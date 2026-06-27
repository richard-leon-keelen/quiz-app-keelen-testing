"""Attempt service with scoring logic."""
import logging
from typing import List, Dict, Any, Tuple
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from ..repositories.attempt_repository import AttemptRepository
from ..repositories.notification_repository import NotificationRepository, NotificationStatus
from ..repositories.quiz_repository import QuizRepository
from ..repositories.user_repository import UserRepository
from ..schemas.attempt import AnswerSubmit, AttemptDetail, UserStats, AttemptResponse
from ..schemas.quiz import OptionResponse

logger = logging.getLogger(__name__)


class AttemptService:
    """Service for quiz attempt business logic."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize service."""
        self.session = session
        self.attempt_repo = AttemptRepository(session)
        self.quiz_repo = QuizRepository(session)
        self.user_repo = UserRepository(session)
        self.notif_repo = NotificationRepository(session)

    async def start_attempt(
        self,
        user_name: str,
        user_email: str,
        quiz_id: UUID
    ) -> Dict[str, Any]:
        """Start a new quiz attempt."""
        try:
            # Get or create user
            user = await self.user_repo.get_or_create(user_name, user_email)

            # Verify quiz exists and is active
            quiz = await self.quiz_repo.get_by_id(quiz_id)
            if not quiz:
                raise ValueError(f"Quiz {quiz_id} not found")
            if not quiz.is_active:
                raise ValueError(f"Quiz {quiz_id} is not active")

            # Create attempt
            attempt = await self.attempt_repo.create_attempt(user.id, quiz_id)

            return {
                "id": attempt.id,
                "user_id": user.id,
                "quiz_id": quiz_id,
                "started_at": attempt.started_at,
                "message": "Attempt started"
            }
        except Exception as e:
            logger.error(f"Error in start_attempt: {e}")
            raise

    async def submit_answers(
        self,
        attempt_id: UUID,
        answers: List[AnswerSubmit],
        background_tasks = None
    ) -> Dict[str, Any]:
        """Submit answers and calculate score."""
        try:
            # Get attempt with all related data
            attempt = await self.attempt_repo.get_by_id(attempt_id)
            if not attempt:
                raise ValueError(f"Attempt {attempt_id} not found")

            if attempt.completed_at:
                raise ValueError("Attempt already completed")

            # Get quiz with questions and correct options
            quiz = await self.quiz_repo.get_by_id(attempt.quiz_id)
            if not quiz:
                raise ValueError("Associated quiz not found")

            # Build question lookup
            question_lookup = {q.id: q for q in quiz.questions}

            # Process each answer
            score = 0
            total_points = 0
            answer_results = []

            for answer_data in answers:
                question = question_lookup.get(answer_data.question_id)
                if not question:
                    raise ValueError(f"Question {answer_data.question_id} not found in quiz")

                total_points += question.points

                # Get correct option IDs
                correct_options = {opt.id for opt in question.options if opt.is_correct}

                # Check if answer is correct
                # Assuming single correct answer per question for simplicity
                selected_set = set(answer_data.selected_option_ids)
                is_correct = selected_set == correct_options

                if is_correct:
                    score += question.points

                # Save answer
                await self.attempt_repo.add_answer(
                    attempt_id=attempt_id,
                    question_id=answer_data.question_id,
                    selected_option_ids=answer_data.selected_option_ids,
                    is_correct=is_correct
                )

                answer_results.append({
                    "question_id": answer_data.question_id,
                    "question_text": question.text,
                    "selected_option_ids": answer_data.selected_option_ids,
                    "is_correct": is_correct,
                    "correct_options": list(correct_options)
                })

            # Calculate percentage
            percentage_val = (score / total_points * 100) if total_points > 0 else 0
            percentage = f"{percentage_val:.1f}%"

            # Generate feedback
            feedback = self._generate_feedback(percentage_val)

            # Complete the attempt
            completed_attempt = await self.attempt_repo.complete_attempt(
                attempt_id,
                score,
                total_points,
                percentage,
                feedback
            )

            # Get user info and schedule notification if background_tasks available
            user = await self.user_repo.get_by_id(attempt.user_id)
            if user and background_tasks:
                try:
                    await self._schedule_notification(
                        background_tasks,
                        attempt_id,
                        user.email,
                        user.name,
                        quiz.title,
                        score,
                        total_points,
                        percentage,
                        feedback
                    )
                except Exception as e:
                    logger.error(f"Failed to schedule notification: {e}")
                    # Don't let email failure break the response

            result = {
                "id": completed_attempt.id,
                "user_id": completed_attempt.user_id,
                "quiz_id": completed_attempt.quiz_id,
                "started_at": completed_attempt.started_at,
                "completed_at": completed_attempt.completed_at,
                "score": completed_attempt.score,
                "total_points": completed_attempt.total_points,
                "percentage": completed_attempt.percentage,
                "feedback": completed_attempt.feedback,
                "answers": answer_results
            }

            return result
        except Exception as e:
            logger.error(f"Error in submit_answers: {e}")
            raise

    def _generate_feedback(self, percentage: float) -> str:
        """Generate feedback based on score percentage."""
        if percentage < 60:
            return f"Keep practicing! You scored {percentage:.1f}%. Review the material and try again."
        elif percentage < 80:
            return f"Good effort! You scored {percentage:.1f}%. You have a solid understanding."
        else:
            return f"Excellent! You scored {percentage:.1f}%. You've mastered this topic!"

    async def _schedule_notification(
        self,
        background_tasks,
        attempt_id: UUID,
        user_email: str,
        user_name: str,
        quiz_title: str,
        score: int,
        total_points: int,
        percentage: str,
        feedback: str
    ) -> None:
        """Schedule email notification in background."""
        background_tasks.add_task(
            self._send_notification_email,
            attempt_id,
            user_email,
            user_name,
            quiz_title,
            score,
            total_points,
            percentage,
            feedback
        )

    async def _send_notification_email(
        self,
        attempt_id: UUID,
        user_email: str,
        user_name: str,
        quiz_title: str,
        score: int,
        total_points: int,
        percentage: str,
        feedback: str
    ) -> None:
        """Send notification email (mock implementation)."""
        try:
            # Create notification record
            notification = await self.notif_repo.create(
                attempt_id,
                user_email,
                user_name,
                quiz_title
            )

            # Mock email sending - log to console
            from datetime import datetime
            sent_at = datetime.utcnow()

            email_content = f"""
=== QUIZ RESULTS EMAIL ===
To: {user_name} <{user_email}>
Subject: Your Quiz Results: {quiz_title}

Dear {user_name},

Your quiz results are ready!

Quiz: {quiz_title}
Your Score: {score}/{total_points} ({percentage})
Feedback: {feedback}

Completed at: {sent_at.isoformat()}

Thank you for using our Quiz App!
"""

            logger.info(f"Mock email sent:\n{email_content}")

            # Update notification as sent
            await self.notif_repo.update_status(
                notification.id,
                status=NotificationStatus.SENT,
                sent_at=sent_at
            )

        except Exception as e:
            logger.error(f"Failed to send notification email: {e}")
            if 'notification' in locals():
                try:
                    await self.notif_repo.update_status(
                        notification.id,
                        status=NotificationStatus.FAILED,
                        error_message=str(e)
                    )
                except Exception:
                    pass
            raise

    async def get_user_attempts(self, user_id: UUID) -> Dict[str, Any]:
        """Get all attempts for a user."""
        try:
            attempts = await self.attempt_repo.get_user_attempts(user_id)
            return {
                "user_id": user_id,
                "attempts": [
                    {
                        "id": a.id,
                        "quiz_id": a.quiz_id,
                        "started_at": a.started_at,
                        "completed_at": a.completed_at,
                        "score": a.score,
                        "total_points": a.total_points,
                        "percentage": a.percentage
                    }
                    for a in attempts
                ]
            }
        except Exception as e:
            logger.error(f"Error in get_user_attempts: {e}")
            raise

    async def get_attempt_detail(self, attempt_id: UUID) -> Dict[str, Any]:
        """Get detailed result of a specific attempt."""
        try:
            attempt = await self.attempt_repo.get_by_id(attempt_id)
            if not attempt:
                raise ValueError(f"Attempt {attempt_id} not found")

            # Build answer results with options
            answer_results = []
            for answer in attempt.answers:
                question = answer.question
                options = [
                    {
                        "id": opt.id,
                        "text": opt.text,
                        "is_correct": opt.is_correct  # Expose for feedback
                    }
                    for opt in question.options
                ]

                answer_results.append({
                    "question_id": question.id,
                    "question_text": question.text,
                    "selected_option_ids": [
                        UUID(opt_id) for opt_id in answer.selected_option_ids.split(",")
                        if opt_id
                    ],
                    "is_correct": answer.is_correct,
                    "correct_options": [
                        opt.id for opt in question.options if opt.is_correct
                    ],
                    "options": options
                })

            return {
                "id": attempt.id,
                "user_id": attempt.user_id,
                "quiz_id": attempt.quiz_id,
                "started_at": attempt.started_at,
                "completed_at": attempt.completed_at,
                "score": attempt.score,
                "total_points": attempt.total_points,
                "percentage": attempt.percentage,
                "feedback": attempt.feedback,
                "answers": answer_results
            }
        except Exception as e:
            logger.error(f"Error in get_attempt_detail: {e}")
            raise

    async def get_user_stats(self, user_id: UUID) -> Dict[str, Any]:
        """Get aggregated statistics for a user."""
        try:
            stats = await self.attempt_repo.get_user_stats(user_id)
            return stats
        except Exception as e:
            logger.error(f"Error in get_user_stats: {e}")
            raise
