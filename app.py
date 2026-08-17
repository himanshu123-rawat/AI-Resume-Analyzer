import streamlit as st
from utils import (
    extract_text_from_pdf,
    analyze_resume,
    match_job_description,
    get_career_insights,
    get_executive_feedback,
    get_interview_questions,
    generate_pdf_report,
    generate_interview_pdf,
)

import os
import streamlit as st

# ─── Page Setup ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="⚡",
    layout="centered",
)

# Securely load API Key from Streamlit Secrets, Environment Variable, or default key
GROQ_KEY = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY", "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"))

# Inject custom CSS
try:
    with open("style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
except Exception:
    pass

# ─── App Header ───────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="text-align: center; margin-bottom: 2rem; padding-top: 1rem;">
        <div style="display: inline-flex; align-items: center; gap: 0.5rem; background: rgba(99, 102, 241, 0.1); border: 1px solid rgba(99, 102, 241, 0.2); padding: 0.35rem 0.85rem; border-radius: 99px; font-size: 0.8rem; font-weight: 600; color: #a5b4fc; margin-bottom: 1rem;">
            <span>⚡ Next-Gen AI Career Assistant</span>
        </div>
        <h1 style="font-size: 2.5rem; font-weight: 800; color: #ffffff; margin: 0 0 0.5rem 0; letter-spacing: -0.03em;">
            AI Resume Analyzer
        </h1>
        <p style="font-size: 1rem; color: #9ca3af; max-width: 540px; margin: 0 auto; line-height: 1.5;">
            Get instant ATS score evaluations, job match scores, personalized learning roadmaps, and executive interview feedback.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── File Upload Card ─────────────────────────────────────────────────────────
uploaded_file = st.file_uploader(
    "Choose PDF File",
    type=["pdf"],
    label_visibility="collapsed",
)

if not uploaded_file:
    st.markdown(
        """
        <div style="text-align: center; margin-top: 3rem; padding: 3rem 1.5rem; background: rgba(17, 24, 39, 0.4); border: 1px dashed #1f2937; border-radius: 16px;">
            <div style="font-size: 2.2rem; margin-bottom: 0.75rem;">📄</div>
            <div style="font-size: 0.95rem; font-weight: 600; color: #e5e7eb;">Upload your Resume in PDF format</div>
            <div style="font-size: 0.82rem; color: #6b7280; margin-top: 0.35rem;">AI powered evaluation using Llama 3 models</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

# ─── File Info Card ───────────────────────────────────────────────────────────
file_bytes = uploaded_file.read()
file_size_kb = len(file_bytes) / 1024
file_size_str = f"{file_size_kb / 1024:.1f} MB" if file_size_kb > 1024 else f"{file_size_kb:.0f} KB"

st.markdown(
    f"""
    <div style="
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-top: 1rem;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
    ">
        <div style="display: flex; align-items: center; justify-content: space-between;">
            <div style="display: flex; align-items: center; gap: 0.85rem;">
                <div style="
                    width: 42px; height: 42px;
                    display: flex; align-items: center; justify-content: center;
                    background: rgba(99, 102, 241, 0.12);
                    border: 1px solid rgba(99, 102, 241, 0.25);
                    border-radius: 10px;
                    font-size: 1.25rem;
                ">📄</div>
                <div>
                    <div style="font-size: 0.9rem; font-weight: 600; color: #f3f4f6; max-width: 320px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                        {uploaded_file.name}
                    </div>
                    <div style="font-size: 0.78rem; color: #6b7280; margin-top: 0.15rem;">
                        {file_size_str} &nbsp;•&nbsp; PDF Document
                    </div>
                </div>
            </div>
            <div style="
                background: rgba(34, 197, 94, 0.12);
                border: 1px solid rgba(34, 197, 94, 0.25);
                color: #4ade80;
                font-size: 0.75rem;
                font-weight: 600;
                padding: 0.25rem 0.65rem;
                border-radius: 99px;
            ">
                Ready
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── Extract PDF Text ─────────────────────────────────────────────────────────
try:
    with st.spinner("Extracting text..."):
        resume_text, meta = extract_text_from_pdf(file_bytes)
except Exception as e:
    st.error(f"Error reading PDF: {e}")
    st.stop()

if len(resume_text.split()) < 30:
    st.error("Could not extract sufficient text. Please upload a standard text-based PDF resume.")
    st.stop()

st.markdown("<div style='margin-top: 1.75rem;'></div>", unsafe_allow_html=True)

# ─── Analysis Tabs ────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "ATS Analysis", "Job Matching", "Career Path", "Interview Prep"
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — ATS ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    if "ats_data" not in st.session_state:
        with st.spinner("Evaluating with AI..."):
            try:
                st.session_state.ats_data = analyze_resume(resume_text, GROQ_KEY)
            except Exception as e:
                st.error(f"ATS Evaluation Failed: {e}")
                st.stop()

    data = st.session_state.ats_data
    score = data.get("score", 0)
    skills = data.get("skills", [])
    structure = data.get("structure", {})
    strengths = data.get("strengths", [])
    improvements = data.get("improvements", [])
    verdict = data.get("verdict", "")

    st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)

    score_color = "#4ade80" if score >= 75 else "#fbbf24" if score >= 50 else "#f87171"
    score_bg = "rgba(34, 197, 94, 0.08)" if score >= 75 else "rgba(245, 158, 11, 0.08)" if score >= 50 else "rgba(239, 68, 68, 0.08)"
    score_border = "rgba(34, 197, 94, 0.25)" if score >= 75 else "rgba(245, 158, 11, 0.25)" if score >= 50 else "rgba(239, 68, 68, 0.25)"

    st.markdown(
        f"""
        <div style="
            background: {score_bg};
            border: 1px solid {score_border};
            border-radius: 16px;
            padding: 1.5rem 1.75rem;
            margin-bottom: 1.5rem;
            display: flex;
            align-items: center;
            gap: 1.75rem;
        ">
            <div style="text-align: center; flex-shrink: 0;">
                <div style="font-size: 3.25rem; font-weight: 800; color: {score_color}; line-height: 1;">
                    {score}
                </div>
                <div style="font-size: 0.72rem; font-weight: 700; color: {score_color}; letter-spacing: 0.1em; margin-top: 0.35rem; text-transform: uppercase;">
                    ATS Score
                </div>
            </div>
            <div style="border-left: 1px solid {score_border}; padding-left: 1.75rem; flex: 1;">
                <div style="font-size: 0.95rem; color: #f3f4f6; font-weight: 500; line-height: 1.5;">
                    {verdict}
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.progress(score / 100)

    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

    # Resume Sections Checklist
    if structure:
        st.markdown(
            """
            <div style="font-size: 0.8rem; font-weight: 700; color: #6b7280; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.75rem;">
                Key Resume Sections
            </div>
            """,
            unsafe_allow_html=True,
        )
        cols = st.columns(2)
        for i, (section, present) in enumerate(structure.items()):
            icon = "✓" if present else "✗"
            color = "#4ade80" if present else "#f87171"
            bg = "rgba(34, 197, 94, 0.06)" if present else "rgba(239, 68, 68, 0.06)"
            border = "rgba(34, 197, 94, 0.15)" if present else "rgba(239, 68, 68, 0.15)"
            
            cols[i % 2].markdown(
                f"""
                <div style="background: {bg}; border: 1px solid {border}; padding: 0.6rem 0.85rem; border-radius: 8px; margin-bottom: 0.5rem; display: flex; align-items: center; gap: 0.5rem;">
                    <span style="color: {color}; font-weight: 800;">{icon}</span>
                    <span style="font-size: 0.875rem; color: #e5e7eb; font-weight: 500;">{section}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()

    # Detected Skills
    if skills:
        st.markdown(
            """
            <div style="font-size: 0.8rem; font-weight: 700; color: #6b7280; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.75rem;">
                Detected Skills & Competencies
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(" ".join([f"`{s}`" for s in skills]))

    st.divider()

    # Strengths and Improvements
    col_str, col_imp = st.columns(2, gap="large")
    with col_str:
        st.markdown(
            """
            <div style="font-size: 0.8rem; font-weight: 700; color: #4ade80; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.75rem;">
                Strengths
            </div>
            """,
            unsafe_allow_html=True,
        )
        for s in strengths:
            st.markdown(f"• <span style='color: #e5e7eb;'>{s}</span>", unsafe_allow_html=True)

    with col_imp:
        st.markdown(
            """
            <div style="font-size: 0.8rem; font-weight: 700; color: #fbbf24; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.75rem;">
                Areas for Improvement
            </div>
            """,
            unsafe_allow_html=True,
        )
        for imp in improvements:
            st.markdown(f"• <span style='color: #e5e7eb;'>{imp}</span>", unsafe_allow_html=True)

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
    if st.button("Re-evaluate Resume", key="reanalyze"):
        del st.session_state["ats_data"]
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — JOB MATCHING
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)
    st.markdown(
        """
        <div style="font-size: 0.8rem; font-weight: 700; color: #6b7280; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.5rem;">
            Target Job Description
        </div>
        """,
        unsafe_allow_html=True,
    )
    jd_text = st.text_area(
        "Job Description Input",
        height=170,
        placeholder="Paste the full job description or target role requirements here...",
        key="jd_input",
        label_visibility="collapsed",
    )

    c_clear, c_match = st.columns([1, 4])
    with c_clear:
        if st.button("Clear", key="jd_clear"):
            if "jd_data" in st.session_state:
                del st.session_state["jd_data"]
            st.rerun()
    with c_match:
        analyze_clicked = st.button("Calculate Match Score", key="jd_btn", disabled=not jd_text)

    if analyze_clicked:
        if len(jd_text.split()) < 15:
            st.warning("Please paste a complete job description.")
        else:
            with st.spinner("Analyzing alignment with Groq AI..."):
                try:
                    st.session_state.jd_data = match_job_description(resume_text, jd_text, GROQ_KEY)
                except Exception as e:
                    st.error(f"Match evaluation failed: {e}")

    if "jd_data" in st.session_state:
        jd = st.session_state.jd_data
        match_score = jd.get("score", 0)
        status = jd.get("status", "")
        summary = jd.get("summary", "")

        st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

        sc = "#4ade80" if match_score >= 75 else "#fbbf24" if match_score >= 50 else "#f87171"
        sb = "rgba(34, 197, 94, 0.08)" if match_score >= 75 else "rgba(245, 158, 11, 0.08)" if match_score >= 50 else "rgba(239, 68, 68, 0.08)"
        sbb = "rgba(34, 197, 94, 0.25)" if match_score >= 75 else "rgba(245, 158, 11, 0.25)" if match_score >= 50 else "rgba(239, 68, 68, 0.25)"

        st.markdown(
            f"""
            <div style="
                background: {sb};
                border: 1px solid {sbb};
                border-radius: 16px;
                padding: 1.5rem 1.75rem;
                margin-bottom: 1.25rem;
                display: flex;
                align-items: center;
                gap: 1.75rem;
            ">
                <div style="text-align: center; flex-shrink: 0;">
                    <div style="font-size: 3rem; font-weight: 800; color: {sc}; line-height: 1;">
                        {match_score}%
                    </div>
                    <div style="font-size: 0.72rem; font-weight: 700; color: {sc}; letter-spacing: 0.1em; margin-top: 0.35rem; text-transform: uppercase;">
                        Match Score
                    </div>
                </div>
                <div style="border-left: 1px solid {sbb}; padding-left: 1.75rem; flex: 1;">
                    <div style="font-size: 0.85rem; font-weight: 700; color: {sc}; margin-bottom: 0.35rem;">
                        {status}
                    </div>
                    <div style="font-size: 0.9rem; color: #f3f4f6; line-height: 1.5;">
                        {summary}
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.progress(match_score / 100)

        st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

        m_col1, m_col2 = st.columns(2, gap="large")
        with m_col1:
            st.markdown(
                """
                <div style="font-size: 0.8rem; font-weight: 700; color: #4ade80; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.5rem;">
                    Matched Skills
                </div>
                """,
                unsafe_allow_html=True,
            )
            for s in jd.get("matched_skills", []):
                st.markdown(f"✓ <span style='color: #e5e7eb;'>{s}</span>", unsafe_allow_html=True)

        with m_col2:
            st.markdown(
                """
                <div style="font-size: 0.8rem; font-weight: 700; color: #f87171; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.5rem;">
                    Missing Skills
                </div>
                """,
                unsafe_allow_html=True,
            )
            for s in jd.get("missing_skills", []):
                st.markdown(f"✗ <span style='color: #e5e7eb;'>{s}</span>", unsafe_allow_html=True)

        recs = jd.get("recommendations", [])
        if recs:
            st.divider()
            st.markdown(
                """
                <div style="font-size: 0.8rem; font-weight: 700; color: #6b7280; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.5rem;">
                    Actionable Recommendations
                </div>
                """,
                unsafe_allow_html=True,
            )
            for rec in recs:
                st.markdown(f"• <span style='color: #e5e7eb;'>{rec}</span>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — CAREER PATH
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)

    if "career_data" not in st.session_state:
        if st.button("Generate Career Roadmap", key="career_btn"):
            with st.spinner("Analyzing career path..."):
                try:
                    st.session_state.career_data = get_career_insights(resume_text, GROQ_KEY)
                except Exception as e:
                    st.error(f"Career analysis failed: {e}")

    if "career_data" in st.session_state:
        c = st.session_state.career_data

        col1, col2 = st.columns(2)
        with col1:
            if c.get("current_level"):
                st.metric("Seniority Level", c["current_level"])
        with col2:
            if c.get("primary_domain"):
                st.metric("Primary Domain", c["primary_domain"])

        st.divider()

        roles = c.get("target_roles", [])
        if roles:
            st.markdown(
                """
                <div style="font-size: 0.8rem; font-weight: 700; color: #6b7280; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.75rem;">
                    Recommended Next Roles
                </div>
                """,
                unsafe_allow_html=True,
            )
            for role in roles:
                pct = role.get("match_perc", 0)
                color = "#4ade80" if pct >= 75 else "#fbbf24" if pct >= 50 else "#6b7280"
                st.markdown(
                    f"""
                    <div style="
                        background: #111827;
                        border: 1px solid #1f2937;
                        border-radius: 12px;
                        padding: 1rem 1.25rem;
                        margin-bottom: 0.75rem;
                    ">
                        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                            <div>
                                <div style="font-size: 0.95rem; font-weight: 700; color: #ffffff;">{role.get('title', '')}</div>
                                <div style="font-size: 0.82rem; color: #9ca3af; margin-top: 0.25rem;">{role.get('reason', '')}</div>
                                <div style="font-size: 0.75rem; color: #6b7280; margin-top: 0.2rem;">{role.get('avg_salary', '')}</div>
                            </div>
                            <div style="font-size: 1.1rem; font-weight: 800; color: {color};">
                                {pct}%
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        roadmap = c.get("learning_roadmap", [])
        if roadmap:
            st.divider()
            st.markdown(
                """
                <div style="font-size: 0.8rem; font-weight: 700; color: #6b7280; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.75rem;">
                    Suggested Learning Roadmap
                </div>
                """,
                unsafe_allow_html=True,
            )
            for item in roadmap:
                priority = item.get("priority", "")
                color = "#f87171" if priority == "High" else "#fbbf24" if priority == "Medium" else "#4ade80"
                st.markdown(
                    f"""
                    <div style="display: flex; gap: 0.6rem; align-items: baseline; margin-bottom: 0.5rem;">
                        <span style="color: {color}; font-size: 0.65rem;">●</span>
                        <div style="font-size: 0.875rem; color: #e5e7eb;">
                            <strong>{item.get('skill', '')}</strong> — {item.get('resource', '')}
                            <span style="color: #6b7280;">({item.get('platform', '')} • {item.get('estimated_time', '')})</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        if st.button("Refresh Insights", key="career_regen"):
            del st.session_state["career_data"]
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — INTERVIEW PREP & AUDIT
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown(
            """
            <div style="font-weight: 700; font-size: 0.95rem; color: #ffffff; margin-bottom: 0.2rem;">Executive Resume Audit</div>
            <div style="font-size: 0.8rem; color: #6b7280; margin-bottom: 0.85rem;">Detailed analysis from an executive recruiter viewpoint.</div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Generate Audit", key="audit_btn", use_container_width=True):
            with st.spinner("Generating executive feedback..."):
                try:
                    st.session_state.audit_text = get_executive_feedback(resume_text, GROQ_KEY)
                except Exception as e:
                    st.error(f"Audit generation failed: {e}")

        if "audit_text" in st.session_state:
            st.markdown(
                f"""
                <div style="
                    background: #111827;
                    border: 1px solid #1f2937;
                    border-radius: 12px;
                    padding: 1.25rem;
                    margin-top: 1rem;
                    font-size: 0.875rem;
                    color: #d1d5db;
                    line-height: 1.6;
                ">
                    {st.session_state.audit_text}
                </div>
                """,
                unsafe_allow_html=True,
            )
            ats_score = st.session_state.get("ats_data", {}).get("score", 0)
            ats_skills = st.session_state.get("ats_data", {}).get("skills", [])
            pdf = generate_pdf_report(ats_score, ats_skills, st.session_state.audit_text, uploaded_file.name)
            st.download_button("Download Audit PDF", data=pdf, file_name="Executive_Resume_Audit.pdf", use_container_width=True)

    with col2:
        st.markdown(
            """
            <div style="font-weight: 700; font-size: 0.95rem; color: #ffffff; margin-bottom: 0.2rem;">Interview Question Bank</div>
            <div style="font-size: 0.8rem; color: #6b7280; margin-bottom: 0.85rem;">Targeted technical & behavioral questions.</div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Generate Questions", key="interview_btn", use_container_width=True):
            with st.spinner("Generating question bank..."):
                try:
                    st.session_state.interview_qs = get_interview_questions(resume_text, GROQ_KEY)
                except Exception as e:
                    st.error(f"Question generation failed: {e}")

        if "interview_qs" in st.session_state:
            st.markdown(
                f"""
                <div style="
                    background: #111827;
                    border: 1px solid #1f2937;
                    border-radius: 12px;
                    padding: 1.25rem;
                    margin-top: 1rem;
                    font-size: 0.875rem;
                    color: #d1d5db;
                    line-height: 1.6;
                ">
                    {st.session_state.interview_qs}
                </div>
                """,
                unsafe_allow_html=True,
            )
            pdf_qs = generate_interview_pdf(st.session_state.interview_qs)
            st.download_button("Download Questions PDF", data=pdf_qs, file_name="Interview_Questions.pdf", use_container_width=True)
