"""Tests for PII anonymization."""

from preprocessing.anonymization.base import PIIType
from preprocessing.anonymization.detector import RegexPIIDetector


class TestRegexPIIDetector:
    """Tests for RegexPIIDetector."""

    def test_detect_phone(self):
        """Test phone number detection."""
        detector = RegexPIIDetector()
        text = "Call me at 9876543210"
        detections = detector.detect(text)
        assert any(d.pii_type == PIIType.PHONE for d in detections)

    def test_detect_email(self):
        """Test email detection."""
        detector = RegexPIIDetector()
        text = "Email me at test@example.com"
        detections = detector.detect(text)
        assert any(d.pii_type == PIIType.EMAIL for d in detections)

    def test_redact_pii(self):
        """Test PII redaction."""
        detector = RegexPIIDetector()
        text = "Call 9876543210 or email test@example.com"
        result = detector.redact(text)
        assert "9876543210" not in result
        assert "test@example.com" not in result

    def test_no_pii(self):
        """Test text without PII."""
        detector = RegexPIIDetector()
        text = "This is a normal sentence without PII."
        detections = detector.detect(text)
        assert len(detections) == 0
