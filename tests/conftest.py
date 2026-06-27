"""Pytest configuration and fixtures."""
import asyncio
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from app.models.base import Base
from app.models.quiz import Quiz, Question, Option
from app.models.attempt import QuizAttempt, Answer
from app.models.user import User
from app.config import Settings

# Test database URL - using SQLite for simplicity in tests
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def test_engine():
    """Create a test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        poolclass=NullPool
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture
async def test_session(test_engine):
    """Create a test database session."""
    async_session = sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    async with async_session() as session:
        yield session
        await session.rollback()
        await session.close()


@pytest.fixture
def settings():
    """Get test settings."""
    return Settings(DATABASE_URL=TEST_DATABASE_URL)


# Sample data fixtures
@pytest_asyncio.fixture
async def sample_quiz(test_session):
    """Create a sample quiz with questions and options."""
    quiz = Quiz(
        title="Test Quiz",
        description="A test quiz",
        is_active=True
    )
    test_session.add(quiz)
    await test_session.flush()

    question1 = Question(
        quiz_id=quiz.id,
        text="What is 2+2?",
        points=1
    )
    test_session.add(question1)
    await test_session.flush()

    options1 = [
        Option(question_id=question1.id, text="3", is_correct=False),
        Option(question_id=question1.id, text="4", is_correct=True),
        Option(question_id=question1.id, text="5", is_correct=False)
    ]
    for opt in options1:
        test_session.add(opt)

    question2 = Question(
        quiz_id=quiz.id,
        text="What is 3+3?",
        points=2
    )
    test_session.add(question2)
    await test_session.flush()

    options2 = [
        Option(question_id=question2.id, text="5", is_correct=False),
        Option(question_id=question2.id, text="6", is_correct=True),
        Option(question_id=question2.id, text="7", is_correct=False)
    ]
    for opt in options2:
        test_session.add(opt)

    await test_session.commit()
    await test_session.refresh(quiz)

    return quiz


@pytest_asyncio.fixture
async def sample_user(test_session):
    """Create a sample user."""
    user = User(
        name="Test User",
        email="test@example.com"
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def sample_attempt(test_session, sample_user, sample_quiz):
    """Create a sample quiz attempt."""
    attempt = QuizAttempt(
        user_id=sample_user.id,
        quiz_id=sample_quiz.id,
        score=0,
        total_points=3,
        percentage="0.0%"
    )
    test_session.add(attempt)
    await test_session.commit()
    await test_session.refresh(attempt)
    return attempt
