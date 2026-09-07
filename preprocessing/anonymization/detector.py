"""PII detection implementation."""

import re

from preprocessing.anonymization.base import PIIDetection, PIIType


class RegexPIIDetector:
    """Regex-based PII detector.

    TODO: Consider integrating Microsoft Presidio or similar
    for more sophisticated PII detection.

    Current limitations:
    - Only handles pattern-based detection
    - May have false positives/negatives
    - Limited Telugu name detection
    """

    # Common PII patterns
    PATTERNS = {
        PIIType.PHONE: re.compile(
            r"(\+91[\s-]?)?[6-9]\d{9}|"
            r"\d{3}[\s-]?\d{3}[\s-]?\d{4}",
            re.IGNORECASE,
        ),
        PIIType.EMAIL: re.compile(
            r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
            re.IGNORECASE,
        ),
        PIIType.VEHICLE_NUMBER: re.compile(
            r"[A-Z]{2,3}[\s-]?\d{1,2}[\s-]?[A-Z]{1,2}[\s-]?\d{4}",
            re.IGNORECASE,
        ),
        PIIType.AADHAAR: re.compile(
            r"\d{4}[\s-]?\d{4}[\s-]?\d{4}",
        ),
        PIIType.PAN: re.compile(
            r"[A-Z]{5}\d{4}[A-Z]",
        ),
        PIIType.IP_ADDRESS: re.compile(
            r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
        ),
    }

    def detect(self, text: str) -> list[PIIDetection]:
        """Detect PII using regex patterns.

        Args:
            text: Text to scan.

        Returns:
            List of detected PII items.
        """
        detections = []

        for pii_type, pattern in self.PATTERNS.items():
            for match in pattern.finditer(text):
                detections.append(
                    PIIDetection(
                        text=match.group(),
                        pii_type=pii_type,
                        start=match.start(),
                        end=match.end(),
                        confidence=0.8,  # Regex-based confidence
                    )
                )

        # Sort by position
        detections.sort(key=lambda x: x.start)
        return detections

    def redact(
        self,
        text: str,
        detections: list[PIIDetection] | None = None,
        replacement: str = "[REDACTED]",
    ) -> str:
        """Redact detected PII from text.

        Args:
            text: Text to redact.
            detections: Pre-computed detections.
            replacement: Replacement string.

        Returns:
            Text with PII redacted.
        """
        if detections is None:
            detections = self.detect(text)

        # Redact in reverse order to preserve positions
        for detection in reversed(detections):
            text = text[: detection.start] + replacement + text[detection.end :]

        return text
