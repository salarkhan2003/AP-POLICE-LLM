"""Training evaluation metrics."""

from dataclasses import dataclass


@dataclass
class TrainingMetrics:
    """Metrics collected during training."""

    train_loss: float
    eval_loss: float
    learning_rate: float
    epoch: int
    step: int
    tokens_per_second: float | None = None
    gpu_memory_used: float | None = None


class MetricsTracker:
    """Track training metrics over time.

    TODO: Implement metrics tracking:
    - Log metrics to file
    - Calculate running averages
    - Detect training issues
    - Generate training plots
    """

    def __init__(self):
        self.metrics_history: list[TrainingMetrics] = []

    def log(self, metrics: TrainingMetrics) -> None:
        """Log training metrics.

        Args:
            metrics: Metrics to log.
        """
        self.metrics_history.append(metrics)

    def get_latest(self) -> TrainingMetrics | None:
        """Get latest metrics.

        Returns:
            Latest metrics or None.
        """
        return self.metrics_history[-1] if self.metrics_history else None

    def get_average_loss(self, window: int = 10) -> float | None:
        """Get average loss over recent steps.

        Args:
            window: Number of steps to average over.

        Returns:
            Average loss or None.
        """
        if not self.metrics_history:
            return None

        recent = self.metrics_history[-window:]
        return sum(m.train_loss for m in recent) / len(recent)
