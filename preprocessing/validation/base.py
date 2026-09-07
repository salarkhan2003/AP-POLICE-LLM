"""Base interface for dataset validation."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ValidationError:
    """Represents a validation error."""

    field: str
    message: str
    severity: str  # "error", "warning"
    line_number: int | None = None


class DatasetValidator(ABC):
    """Abstract base class for dataset validation.

    Validates datasets for completeness, format compliance,
    and quality before they are used for training or RAG.
    """

    @abstractmethod
    def validate(self, dataset: dict) -> tuple[bool, list[ValidationError]]:
        """Validate a dataset.

        Args:
            dataset: Dataset dictionary to validate.

        Returns:
            Tuple of (is_valid, list_of_errors).
        """
        ...
