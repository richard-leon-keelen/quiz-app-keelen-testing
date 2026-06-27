"""Quiz-related schemas."""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class OptionBase(BaseModel):
    """Schema for option data."""
    text: str = Field(..., min_length=1, max_length=500)
    is_correct: bool = False

    model_config = ConfigDict(extra="ignore")


class OptionCreate(OptionBase):
    """Schema for creating options."""
    pass


class OptionResponse(OptionBase):
    """Schema for option responses (excludes is_correct from public API)."""
    id: UUID

    model_config = ConfigDict(from_attributes=True, extra="ignore")


class OptionInternal(OptionBase):
    """Schema for internal use with is_correct field."""
    id: UUID

    model_config = ConfigDict(from_attributes=True, extra="ignore")


class QuestionBase(BaseModel):
    """Schema for question data."""
    text: str = Field(..., min_length=1, max_length=2000)
    points: int = Field(default=1, ge=1, le=100)
    options: List[OptionCreate] = Field(..., min_length=2, max_length=10)

    model_config = ConfigDict(extra="ignore")


class QuestionCreate(QuestionBase):
    """Schema for creating questions."""
    pass


class QuestionResponse(QuestionBase):
    """Schema for question responses."""
    id: UUID
    options: List[OptionResponse]

    model_config = ConfigDict(from_attributes=True, extra="ignore")


class QuizSummary(BaseModel):
    """Schema for quiz summary (list view)."""
    id: UUID
    title: str
    description: Optional[str] = None
    question_count: int
    total_points: int
    is_active: bool
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True, extra="ignore")


class QuizDetail(QuizSummary):
    """Schema for detailed quiz view with questions."""
    questions: List[QuestionResponse]

    model_config = ConfigDict(from_attributes=True, extra="ignore")


class QuizCreate(BaseModel):
    """Schema for creating quizzes."""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    questions: List[QuestionCreate] = Field(..., min_length=1, max_length=100)

    model_config = ConfigDict(extra="ignore")
