from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import LearningRoadmap, User
from app.schemas.schemas import RoadmapRequest, RoadmapOut
from app.api.deps import get_current_user
from app.services.llm_service import ask, prompt_roadmap

router = APIRouter(prefix="/api/roadmap", tags=["learning roadmap"])


@router.post("/generate", response_model=RoadmapOut)
def generate_roadmap(
    payload: RoadmapRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = ask(prompt_roadmap(payload.target_role, payload.current_skills, payload.timeframe_weeks))

    roadmap = LearningRoadmap(
        user_id=current_user.id,
        target_role=payload.target_role,
        timeframe_weeks=payload.timeframe_weeks,
        content=content,
    )
    db.add(roadmap)
    db.commit()
    db.refresh(roadmap)
    return roadmap


@router.get("/history", response_model=list[RoadmapOut])
def roadmap_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.user_id == current_user.id)
        .order_by(LearningRoadmap.created_at.desc())
        .all()
    )
