import os
import uuid

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import get_db
from app.db.models import Resume, User
from app.schemas.schemas import ResumeOut, ResumeImproveRequest, ResumeImproveResponse
from app.api.deps import get_current_user
from app.services.resume_service import extract_text, analyze_ats
from app.services.llm_service import ask, prompt_resume_improve

router = APIRouter(prefix="/api/resume", tags=["resume"])


@router.post("/upload", response_model=ResumeOut)
def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload a resume (PDF or TXT). Text is extracted immediately and run
    through the ATS Resume Analyzer, so the response already includes a score."""
    os.makedirs(settings.RESUME_UPLOAD_DIR, exist_ok=True)
    resume_id = str(uuid.uuid4())
    dest_path = os.path.join(settings.RESUME_UPLOAD_DIR, f"{resume_id}_{file.filename}")

    with open(dest_path, "wb") as f:
        f.write(file.file.read())

    try:
        raw_text = extract_text(dest_path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read resume: {exc}")

    if not raw_text.strip():
        raise HTTPException(status_code=400, detail="No extractable text found in this file.")

    report = analyze_ats(raw_text)

    resume = Resume(
        id=resume_id,
        owner_id=current_user.id,
        filename=file.filename,
        file_path=dest_path,
        raw_text=raw_text,
        ats_score=report["ats_score"],
        ats_report=report,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


@router.get("", response_model=list[ResumeOut])
def list_resumes(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return (
        db.query(Resume)
        .filter(Resume.owner_id == current_user.id)
        .order_by(Resume.uploaded_at.desc())
        .all()
    )


@router.get("/{resume_id}", response_model=ResumeOut)
def get_resume(resume_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.owner_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume


@router.post("/improve", response_model=ResumeImproveResponse)
def improve_resume(
    payload: ResumeImproveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = db.query(Resume).filter(
        Resume.id == payload.resume_id, Resume.owner_id == current_user.id
    ).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    target_role = payload.target_role or current_user.target_role or ""
    suggestions = ask(prompt_resume_improve(resume.raw_text, target_role))
    return ResumeImproveResponse(suggestions=suggestions)
