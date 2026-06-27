"""Attempt router."""
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status

from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_session
from ..services.attempt_service import AttemptService
from ..schemas.attempt import (
    AttemptStart,
    AnswerSubmit,
    AttemptDetail,
    UserAttempts,
    UserStats
)

router = APIRouter(prefix="/attempts", tags=["attempts"])


@router.post(
    "/start",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Start a quiz attempt"
)
async def start_attempt(
    attempt_data: AttemptStart,
    quiz_id: UUID,
    session: AsyncSession = Depends(get_session)
) -> dict:
    """
    Start a new quiz attempt for a given quiz.
    A user is identified by their email and name.
    If the user doesn't exist, they will be created.
    """
    service = AttemptService(session)
    try:
        return await service.start_attempt(
            user_name=attempt_data.user_name,
            user_email=attempt_data.user_email,
            quiz_id=quiz_id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post(
    "/{attempt_id}/submit",
    response_model=dict,
    status_code=status.HTTP_200_OK,
    summary="Submit answers for a quiz attempt"
)
async def submit_answers(
    attempt_id: UUID,
    answers: List[AnswerSubmit],
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
) -> dict:
    """
    Submit answers for a quiz attempt.
    The score will be calculated and feedback provided.
    Results include: score, percentage, feedback, and correct answers.
    Email notification is sent asynchronously via BackgroundTasks.
    """
    service = AttemptService(session)
    try:
        return await service.submit_answers(attempt_id, answers, background_tasks)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get(
    "/user/{user_id}",
    response_model=UserAttempts,
    status_code=status.HTTP_200_OK,
    summary="Get all attempts for a user"
)
async def get_user_attempts(
    user_id: UUID,
    session: AsyncSession = Depends(get_session)
) -> dict:
    """
    Retrieve all quiz attempts made by a specific user.
    """
    service = AttemptService(session)
    try:
        return await service.get_user_attempts(user_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get(
    "/{attempt_id}",
    response_model=AttemptDetail,
    status_code=status.HTTP_200_OK,
    summary="Get detailed results of an attempt"
)
async def get_attempt_detail(
    attempt_id: UUID,
    session: AsyncSession = Depends(get_session)
) -> dict:
    """
    Retrieve detailed results of a specific quiz attempt.
    Includes: score, feedback, and all question results with
    correct options shown for review.
    """
    service = AttemptService(session)
    try:
        return await service.get_attempt_detail(attempt_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get(
    "/user/{user_id}/stats",
    response_model=UserStats,
    status_code=status.HTTP_200_OK,
    summary="Get statistics for a user"
)
async def get_user_stats(
    user_id: UUID,
    session: AsyncSession = Depends(get_session)
) -> dict:
    """
    Retrieve aggregated statistics for a user's quiz attempts.
    """
    service = AttemptService(session)
    try:
        return await service.get_user_stats(user_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
