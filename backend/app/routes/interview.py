from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import logging

from ..database import get_db
from ..models import User, Interview, Question
from ..schemas import (
    InterviewCreate,
    InterviewResponse,
    QuestionResponse,
    AnswerSubmit,
    QuestionGenerate
)
from ..auth import get_current_user
from ..ai_evaluator import ai_evaluator
from ..usage_service import usage_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/interviews", tags=["Interviews"])


@router.post("/", response_model=InterviewResponse, status_code=status.HTTP_201_CREATED)
def create_interview(
    interview_data: InterviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start a new interview session"""
    new_interview = Interview(
        user_id=current_user.id,
        position=interview_data.position,
        difficulty=interview_data.difficulty,
        status="in_progress"
    )
    
    db.add(new_interview)
    db.commit()
    db.refresh(new_interview)
    
    return new_interview


@router.get("/", response_model=List[InterviewResponse])
def get_user_interviews(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all interviews for the current user"""
    interviews = db.query(Interview).filter(
        Interview.user_id == current_user.id
    ).order_by(Interview.started_at.desc()).all()
    
    return interviews


@router.get("/{interview_id}", response_model=InterviewResponse)
def get_interview(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific interview"""
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    return interview


@router.post("/{interview_id}/questions", response_model=QuestionResponse)
def generate_question(
    interview_id: int,
    question_data: QuestionGenerate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate a new question for the interview"""
    # Verify interview exists and belongs to user
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    if interview.status == "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Interview is already completed"
        )
    
    # Get previous questions to avoid repetition
    previous_questions = db.query(Question).filter(
        Question.interview_id == interview_id
    ).all()
    previous_texts = [q.question_text for q in previous_questions]
    
    # Generate question using AI
    question_text = ai_evaluator.generate_question(
        position=interview.position,
        difficulty=interview.difficulty,
        question_type=question_data.question_type,
        previous_questions=previous_texts
    )
    
    # Save question
    new_question = Question(
        interview_id=interview_id,
        question_text=question_text,
        question_type=question_data.question_type
    )
    
    db.add(new_question)
    db.commit()
    db.refresh(new_question)
    
    return new_question


@router.get("/{interview_id}/questions", response_model=List[QuestionResponse])
def get_interview_questions(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all questions for an interview"""
    # Verify interview exists and belongs to user
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    questions = db.query(Question).filter(
        Question.interview_id == interview_id
    ).order_by(Question.asked_at).all()
    
    return questions


def evaluate_answer_background(question_id: int, db_url: str):
    """Background task for AI evaluation"""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    
    # Create new DB session for background task
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        question = db.query(Question).filter(Question.id == question_id).first()
        if not question:
            logger.error(f"Question {question_id} not found for evaluation")
            return
        
        interview = db.query(Interview).filter(Interview.id == question.interview_id).first()
        
        # Update status
        question.evaluation_status = "evaluating"
        db.commit()
        
        # Perform AI evaluation
        evaluation = ai_evaluator.evaluate_answer(
            question=question.question_text,
            answer=question.user_answer,
            position=interview.position,
            question_type=question.question_type
        )
        
        # Update question with evaluation
        question.ai_evaluation = evaluation
        question.evaluation_status = "complete"
        db.commit()
        
        # Track usage (estimate ~1000 tokens per evaluation)
        usage_service.track_usage(db, interview.user_id, tokens=1000, evaluations=1)
        
        logger.info(f"Evaluation complete for question {question_id}")
        
    except Exception as e:
        logger.error(f"Evaluation failed for question {question_id}: {str(e)}")
        question.evaluation_status = "failed"
        db.commit()
    finally:
        db.close()


@router.post("/{interview_id}/questions/{question_id}/answer", response_model=QuestionResponse)
def submit_answer(
    interview_id: int,
    question_id: int,
    answer_data: AnswerSubmit,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit an answer to a question and trigger async AI evaluation"""
    # Check usage quota
    usage_service.check_quota(db, current_user.id)
    
    # Verify interview and question
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    question = db.query(Question).filter(
        Question.id == question_id,
        Question.interview_id == interview_id
    ).first()
    
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    
    # Save answer immediately
    question.user_answer = answer_data.answer
    question.answered_at = datetime.utcnow()
    question.evaluation_status = "pending"
    
    db.commit()
    db.refresh(question)
    
    # Trigger background evaluation
    from ..database import DATABASE_URL
    background_tasks.add_task(
        evaluate_answer_background,
        question_id=question.id,
        db_url=DATABASE_URL
    )
    
    logger.info(f"Answer submitted for question {question_id}, evaluation queued")
    
    return question


@router.post("/{interview_id}/complete", response_model=InterviewResponse)
def complete_interview(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Complete an interview and generate overall feedback"""
    interview = db.query(Interview).filter(
        Interview.id == interview_id,
        Interview.user_id == current_user.id
    ).first()
    
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    if interview.status == "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Interview is already completed"
        )
    
    # Get all answered questions
    questions = db.query(Question).filter(
        Question.interview_id == interview_id,
        Question.user_answer.isnot(None)
    ).all()
    
    if not questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No answered questions found"
        )
    
    # Prepare data for overall evaluation
    qa_data = [
        {
            "question": q.question_text,
            "answer": q.user_answer,
            "evaluation": q.ai_evaluation
        }
        for q in questions
    ]
    
    # Generate overall feedback
    overall_result = ai_evaluator.generate_overall_feedback(
        position=interview.position,
        questions_and_evaluations=qa_data
    )
    
    # Update interview
    interview.status = "completed"
    interview.overall_score = overall_result["overall_score"]
    interview.feedback = overall_result["feedback"]
    interview.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(interview)
    
    return interview


@router.get("/performance-analysis")
def get_performance_analysis(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Analyze candidate's performance across all completed interviews
    to identify patterns, weaknesses, and root causes
    """
    # Get all completed interviews for the user
    interviews = db.query(Interview).filter(
        Interview.user_id == current_user.id,
        Interview.status == "completed"
    ).all()
    
    if not interviews:
        return {
            "failure_patterns": [],
            "root_causes": [],
            "confidence_level": "Low",
            "message": "No completed interviews found",
            "total_evaluations": 0,
            "average_score": 0
        }
    
    # Collect all evaluations from all interviews
    all_evaluations = []
    for interview in interviews:
        questions = db.query(Question).filter(
            Question.interview_id == interview.id,
            Question.ai_evaluation.isnot(None)
        ).all()
        
        for question in questions:
            if question.ai_evaluation:
                all_evaluations.append(question.ai_evaluation)
    
    if not all_evaluations:
        return {
            "failure_patterns": [],
            "root_causes": [],
            "confidence_level": "Low",
            "message": "No evaluations found in completed interviews",
            "total_evaluations": 0,
            "average_score": 0
        }
    
    # Perform analysis
    analysis = ai_evaluator.analyze_performance(all_evaluations)
    
    return analysis


@router.get("/usage-stats")
def get_usage_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current usage statistics for the authenticated user"""
    stats = usage_service.get_usage_stats(db, current_user.id)
    return stats

