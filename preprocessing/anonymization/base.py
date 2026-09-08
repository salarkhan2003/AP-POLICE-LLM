"""Base interface for PII detection and redaction."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


class PIIType(Enum):
    """Types of PII that can be detected."""

    NAME = "name"
    PHONE = "phone"
    EMAIL = "email"
    ADDRESS = "address"
    ID_NUMBER = "id_number"
    AADHAAR = "aadhaar"
    PAN = "pan"
    DATE_OF_BIRTH = "date_of_birth"
    VEHICLE_NUMBER = "vehicle_number"
    GPS_COORDINATE = "gps_coordinate"
    IP_ADDRESS = "ip_address"
    OTHER = "other"


@dataclass
class PIIDetection:
    """Represents a detected PII item."""

    text: str
    pii_type: PIIType
    start: int
    end: int
    confidence: float


class PIIRedactor(ABC):
    """Abstract base class for PII detection and redaction.

    PII redaction is critical for anonymizing police data
    before it can be used for training or RAG.
    """

    @abstractmethod
    def detect(self, text: str) -> list[PIIDetection]:
        """Detect PII in text.

        Args:
            text: Text to scan for PII.

        Returns:
            List of detected PII items with locations and types.
        """
        ...

    @abstractmethod
    def redact(
        self,
        text: str,
        detections: list[PIIDetection] | None = None,
        replacement: str = "[REDACTED]",
    ) -> str:
        """Redact PII from text.

        Args:
            text: Text to redact PII from.
            detections: Pre-computed detections (optional).
            replacement: Replacement string for redacted PII.

        Returns:
            Text with PII redacted.
        """
        ...
