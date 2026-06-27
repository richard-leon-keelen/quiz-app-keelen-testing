"""Attempt repository."""
import logging
from typing import List, Optional, Dict, Any
from uuid import UUID

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import selectinload

from ..models.attempt import QuizAttempt, Answer, Notification
from ..models.quiz import Question, Quiz

logger = logging.getLogger(__name__)


class AttemptRepository:
    """Repository for quiz attempt operations."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize repository."""
        self.session = session

    async def create_attempt(
        self,
        user_id: UUID,
        quiz_id: UUID
    ) -> QuizAttempt:
        """Create a new quiz attempt."""
        try:
            attempt = QuizAttempt(user_id=user_id, quiz_id=quiz_id)
            self.session.add(attempt)
            await self.session.flush()
            await self.session.refresh(attempt)
            return attempt
        except SQLAlchemyError as e:
            logger.error(f"Error creating attempt: {e}")
            raise

    async def get_by_id(self, attempt_id: UUID) -> Optional[QuizAttempt]:
        """Get attempt by ID with related data."""
        try:
            stmt = (
                select(QuizAttempt)
                .options(
                    selectinload(QuizAttempt.answers).selectinload(Answer.question),
                    selectinload(QuizAttempt.quiz).selectinload(Quiz.questions).selectinload(Question.options)
                )
                .where(QuizAttempt.id == attempt_id)
            )
            result = await self.session.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            logger.error(f"Error fetching attempt {attempt_id}: {e}")
            raise

    async def get_user_attempts(self, user_id: UUID) -> List[QuizAttempt]:
        """Get all attempts for a user."""
        try:
            stmt = (
                select(QuizAttempt)
                .where(QuizAttempt.user_id == user_id)
                .order_by(QuizAttempt.started_at.desc())
            )
            result = await self.session.execute(stmt)
            return list(result.scalars().all())
        except SQLAlchemyError as e:
            logger.error(f"Error fetching attempts for user {user_id}: {e}")
            raise

    async def complete_attempt(
        self,
        attempt_id: UUID,
        score: int,
        total_points: int,
        percentage: str,
        feedback: str
    ) -> Optional[QuizAttempt]:
        """Mark attempt as completed with results."""
        try:
            attempt = await self.get_by_id(attempt_id)
            if not attempt:
                return None

            attempt.completed_at = func.now()
            attempt.score = score
            attempt.total_points = total_points
            attempt.percentage = percentage
            attempt.feedback = feedback

            await self.session.merge(attempt)
            await self.session.refresh(attempt)
            return attempt
        except SQLAlchemyError as e:
            logger.error(f"Error completing attempt {attempt_id}: {e}")
            raise

    async def add_answer(
        self,
        attempt_id: UUID,
        question_id: UUID,
        selected_option_ids: List[UUID],
        is_correct: bool
    ) -> Answer:
        """Add an answer to an attempt."""
        try:
            # Store selected option IDs as comma-separated string
            option_ids_str = ",".join(str(opt_id) for opt_id in selected_option_ids)

            answer = Answer(
                attempt_id=attempt_id,
                question_id=question_id,
                selected_option_ids=option_ids_str,
                is_correct=is_correct
            )
            self.session.add(answer)
            await self.session.flush()
            await self.session.refresh(answer)
            return answer
        except SQLAlchemyError as e:
            logger.error(f"Error adding answer: {e}")
            raise

    async def get_user_stats(self, user_id: UUID) -> Dict[str, Any]:
        """Get aggregated statistics for a user."""
        try:
            from sqlalchemy import Float
            stmt = select(
                func.count(QuizAttempt.id).label("total_attempts"),
                func.avg(QuizAttempt.score).label("avg_score"),
                func.max(QuizAttempt.score).label("best_score"),
                func.avg(
                    QuizAttempt.score * 100.0 / QuizAttempt.total_points
                ).cast(Float).label("avg_percentage"),
                func.max(
                    QuizAttempt.score * 100.0 / QuizAttempt.total_points
                ).cast(Float).label("best_percentage")
            ).where(QuizAttempt.user_id == user_id)

            result = await self.session.execute(stmt)
            row = result.one()

            total = row.total_attempts or 0
            avg_score = float(row.avg_score or 0)
            best_score = int(row.best_score or 0)
            avg_pct = float(row.avg_percentage or 0)
            best_pct = float(row.best_percentage or 0)

            return {
                "user_id": user_id,
                "total_attempts": total,
                "average_score": round(avg_score, 2),
                "average_percentage": f"{avg_pct:.1f}%" if avg_pct != 0 else "0.0%",
                "best_score": best_score,
                "best_percentage": f"{best_pct:.1f}%" if best_pct != 0 else "0.0%"
            }
        except SQLAlchemyError as e:
            logger.error(f"Error fetching stats for user {user_id}: {e}")
            raise
