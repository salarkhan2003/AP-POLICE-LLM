"""Dataset validation implementation."""

from preprocessing.validation.base import DatasetValidator, ValidationError


class DefaultDatasetValidator(DatasetValidator):
    """Default dataset validator.

    Validates dataset structure, required fields, and basic quality.
    TODO: Add more validation rules:
    - Telugu text quality checks
    - Police-specific format validation
    - Statistical outlier detection
    - Duplicate detection
    """

    REQUIRED_FIELDS = ["id", "input", "output"]
    VALID_CLASSIFICATIONS = ["public", "internal", "sensitive", "synthetic", "anonymized"]

    def validate(self, dataset: dict) -> tuple[bool, list[ValidationError]]:
        """Validate a dataset.

        Args:
            dataset: Dataset dictionary to validate.

        Returns:
            Tuple of (is_valid, list_of_errors).
        """
        errors = []

        # Check top-level structure
        if "metadata" not in dataset:
            errors.append(
                ValidationError(
                    field="metadata",
                    message="Dataset must have a metadata section",
                    severity="error",
                )
            )

        if "data" not in dataset:
            errors.append(
                ValidationError(
                    field="data",
                    message="Dataset must have a data section",
                    severity="error",
                )
            )
            return False, errors

        # Validate metadata
        if "metadata" in dataset:
            metadata = dataset["metadata"]
            for field in ["dataset_name", "version", "classification"]:
                if field not in metadata:
                    errors.append(
                        ValidationError(
                            field=f"metadata.{field}",
                            message=f"Metadata must include {field}",
                            severity="error",
                        )
                    )

            if metadata.get("classification") not in self.VALID_CLASSIFICATIONS:
                errors.append(
                    ValidationError(
                        field="metadata.classification",
                        message=f"Invalid classification: {metadata.get('classification')}",
                        severity="error",
                    )
                )

        # Validate data entries
        data = dataset.get("data", [])
        if not isinstance(data, list):
            errors.append(
                ValidationError(
                    field="data",
                    message="Data must be a list",
                    severity="error",
                )
            )
            return False, errors

        for i, entry in enumerate(data):
            for field in self.REQUIRED_FIELDS:
                if field not in entry:
                    errors.append(
                        ValidationError(
                            field=f"data[{i}].{field}",
                            message=f"Entry {i} missing required field: {field}",
                            severity="error",
                            line_number=i,
                        )
                    )

            # Check for empty fields
            for field in self.REQUIRED_FIELDS:
                if field in entry and not entry[field]:
                    errors.append(
                        ValidationError(
                            field=f"data[{i}].{field}",
                            message=f"Entry {i} has empty {field}",
                            severity="warning",
                            line_number=i,
                        )
                    )

        is_valid = not any(e.severity == "error" for e in errors)
        return is_valid, errors
