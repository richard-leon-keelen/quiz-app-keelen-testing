"""Database seeding script."""
import asyncio
import logging
import os
import sys
from uuid import UUID

# Add app to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import init_db, get_session_local
from app.models.quiz import Quiz, Question, Option
from app.config import get_settings


async def seed_database():
    """Seed the database with initial quiz data."""
    logger = logging.getLogger("seed")
    logger.info("Initializing database...")
    await init_db()

    session_factory = get_session_local()
    async with session_factory() as session:
        try:
            # Check if quizzes already exist
            result = await session.execute(select(Quiz))
            existing_quizzes = result.scalars().all()

            if existing_quizzes:
                logger.info(f"Database already has {len(existing_quizzes)} quizzes. Skipping seed.")
                return

            logger.info("Seeding database with initial quizzes...")

            # Quiz 1: Python Basics
            quiz1 = Quiz(
                title="Python Basics",
                description="Test your knowledge of Python fundamentals",
                is_active=True
            )
            session.add(quiz1)
            await session.flush()

            questions1 = [
                {
                    "text": "What is the correct way to create a list in Python?",
                    "points": 1,
                    "options": [
                        {"text": "list = (1, 2, 3)", "is_correct": False},
                        {"text": "list = [1, 2, 3]", "is_correct": True},
                        {"text": "list = {1, 2, 3}", "is_correct": False},
                        {"text": "list = <1, 2, 3>", "is_correct": False}
                    ]
                },
                {
                    "text": "Which keyword is used to define a function in Python?",
                    "points": 2,
                    "options": [
                        {"text": "def", "is_correct": True},
                        {"text": "function", "is_correct": False},
                        {"text": "func", "is_correct": False},
                        {"text": "define", "is_correct": False}
                    ]
                },
                {
                    "text": "What is the output of print(2 ** 3)?",
                    "points": 1,
                    "options": [
                        {"text": "6", "is_correct": False},
                        {"text": "8", "is_correct": True},
                        {"text": "9", "is_correct": False},
                        {"text": "23", "is_correct": False}
                    ]
                },
                {
                    "text": "How do you create a dictionary in Python?",
                    "points": 1,
                    "options": [
                        {"text": "dict = {key: value}", "is_correct": True},
                        {"text": "dict = [key: value]", "is_correct": False},
                        {"text": "dict = (key: value)", "is_correct": False},
                        {"text": "dict = <key: value>", "is_correct": False}
                    ]
                },
                {
                    "text": "What does the 'len()' function do?",
                    "points": 2,
                    "options": [
                        {"text": "Returns the length of an object", "is_correct": True},
                        {"text": "Returns the type of an object", "is_correct": False},
                        {"text": "Returns the last element", "is_correct": False},
                        {"text": "Converts to integer", "is_correct": False}
                    ]
                },
                {
                    "text": "Which of these is a mutable data type?",
                    "points": 1,
                    "options": [
                        {"text": "tuple", "is_correct": False},
                        {"text": "string", "is_correct": False},
                        {"text": "list", "is_correct": True},
                        {"text": "int", "is_correct": False}
                    ]
                }
            ]

            for q_data in questions1:
                question = Question(
                    quiz_id=quiz1.id,
                    text=q_data["text"],
                    points=q_data["points"]
                )
                session.add(question)
                await session.flush()

                for opt_data in q_data["options"]:
                    option = Option(
                        question_id=question.id,
                        text=opt_data["text"],
                        is_correct=opt_data["is_correct"]
                    )
                    session.add(option)

            # Quiz 2: Web Development Fundamentals
            quiz2 = Quiz(
                title="Web Development Fundamentals",
                description="HTML, CSS, and JavaScript basics",
                is_active=True
            )
            session.add(quiz2)
            await session.flush()

            questions2 = [
                {
                    "text": "What does HTML stand for?",
                    "points": 1,
                    "options": [
                        {"text": "Hyper Text Markup Language", "is_correct": True},
                        {"text": "High Tech Modern Language", "is_correct": False},
                        {"text": "Hyper Transfer Markup Language", "is_correct": False},
                        {"text": "Home Tool Markup Language", "is_correct": False}
                    ]
                },
                {
                    "text": "Which CSS property controls text size?",
                    "points": 1,
                    "options": [
                        {"text": "font-style", "is_correct": False},
                        {"text": "text-size", "is_correct": False},
                        {"text": "font-size", "is_correct": True},
                        {"text": "text-style", "is_correct": False}
                    ]
                },
                {
                    "text": "How do you write 'Hello World' in an alert box?",
                    "points": 2,
                    "options": [
                        {"text": "msg('Hello World')", "is_correct": False},
                        {"text": "alertBox('Hello World')", "is_correct": False},
                        {"text": "alert('Hello World')", "is_correct": True},
                        {"text": "msgBox('Hello World')", "is_correct": False}
                    ]
                },
                {
                    "text": "What is the correct HTML element for the largest heading?",
                    "points": 1,
                    "options": [
                        {"text": "<h1>", "is_correct": True},
                        {"text": "<head>", "is_correct": False},
                        {"text": "<h6>", "is_correct": False},
                        {"text": "<header>", "is_correct": False}
                    ]
                },
                {
                    "text": "How do you select an element with id 'header' in CSS?",
                    "points": 2,
                    "options": [
                        {"text": ".header", "is_correct": False},
                        {"text": "#header", "is_correct": True},
                        {"text": "header", "is_correct": False},
                        {"text": "*header", "is_correct": False}
                    ]
                },
                {
                    "text": "Which property is used to change the background color?",
                    "points": 1,
                    "options": [
                        {"text": "bgcolor", "is_correct": False},
                        {"text": "background-color", "is_correct": True},
                        {"text": "color", "is_correct": False},
                        {"text": "bg-color", "is_correct": False}
                    ]
                },
                {
                    "text": "How do you declare a JavaScript variable?",
                    "points": 1,
                    "options": [
                        {"text": "var x = 5", "is_correct": True},
                        {"text": "variable x = 5", "is_correct": False},
                        {"text": "v x = 5", "is_correct": False},
                        {"text": "int x = 5", "is_correct": False}
                    ]
                }
            ]

            for q_data in questions2:
                question = Question(
                    quiz_id=quiz2.id,
                    text=q_data["text"],
                    points=q_data["points"]
                )
                session.add(question)
                await session.flush()

                for opt_data in q_data["options"]:
                    option = Option(
                        question_id=question.id,
                        text=opt_data["text"],
                        is_correct=opt_data["is_correct"]
                    )
                    session.add(option)

            await session.commit()

            logger.info("✅ Database seeded successfully!")
            logger.info(f"  - Created quiz: {quiz1.title}")
            logger.info(f"  - Created quiz: {quiz2.title}")

        except Exception as e:
            logger.error(f"❌ Error seeding database: {e}")
            await session.rollback()
            raise
        finally:
            await session.close()


if __name__ == "__main__":
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    asyncio.run(seed_database())
