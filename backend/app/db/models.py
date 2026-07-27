"""
ORM models covering every feature of the Placement & Interview Prep Assistant.
"""
import uuid
from datetime import datetime

from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship

from app.db.database import Base


def gen_uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    target_role = Column(String, nullable=True)  # e.g. "Backend Developer"
    created_at = Column(DateTime, default=datetime.utcnow)

    resumes = relationship("Resume", back_populates="owner")
    interview_sessions = relationship("InterviewSession", back_populates="user")


class Resume(Base):
    """An uploaded resume plus its extracted text and latest ATS score."""
    __tablename__ = "resumes"

    id = Column(String, primary_key=True, default=gen_uuid)
    owner_id = Column(String, ForeignKey("users.id"))
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    raw_text = Column(Text, nullable=False)
    ats_score = Column(Float, nullable=True)
    ats_report = Column(JSON, nullable=True)   # {strengths: [...], issues: [...], keywords_found: [...]}
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="resumes")
    match_results = relationship("MatchResult", back_populates="resume")


class MatchResult(Base):
    """Result of comparing a resume against a job description (embeddings + LLM gap analysis)."""
    __tablename__ = "match_results"

    id = Column(String, primary_key=True, default=gen_uuid)
    resume_id = Column(String, ForeignKey("resumes.id"))
    user_id = Column(String, ForeignKey("users.id"))
    job_title = Column(String, nullable=True)
    job_description = Column(Text, nullable=False)
    match_score = Column(Float, nullable=False)          # 0-100, from FAISS similarity
    missing_skills = Column(JSON, nullable=True)          # list[str]
    matching_skills = Column(JSON, nullable=True)          # list[str]
    suggestions = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    resume = relationship("Resume", back_populates="match_results")


class CoverLetter(Base):
    __tablename__ = "cover_letters"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id"))
    company = Column(String, nullable=False)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class LearningRoadmap(Base):
    __tablename__ = "learning_roadmaps"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id"))
    target_role = Column(String, nullable=False)
    timeframe_weeks = Column(Integer, default=8)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class CodingQuestionSet(Base):
    __tablename__ = "coding_question_sets"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id"))
    topic = Column(String, nullable=False)
    difficulty = Column(String, default="medium")
    questions = Column(JSON, nullable=False)  # list[{question, hint, difficulty}]
    created_at = Column(DateTime, default=datetime.utcnow)


class InterviewSession(Base):
    """A single mock interview (HR or technical)."""
    __tablename__ = "interview_sessions"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id"))
    interview_type = Column(String, nullable=False)  # "hr" | "technical"
    role = Column(String, nullable=False)             # target job role
    status = Column(String, default="in_progress")    # in_progress | completed
    overall_score = Column(Float, nullable=True)       # 0-10 average across turns
    overall_feedback = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="interview_sessions")
    turns = relationship("InterviewTurn", back_populates="session", order_by="InterviewTurn.turn_index")


class InterviewTurn(Base):
    """One question/answer/feedback exchange within an interview session."""
    __tablename__ = "interview_turns"

    id = Column(String, primary_key=True, default=gen_uuid)
    session_id = Column(String, ForeignKey("interview_sessions.id"))
    turn_index = Column(Integer, nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=True)
    feedback = Column(Text, nullable=True)
    score = Column(Float, nullable=True)  # 0-10
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("InterviewSession", back_populates="turns")
