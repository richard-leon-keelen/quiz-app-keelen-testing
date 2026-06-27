"""
Workflow test script - demonstrates complete quiz flow with logging.

This script will:
1. List available quizzes
2. Start a quiz attempt
3. Submit answers (both correct and incorrect)
4. Display results with scoring
5. Check notification status
6. Show user statistics

Run with: python test_workflow.py
"""
import asyncio
import json
import sys
import os
from uuid import UUID

# Add app to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import logging
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import init_db, get_session_local
from app.services.quiz_service import QuizService
from app.services.attempt_service import AttemptService
from app.repositories.notification_repository import NotificationRepository

# Configure logging to see everything
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


async def print_separator(title=""):
    """Print a visual separator."""
    if title:
        print(f"\n{'='*60}")
        print(f"  {title}")
        print(f"{'='*60}\n")
    else:
        print(f"\n{'-'*60}\n")


async def list_quizzes(session: AsyncSession):
    """Step 1: List all available quizzes."""
    await print_separator("STEP 1: LISTING QUIZZES")
    service = QuizService(session)
    quizzes = await service.list_quizzes()

    if not quizzes:
        logger.error("No quizzes found! Please run seed.py first.")
        return None

    logger.info(f"Found {len(quizzes)} quiz(zes):")
    for idx, quiz in enumerate(quizzes, 1):
        print(f"  {idx}. {quiz['title']}")
        print(f"     ID: {quiz['id']}")
        print(f"     Description: {quiz.get('description', 'N/A')}")
        print(f"     Questions: {quiz['question_count']}")
        print(f"     Total Points: {quiz['total_points']}")
        print(f"     Active: {quiz['is_active']}")
        if 'created_at' in quiz and quiz['created_at']:
            print(f"     Created: {quiz['created_at']}")
        print()

    return quizzes[0]['id']  # Return first quiz ID


async def get_quiz_details(session: AsyncSession, quiz_id: UUID):
    """Step 2: Get quiz details with questions and options."""
    await print_separator("STEP 2: QUIZ DETAILS")
    service = QuizService(session)
    quiz = await service.get_quiz(quiz_id)

    logger.info(f"Quiz: {quiz['title']}")
    logger.info(f"Total Questions: {len(quiz['questions'])}")
    logger.info(f"Total Points: {quiz['total_points']}")

    print("\nQuestions:")
    for idx, question in enumerate(quiz['questions'], 1):
        print(f"\n  Q{idx}: {question['text']}")
        print(f"     (Points: {question['points']})")
        print(f"     Options:")
        for opt in question['options']:
            # Note: is_correct is NOT included in response
            print(f"       - {opt['text']}")

    return quiz


async def start_attempt(session: AsyncSession, quiz_id: UUID, user_name: str, user_email: str):
    """Step 3: Start a quiz attempt."""
    await print_separator("STEP 3: STARTING ATTEMPT")
    service = AttemptService(session)
    result = await service.start_attempt(
        user_name=user_name,
        user_email=user_email,
        quiz_id=quiz_id
    )

    logger.info(f"Attempt started!")
    logger.info(f"  Attempt ID: {result['id']}")
    logger.info(f"  User ID: {result['user_id']}")
    logger.info(f"  Quiz ID: {result['quiz_id']}")
    logger.info(f"  Started at: {result['started_at']}")

    return result['id']


async def submit_answers(session: AsyncSession, attempt_id: UUID, quiz: dict, answer_all: bool = True):
    """Step 4: Submit answers for the quiz attempt."""
    await print_separator("STEP 4: SUBMITTING ANSWERS")
    service = AttemptService(session)

    # Get all questions and submit answers
    from app.schemas.attempt import AnswerSubmit

    answers = []
    if answer_all:
        # Submit all answers (first option for each question)
        logger.info("Submitting first option for each question...")
        for question in quiz['questions']:
            if question['options']:
                # Select first option (may be correct or incorrect)
                first_option_id = question['options'][0]['id']
                answers.append(
                    AnswerSubmit(
                        question_id=question['id'],
                        selected_option_ids=[first_option_id]
                    )
                )
    else:
        # Interactive mode would go here
        pass

    logger.info(f"Submitting {len(answers)} answers...")
    result = await service.submit_answers(attempt_id, answers, None)  # No background tasks in test

    await print_separator("RESULTS")
    logger.info(f"Score: {result['score']} / {result['total_points']}")
    logger.info(f"Percentage: {result['percentage']}")
    logger.info(f"Feedback: {result['feedback']}")
    print("\nAnswer Details:")

    for idx, answer in enumerate(result['answers'], 1):
        status = "✓ CORRECT" if answer['is_correct'] else "✗ INCORRECT"
        print(f"\n  Q{idx}: {answer['question_text']}")
        print(f"     Status: {status}")
        print(f"     Your answer: {answer['selected_option_ids']}")
        print(f"     Correct answer(s): {answer['correct_options']}")
        if not answer['is_correct']:
            print(f"     Options:")
            for opt in answer['options']:
                marker = " ← CORRECT" if opt['is_correct'] else ""
                print(f"       - {opt['text']}{marker}")

    return result


async def check_notifications(session: AsyncSession, attempt_id: UUID):
    """Step 5: Check notification status."""
    await print_separator("STEP 5: NOTIFICATION STATUS")
    repo = NotificationRepository(session)

    # Check if notification was created
    from sqlalchemy import select
    from app.models.attempt import Notification

    stmt = select(Notification).where(Notification.attempt_id == attempt_id)
    result = await session.execute(stmt)
    notifications = result.scalars().all()

    if not notifications:
        logger.warning(f"No notifications found for attempt {attempt_id}")
        return

    for notif in notifications:
        logger.info(f"Notification ID: {notif.id}")
        logger.info(f"  To: {notif.user_name} <{notif.user_email}>")
        logger.info(f"  Quiz: {notif.quiz_title}")
        logger.info(f"  Status: {notif.status}")
        logger.info(f"  Sent at: {notif.sent_at}")
        if notif.error_message:
            logger.error(f"  Error: {notif.error_message}")


async def get_user_stats(session: AsyncSession, user_id: UUID):
    """Step 6: Get user statistics."""
    await print_separator("STEP 6: USER STATISTICS")
    service = AttemptService(session)
    stats = await service.get_user_stats(user_id)

    logger.info(f"User ID: {stats['user_id']}")
    logger.info(f"Total Attempts: {stats['total_attempts']}")
    logger.info(f"Average Score: {stats['average_score']} / {stats.get('best_score', 'N/A')}")
    logger.info(f"Average Percentage: {stats['average_percentage']}")
    logger.info(f"Best Score: {stats['best_score']}")
    logger.info(f"Best Percentage: {stats['best_percentage']}")


async def get_user_attempts(session: AsyncSession, user_id: UUID):
    """Step 7: Get all attempts for the user."""
    await print_separator("STEP 7: USER ATTEMPT HISTORY")
    service = AttemptService(session)
    result = await service.get_user_attempts(user_id)

    logger.info(f"User {user_id} has {len(result['attempts'])} attempt(s):")
    for idx, attempt in enumerate(result['attempts'], 1):
        print(f"\n  Attempt {idx}:")
        print(f"    ID: {attempt['id']}")
        print(f"    Quiz ID: {attempt['quiz_id']}")
        print(f"    Started: {attempt['started_at']}")
        print(f"    Completed: {attempt['completed_at']}")
        print(f"    Score: {attempt['score']}/{attempt['total_points']}")
        print(f"    Percentage: {attempt['percentage']}")


async def main():
    """Main workflow."""
    try:
        await print_separator("QUIZ WORKFLOW TEST")
        logger.info("Initializing database connection...")
        await init_db()

        session_factory = get_session_local()

        async with session_factory() as session:
            # Step 1: List quizzes
            quiz_id = await list_quizzes(session)
            if not quiz_id:
                return

            # Step 2: Get quiz details (ask user to confirm)
            print("\nPress Enter to view quiz details, or type 'skip' to skip: ")
            user_input = input().strip().lower()
            if user_input != 'skip':
                quiz = await get_quiz_details(session, quiz_id)
            else:
                # Need quiz data for submission
                quiz_service = QuizService(session)
                quiz = await quiz_service.get_quiz(quiz_id)

            # Step 3: Start attempt
            user_name = "Test User"
            user_email = f"test-{int(asyncio.get_event_loop().time() * 1000)}@example.com"
            attempt_id = await start_attempt(session, quiz_id, user_name, user_email)

            # Step 4: Submit answers
            result = await submit_answers(session, attempt_id, quiz, answer_all=True)

            # Step 5: Check notifications
            await check_notifications(session, attempt_id)

            # Step 6: Get user stats
            # Get user_id from the attempt result
            user_id = result['user_id']
            await get_user_stats(session, user_id)

            # Step 7: Get user attempts
            await get_user_attempts(session, user_id)

            await print_separator("WORKFLOW COMPLETED SUCCESSFULLY")
            logger.info("All steps executed without errors!")
            print("\nYou can also check:")
            print("  - Swagger UI: http://localhost:8000/docs")
            print("  - Attempt detail: GET /api/v1/attempts/" + str(attempt_id))
            print("  - User stats: GET /api/v1/attempts/user/" + str(user_id) + "/stats")

    except Exception as e:
        logger.error(f"Workflow failed: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    asyncio.run(main())
