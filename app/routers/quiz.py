"""Quiz router."""
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_session
from ..services.quiz_service import QuizService
from ..schemas.quiz import QuizCreate, QuizDetail, QuizSummary

router = APIRouter(prefix="/quizzes", tags=["quizzes"])


@router.get(
    "",
    response_model=List[QuizSummary],
    status_code=status.HTTP_200_OK,
    summary="List all quizzes"
)
async def list_quizzes(
    session: AsyncSession = Depends(get_session)
) -> List[dict]:
    """
    Retrieve all quizzes with summary information.
    """
    service = QuizService(session)
    return await service.list_quizzes()


@router.get(
    "/{quiz_id}",
    response_model=QuizDetail,
    status_code=status.HTTP_200_OK,
    summary="Get quiz details"
)
async def get_quiz(
    quiz_id: UUID,
    session: AsyncSession = Depends(get_session)
) -> dict:
    """
    Retrieve a specific quiz with questions and options.
    Note: Option correctness is not included in the response.
    """
    service = QuizService(session)
    try:
        return await service.get_quiz(quiz_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post(
    "",
    response_model=QuizSummary,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new quiz"
)
async def create_quiz(
    quiz_data: QuizCreate,
    session: AsyncSession = Depends(get_session)
) -> dict:
    """
    Create a new quiz with questions and options.
    """
    service = QuizService(session)
    try:
        return await service.create_quiz(quiz_data)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
