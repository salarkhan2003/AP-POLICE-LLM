"""LoRA adapter utilities for training."""

from dataclasses import dataclass


@dataclass
class LoRAAdapterInfo:
    """Information about a LoRA adapter."""

    adapter_path: str
    base_model: str
    rank: int
    alpha: int
    target_modules: list[str]
    num_parameters: int
    trainable_parameters: int


class LoRAUtils:
    """Utility functions for LoRA adapters.

    TODO: Implement LoRA adapter management:
    - Load and save adapters
    - Merge adapters with base model
    - Calculate adapter statistics
    - Visualize adapter weights
    """

    @staticmethod
    def calculate_parameters(base_model_params: int, rank: int, num_layers: int) -> dict:
        """Calculate LoRA parameter counts.

        Args:
            base_model_params: Total parameters in base model.
            rank: LoRA rank.
            num_layers: Number of layers with LoRA.

        Returns:
            Dictionary with parameter counts.
        """
        # LoRA adds rank * (input_dim + output_dim) per layer
        # Approximate for demonstration
        lora_params = num_layers * rank * 1024 * 2  # Rough estimate

        return {
            "base_model_params": base_model_params,
            "lora_params": lora_params,
            "total_params": base_model_params + lora_params,
            "trainable_percentage": (lora_params / base_model_params) * 100,
        }

    @staticmethod
    def get_default_target_modules() -> list[str]:
        """Get default target modules for LoRA.

        Returns:
            List of module names to apply LoRA to.
        """
        return [
            "q_proj",
            "v_proj",
            "k_proj",
            "o_proj",
            "gate_proj",
            "up_proj",
            "down_proj",
        ]
