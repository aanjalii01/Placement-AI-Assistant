from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Resume, MatchResult, User
from app.schemas.schemas import MatchRequest, MatchResponse
from app.api.deps import get_current_user
from app.services.matcher_service import compute_match_score, analyze_gap

router = APIRouter(prefix="/api/match", tags=["jd matcher"])


@router.post("", response_model=MatchResponse)
def match_resume_to_job(
    payload: MatchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = db.query(Resume).filter(
        Resume.id == payload.resume_id, Resume.owner_id == current_user.id
    ).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    score = compute_match_score(resume.raw_text, payload.job_description)
    gap = analyze_gap(resume.raw_text, payload.job_description)

    result = MatchResult(
        resume_id=resume.id,
        user_id=current_user.id,
        job_title=payload.job_title,
        job_description=payload.job_description,
        match_score=score,
        matching_skills=gap["matching_skills"],
        missing_skills=gap["missing_skills"],
        suggestions=gap["suggestions"],
    )
    db.add(result)
    db.commit()
    db.refresh(result)

    return MatchResponse(
        id=result.id,
        match_score=result.match_score,
        matching_skills=result.matching_skills or [],
        missing_skills=result.missing_skills or [],
        suggestions=result.suggestions or "",
    )


@router.get("/history", response_model=list[MatchResponse])
def match_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    results = (
        db.query(MatchResult)
        .filter(MatchResult.user_id == current_user.id)
        .order_by(MatchResult.created_at.desc())
        .all()
    )
    return [
        MatchResponse(
            id=r.id, match_score=r.match_score,
            matching_skills=r.matching_skills or [], missing_skills=r.missing_skills or [],
            suggestions=r.suggestions or "",
        )
        for r in results
    ]
