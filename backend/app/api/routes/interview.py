from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import InterviewSession, InterviewTurn, User
from app.schemas.schemas import InterviewStartRequest, InterviewAnswerRequest, InterviewSessionOut
from app.api.deps import get_current_user
from app.services.interview_service import generate_question, evaluate_answer, summarize_session

router = APIRouter(prefix="/api/interview", tags=["mock interview"])


def _session_or_404(session_id: str, db: Session, user: User) -> InterviewSession:
    session = db.query(InterviewSession).filter(
        InterviewSession.id == session_id, InterviewSession.user_id == user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")
    return session


@router.post("/start", response_model=InterviewSessionOut)
def start_interview(
    payload: InterviewStartRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Starts a new HR or Technical mock interview session and returns the first question."""
    if payload.interview_type not in ("hr", "technical"):
        raise HTTPException(status_code=400, detail="interview_type must be 'hr' or 'technical'")

    session = InterviewSession(
        user_id=current_user.id, interview_type=payload.interview_type, role=payload.role,
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    question = generate_question(payload.interview_type, payload.role, 0, [])
    turn = InterviewTurn(session_id=session.id, turn_index=0, question=question)
    db.add(turn)
    db.commit()

    db.refresh(session)
    return session


@router.post("/{session_id}/answer", response_model=InterviewSessionOut)
def submit_answer(
    session_id: str,
    payload: InterviewAnswerRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Scores the answer to the current (last, unanswered) question, then either
    asks the next question or -- once max_turns is reached -- closes the
    session with an overall score + summary feedback.
    """
    session = _session_or_404(session_id, db, current_user)
    if session.status == "completed":
        raise HTTPException(status_code=400, detail="This interview session is already completed")

    current_turn = (
        db.query(InterviewTurn)
        .filter(InterviewTurn.session_id == session.id, InterviewTurn.answer.is_(None))
        .order_by(InterviewTurn.turn_index.desc())
        .first()
    )
    if not current_turn:
        raise HTTPException(status_code=400, detail="No pending question to answer")

    evaluation = evaluate_answer(session.interview_type, session.role, current_turn.question, payload.answer)
    current_turn.answer = payload.answer
    current_turn.feedback = evaluation["feedback"]
    current_turn.score = evaluation["score"]
    db.commit()

    all_turns = db.query(InterviewTurn).filter(InterviewTurn.session_id == session.id).order_by(InterviewTurn.turn_index).all()
    max_turns = 5  # keep interviews short and focused

    if len(all_turns) >= max_turns:
        scores = [t.score for t in all_turns if t.score is not None]
        session.overall_score = round(sum(scores) / len(scores), 2) if scores else None
        session.overall_feedback = summarize_session(
            session.interview_type, session.role,
            [{"question": t.question, "answer": t.answer, "score": t.score} for t in all_turns],
        )
        session.status = "completed"
        db.commit()
    else:
        history = [{"question": t.question, "answer": t.answer} for t in all_turns]
        next_question = generate_question(session.interview_type, session.role, len(all_turns), history)
        next_turn = InterviewTurn(session_id=session.id, turn_index=len(all_turns), question=next_question)
        db.add(next_turn)
        db.commit()

    db.refresh(session)
    return session


@router.get("/{session_id}", response_model=InterviewSessionOut)
def get_session(session_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return _session_or_404(session_id, db, current_user)


@router.get("", response_model=list[InterviewSessionOut])
def list_sessions(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return (
        db.query(InterviewSession)
        .filter(InterviewSession.user_id == current_user.id)
        .order_by(InterviewSession.created_at.desc())
        .all()
    )
