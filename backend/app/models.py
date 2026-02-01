from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Float, JSON, Date
from sqlalchemy.orm import relationship
from datetime import datetime, date
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    interviews = relationship("Interview", back_populates="user")
    usage_records = relationship("UserUsage", back_populates="user")


class Interview(Base):
    __tablename__ = "interviews"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    position = Column(String, nullable=False)
    difficulty = Column(String, default="medium")  # easy, medium, hard
    status = Column(String, default="in_progress")  # in_progress, completed
    overall_score = Column(Float, nullable=True)
    feedback = Column(Text, nullable=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="interviews")
    questions = relationship("Question", back_populates="interview", cascade="all, delete-orphan")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("interviews.id"), nullable=False)
    question_text = Column(Text, nullable=False)
    question_type = Column(String, default="technical")  # technical, behavioral, coding
    user_answer = Column(Text, nullable=True)
    ai_evaluation = Column(JSON, nullable=True)  # Stores score, feedback, suggestions
    evaluation_status = Column(String, default="pending")  # pending, evaluating, complete, failed
    asked_at = Column(DateTime, default=datetime.utcnow)
    answered_at = Column(DateTime, nullable=True)
    
    # Relationships
    interview = relationship("Interview", back_populates="questions")


class KnowledgeBase(Base):
    """Stores documents for RAG system"""
    __tablename__ = "knowledge_base"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String, index=True, nullable=False)
    content = Column(Text, nullable=False)
    doc_metadata = Column(JSON, nullable=True)  # Renamed from 'metadata' (reserved word)
    created_at = Column(DateTime, default=datetime.utcnow)


class UserUsage(Base):
    """Track user API usage for cost control"""
    __tablename__ = "user_usage"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(Date, default=date.today, index=True)
    evaluations_count = Column(Integer, default=0)
    tokens_used = Column(Integer, default=0)
    
    # Relationships
    user = relationship("User", back_populates="usage_records")
