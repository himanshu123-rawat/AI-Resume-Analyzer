import PyPDF2
import io
import json
import re
from fpdf import FPDF
from groq import Groq

# ─── Groq Model ──────────────────────────────────────────────────────────────
GROQ_MODEL = "qwen/qwen3.6-27b"


def get_groq_client(api_key: str) -> Groq:
    return Groq(api_key=api_key)


def ask_groq(api_key: str, prompt: str) -> str:
    """Send a prompt to Groq and return the response text."""
    client = get_groq_client(api_key)
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=4096,
    )
    return response.choices[0].message.content.strip()


def ask_groq_json(api_key: str, prompt: str) -> dict:
    """Send a prompt expecting a JSON response. Returns parsed dict."""
    client = get_groq_client(api_key)
    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are a JSON-only response engine. Return ONLY valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=4096,
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content.strip()
    except Exception:
        raw = ask_groq(api_key, prompt)

    # Strip markdown code fences if present
    clean = re.sub(r"```(?:json)?", "", raw).replace("```", "").strip()
    
    # Extract JSON object substring if model wrapped it in text
    match = re.search(r"\{.*\}", clean, re.DOTALL)
    if match:
        clean = match.group(0)

    try:
        return json.loads(clean)
    except Exception as e:
        raise RuntimeError(f"Failed to parse AI output into JSON: {e}")


# ─── PDF Extraction ───────────────────────────────────────────────────────────

def extract_text_from_pdf(file_bytes: bytes) -> tuple[str, dict]:
    """
    Extract text from a PDF file.
    Returns: (text, metadata)
    """
    metadata = {"pages": 0, "words": 0, "size_kb": round(len(file_bytes) / 1024, 1)}
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        metadata["pages"] = len(reader.pages)
        text = ""
        for page in reader.pages:
            content = page.extract_text()
            if content:
                text += content + "\n"
        text = text.strip()
        metadata["words"] = len(text.split())
        return text, metadata
    except Exception as e:
        raise RuntimeError(f"PDF extraction failed: {e}")


# ─── AI Analysis Functions ─────────────────────────────────────────────────────

def analyze_resume(resume_text: str, api_key: str) -> dict:
    """
    Full ATS resume analysis using Groq AI.
    Returns score, skills, structure, and improvement tips.
    """
    prompt = f"""You are a strict, expert ATS (Applicant Tracking System) evaluator and career coach.

Analyze the resume below and return ONLY a valid JSON object with these exact keys:

{{
  "score": <integer 0-100, be realistic and strict — penalize for: missing sections, no metrics, generic language, weak structure>,
  "skills": ["skill1", "skill2", ...],
  "structure": {{
    "Contact Info": <true/false>,
    "Summary/Objective": <true/false>,
    "Work Experience": <true/false>,
    "Education": <true/false>,
    "Skills": <true/false>,
    "Projects": <true/false>,
    "Certifications": <true/false>
  }},
  "strengths": ["strength1", "strength2", ...],
  "improvements": ["specific fix 1", "specific fix 2", ...],
  "verdict": "<one sentence overall hiring manager verdict>"
}}

Be strict. If a section is thin or missing, deduct points. If there are no numbers/metrics, deduct. 
Do NOT return markdown — return raw JSON only.

RESUME:
{resume_text[:6000]}"""

    return ask_groq_json(api_key, prompt)


def match_job_description(resume_text: str, jd_text: str, api_key: str) -> dict:
    """
    Deep AI semantic match between resume and job description.
    """
    prompt = f"""You are an expert technical recruiter performing a deep semantic match analysis.

Compare the resume against the job description and return ONLY a valid JSON object:

{{
  "score": <integer 0-100>,
  "status": "<Weak Match | Moderate Match | Strong Match>",
  "matched_skills": ["skill1", ...],
  "missing_skills": ["skill1", ...],
  "matched_requirements": ["requirement1", ...],
  "missing_requirements": ["requirement1", ...],
  "recommendations": ["specific actionable advice 1", "specific actionable advice 2", ...],
  "summary": "<2-3 sentence analysis of how well this candidate fits the role>"
}}

Be thorough — look beyond exact keywords for semantic equivalents too.
Do NOT return markdown — return raw JSON only.

RESUME:
{resume_text[:4000]}

JOB DESCRIPTION:
{jd_text[:3000]}"""

    return ask_groq_json(api_key, prompt)


def get_career_insights(resume_text: str, api_key: str) -> dict:
    """
    AI-powered career role recommendations and learning roadmap.
    """
    prompt = f"""You are a senior career counselor and industry expert.

Based on this resume, provide personalised career guidance. Return ONLY a valid JSON object:

{{
  "current_level": "<Junior | Mid-level | Senior | Lead | Executive>",
  "primary_domain": "<e.g. Full-Stack Development, Data Science, DevOps, etc.>",
  "target_roles": [
    {{
      "title": "Role Title",
      "match_perc": <integer 0-100>,
      "reason": "Why this candidate fits",
      "avg_salary": "<salary range e.g. $80k-$120k>"
    }}
  ],
  "skill_gaps": ["gap1", "gap2", ...],
  "learning_roadmap": [
    {{
      "skill": "Skill to learn",
      "priority": "<High | Medium | Low>",
      "resource": "Specific course/resource name",
      "platform": "Platform name",
      "estimated_time": "e.g. 4 weeks"
    }}
  ],
  "industry_trends": ["trend1 relevant to their field", "trend2", ...]
}}

Do NOT return markdown — return raw JSON only.

RESUME:
{resume_text[:5000]}"""

    return ask_groq_json(api_key, prompt)


def get_executive_feedback(resume_text: str, api_key: str) -> str:
    """
    Detailed hiring manager style executive feedback in Markdown.
    """
    prompt = f"""You are a senior hiring manager and executive career coach with 20+ years of experience.

Provide a thorough, honest, and constructive review of this resume as if you were deciding whether to interview this candidate. 
Format your response in clean Markdown with these sections:

## Executive Summary
Brief overall impression (3-4 sentences)

## ✅ Key Strengths
- Bullet points of what stands out

## ⚠️ Critical Weaknesses
- Specific issues that would hurt their application

## 🔧 Actionable Improvements
Specific, numbered action items with examples of how to fix each.

## 📊 Hiring Decision
Would you shortlist this candidate? Why/why not? What would make you say yes?

Be honest and specific. Do NOT be generic. Reference actual content from their resume.

RESUME:
{resume_text[:6000]}"""

    return ask_groq(api_key, prompt)


def get_interview_questions(resume_text: str, api_key: str) -> str:
    """
    Generate tailored interview questions based on the resume.
    """
    prompt = f"""You are an expert technical interviewer.

Based on this specific resume, generate 8 highly targeted interview questions (mix of technical and behavioral).
For each question, provide:
- The question itself
- What you're evaluating with this question
- What a strong answer would include

Format in clean Markdown. Make questions SPECIFIC to their actual experience, projects, and skills listed.
Do NOT generate generic questions.

RESUME:
{resume_text[:5000]}"""

    return ask_groq(api_key, prompt)


def rewrite_resume_section(section_text: str, section_name: str, api_key: str) -> str:
    """
    AI-powered rewrite of a specific resume section.
    """
    prompt = f"""You are a professional resume writer.

Rewrite the following "{section_name}" section to be more impactful, ATS-friendly, and use strong action verbs and quantifiable metrics where possible.

Keep the same facts but make it significantly better. Return ONLY the rewritten section text, no explanations.

ORIGINAL:
{section_text[:2000]}"""

    return ask_groq(api_key, prompt)


# ─── PDF Report Generation ─────────────────────────────────────────────────────

def generate_pdf_report(score: int, skills: list, feedback: str, resume_name: str = "Resume") -> bytes:
    """Generate a downloadable PDF audit report."""
    pdf = FPDF()
    pdf.add_page()

    # Title
    pdf.set_font("Arial", "B", 18)
    pdf.cell(0, 12, "AI Resume Audit Report", ln=True, align="C")
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, f"Resume: {resume_name}", ln=True, align="C")
    pdf.ln(6)

    # Score
    pdf.set_font("Arial", "B", 13)
    pdf.cell(0, 10, f"ATS Compatibility Score: {score}/100", ln=True)
    pdf.ln(3)

    # Skills
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "Detected Technical Skills:", ln=True)
    pdf.set_font("Arial", "", 10)
    skills_text = ", ".join(skills) if skills else "None detected"
    pdf.multi_cell(0, 6, skills_text.encode("latin-1", "replace").decode("latin-1"))
    pdf.ln(5)

    # Feedback
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "Executive AI Feedback:", ln=True)
    pdf.set_font("Arial", "", 10)
    # Strip markdown for PDF
    clean = re.sub(r"[#*`_~]", "", feedback)
    clean = clean.encode("latin-1", "replace").decode("latin-1")
    pdf.multi_cell(0, 5, clean[:3000])

    return bytes(pdf.output())


def generate_interview_pdf(questions_text: str) -> bytes:
    """Generate a downloadable PDF of interview questions."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 12, "AI Interview Question Bank", ln=True, align="C")
    pdf.ln(6)
    pdf.set_font("Arial", "", 10)
    clean = re.sub(r"[#*`_~]", "", questions_text)
    clean = clean.encode("latin-1", "replace").decode("latin-1")
    pdf.multi_cell(0, 5, clean[:4000])
    return bytes(pdf.output())
