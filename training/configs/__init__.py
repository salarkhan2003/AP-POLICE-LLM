"""Training configuration management."""

from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class ModelConfig:
    """Model configuration."""

    name: str = "meta-llama/Llama-3.2-1B"
    tokenizer: str = "meta-llama/Llama-3.2-1B"
    max_seq_length: int = 2048
    torch_dtype: str = "float16"
    device_map: str = "auto"
    trust_remote_code: bool = False


@dataclass
class TrainingConfig:
    """Training configuration."""

    output_dir: str = "./checkpoints"
    num_train_epochs: int = 3
    per_device_train_batch_size: int = 4
    gradient_accumulation_steps: int = 4
    learning_rate: float = 2e-4
    weight_decay: float = 0.01
    warmup_ratio: float = 0.1
    lr_scheduler_type: str = "cosine"
    fp16: bool = True
    bf16: bool = False
    logging_steps: int = 10
    save_steps: int = 100
    eval_steps: int = 100
    save_total_limit: int = 3
    load_best_model_at_end: bool = True
    metric_for_best_model: str = "eval_loss"
    greater_is_better: bool = False


@dataclass
class LoRAConfig:
    """LoRA configuration."""

    enabled: bool = True
    rank: int = 16
    alpha: int = 32
    dropout: float = 0.05
    target_modules: list[str] = field(
        default_factory=lambda: [
            "q_proj",
            "v_proj",
            "k_proj",
            "o_proj",
        ]
    )
    bias: str = "none"
    task_type: str = "CAUSAL_LM"


@dataclass
class DatasetConfig:
    """Dataset configuration."""

    train_path: str = "../data/synthetic/train.jsonl"
    eval_path: str = "../data/synthetic/eval.jsonl"
    max_samples: int | None = None


@dataclass
class TrainingPipelineConfig:
    """Complete training pipeline configuration."""

    model: ModelConfig = field(default_factory=ModelConfig)
    training: TrainingConfig = field(default_factory=TrainingConfig)
    lora: LoRAConfig = field(default_factory=LoRAConfig)
    dataset: DatasetConfig = field(default_factory=DatasetConfig)

    @classmethod
    def from_yaml(cls, path: str | Path) -> "TrainingPipelineConfig":
        """Load configuration from YAML file.

        Args:
            path: Path to YAML configuration file.

        Returns:
            TrainingPipelineConfig instance.
        """
        with open(path) as f:
            data = yaml.safe_load(f)

        config = cls()
        if "model" in data:
            config.model = ModelConfig(**data["model"])
        if "training" in data:
            config.training = TrainingConfig(**data["training"])
        if "lora" in data:
            config.lora = LoRAConfig(**data["lora"])
        if "dataset" in data:
            config.dataset = DatasetConfig(**data["dataset"])

        return config

    def to_yaml(self, path: str | Path) -> None:
        """Save configuration to YAML file.

        Args:
            path: Path to save YAML configuration.
        """
        from dataclasses import asdict

        with open(path, "w") as f:
            yaml.dump(asdict(self), f, default_flow_style=False)
