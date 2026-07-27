"""
Resume ingestion: extract text from an uploaded PDF/DOCX/TXT resume, then run
the ATS analysis prompt through Gemini.
"""
from pypdf import PdfReader

from app.services.llm_service import ask_json, prompt_ats_analysis


def extract_text(file_path: str) -> str:
    """Extract plain text from a resume file. Supports PDF and plain text;
    for best results ask users to upload PDF or TXT (DOCX would need an
    extra parser such as python-docx if you want to support it)."""
    if file_path.lower().endswith(".pdf"):
        reader = PdfReader(file_path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def analyze_ats(resume_text: str) -> dict:
    """
    Runs the ATS scoring prompt and returns a dict:
    {ats_score, strengths, issues, keywords_found}
    Falls back to a safe default shape if the model output can't be parsed.
    """
    try:
        result = ask_json(prompt_ats_analysis(resume_text))
        # Basic shape validation with sane fallbacks
        return {
            "ats_score": float(result.get("ats_score", 0)),
            "strengths": result.get("strengths", []),
            "issues": result.get("issues", []),
            "keywords_found": result.get("keywords_found", []),
        }
    except Exception as exc:
        return {
            "ats_score": 0.0,
            "strengths": [],
            "issues": [f"Automatic analysis failed: {exc}"],
            "keywords_found": [],
        }
