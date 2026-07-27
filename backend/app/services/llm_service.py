"""
Thin wrapper around Gemini (via langchain-google-genai): a chat model for
generation/reasoning tasks and an embeddings model for the vector-similarity
features (JD Matcher). Prompt Engineering for every tool lives in this file
so it's easy to inspect/tune in one place.
"""
import json
import re

from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

from app.core.config import settings

_llm = None
_embeddings = None


def get_llm() -> ChatGoogleGenerativeAI:
    global _llm
    if _llm is None:
        _llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_CHAT_MODEL,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.4,
        )
    return _llm


def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    global _embeddings
    if _embeddings is None:
        _embeddings = GoogleGenerativeAIEmbeddings(
            model=settings.GEMINI_EMBEDDING_MODEL,
            google_api_key=settings.GOOGLE_API_KEY,
        )
    return _embeddings


def ask(prompt: str) -> str:
    """Plain text generation."""
    return get_llm().invoke(prompt).content


def ask_json(prompt: str) -> dict | list:
    """
    Generation where we expect strict JSON back. Adds an instruction to
    respond with JSON only, then defensively strips markdown code fences
    before parsing (Gemini sometimes wraps JSON in ```json ... ```).
    """
    full_prompt = (
        f"{prompt}\n\n"
        "Respond with ONLY valid JSON. No markdown fences, no preamble, no explanation."
    )
    raw = get_llm().invoke(full_prompt).content
    cleaned = re.sub(r"^```(json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Model did not return valid JSON: {exc}\nRaw output: {raw[:500]}")


# ---------------------------------------------------------------------------
# Prompt Engineering: templates for every generative feature
# ---------------------------------------------------------------------------

def prompt_ats_analysis(resume_text: str) -> str:
    return f"""You are an ATS (Applicant Tracking System) resume analyzer used by recruiters.
Analyze the resume text below and return a JSON object with EXACTLY this shape:
{{
  "ats_score": <integer 0-100>,
  "strengths": [<3-5 short strings>],
  "issues": [<3-6 short strings describing formatting, keyword, or structure problems>],
  "keywords_found": [<important skill/tech keywords detected in the resume>]
}}
Score based on: use of quantifiable achievements, clear section headers, presence of
role-relevant keywords, absence of graphics/tables that break ATS parsing, consistent
formatting, and appropriate length.

Resume text:
---
{resume_text}
---"""


def prompt_resume_improve(resume_text: str, target_role: str) -> str:
    role_line = f" for the target role of {target_role}" if target_role else ""
    return f"""You are an expert resume coach. Improve the resume below{role_line}.
Provide specific, rewritten bullet-point suggestions (before -> after) for the weakest
2-4 bullet points, plus 3 general recommendations (structure, keywords, quantification).
Keep it concise and actionable. Do not invent facts not implied by the original resume.

Resume text:
---
{resume_text}
---"""


def prompt_skill_gap(resume_text: str, job_description: str) -> str:
    return f"""Compare the resume and job description below. Return ONLY valid JSON:
{{
  "matching_skills": [<skills/keywords present in both>],
  "missing_skills": [<important skills/keywords in the JD but missing from the resume>],
  "suggestions": "<2-3 sentence string with concrete advice to close the gap>"
}}

Resume:
---
{resume_text}
---

Job description:
---
{job_description}
---"""


def prompt_cover_letter(resume_text: str, company: str, role: str, job_description: str, tone: str) -> str:
    jd_block = f"\n\nJob description:\n---\n{job_description}\n---" if job_description else ""
    return f"""Write a {tone} cover letter for the role of {role} at {company}, based on the
candidate's resume below. Keep it under 350 words, 3-4 paragraphs, no placeholders like
"[Your Name]" (just omit the header/signature block). Reference specific, real experience
from the resume rather than generic claims.

Resume:
---
{resume_text}
---{jd_block}"""


def prompt_roadmap(target_role: str, current_skills: list[str], timeframe_weeks: int) -> str:
    skills_line = ", ".join(current_skills) if current_skills else "no specific skills listed yet"
    return f"""Create a {timeframe_weeks}-week personalized learning roadmap for a student
targeting the role of "{target_role}". Their current skills: {skills_line}.
Structure it week by week (or in 2-week blocks for longer plans) with:
- topics/skills to learn
- 1-2 suggested resources or project ideas per block
- a milestone/checkpoint per block
Keep it realistic for a student studying part-time alongside coursework."""


def prompt_coding_questions(topic: str, difficulty: str, count: int) -> str:
    return f"""Generate {count} coding interview questions on the topic "{topic}" at
{difficulty} difficulty. Return ONLY valid JSON: a list of objects, each shaped as:
{{"question": "<problem statement>", "hint": "<one short hint, no full solution>", "difficulty": "{difficulty}"}}"""


def prompt_interview_question(interview_type: str, role: str, turn_index: int, history: list[dict]) -> str:
    kind = "HR / behavioral" if interview_type == "hr" else "technical"
    history_text = "\n".join(
        f"Q{i+1}: {h['question']}\nA{i+1}: {h.get('answer', '(no answer yet)')}" for i, h in enumerate(history)
    ) or "(this is the first question)"
    return f"""You are conducting a {kind} mock interview for the role of "{role}".
This is question number {turn_index + 1}. Interview so far:
{history_text}

Ask ONE new, relevant {kind} interview question. Do not repeat earlier questions.
Return ONLY the question text, nothing else."""


def prompt_interview_feedback(interview_type: str, role: str, question: str, answer: str) -> str:
    kind = "HR / behavioral" if interview_type == "hr" else "technical"
    return f"""You are a {kind} interviewer for the role of "{role}". The candidate was asked:
"{question}"
They answered:
"{answer}"

Evaluate the answer. Return ONLY valid JSON:
{{"score": <number 0-10>, "feedback": "<2-3 sentences: what was good, what to improve>"}}"""


def prompt_overall_feedback(interview_type: str, role: str, turns: list[dict]) -> str:
    transcript = "\n\n".join(
        f"Q{i+1}: {t['question']}\nA{i+1}: {t.get('answer','')}\nScore: {t.get('score','-')}"
        for i, t in enumerate(turns)
    )
    return f"""Summarize this {interview_type} mock interview transcript for the role of "{role}"
in 3-4 sentences: overall impression, top strength, top area to improve, and one concrete
tip for the next interview.

Transcript:
{transcript}"""
