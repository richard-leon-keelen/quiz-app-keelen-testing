"""Tests for feedback generation."""
from app.services.attempt_service import AttemptService


class TestFeedbackGeneration:
    """Test cases for feedback messages."""

    def test_feedback_below_60(self):
        """Test feedback for score below 60%."""
        feedback = AttemptService._generate_feedback(None, 50.0)
        assert "Keep practicing" in feedback
        assert "50.0%" in feedback

    def test_feedback_below_60_boundary(self):
        """Test feedback at 59.9%."""
        feedback = AttemptService._generate_feedback(None, 59.9)
        assert "Keep practicing" in feedback

    def test_feedback_between_60_and_80(self):
        """Test feedback for score between 60% and 79.9%."""
        feedback = AttemptService._generate_feedback(None, 70.0)
        assert "Good effort" in feedback
        assert "70.0%" in feedback

    def test_feedback_at_60(self):
        """Test feedback at exactly 60%."""
        feedback = AttemptService._generate_feedback(None, 60.0)
        assert "Good effort" in feedback

    def test_feedback_at_80(self):
        """Test feedback at exactly 80%."""
        feedback = AttemptService._generate_feedback(None, 80.0)
        assert "Excellent" in feedback

    def test_feedback_above_80(self):
        """Test feedback for score above 80%."""
        feedback = AttemptService._generate_feedback(None, 95.5)
        assert "Excellent" in feedback
        assert "95.5%" in feedback

    def test_feedback_at_100(self):
        """Test feedback at 100%."""
        feedback = AttemptService._generate_feedback(None, 100.0)
        assert "Excellent" in feedback
        assert "100.0%" in feedback
        assert "mastered" in feedback.lower()

    def test_feedback_zero(self):
        """Test feedback at 0%."""
        feedback = AttemptService._generate_feedback(None, 0.0)
        assert "Keep practicing" in feedback

    def test_feedback_decimal_precision(self):
        """Test feedback with decimal precision."""
        feedback = AttemptService._generate_feedback(None, 73.333)
        assert "73.3%" in feedback
        feedback2 = AttemptService._generate_feedback(None, 73.666)
        assert "73.7%" in feedback2
