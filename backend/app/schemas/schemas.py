"""
Pydantic schemas used for request validation and response serialization.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any

from pydantic import BaseModel, EmailStr


# ---------- Auth ----------
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    target_role: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: str
    name: str
    email: EmailStr
    target_role: Optional[str] = None

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Resume / ATS ----------
class ResumeOut(BaseModel):
    id: str
    filename: str
    ats_score: Optional[float]
    ats_report: Optional[Dict[str, Any]]
    uploaded_at: datetime

    class Config:
        from_attributes = True


class ResumeImproveRequest(BaseModel):
    resume_id: str
    target_role: Optional[str] = None


class ResumeImproveResponse(BaseModel):
    suggestions: str


# ---------- Job Description Matcher ----------
class MatchRequest(BaseModel):
    resume_id: str
    job_title: Optional[str] = None
    job_description: str


class MatchResponse(BaseModel):
    id: str
    match_score: float
    matching_skills: List[str]
    missing_skills: List[str]
    suggestions: str

    class Config:
        from_attributes = True


# ---------- Cover Letter ----------
class CoverLetterRequest(BaseModel):
    resume_id: str
    company: str
    role: str
    job_description: Optional[str] = None
    tone: Optional[str] = "professional"


class CoverLetterOut(BaseModel):
    id: str
    company: str
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Learning Roadmap ----------
class RoadmapRequest(BaseModel):
    target_role: str
    current_skills: List[str] = []
    timeframe_weeks: int = 8


class RoadmapOut(BaseModel):
    id: str
    target_role: str
    timeframe_weeks: int
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Coding Question Generator ----------
class CodingQuestionRequest(BaseModel):
    topic: str
    difficulty: str = "medium"  # easy | medium | hard
    count: int = 5


class CodingQuestionSetOut(BaseModel):
    id: str
    topic: str
    difficulty: str
    questions: List[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Mock Interviews (HR + Technical) ----------
class InterviewStartRequest(BaseModel):
    interview_type: str  # "hr" | "technical"
    role: str
    max_turns: int = 5


class InterviewTurnOut(BaseModel):
    turn_index: int
    question: str
    answer: Optional[str]
    feedback: Optional[str]
    score: Optional[float]

    class Config:
        from_attributes = True


class InterviewSessionOut(BaseModel):
    id: str
    interview_type: str
    role: str
    status: str
    overall_score: Optional[float]
    overall_feedback: Optional[str]
    created_at: datetime
    turns: List[InterviewTurnOut] = []

    class Config:
        from_attributes = True


class InterviewAnswerRequest(BaseModel):
    answer: str


# ---------- Performance Dashboard ----------
class DashboardSummary(BaseModel):
    total_sessions: int
    hr_sessions: int
    technical_sessions: int
    average_score: float
    best_score: float
    recent_sessions: List[InterviewSessionOut]
