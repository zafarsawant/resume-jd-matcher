# Session Summary
**Date:** 2026-06-21
**Project:** Resume ↔ JD Matcher (PM Curve Capstone)

---

## What We Did

### 1. Defined the Product
Built the problem statement and core product concept:
- **Problem:** Candidates waste time applying to roles they have little chance of hearing back from
- **Solution:** Score a resume against a specific JD, flag gaps by severity, suggest rewrite-ready edits, generate a cover letter
- **Core loop:** Upload resume + provide JD → get score + gaps + suggestions + cover letter in under 2 minutes

### 2. Created the Full Build Plan (`plan.md`)
Laid out the complete technical plan including:
- Tech stack: Python, Claude (claude-sonnet-4-6), pdfplumber, python-docx, Streamlit
- Architecture: Parser → Matcher (Claude) → Formatter, orchestrated via UI
- File structure for the project
- 7-step build sequence from parser through prompt calibration
- Scoring rubric with 5 weighted dimensions
- Risks and mitigations
- 7 milestones from M1 (parser) to M7 (20 test pairs pass quality bar)

### 3. Created the PRD (`PRD.md`) — v1.1
Full product requirements document covering:
- User flow, functional requirements, non-functional requirements
- Output data contract (JSON schema)
- Resolved 4 open design questions (see below)
- Updated with 2 product changes (URL input, cover letter)

### 4. Resolved 4 Design Questions
| Question | Decision |
|---|---|
| Suggest adding Skills section if missing? | Yes — always flag as structural gap if JD has hard skill requirements |
| Overqualification override Apply? | No — keep Apply but show visible warning |
| Show recoverable score points in Maybe? | No — just show gaps and suggestions |
| Thin JD handling (<50 words)? | Hard reject with clear error message |

### 5. Added 2 Product Changes to PRD
1. **JD via URL** — Accept any public job posting URL (LinkedIn, Naukri, iimjobs, or other); scrape and extract JD text automatically; fallback to paste if blocked
2. **Cover letter generation** — In scope for v1; ≤500 characters, 2–3 paragraphs, grounded in resume, references role/company from JD

### 6. Competitive Research (`competition-rtb-gaps-moat.md`)
Benchmarked LinkedIn, Naukri, and IIMjobs job matchers:

**Key finding:** All three are profile matchers, not document-level JD-specific analyzers.

**Our RTBs:**
- Resume-first (not profile-first) — we analyze what the recruiter actually receives
- JD-specific scoring, not generic completeness check
- Every gap cites the JD — no hallucinated requirements
- Rewrite-ready suggestions (copy-paste, not vague advice)
- Works across all job portals — not locked to one platform
- Cover letter bundled — no competitor does this
- Overqualification detection — all three competitors miss this

**Structural gaps vs competitors (moats we cannot cross):**
- LinkedIn network/connection signal
- Application volume data (Naukri)
- Recruiter-side discovery (LinkedIn, Naukri)
- Historical callback rate data (Naukri)

**Conclusion:** Our moat is candidate-side depth. We win by being the most useful tool before hitting Apply — not by becoming a job board.

### 7. Designed UX and Data Schema
- Streamlit layout: two-column input (resume + JD) → Analyze button → results (score gauge, dimension breakdown, gaps, suggestions, cover letter)
- Full Pydantic schema defined for `MatchInput`, `MatchOutput`, `Gap`, `Suggestion`, `DimensionScores`
- `jd_quote` is non-optional on `Gap` to enforce no-hallucination at schema level
- `current_text` is optional on `Suggestion` to handle missing sections

---

## Key Decisions Locked

| Decision | Choice |
|---|---|
| UI | Streamlit web app (no CLI) |
| Resume input | PDF or DOCX, max 2 pages |
| JD input | URL / PDF / DOCX (max 2 pages) / paste |
| LLM | claude-sonnet-4-6 with structured output |
| Scoring dimensions | Skills 35%, Experience 25%, Keywords 20%, Education 10%, Seniority 10% |
| Apply threshold | ≥ 72 |
| Maybe threshold | 55–71 |
| Skip threshold | < 55 |
| Overqualification | Warning flag, no recommendation override |
| Cover letter limit | ≤ 500 characters, 2–3 paragraphs |
| Missing Skills section | Always flag + suggest adding |
| Thin JD | Reject if < 50 words |

---

## Files Created This Session

| File | Purpose |
|---|---|
| `plan.md` | Full technical build plan |
| `PRD.md` | Product requirements document (v1.1) |
| `competition-rtb-gaps-moat.md` | Competitive research vs LinkedIn, Naukri, IIMjobs |
| `SESSION_SUMMARY.md` | This file |

---

## Next Steps

1. **Start building** — nothing has been coded yet; all planning is complete
2. **Step 1: `parser.py`** — text extraction from PDF, DOCX, and URL (scraping)
   - `extract_text(file_path)` for resume and JD files
   - `scrape_jd(url)` with BeautifulSoup + fallback handling
   - Enforce 2-page limit; reject thin JDs (<50 words)
3. **Step 2: `models.py`** — implement the Pydantic schema designed this session
4. **Step 3: Prompt design** — system + user prompt for Claude; few-shot examples for gap and suggestion quality
5. **Step 4: `matcher.py`** — Claude API call with structured output
6. **Step 5: `formatter.py`** + **`main.py`** — Streamlit UI
7. **Step 6: Calibration** — test with 10–20 real resume/JD pairs; tune scoring weights
