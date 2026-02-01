from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# User Schemas
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


# Interview Schemas
class InterviewCreate(BaseModel):
    position: str = Field(..., description="Job position for the interview")
    difficulty: str = Field(default="medium", pattern="^(easy|medium|hard)$")


class InterviewResponse(BaseModel):
    id: int
    user_id: int
    position: str
    difficulty: str
    status: str
    overall_score: Optional[float] = None
    feedback: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Question Schemas
class QuestionResponse(BaseModel):
    id: int
    interview_id: int
    question_text: str
    question_type: str
    user_answer: Optional[str] = None
    ai_evaluation: Optional[Dict[str, Any]] = None
    asked_at: datetime
    answered_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AnswerSubmit(BaseModel):
    answer: str = Field(..., description="User's answer to the question")


class QuestionGenerate(BaseModel):
    interview_id: int
    question_type: str = Field(default="technical", pattern="^(technical|behavioral|coding)$")


# AI Evaluation Schemas
class EvaluationResult(BaseModel):
    score: float = Field(..., ge=0, le=10, description="Score from 0-10")
    feedback: str
    strengths: List[str]
    improvements: List[str]
    follow_up_suggested: bool = False


# Knowledge Base Schemas
class KnowledgeBaseCreate(BaseModel):
    topic: str
    content: str
    metadata: Optional[Dict[str, Any]] = None


class KnowledgeBaseResponse(BaseModel):
    id: int
    topic: str
    content: str
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True
