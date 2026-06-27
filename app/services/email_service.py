"""Email service (mock implementation)."""
import logging
from typing import Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class EmailService:
    """Mock email service for sending quiz results."""

    @staticmethod
    async def send_quiz_results_email(
        user_name: str,
        user_email: str,
        quiz_title: str,
        score: int,
        total_points: int,
        percentage: str,
        feedback: str,
        completed_at: datetime
    ) -> Dict[str, bool]:
        """
        Mock email sending - logs to console.

        Returns:
            Dict with success status and message.
        """
        try:
            email_content = f"""
=== QUIZ RESULTS EMAIL ===
To: {user_name} <{user_email}>
Subject: Your Quiz Results: {quiz_title}

Dear {user_name},

Your quiz results are ready!

Quiz: {quiz_title}
Your Score: {score}/{total_points} ({percentage})
Feedback: {feedback}

Completed at: {completed_at.isoformat()}

Thank you for using our Quiz App!
"""
            logger.info(f"Mock email sent:\n{email_content}")

            return {
                "success": True,
                "message": "Email notification logged"
            }
        except Exception as e:
            logger.error(f"Error sending mock email: {e}")
            return {
                "success": False,
                "message": str(e)
            }
