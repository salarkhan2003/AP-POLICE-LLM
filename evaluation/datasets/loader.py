"""Evaluation dataset loader."""

import json
from pathlib import Path
from dataclasses import dataclass


@dataclass
class EvaluationSample:
    """A single evaluation sample."""

    id: str
    input: str
    expected_output: str
    metadata: dict | None = None


class EvaluationDatasetLoader:
    """Load and manage evaluation datasets.

    TODO: Implement:
    - Load JSONL format datasets
    - Validate dataset structure
    - Support multiple languages
    - Handle filtering and sampling
    """

    def __init__(self, dataset_dir: str = "datasets"):
        self.dataset_dir = Path(dataset_dir)

    def load(self, dataset_name: str) -> list[EvaluationSample]:
        """Load an evaluation dataset.

        Args:
            dataset_name: Name of the dataset file (without extension).

        Returns:
            List of EvaluationSample objects.
        """
        path = self.dataset_dir / f"{dataset_name}.jsonl"
        samples = []

        with open(path) as f:
            for line in f:
                data = json.loads(line)
                samples.append(
                    EvaluationSample(
                        id=data["id"],
                        input=data["input"],
                        expected_output=data["expected_output"],
                        metadata=data.get("metadata"),
                    )
                )

        return samples

    def list_datasets(self) -> list[str]:
        """List available evaluation datasets.

        Returns:
            List of dataset names.
        """
        return [
            p.stem
            for p in self.dataset_dir.glob("*.jsonl")
        ]
