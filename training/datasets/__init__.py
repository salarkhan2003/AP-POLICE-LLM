"""Dataset loading utilities for training."""

from pathlib import Path

import json


class TrainingDatasetLoader:
    """Load and prepare datasets for training.

    TODO: Implement full dataset loading:
    - Load JSONL format datasets
    - Tokenize inputs
    - Apply chat templates
    - Handle multi-turn conversations
    - Support Telugu and English
    """

    def __init__(self, max_samples: int | None = None):
        self.max_samples = max_samples

    def load_jsonl(self, path: str | Path) -> list[dict]:
        """Load dataset from JSONL file.

        Args:
            path: Path to JSONL file.

        Returns:
            List of dataset examples.
        """
        examples = []
        with open(path) as f:
            for i, line in enumerate(f):
                if self.max_samples and i >= self.max_samples:
                    break
                examples.append(json.loads(line))
        return examples

    def format_for_training(self, examples: list[dict]) -> list[dict]:
        """Format examples for training.

        TODO: Implement proper formatting:
        - Apply chat template
        - Add system prompt
        - Handle instruction/input/output format
        - Support Telugu prompts
        """
        formatted = []
        for example in examples:
            formatted.append({
                "text": self._format_single(example),
            })
        return formatted

    def _format_single(self, example: dict) -> str:
        """Format a single example.

        TODO: Implement proper formatting with chat template.
        """
        # Placeholder format
        instruction = example.get("input", "")
        response = example.get("output", "")
        return f"### Instruction:\n{instruction}\n\n### Response:\n{response}"
