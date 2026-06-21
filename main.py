from __future__ import annotations
import streamlit as st

from models import JDInput, MatchInput, ResumeInput
from matcher import match
from parser import extract_from_file, extract_from_url


@st.cache_data(show_spinner=False)
def _cached_match(resume_text: str, jd_text: str):
    from models import ResumeInput, JDInput, MatchInput
    return match(MatchInput(resume=ResumeInput(text=resume_text, page_count=1), jd=JDInput(text=jd_text, source="paste")))

st.set_page_config(page_title="Resume ↔ JD Matcher", layout="wide")
st.title("Resume ↔ JD Matcher")
st.caption("Score your resume against a job description, fix the gaps, and get a cover letter — in under 2 minutes.")

# ── Severity colours ──────────────────────────────────────────────────────────
SEVERITY_ICON = {"critical": "🔴", "moderate": "🟡", "minor": "🟢"}
SCORE_COLOR = lambda s: "#2ecc71" if s >= 72 else "#f39c12" if s >= 55 else "#e74c3c"

# ── Input columns ─────────────────────────────────────────────────────────────
col_resume, col_jd = st.columns(2)

with col_resume:
    st.subheader("Your Resume")
    resume_file = st.file_uploader("Upload PDF or DOCX (max 2 pages)", type=["pdf", "docx"], key="resume")

with col_jd:
    st.subheader("Job Description")
    jd_tab_url, jd_tab_file, jd_tab_paste = st.tabs(["🔗 URL", "📄 File", "📋 Paste"])

    with jd_tab_url:
        jd_url = st.text_input("Paste job posting URL (Naukri, IIMjobs, or any public URL)")

    with jd_tab_file:
        jd_file = st.file_uploader("Upload PDF or DOCX (max 2 pages)", type=["pdf", "docx"], key="jd")

    with jd_tab_paste:
        jd_paste = st.text_area("Paste job description here", height=200)

# ── Analyze button ─────────────────────────────────────────────────────────────
st.divider()
analyze = st.button("Analyze Match", type="primary", use_container_width=True)

if analyze:
    errors = []

    # Validate resume
    if not resume_file:
        errors.append("Please upload your resume.")

    # Determine JD source
    jd_source = None
    if jd_url.strip():
        jd_source = "url"
    elif jd_file:
        jd_source = "file"
    elif jd_paste.strip():
        jd_source = "paste"
    else:
        errors.append("Please provide a job description via URL, file upload, or paste.")

    if errors:
        for e in errors:
            st.error(e)
        st.stop()

    if jd_source == "file" and resume_file and jd_file:
        if resume_file.read() == jd_file.read():
            st.error("The resume and job description appear to be the same file. Please check the uploaded files.")
            st.stop()
        resume_file.seek(0)
        jd_file.seek(0)

    with st.spinner("Analyzing your resume against the job description..."):
        try:
            # Parse resume
            resume_bytes = resume_file.read()
            resume_text, resume_pages = extract_from_file(resume_bytes, resume_file.name)
            resume_input = ResumeInput(text=resume_text, page_count=resume_pages)

            # Parse JD
            if jd_source == "url":
                jd_text = extract_from_url(jd_url.strip())
                jd_input = JDInput(text=jd_text, source="url", source_url=jd_url.strip())
            elif jd_source == "file":
                jd_bytes = jd_file.read()
                jd_text, jd_pages = extract_from_file(jd_bytes, jd_file.name)
                jd_input = JDInput(text=jd_text, source="file", page_count=jd_pages)
            else:
                jd_input = JDInput(text=jd_paste.strip(), source="paste")

            result = _cached_match(resume_input.text, jd_input.text)

        except ValueError as e:
            st.error(str(e))
            st.stop()
        except Exception as e:
            st.error(f"Something went wrong: {e}")
            st.stop()

    # ── Results ───────────────────────────────────────────────────────────────
    st.divider()

    # Score + recommendation
    score_col, rec_col = st.columns([2, 1])
    with score_col:
        st.subheader("Match Score")
        color = SCORE_COLOR(result.overall_score)
        st.markdown(
            f"<h1 style='color:{color};margin:0'>{result.overall_score} / 100</h1>",
            unsafe_allow_html=True,
        )
        st.progress(result.overall_score / 100)

    with rec_col:
        st.subheader("Recommendation")
        rec_map = {
            "apply": ("✅ APPLY", "success"),
            "maybe": ("⚠️ MAYBE", "warning"),
            "skip":  ("❌ SKIP",  "error"),
        }
        label, kind = rec_map[result.recommendation]
        getattr(st, kind)(label)
        if result.overqualification_warning:
            st.warning("⚠️ Overqualification detected — you may be above the target level for this role.")

    st.caption(result.summary)

    # Dimension scores
    st.subheader("Score Breakdown")
    d = result.dimension_scores
    dim_cols = st.columns(5)
    dims = [
        ("Skills Match", d.skills_match, "35%"),
        ("Experience", d.experience_level, "25%"),
        ("Keywords", d.keywords, "20%"),
        ("Education", d.education, "10%"),
        ("Seniority Fit", d.seniority_fit, "10%"),
    ]
    for col, (label, score, weight) in zip(dim_cols, dims):
        with col:
            st.metric(label=f"{label} ({weight})", value=f"{score}/100")
            st.progress(score / 100)

    st.divider()

    # Gaps
    st.subheader("Gaps")
    if not result.gaps:
        st.success("No significant gaps found.")
    else:
        for gap in result.gaps:
            icon = SEVERITY_ICON[gap.severity]
            with st.expander(f"{icon} {gap.severity.upper()} — {gap.description}"):
                st.markdown(f"**Type:** {gap.type.replace('_', ' ').title()}")
                st.markdown(f"**From JD:** *\"{gap.jd_quote}\"*")

    st.divider()

    # Suggestions
    st.subheader("Suggested Rewrites")
    if not result.suggestions:
        st.info("No rewrites suggested.")
    else:
        for s in result.suggestions:
            with st.expander(f"✏️ {s.section} section"):
                if s.current_text:
                    st.markdown("**Before:**")
                    st.code(s.current_text, language=None)
                else:
                    st.markdown("**Before:** *(section does not exist — add it)*")
                st.markdown("**After:**")
                st.code(s.suggested_text, language=None)
                st.caption(f"Why: {s.rationale}")
                st.button(
                    "Copy suggestion",
                    key=f"copy_{s.section}_{hash(s.suggested_text)}",
                    on_click=lambda text=s.suggested_text: st.write(text),
                )

    st.divider()

    # Cover letter
    st.subheader("Cover Letter")
    st.markdown(
        f"<div style='background:#f8f9fa;padding:16px;border-radius:8px;white-space:pre-wrap'>{result.cover_letter}</div>",
        unsafe_allow_html=True,
    )
    char_count = len(result.cover_letter)
    st.caption(f"{char_count} / 500 characters")
    st.code(result.cover_letter, language=None)
