"""Quiz service."""
import logging
from typing import List, Dict, Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from ..repositories.quiz_repository import QuizRepository
from ..repositories.user_repository import UserRepository
from ..schemas.quiz import QuizCreate, QuizSummary, QuizDetail

logger = logging.getLogger(__name__)


class QuizService:
    """Service for quiz business logic."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize service."""
        self.session = session
        self.quiz_repo = QuizRepository(session)
        self.user_repo = UserRepository(session)

    async def list_quizzes(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """List all quizzes with summary info."""
        try:
            quizzes = await self.quiz_repo.get_all(active_only)
            result = []
            for quiz in quizzes:
                # Calculate question count and total points
                q_count = len(quiz.questions)
                total_points = sum(q.points for q in quiz.questions)

                result.append({
                    "id": quiz.id,
                    "title": quiz.title,
                    "description": quiz.description,
                    "question_count": q_count,
                    "total_points": total_points,
                    "is_active": quiz.is_active,
                    "created_at": quiz.created_at
                })
            return result
        except Exception as e:
            logger.error(f"Error in list_quizzes: {e}")
            raise

    async def get_quiz(self, quiz_id: UUID) -> Dict[str, Any]:
        """Get quiz details with questions and options (no is_correct)."""
        try:
            quiz = await self.quiz_repo.get_by_id(quiz_id)
            if not quiz:
                raise ValueError(f"Quiz {quiz_id} not found")

            questions = []
            for question in quiz.questions:
                options = [
                    {
                        "id": opt.id,
                        "text": opt.text
                        # is_correct intentionally excluded from public API
                    }
                    for opt in question.options
                ]
                questions.append({
                    "id": question.id,
                    "text": question.text,
                    "points": question.points,
                    "options": options
                })

            return {
                "id": quiz.id,
                "title": quiz.title,
                "description": quiz.description,
                "question_count": len(questions),
                "total_points": sum(q.points for q in quiz.questions),
                "is_active": quiz.is_active,
                "questions": questions
            }
        except Exception as e:
            logger.error(f"Error in get_quiz {quiz_id}: {e}")
            raise

    async def create_quiz(self, quiz_data: QuizCreate) -> Dict[str, Any]:
        """Create a new quiz."""
        try:
            quiz_dict = quiz_data.model_dump()
            quiz = await self.quiz_repo.create(quiz_dict)

            # Reload with relationships
            await self.session.refresh(quiz, attribute_names=["questions"])

            return {
                "id": quiz.id,
                "title": quiz.title,
                "description": quiz.description,
                "question_count": len(quiz.questions),
                "total_points": sum(q.points for q in quiz.questions),
                "is_active": quiz.is_active,
                "created_at": quiz.created_at
            }
        except Exception as e:
            logger.error(f"Error in create_quiz: {e}")
            raise
