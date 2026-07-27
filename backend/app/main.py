"""
Placement & Interview Prep AI Assistant - FastAPI entrypoint.

Run locally:
    uvicorn app.main:app --reload --port 8000

Interactive API docs: http://localhost:8000/docs
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.database import Base, engine
from app.api.routes import (
    auth, resume, matcher, cover_letter, roadmap, coding, interview, dashboard,
)

# Create tables on startup if they don't exist yet.
# For production, use Alembic migrations instead (see backend/alembic/).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Placement & Interview Prep AI Assistant",
    description="GenAI-powered placement prep: ATS resume analysis, JD matching, "
                 "resume improvement, cover letters, learning roadmaps, coding question "
                 "generation, and mock HR/technical interviews with a performance dashboard.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(resume.router)
app.include_router(matcher.router)
app.include_router(cover_letter.router)
app.include_router(roadmap.router)
app.include_router(coding.router)
app.include_router(interview.router)
app.include_router(dashboard.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "Placement & Interview Prep AI Assistant API"}


@app.get("/api/health")
def health_check():
    return {"status": "healthy"}
