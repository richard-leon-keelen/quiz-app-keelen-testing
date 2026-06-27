"""Tests for scoring logic."""
import pytest
from datetime import datetime
from uuid import UUID

from app.services.attempt_service import AttemptService
from app.repositories.attempt_repository import AttemptRepository


class TestScoringLogic:
    """Test cases for quiz scoring."""

    @pytest.mark.asyncio
    async def test_single_question_correct(self, test_session, sample_quiz, sample_user):
        """Test scoring for a single correct answer."""
        service = AttemptService(test_session)

        # Start attempt
        attempt_data = await service.start_attempt(
            user_name=sample_user.name,
            user_email=sample_user.email,
            quiz_id=sample_quiz.id
        )
        attempt_id = attempt_data["id"]

        # Get first question from the sample_quiz (lazy load if needed)
        question1 = sample_quiz.questions[0]
        correct_option = next(opt for opt in question1.options if opt.is_correct)

        # Submit answer
        from app.schemas.attempt import AnswerSubmit
        answers = [
            AnswerSubmit(
                question_id=question1.id,
                selected_option_ids=[correct_option.id]
            )
        ]

        result = await service.submit_answers(attempt_id, answers, None)

        assert result["score"] == 1
        assert result["total_points"] == 3  # 1 (q1) + 2 (q2)
        assert result["answers"][0]["is_correct"] is True

    @pytest.mark.asyncio
    async def test_single_question_incorrect(self, test_session, sample_quiz, sample_user):
        """Test scoring for an incorrect answer."""
        service = AttemptService(test_session)

        # Start attempt
        attempt_data = await service.start_attempt(
            user_name=sample_user.name,
            user_email=sample_user.email,
            quiz_id=sample_quiz.id
        )
        attempt_id = attempt_data["id"]

        # Get first question from sample_quiz
        question1 = sample_quiz.questions[0]
        wrong_option = next(opt for opt in question1.options if not opt.is_correct)

        # Submit answer
        from app.schemas.attempt import AnswerSubmit
        answers = [
            AnswerSubmit(
                question_id=question1.id,
                selected_option_ids=[wrong_option.id]
            )
        ]

        result = await service.submit_answers(attempt_id, answers, None)

        assert result["score"] == 0
        assert result["total_points"] == 3
        assert result["answers"][0]["is_correct"] is False

    @pytest.mark.asyncio
    async def test_perfect_score(self, test_session, sample_quiz, sample_user):
        """Test scoring when all answers are correct."""
        service = AttemptService(test_session)

        # Start attempt
        attempt_data = await service.start_attempt(
            user_name=sample_user.name,
            user_email=sample_user.email,
            quiz_id=sample_quiz.id
        )
        attempt_id = attempt_data["id"]

        # Get all questions from sample_quiz with correct options
        answers = []
        for question in sample_quiz.questions:
            correct_option = next(opt for opt in question.options if opt.is_correct)
            from app.schemas.attempt import AnswerSubmit
            answers.append(
                AnswerSubmit(
                    question_id=question.id,
                    selected_option_ids=[correct_option.id]
                )
            )

        result = await service.submit_answers(attempt_id, answers, None)

        assert result["score"] == 3  # 1 + 2
        assert result["total_points"] == 3
        assert result["percentage"] == "100.0%"

    @pytest.mark.asyncio
    async def test_zero_score(self, test_session, sample_quiz, sample_user):
        """Test scoring when all answers are incorrect."""
        service = AttemptService(test_session)

        # Start attempt
        attempt_data = await service.start_attempt(
            user_name=sample_user.name,
            user_email=sample_user.email,
            quiz_id=sample_quiz.id
        )
        attempt_id = attempt_data["id"]

        # Get all questions with wrong options
        from app.schemas.attempt import AnswerSubmit
        answers = []
        for question in sample_quiz.questions:
            wrong_options = [opt for opt in question.options if not opt.is_correct]
            wrong_option = wrong_options[0]
            answers.append(
                AnswerSubmit(
                    question_id=question.id,
                    selected_option_ids=[wrong_option.id]
                )
            )

        result = await service.submit_answers(attempt_id, answers, None)

        assert result["score"] == 0
        assert result["total_points"] == 3
        assert result["percentage"] == "0.0%"

    @pytest.mark.asyncio
    async def test_mixed_answers(self, test_session, sample_quiz, sample_user):
        """Test scoring with mixed correct and incorrect answers."""
        service = AttemptService(test_session)

        # Start attempt
        attempt_data = await service.start_attempt(
            user_name=sample_user.name,
            user_email=sample_user.email,
            quiz_id=sample_quiz.id
        )
        attempt_id = attempt_data["id"]

        from app.schemas.attempt import AnswerSubmit
        answers = []

        # First question: correct
        q1 = sample_quiz.questions[0]
        correct1 = next(opt for opt in q1.options if opt.is_correct)
        answers.append(
            AnswerSubmit(question_id=q1.id, selected_option_ids=[correct1.id])
        )

        # Second question: incorrect
        q2 = sample_quiz.questions[1]
        wrong2 = next(opt for opt in q2.options if not opt.is_correct)
        answers.append(
            AnswerSubmit(question_id=q2.id, selected_option_ids=[wrong2.id])
        )

        result = await service.submit_answers(attempt_id, answers, None)

        # Score: q1 (1 pt correct) + q2 (2 pts incorrect) = 1
        assert result["score"] == 1
        assert result["total_points"] == 3
        assert result["answers"][0]["is_correct"] is True
        assert result["answers"][1]["is_correct"] is False
