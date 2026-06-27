"""Quiz attempt models."""
import uuid
from typing import List
from sqlalchemy import String, Text, ForeignKey, Integer, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
import enum

from .base import Base


class NotificationStatus(str, enum.Enum):
    """Notification status enum."""
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


class QuizAttempt(Base):
    """Quiz attempt model."""
    __tablename__ = "quiz_attempts"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )
    quiz_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("quizzes.id"),
        nullable=False
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    completed_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=True
    )
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_points: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    percentage: Mapped[str] = mapped_column(
        String(10),
        default="0.0%",
        nullable=False
    )
    feedback: Mapped[str] = mapped_column(
        Text,
        nullable=True
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="attempts")
    quiz: Mapped["Quiz"] = relationship()
    answers: Mapped[List["Answer"]] = relationship(
        back_populates="attempt",
        cascade="all, delete-orphan"
    )


class Answer(Base):
    """Answer model."""
    __tablename__ = "answers"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        nullable=False
    )
    attempt_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("quiz_attempts.id", ondelete="CASCADE"),
        nullable=False
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("questions.id"),
        nullable=False
    )
    selected_option_ids: Mapped[str] = mapped_column(String, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    attempt: Mapped["QuizAttempt"] = relationship(back_populates="answers")
    question: Mapped["Question"] = relationship()


class Notification(Base):
    """Notification model for tracking email status."""
    __tablename__ = "notifications"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        nullable=False
    )
    attempt_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("quiz_attempts.id"),
        nullable=False
    )
    user_email: Mapped[str] = mapped_column(String(200), nullable=False)
    user_name: Mapped[str] = mapped_column(String(100), nullable=False)
    quiz_title: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[NotificationStatus] = mapped_column(
        SQLEnum(NotificationStatus),
        default=NotificationStatus.PENDING,
        nullable=False
    )
    sent_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=True
    )
    error_message: Mapped[str] = mapped_column(Text, nullable=True)

    # Relationships
    attempt: Mapped["QuizAttempt"] = relationship()
