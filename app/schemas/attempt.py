"""Quiz attempt schemas."""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, EmailStr

from .quiz import QuestionResponse, OptionResponse


class AnswerSubmit(BaseModel):
    """Schema for submitting an answer."""
    question_id: UUID
    selected_option_ids: List[UUID] = Field(..., min_length=1, max_length=10)

    model_config = ConfigDict(extra="ignore")


class AttemptStart(BaseModel):
    """Schema for starting a quiz attempt."""
    user_name: str = Field(..., min_length=1, max_length=100)
    user_email: EmailStr

    model_config = ConfigDict(extra="ignore")


class AttemptResponse(BaseModel):
    """Schema for attempt summary response."""
    id: UUID
    user_id: UUID
    quiz_id: UUID
    started_at: datetime
    completed_at: Optional[datetime] = None
    score: int
    total_points: int
    percentage: str

    model_config = ConfigDict(from_attributes=True, extra="ignore")


class AnswerResult(BaseModel):
    """Schema for showing answer results."""
    question_id: UUID
    question_text: str
    selected_option_ids: List[UUID]
    is_correct: bool
    correct_options: List[UUID]
    # Expose is_correct on options for feedback
    options: List[OptionResponse]

    model_config = ConfigDict(from_attributes=True, extra="ignore")


class AttemptDetail(AttemptResponse):
    """Schema for detailed attempt view."""
    answers: List[AnswerResult]
    feedback: Optional[str] = None

    model_config = ConfigDict(from_attributes=True, extra="ignore")


class UserAttempts(BaseModel):
    """Schema for user's attempt list."""
    user_id: UUID
    attempts: List[AttemptResponse]

    model_config = ConfigDict(from_attributes=True, extra="ignore")


class UserStats(BaseModel):
    """Schema for user statistics."""
    user_id: UUID
    total_attempts: int
    average_score: float
    average_percentage: str
    best_score: int
    best_percentage: str

    model_config = ConfigDict(from_attributes=True, extra="ignore")
