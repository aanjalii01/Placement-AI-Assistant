from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import CodingQuestionSet, User
from app.schemas.schemas import CodingQuestionRequest, CodingQuestionSetOut
from app.api.deps import get_current_user
from app.services.llm_service import ask_json, prompt_coding_questions

router = APIRouter(prefix="/api/coding-questions", tags=["coding questions"])


@router.post("/generate", response_model=CodingQuestionSetOut)
def generate_coding_questions(
    payload: CodingQuestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        questions = ask_json(prompt_coding_questions(payload.topic, payload.difficulty, payload.count))
        if not isinstance(questions, list):
            raise ValueError("Expected a JSON list of questions")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Could not generate questions: {exc}")

    question_set = CodingQuestionSet(
        user_id=current_user.id,
        topic=payload.topic,
        difficulty=payload.difficulty,
        questions=questions,
    )
    db.add(question_set)
    db.commit()
    db.refresh(question_set)
    return question_set


@router.get("/history", response_model=list[CodingQuestionSetOut])
def coding_question_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return (
        db.query(CodingQuestionSet)
        .filter(CodingQuestionSet.user_id == current_user.id)
        .order_by(CodingQuestionSet.created_at.desc())
        .all()
    )
