from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import InterviewSession, User
from app.schemas.schemas import DashboardSummary
from app.api.deps import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["performance dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    sessions = (
        db.query(InterviewSession)
        .filter(InterviewSession.user_id == current_user.id, InterviewSession.status == "completed")
        .order_by(InterviewSession.created_at.desc())
        .all()
    )

    scores = [s.overall_score for s in sessions if s.overall_score is not None]

    return DashboardSummary(
        total_sessions=len(sessions),
        hr_sessions=sum(1 for s in sessions if s.interview_type == "hr"),
        technical_sessions=sum(1 for s in sessions if s.interview_type == "technical"),
        average_score=round(sum(scores) / len(scores), 2) if scores else 0.0,
        best_score=max(scores) if scores else 0.0,
        recent_sessions=sessions[:10],
    )
