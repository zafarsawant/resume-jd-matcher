# Competitive Research: Resume ↔ JD Matcher
## LinkedIn vs Naukri vs IIMjobs vs Our Tool

---

## What Each Platform Actually Does

| Capability | LinkedIn | Naukri | IIMjobs | Our Tool |
|---|---|---|---|---|
| Match basis | LinkedIn profile, not resume | Profile completeness + keywords | Profile-based job reco | Actual resume vs specific JD |
| Match score | Yes — skill % match | Yes — resume score + % match | Basic job reco, no score | Yes — 5-dimension weighted score |
| Gap identification | Missing skills list only | Generic profile gaps | None | Gaps ranked by severity, cited from JD |
| Rewrite suggestions | LinkedIn Learning courses (not resume edits) | Generic "add more details" | None | Section-level copy-paste rewrites |
| Cover letter | No | No | No | Yes — ≤500 chars, JD-tailored |
| JD input | Fixed — the job you're viewing | Fixed — their listings only | Fixed — their listings only | Any URL, file upload, or paste |
| Overqualification signal | No | No | No | Yes — warning flag |
| ATS keyword check | Partial | Partial | No | Yes — explicit keyword dimension |
| Works outside platform | No | No | No | Yes — any job from any source |

---

## RTBs (Reasons to Believe) — Our Tool vs Competition

| RTB | Why It Matters |
|---|---|
| **Resume-first, not profile-first** | Competitors score your static profile. We score the actual document a recruiter receives — which is what actually gets screened |
| **JD-specific, not generic** | LinkedIn/Naukri score resume completeness. We score fit against one specific role |
| **Every gap cites the JD** | No hallucinated gaps. Candidates know exactly what the recruiter is reading vs what they submitted |
| **Rewrite-ready suggestions** | Competitors say "add more skills." We say "change line 3 of your Experience section to this exact text" |
| **Works across all job portals** | Not locked to one platform. Paste a Naukri URL or an IIMjobs URL — same analysis |
| **Cover letter in one click** | No competitor bundles this. Candidate leaves with a resume analysis + a ready-to-send cover letter |
| **Overqualification detection** | All three competitors miss this. A Director applying for a Senior role gets flagged before wasting an application |

---

## Gaps — Where Competitors Beat Us

| Gap | Who Has It | Impact |
|---|---|---|
| **Network signal** | LinkedIn | LinkedIn knows if you have a 1st/2nd degree connection at the company — a signal we can never replicate |
| **Application volume data** | Naukri | Naukri shows how many people applied — helps candidates self-select out of hyper-competitive roles |
| **Recruiter-side matching** | LinkedIn, Naukri | Recruiters actively search these platforms. Our tool is candidate-side only — no recruiter discovery |
| **Historical response rate data** | Naukri | Naukri can infer which resume types get callbacks based on platform data. We have no historical signal |
| **Portfolio / multi-resume management** | Naukri | Power users managing 20+ applications need this; we don't offer it in v1 |
| **Company intelligence** | LinkedIn | Culture, team size, recent news — context that helps candidates write better cover letters |

---

## Moat Assessment

### Our Structural Advantages
- **Document-level analysis** — competitors match profiles, we match the actual resume the recruiter sees
- **Platform-agnostic** — works with any job posting URL, not just listings on our platform
- **Specificity of output** — JD-cited gaps and copy-paste rewrites are genuinely differentiated
- **Bundled cover letter** — no competitor combines matching + cover letter in one workflow

### Gaps We Cannot Cross (Structural Moats of Competitors)
LinkedIn, Naukri, and IIMjobs have platform-side data we will never have:
- Network and connection graphs (LinkedIn)
- Recruiter search and active hiring signals (LinkedIn, Naukri)
- Application volume and competition density (Naukri)
- Historical callback rates by resume type (Naukri)

**Conclusion:** These are moats we should not try to cross in v1. Our moat is the opposite side of the table — candidate-side depth, not platform breadth. The product wins by being the most useful tool a candidate can use *before* hitting Apply, not by becoming a job board.
