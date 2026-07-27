from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Resume, CoverLetter, User
from app.schemas.schemas import CoverLetterRequest, CoverLetterOut
from app.api.deps import get_current_user
from app.services.llm_service import ask, prompt_cover_letter

router = APIRouter(prefix="/api/cover-letter", tags=["cover letter"])


@router.post("/generate", response_model=CoverLetterOut)
def generate_cover_letter(
    payload: CoverLetterRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = db.query(Resume).filter(
        Resume.id == payload.resume_id, Resume.owner_id == current_user.id
    ).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    content = ask(prompt_cover_letter(
        resume.raw_text, payload.company, payload.role,
        payload.job_description or "", payload.tone or "professional",
    ))

    letter = CoverLetter(user_id=current_user.id, company=payload.company, role=payload.role, content=content)
    db.add(letter)
    db.commit()
    db.refresh(letter)
    return letter


@router.get("/history", response_model=list[CoverLetterOut])
def cover_letter_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return (
        db.query(CoverLetter)
        .filter(CoverLetter.user_id == current_user.id)
        .order_by(CoverLetter.created_at.desc())
        .all()
    )
