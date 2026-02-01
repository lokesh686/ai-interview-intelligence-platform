from typing import Dict, Any
from datetime import date
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from .models import UserUsage
import logging

logger = logging.getLogger(__name__)


class UsageService:
    """Service for tracking and controlling user API usage"""
    
    # Limits (configurable via environment)
    DAILY_EVAL_LIMIT = 20  # Free tier: 20 evaluations per day
    DAILY_TOKEN_LIMIT = 50000  # Approximately $0.50/day at GPT-4 pricing
    
    @staticmethod
    def check_quota(db: Session, user_id: int) -> bool:
        """
        Check if user has remaining quota for today
        
        Args:
            db: Database session
            user_id: User ID to check
            
        Returns:
            True if user has quota remaining
            
        Raises:
            HTTPException: If quota exceeded
        """
        usage = db.query(UserUsage).filter(
            UserUsage.user_id == user_id,
            UserUsage.date == date.today()
        ).first()
        
        if not usage:
            # First request today - create record
            return True
        
        # Check evaluation limit
        if usage.evaluations_count >= UsageService.DAILY_EVAL_LIMIT:
            logger.warning(f"User {user_id} exceeded daily evaluation limit")
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Daily evaluation limit ({UsageService.DAILY_EVAL_LIMIT}) reached. Please try again tomorrow."
            )
        
        # Check token limit
        if usage.tokens_used >= UsageService.DAILY_TOKEN_LIMIT:
            logger.warning(f"User {user_id} exceeded daily token limit")
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Daily token limit reached. Please try again tomorrow."
            )
        
        return True
    
    @staticmethod
    def track_usage(db: Session, user_id: int, tokens: int = 0, evaluations: int = 1):
        """
        Track user usage for the day
        
        Args:
            db: Database session
            user_id: User ID
            tokens: Number of tokens used (estimated)
            evaluations: Number of evaluations (default 1)
        """
        usage = db.query(UserUsage).filter(
            UserUsage.user_id == user_id,
            UserUsage.date == date.today()
        ).first()
        
        if not usage:
            # Create new usage record
            usage = UserUsage(
                user_id=user_id,
                date=date.today(),
                evaluations_count=evaluations,
                tokens_used=tokens
            )
            db.add(usage)
        else:
            # Update existing record
            usage.evaluations_count += evaluations
            usage.tokens_used += tokens
        
        db.commit()
        logger.info(f"User {user_id} usage tracked: {evaluations} evals, {tokens} tokens")
    
    @staticmethod
    def get_usage_stats(db: Session, user_id: int) -> Dict[str, Any]:
        """
        Get current usage statistics for user
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            Dictionary with usage stats
        """
        usage = db.query(UserUsage).filter(
            UserUsage.user_id == user_id,
            UserUsage.date == date.today()
        ).first()
        
        if not usage:
            return {
                "evaluations_used": 0,
                "evaluations_remaining": UsageService.DAILY_EVAL_LIMIT,
                "tokens_used": 0,
                "tokens_remaining": UsageService.DAILY_TOKEN_LIMIT
            }
        
        return {
            "evaluations_used": usage.evaluations_count,
            "evaluations_remaining": max(0, UsageService.DAILY_EVAL_LIMIT - usage.evaluations_count),
            "tokens_used": usage.tokens_used,
            "tokens_remaining": max(0, UsageService.DAILY_TOKEN_LIMIT - usage.tokens_used)
        }


usage_service = UsageService()
