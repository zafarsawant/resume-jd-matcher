from __future__ import annotations
import io
import re
from typing import Tuple
from urllib.parse import urlparse

import httpx
import pdfplumber
from bs4 import BeautifulSoup
from docx import Document

LINKEDIN_DOMAINS = {"linkedin.com", "www.linkedin.com"}
MIN_JD_WORDS = 50


def _clean(text: str) -> str:
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


# ── PDF ──────────────────────────────────────────────────────────────────────

def _extract_pdf(file_bytes: bytes) -> Tuple[str, int]:
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        page_count = len(pdf.pages)
        pages = []
        for page in pdf.pages:
            text = page.extract_text(x_tolerance=2, y_tolerance=2)
            if text:
                pages.append(text)
        return _clean("\n\n".join(pages)), page_count


# ── DOCX ─────────────────────────────────────────────────────────────────────

def _extract_docx(file_bytes: bytes) -> Tuple[str, int]:
    doc = Document(io.BytesIO(file_bytes))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    # Estimate page count: ~300 words per page
    word_count = sum(len(p.split()) for p in paragraphs)
    page_count = max(1, round(word_count / 300))
    return _clean("\n\n".join(paragraphs)), page_count


# ── URL scraping ──────────────────────────────────────────────────────────────

def _is_linkedin(url: str) -> bool:
    try:
        return urlparse(url).hostname in LINKEDIN_DOMAINS
    except Exception:
        return False


def _scrape_url(url: str) -> str:
    if _is_linkedin(url):
        raise ValueError(
            "LinkedIn blocks automated access. Please copy and paste the job "
            "description text directly into the text box."
        )

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }
    try:
        resp = httpx.get(url, headers=headers, follow_redirects=True, timeout=15)
        resp.raise_for_status()
    except httpx.HTTPStatusError as e:
        raise ValueError(f"Could not fetch URL (HTTP {e.response.status_code}). Try pasting the JD text instead.")
    except httpx.RequestError:
        raise ValueError("Could not reach the URL. Check the link or paste the JD text instead.")

    soup = BeautifulSoup(resp.text, "html.parser")

    # Remove boilerplate elements
    for tag in soup(["script", "style", "nav", "header", "footer",
                      "aside", "form", "iframe", "noscript"]):
        tag.decompose()

    # Try known job description containers first
    jd_selectors = [
        {"class": re.compile(r"job.?description", re.I)},
        {"class": re.compile(r"job.?detail", re.I)},
        {"id": re.compile(r"job.?description", re.I)},
        {"class": re.compile(r"description", re.I)},
    ]
    for selector in jd_selectors:
        container = soup.find(attrs=selector)
        if container:
            text = container.get_text(separator="\n")
            if len(text.split()) >= MIN_JD_WORDS:
                return _clean(text)

    # Fallback: main content or body
    main = soup.find("main") or soup.find("article") or soup.body
    text = main.get_text(separator="\n") if main else soup.get_text(separator="\n")
    return _clean(text)


# ── Public API ────────────────────────────────────────────────────────────────

def extract_from_file(file_bytes: bytes, filename: str) -> Tuple[str, int]:
    """Extract text and page count from an uploaded PDF or DOCX file."""
    name = filename.lower()
    if name.endswith(".pdf"):
        return _extract_pdf(file_bytes)
    elif name.endswith(".docx"):
        return _extract_docx(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: {filename}. Please upload a PDF or DOCX.")


def extract_from_url(url: str) -> str:
    """Scrape JD text from a public job posting URL."""
    return _scrape_url(url)
