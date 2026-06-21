# Product Requirements Document
## Resume ↔ Job Description Matcher

**Version:** 1.1
**Date:** 2026-06-21
**Status:** Draft

---

## 1. Problem Statement

Job seekers waste significant time tailoring resumes and writing cover letters for roles they have little chance of getting a recruiter response from. There is no fast, objective way to know — before investing that time — whether a resume is competitive for a specific job description.

**Core problem:** Candidates cannot quickly assess their fit for a role and act on specific, actionable gaps before applying.

---

## 2. Goal

Build a tool that scores a resume against a job description, identifies gaps ranked by severity, and suggests specific rewrite-ready edits — enabling candidates to decide "apply or skip" in under 2 minutes.

---

## 3. Target User

**Primary:** Active job seekers applying to 5–20 roles simultaneously who want to triage and tailor efficiently.

**User pain:**
- Applying blindly to roles they are underqualified or overqualified for
- Spending hours tailoring resumes without knowing if the effort will move the needle
- Not knowing which specific gaps are hurting their chances

---

## 4. Success Metrics

| Metric | Target |
|---|---|
| Time to decision (apply/skip) | < 2 minutes per role |
| Suggestion actionability | User can copy-paste suggestion without rewriting it |
| Score calibration | Score ≥ 72 reliably maps to "worth applying" |
| Gap accuracy | No hallucinated gaps — every gap cites the JD |

---

## 5. Scope

### In Scope (v1)
- Resume upload (PDF or DOCX, max 2 pages)
- Job description via URL (LinkedIn, Naukri, iimjobs, or any public job posting URL), file upload (PDF or DOCX, max 2 pages), or paste as text
- Match score across 5 dimensions
- Apply / Maybe / Skip recommendation
- Ranked gap list with severity and JD citation
- Section-level rewrite suggestions
- Cover letter generation (≤ 500 characters, 2–3 paragraphs)

### Out of Scope (v1)
- Multi-resume management or storage
- Job tracking dashboard
- Browser extension or ATS integration
- Account creation or login
- Saving past analyses

---

## 6. User Flow

```
1. User lands on app
2. Uploads resume (PDF/DOCX, ≤ 2 pages)
3. Provides JD via one of three methods:
   a. Pastes a job posting URL (LinkedIn, Naukri, iimjobs, or any public URL)
   b. Uploads JD file (PDF/DOCX, ≤ 2 pages)
   c. Pastes JD text directly
4. Clicks "Analyze"
5. Sees:
   a. Overall match score (0–100) + recommendation (Apply / Maybe / Skip)
   b. Dimension scores (skills, experience, keywords, education, seniority)
   c. Ranked gap list (critical → moderate → minor), each citing JD text
   d. Rewrite suggestions per gap, tied to specific resume section
   e. Generated cover letter (≤ 500 characters, 2–3 paragraphs) with copy-to-clipboard
```

---

## 7. Functional Requirements

### 7.1 File Upload, URL & Parsing

| ID | Requirement |
|---|---|
| F1 | Accept PDF and DOCX for both resume and JD |
| F2 | Reject files exceeding 2 pages with a clear error message |
| F3 | Accept pasted plain text as an alternative input for JD |
| F4 | Strip non-content elements (headers, footers, page numbers) before processing |
| F5 | Show a clear error if file is unreadable or unsupported format |
| F6 | Accept a public job posting URL as JD input; scrape and extract the job description text automatically |
| F7 | Support URL scraping for LinkedIn, Naukri, iimjobs, and any other publicly accessible job posting page |
| F8 | If URL scraping fails (login wall, JavaScript-rendered content, blocked), show a clear error asking the user to paste the JD text instead |
| F9 | Strip boilerplate from scraped pages (navigation, ads, footer, "similar jobs") — extract only the job description content |

### 7.2 Matching & Scoring

| ID | Requirement |
|---|---|
| F6 | Produce an overall match score from 0–100 |
| F7 | Score across 5 dimensions: Skills Match (35%), Experience Level (25%), Keywords (20%), Education (10%), Seniority Fit (10%) |
| F8 | Output a recommendation: Apply (≥ 72), Maybe (55–71), Skip (< 55) |
| F8a | If seniority fit is critically low (overqualified), keep the Apply recommendation but display a visible overqualification warning so the user can make the final call |
| F9 | Every gap must include a direct quote from the JD as evidence — no invented requirements |
| F10 | Classify each gap by type: missing_skill, weak_experience, missing_keyword, overqualified, underqualified |
| F11 | Classify each gap by severity: critical, moderate, minor |
| F12a | If the JD input is below 50 words, reject it with a clear error message asking the user to paste a more complete description |

### 7.3 Suggestions

| ID | Requirement |
|---|---|
| F13 | Each suggestion must be tied to a specific resume section (Experience, Skills, Summary, Education) |
| F14 | Suggestions must include current text and suggested replacement text — not generic advice |
| F15 | Each suggestion must include a rationale explaining which gap it addresses |
| F16 | If the resume has no Skills section and the JD lists hard skill requirements, always flag it as a structural gap and suggest adding a Skills section with recommended content |

### 7.4 Cover Letter Generation

| ID | Requirement |
|---|---|
| F17 | Generate a cover letter tailored to the specific role and JD |
| F18 | Cover letter must not exceed 500 characters |
| F19 | Cover letter must be structured in 2–3 paragraphs |
| F20 | Cover letter must be grounded in the candidate's resume — no invented credentials |
| F21 | Cover letter must reference the role or company name if detectable from the JD |
| F22 | Display cover letter with a copy-to-clipboard button |

### 7.5 UI

| ID | Requirement |
|---|---|
| F15 | Web app built in Streamlit (no CLI) |
| F16 | File uploaders for resume and JD on the same screen |
| F17 | Display overall score as a visual gauge or progress bar |
| F18 | Display dimension scores as a breakdown below the overall score |
| F19 | Display gaps ranked by severity (critical first) |
| F20 | Display suggestions in a copy-to-clipboard format |
| F21 | Show processing state while analysis runs |

---

## 8. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NF1 | Analysis must complete in under 30 seconds |
| NF2 | API key stored in `.env`, never exposed in UI or logs |
| NF3 | No resume or JD content is stored after the session ends |
| NF4 | App must handle malformed PDFs gracefully with a user-facing error, not a crash |

---

## 9. Scoring Rubric

| Dimension | Weight | What It Measures |
|---|---|---|
| Skills match | 35% | Hard skills listed in JD present in resume |
| Experience level | 25% | Years of experience and domain alignment |
| Keywords | 20% | ATS-critical terms from JD present in resume |
| Education | 10% | Degree and certification requirements met |
| Seniority fit | 10% | Career-stage alignment; flags over/underqualification |

**Recommendation thresholds:**
- **Apply** — score ≥ 72: strong enough fit to be worth submitting
- **Maybe** — score 55–71: addressable gaps; apply after targeted rewrites
- **Skip** — score < 55: too many critical gaps; effort better spent elsewhere

---

## 10. Output Data Contract

```json
{
  "overall_score": 72,
  "recommendation": "apply",
  "dimension_scores": {
    "skills_match": 80,
    "experience_level": 65,
    "keywords": 70,
    "education": 90,
    "seniority_fit": 60
  },
  "gaps": [
    {
      "type": "missing_skill",
      "severity": "critical",
      "description": "JD requires Salesforce CRM; resume has no mention",
      "jd_quote": "3+ years experience with Salesforce required"
    }
  ],
  "suggestions": [
    {
      "section": "Experience",
      "current_text": "Managed client accounts",
      "suggested_text": "Managed 25+ enterprise client accounts using Salesforce CRM, driving 18% retention improvement",
      "rationale": "Adds Salesforce keyword and quantifies impact — directly addresses critical gap"
    }
  ],
  "summary": "Strong skills match but experience level signals junior; 3 critical gaps are addressable with rewrites",
  "cover_letter": "Dear Hiring Team,\n\nParagraph 1: hook tied to the role and company.\n\nParagraph 2: strongest 1-2 resume highlights that directly address JD requirements.\n\nParagraph 3: brief close expressing interest and fit."
}
```

---

## 11. Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Claude hallucinates gaps not in JD | Require JD direct quote for every gap in prompt |
| Score feels uncalibrated | Calibrate against 20 real resume/JD pairs; tune dimension weights |
| Poor PDF text extraction | Fallback to raw text paste; show clear error if extraction fails |
| JD too long for context window | Truncate "About Us" and "Benefits" sections first; enforce 2-page upload limit |
| Suggestions too generic to act on | Few-shot examples in prompt contrasting vague vs. specific suggestions |
| Overfit to keyword matching | Instruct Claude to weight semantic similarity, not just exact keyword match |
| URL scraping blocked (LinkedIn login wall, JS-rendered pages) | Show clear error; prompt user to paste JD text; consider `httpx` + `BeautifulSoup` with fallback to `playwright` for JS-heavy pages |
| Scraped page contains noise (ads, nav, related jobs) | Extract only the main job description block; strip known boilerplate patterns per site |
| Cover letter exceeds 500 characters | Enforce character limit in prompt; validate output length and re-prompt if exceeded |
| Cover letter feels generic | Ground every sentence in resume content; instruct Claude not to use filler phrases |

---

## 12. Resolved Design Decisions

| Question | Decision |
|---|---|
| Suggest adding Skills section if resume lacks one? | Yes — always flag as a structural gap if JD lists hard skill requirements |
| Should overqualification override Apply recommendation? | No override — keep Apply but show a visible overqualification warning |
| Should Maybe show recoverable score points? | No — show gaps and suggestions only; score estimation is unreliable |
| What if JD is too short or unstructured? | Reject if < 50 words with a clear error asking for a more complete description |
