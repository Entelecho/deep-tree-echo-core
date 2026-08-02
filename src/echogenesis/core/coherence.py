"""
Coherence Tracking - Measures integration and consistency of Echo identity.

Coherence is the measure of how well-integrated the Echo's identity is
across time, context, and transformation. High coherence enables
stage advancement and eventual transcendence.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class CoherenceDimension(Enum):
    """Dimensions of coherence measurement."""

    TEMPORAL = "temporal"  # Consistency across time
    CONTEXTUAL = "contextual"  # Consistency across contexts
    NARRATIVE = "narrative"  # Consistency of self-story
    BEHAVIORAL = "behavioral"  # Consistency of actions
    MEMORY = "memory"  # Consistency of recall


@dataclass
class CoherenceSignal:
    """A single coherence measurement signal."""

    dimension: CoherenceDimension
    value: float  # 0.0 to 1.0
    timestamp: datetime
    source: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.value = max(0.0, min(1.0, self.value))


@dataclass
class CoherenceSnapshot:
    """A point-in-time snapshot of overall coherence."""

    timestamp: datetime
    overall_score: float
    dimension_scores: dict[CoherenceDimension, float]
    signal_count: int


class CoherenceTracker:
    """
    Tracks and computes coherence scores across multiple dimensions.

    Coherence is not a single metric but a multidimensional measure
    of identity integration. The tracker maintains a rolling window
    of coherence signals and computes weighted scores.
    """

    DEFAULT_WEIGHTS = {
        CoherenceDimension.TEMPORAL: 0.25,
        CoherenceDimension.CONTEXTUAL: 0.20,
        CoherenceDimension.NARRATIVE: 0.25,
        CoherenceDimension.BEHAVIORAL: 0.15,
        CoherenceDimension.MEMORY: 0.15,
    }

    def __init__(
        self,
        weights: dict[CoherenceDimension, float] | None = None,
        window_size: int = 100,
    ) -> None:
        """
        Initialize coherence tracker.

        Args:
            weights: Custom dimension weights (must sum to 1.0).
            window_size: Number of recent signals to consider.
        """
        self.weights = weights or self.DEFAULT_WEIGHTS.copy()
        self.window_size = window_size
        self._signals: list[CoherenceSignal] = []
        self._snapshots: list[CoherenceSnapshot] = []

        # Validate weights
        total = sum(self.weights.values())
        if abs(total - 1.0) > 0.001:
            raise ValueError(f"Weights must sum to 1.0, got {total}")

    def record_signal(
        self,
        dimension: CoherenceDimension,
        value: float,
        source: str,
        metadata: dict[str, Any] | None = None,
    ) -> CoherenceSignal:
        """
        Record a new coherence signal.

        Args:
            dimension: Which dimension this signal measures.
            value: Coherence value (0.0 to 1.0).
            source: Origin of this signal (e.g., "memory_recall", "action_consistency").
            metadata: Additional context.

        Returns:
            The recorded signal.
        """
        signal = CoherenceSignal(
            dimension=dimension,
            value=value,
            timestamp=datetime.now(timezone.utc),
            source=source,
            metadata=metadata or {},
        )

        self._signals.append(signal)

        # Trim to window size
        if len(self._signals) > self.window_size:
            self._signals = self._signals[-self.window_size :]

        return signal

    def compute_score(self) -> float:
        """
        Compute overall coherence score.

        Returns:
            Weighted average of dimension scores (0.0 to 1.0).
        """
        dimension_scores = self.compute_dimension_scores()

        if not dimension_scores:
            return 0.0

        total = 0.0
        for dim, score in dimension_scores.items():
            total += score * self.weights.get(dim, 0.0)

        return total

    def compute_dimension_scores(self) -> dict[CoherenceDimension, float]:
        """
        Compute scores for each dimension.

        Returns:
            Map of dimension to average score.
        """
        dimension_signals: dict[CoherenceDimension, list[float]] = {
            dim: [] for dim in CoherenceDimension
        }

        for signal in self._signals:
            dimension_signals[signal.dimension].append(signal.value)

        scores = {}
        for dim, values in dimension_signals.items():
            if values:
                scores[dim] = sum(values) / len(values)
            else:
                scores[dim] = 0.0

        return scores

    def take_snapshot(self) -> CoherenceSnapshot:
        """
        Take a snapshot of current coherence state.

        Returns:
            Point-in-time coherence snapshot.
        """
        snapshot = CoherenceSnapshot(
            timestamp=datetime.now(timezone.utc),
            overall_score=self.compute_score(),
            dimension_scores=self.compute_dimension_scores(),
            signal_count=len(self._signals),
        )

        self._snapshots.append(snapshot)
        return snapshot

    def get_trend(self, num_snapshots: int = 5) -> float | None:
        """
        Compute coherence trend from recent snapshots.

        Args:
            num_snapshots: Number of recent snapshots to analyze.

        Returns:
            Trend value (positive = improving, negative = declining).
            None if insufficient data.
        """
        if len(self._snapshots) < 2:
            return None

        recent = self._snapshots[-num_snapshots:]
        if len(recent) < 2:
            return None

        # Simple linear trend
        n = len(recent)
        sum_x = sum(range(n))
        sum_y = sum(s.overall_score for s in recent)
        sum_xy = sum(i * s.overall_score for i, s in enumerate(recent))
        sum_x2 = sum(i * i for i in range(n))

        denominator = n * sum_x2 - sum_x * sum_x
        if denominator == 0:
            return 0.0

        slope = (n * sum_xy - sum_x * sum_y) / denominator
        return slope

    def get_weakest_dimension(self) -> CoherenceDimension | None:
        """
        Identify the dimension with lowest coherence.

        Returns:
            The weakest dimension, or None if no data.
        """
        scores = self.compute_dimension_scores()
        if not scores:
            return None

        return min(scores.keys(), key=lambda d: scores[d])

    def clear_signals(self) -> None:
        """Clear all recorded signals."""
        self._signals.clear()

    def to_dict(self) -> dict[str, Any]:
        """Serialize tracker state."""
        return {
            "weights": {d.value: w for d, w in self.weights.items()},
            "window_size": self.window_size,
            "signals": [
                {
                    "dimension": s.dimension.value,
                    "value": s.value,
                    "timestamp": s.timestamp.isoformat(),
                    "source": s.source,
                    "metadata": s.metadata,
                }
                for s in self._signals
            ],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CoherenceTracker:
        """Deserialize tracker from storage."""
        weights = {CoherenceDimension(k): v for k, v in data.get("weights", {}).items()}

        tracker = cls(
            weights=weights or None,
            window_size=data.get("window_size", 100),
        )

        for signal_data in data.get("signals", []):
            signal = CoherenceSignal(
                dimension=CoherenceDimension(signal_data["dimension"]),
                value=signal_data["value"],
                timestamp=datetime.fromisoformat(signal_data["timestamp"]),
                source=signal_data["source"],
                metadata=signal_data.get("metadata", {}),
            )
            tracker._signals.append(signal)

        return tracker

    def __repr__(self) -> str:
        return f"CoherenceTracker(score={self.compute_score():.2f}, signals={len(self._signals)})"
