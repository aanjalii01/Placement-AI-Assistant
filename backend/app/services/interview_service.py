"""
Mock interview engine (HR + Technical). Each session is a sequence of
LLM-generated questions; each answer is scored and given feedback by the LLM,
and the session ends with an overall summary.
"""
from app.services.llm_service import (
    ask, ask_json, prompt_interview_question, prompt_interview_feedback, prompt_overall_feedback,
)


def generate_question(interview_type: str, role: str, turn_index: int, history: list[dict]) -> str:
    prompt = prompt_interview_question(interview_type, role, turn_index, history)
    return ask(prompt).strip()


def evaluate_answer(interview_type: str, role: str, question: str, answer: str) -> dict:
    """Returns {"score": float 0-10, "feedback": str}."""
    try:
        result = ask_json(prompt_interview_feedback(interview_type, role, question, answer))
        return {
            "score": float(result.get("score", 5)),
            "feedback": result.get("feedback", ""),
        }
    except Exception as exc:
        return {"score": 5.0, "feedback": f"Automatic evaluation unavailable ({exc}); please self-review."}


def summarize_session(interview_type: str, role: str, turns: list[dict]) -> str:
    return ask(prompt_overall_feedback(interview_type, role, turns)).strip()
