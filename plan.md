# Resume ↔ JD Matcher — Full Build Plan

## Problem Statement

Help candidates apply only to jobs where they have a real chance of getting a response from a recruiter. The tool scores a resume against a job description, flags gaps, and suggests tailored edits to improve the match.

---

## 1. Product Scope

**Core loop:** User pastes/uploads a resume + pastes a JD → gets a match score, ranked gap list, and specific rewrite suggestions.

**Out of scope (v1):** Multi-resume management, job tracking dashboard, browser extension, ATS simulation, cover letter generation.

**Primary user:** Active job seeker applying to 5–20 roles, wants to triage quickly before spending time on tailoring.

**Success metric:** User can decide "apply or skip" in under 2 minutes, with suggestions specific enough to act on without re-reading the JD.

---

## 2. Tech Stack Decisions

| Layer | Choice | Reason |
|---|---|---|
| Language | Python | Best library support for PDF/DOCX parsing |
| LLM | Claude (claude-sonnet-4-6) | Structured output, long context for resume+JD, instruction following |
| Resume parsing | `pdfplumber` (PDF), `python-docx` (DOCX), plain text fallback | Handles most real-world formats |
| Output format | JSON from Claude → rendered in terminal or simple web UI | Structured enough to validate, flexible to render |
| UI (v1) | Streamlit web app | Fast to build, no CLI |
| Config | `.env` for API key | Standard |

---

## 3. Data Model

**Input:**
```
resume: raw text (extracted from PDF/DOCX upload or pasted)
jd: raw text (extracted from PDF/DOCX upload or pasted)
```

**Output contract (what Claude must return):**
```json
{
  "overall_score": 72,
  "recommendation": "apply" | "maybe" | "skip",
  "dimension_scores": {
    "skills_match": 80,
    "experience_level": 65,
    "keywords": 70,
    "education": 90,
    "seniority_fit": 60
  },
  "gaps": [
    {
      "type": "missing_skill" | "weak_experience" | "missing_keyword" | "overqualified" | "underqualified",
      "severity": "critical" | "moderate" | "minor",
      "description": "JD requires Salesforce CRM; resume has no mention",
      "jd_quote": "3+ years experience with Salesforce required"
    }
  ],
  "suggestions": [
    {
      "section": "Experience" | "Skills" | "Summary" | "Education",
      "current_text": "Managed client accounts",
      "suggested_text": "Managed 25+ enterprise client accounts using Salesforce CRM, driving 18% retention improvement",
      "rationale": "Adds Salesforce keyword and quantifies impact — directly addresses critical gap"
    }
  ],
  "summary": "Strong skills match but experience level signals junior; 3 critical gaps are addressable with rewrites"
}
```

---

## 4. Architecture

```
┌─────────────────────────────────────────────┐
│                   UI Layer                  │
│         (CLI or Streamlit web app)          │
└──────────────┬──────────────────────────────┘
               │
┌──────────────▼──────────────────────────────┐
│              Orchestrator                   │
│   - accepts resume file/text + JD text      │
│   - calls parser → matcher → formatter      │
└──────┬───────────────────────┬──────────────┘
       │                       │
┌──────▼──────┐       ┌────────▼────────────┐
│   Parser    │       │   Matcher (Claude)  │
│  - PDF      │       │  - score            │
│  - DOCX     │       │  - gaps             │
│  - plain    │       │  - suggestions      │
└─────────────┘       └─────────────────────┘
```

---

## 5. File Structure

```
resume-jd-matcher/
├── main.py                  # entry point (CLI or Streamlit)
├── parser.py                # resume + JD text extraction
├── matcher.py               # Claude API call + prompt
├── prompts/
│   └── match_prompt.txt     # system + user prompt templates
├── formatter.py             # render output to terminal/UI
├── models.py                # Pydantic models for input/output
├── tests/
│   ├── sample_resumes/      # 5-10 real resume fixtures
│   ├── sample_jds/          # 5-10 real JD fixtures
│   └── test_matcher.py      # prompt calibration tests
├── .env                     # ANTHROPIC_API_KEY
├── requirements.txt
└── README.md
```

---

## 6. Build Sequence

### Step 1 — Parser (`parser.py`)
- `extract_text(file_path)` → plain text string
- Handles PDF (pdfplumber), DOCX (python-docx), .txt — for both resume and JD
- Strips headers/footers, page numbers, tables → clean prose

### Step 2 — Data models (`models.py`)
- `MatchInput`: resume_text, jd_text
- `MatchOutput`: overall_score, recommendation, dimension_scores, gaps, suggestions, summary
- Use Pydantic for validation

### Step 3 — Prompt design (`prompts/match_prompt.txt`)
- System prompt: defines scorer role, scoring rubric, output schema
- User prompt: injects `{resume_text}` and `{jd_text}`
- Critical: instruct Claude to quote JD text for each gap (prevents hallucination)
- Use `claude-sonnet-4-6` with structured output / tool use for guaranteed JSON

### Step 4 — Matcher (`matcher.py`)
- `match(resume_text, jd_text) → MatchOutput`
- Calls Claude API with prompt
- Parses and validates structured JSON response
- Handles token limits: if resume+JD > context limit, truncate JD secondary sections first

### Step 5 — Formatter (`formatter.py`)
- Terminal: colored output, score bar, ranked gaps, suggestions as diffs
- Streamlit (v1.5+): score gauge, expandable gap cards, copy-to-clipboard for suggestions

### Step 6 — CLI / UI entry point (`main.py`)
- CLI: `python main.py --resume path/to/resume.pdf --jd "paste JD here or path"`
- Streamlit: two text areas + file uploader + "Analyze" button

### Step 7 — Prompt calibration (tests)
- Run 10–20 real resume/JD pairs
- Check: does score ≥75 actually feel like a strong match?
- Check: are gaps real gaps, not hallucinated ones?
- Check: are suggestions specific enough to copy-paste?
- Iterate prompt until results are trustworthy

---

## 7. Prompt Engineering Strategy (the hardest part)

**Key constraints to bake into the prompt:**
1. Every gap must cite a direct quote from the JD — no invented requirements
2. Suggestions must be rewrite-ready, not vague advice like "add more metrics"
3. Score must be calibrated to recruiter behavior, not keyword density — 60 = "long shot", 75 = "worth applying", 90 = "strong fit"
4. Seniority mismatch (overqualified) must surface as a gap, not a positive signal
5. Soft skills gaps (leadership, communication) should be `minor` severity unless the JD explicitly lists them as requirements

**Prompt structure:**
```
[System]
You are an expert technical recruiter scoring a resume against a job description.
Your output must be grounded strictly in the JD text — never invent requirements.
...scoring rubric...
Return structured JSON matching this schema exactly: ...

[User]
## Resume
{resume_text}

## Job Description
{jd_text}
```

---

## 8. Scoring Rubric (weights)

| Dimension | Weight | What it measures |
|---|---|---|
| Skills match | 35% | Hard skills in JD present in resume |
| Experience level | 25% | Years + seniority alignment |
| Keywords | 20% | ATS-critical terms from JD |
| Education | 10% | Degree requirements met |
| Seniority fit | 10% | Not overqualified/underqualified |

**Recommendation thresholds:**
- `apply`: score ≥ 72
- `maybe`: score 55–71 (worth applying if you can close 1–2 gaps with rewrites)
- `skip`: score < 55

---

## 9. Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Claude hallucinates gaps | Require JD quote for every gap in prompt |
| Score feels arbitrary | Calibrate against 20 real pairs, tune weights |
| Poor PDF extraction | Fallback to raw text paste if pdfplumber fails |
| JD too long (token limit) | Truncate JD "about us" / "benefits" sections first |
| Suggestions too generic | Few-shot examples in prompt of bad vs good suggestions |
| Overfit to keywords | Weight semantic similarity, not just exact keyword match |

---

## 10. Milestones

| Milestone | Deliverable |
|---|---|
| M1 | Parser works on PDF, DOCX, txt |
| M2 | Claude returns valid structured JSON for any resume+JD pair |
| M3 | Scores feel calibrated across 10 test pairs |
| M4 | Suggestions are specific enough to copy-paste |
| M5 | CLI works end-to-end |
| M6 | Streamlit UI works end-to-end |
| M7 | 20 test pairs pass quality bar |
