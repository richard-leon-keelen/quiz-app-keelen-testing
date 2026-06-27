"""Quiz repository."""
import logging
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import selectinload

from ..models.quiz import Quiz, Question, Option

logger = logging.getLogger(__name__)


class QuizRepository:
    """Repository for quiz operations."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize repository."""
        self.session = session

    async def get_all(self, active_only: bool = True) -> List[Quiz]:
        """Get all quizzes with questions loaded."""
        try:
            stmt = (
                select(Quiz)
                .options(selectinload(Quiz.questions))
                .order_by(Quiz.created_at.desc())
            )
            if active_only:
                stmt = stmt.where(Quiz.is_active == True)  # noqa: E712
            result = await self.session.execute(stmt)
            return list(result.scalars().unique().all())
        except SQLAlchemyError as e:
            logger.error(f"Error fetching quizzes: {e}")
            raise

    async def get_by_id(self, quiz_id: UUID) -> Optional[Quiz]:
        """Get quiz by ID with questions and options loaded."""
        try:
            stmt = (
                select(Quiz)
                .options(
                    selectinload(Quiz.questions).selectinload(Question.options)
                )
                .where(Quiz.id == quiz_id)
            )
            result = await self.session.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            logger.error(f"Error fetching quiz {quiz_id}: {e}")
            raise

    async def create(self, quiz_data: dict) -> Quiz:
        """Create a new quiz with questions and options."""
        try:
            quiz = Quiz(
                title=quiz_data["title"],
                description=quiz_data.get("description"),
                is_active=quiz_data.get("is_active", True)
            )
            self.session.add(quiz)
            await self.session.flush()

            # Add questions and options
            for q_data in quiz_data["questions"]:
                question = Question(
                    quiz_id=quiz.id,
                    text=q_data["text"],
                    points=q_data.get("points", 1)
                )
                self.session.add(question)
                await self.session.flush()

                for opt_data in q_data["options"]:
                    option = Option(
                        question_id=question.id,
                        text=opt_data["text"],
                        is_correct=opt_data.get("is_correct", False)
                    )
                    self.session.add(option)

            await self.session.refresh(quiz)
            return quiz
        except SQLAlchemyError as e:
            logger.error(f"Error creating quiz: {e}")
            raise

    async def get_questions_with_options(self, quiz_id: UUID) -> List[Question]:
        """Get quiz questions with options (for detailed view)."""
        try:
            stmt = (
                select(Question)
                .where(Question.quiz_id == quiz_id)
                .options(
                    # Load options relationship
                    selectinload(Option)
                )
                .order_by(Question.id)
            )
            result = await self.session.execute(stmt)
            return list(result.scalars().unique().all())
        except SQLAlchemyError as e:
            logger.error(f"Error fetching questions for quiz {quiz_id}: {e}")
            raise
