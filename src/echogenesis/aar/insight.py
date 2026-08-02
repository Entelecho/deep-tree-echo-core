"""
Insight - Higher-level patterns derived from reflections.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class InsightCategory(Enum):
    """Categories of insights."""

    BEHAVIORAL = "behavioral"  # Insights about behavior patterns
    CAUSAL = "causal"  # Cause-effect insights
    STRATEGIC = "strategic"  # Strategy-level insights
    TACTICAL = "tactical"  # Tactical/operational insights
    SELF_MODEL = "self_model"  # Insights about self
    ENVIRONMENTAL = "environmental"  # Insights about environment
    RELATIONAL = "relational"  # Insights about relationships


@dataclass
class Insight:
    """
    A higher-level insight derived from reflections.

    Insights represent patterns and understanding that emerge from
    multiple reflections, informing future behavior and growth.
    """

    insight_id: str
    category: InsightCategory
    observation: str  # What was observed
    pattern: str  # Pattern identified
    recommendation: str  # Recommended action
    confidence: float  # Confidence level (0.0 to 1.0)
    reflection_ids: list[str]  # Source reflections
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    validated: bool = False  # Has this insight been validated?
    validation_count: int = 0  # Times validated
    invalidation_count: int = 0  # Times invalidated
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate confidence bounds."""
        self.confidence = max(0.0, min(1.0, self.confidence))

    @property
    def validation_ratio(self) -> float:
        """Ratio of validations to total checks."""
        total = self.validation_count + self.invalidation_count
        return self.validation_count / total if total > 0 else 0.5

    def validate(self) -> None:
        """Record a validation of this insight."""
        self.validation_count += 1
        self.validated = True
        # Increase confidence slightly
        self.confidence = min(1.0, self.confidence + 0.05)

    def invalidate(self) -> None:
        """Record an invalidation of this insight."""
        self.invalidation_count += 1
        # Decrease confidence
        self.confidence = max(0.0, self.confidence - 0.1)
        if self.confidence < 0.3:
            self.validated = False

    def is_reliable(self, threshold: float = 0.6) -> bool:
        """Check if this insight is considered reliable."""
        return self.confidence >= threshold and self.validation_ratio >= 0.5

    def to_dict(self) -> dict[str, Any]:
        """Serialize insight."""
        return {
            "insight_id": self.insight_id,
            "category": self.category.value,
            "observation": self.observation,
            "pattern": self.pattern,
            "recommendation": self.recommendation,
            "confidence": self.confidence,
            "reflection_ids": self.reflection_ids,
            "timestamp": self.timestamp.isoformat(),
            "validated": self.validated,
            "validation_count": self.validation_count,
            "invalidation_count": self.invalidation_count,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Insight:
        """Deserialize insight."""
        return cls(
            insight_id=data["insight_id"],
            category=InsightCategory(data["category"]),
            observation=data["observation"],
            pattern=data["pattern"],
            recommendation=data["recommendation"],
            confidence=data.get("confidence", 0.5),
            reflection_ids=data.get("reflection_ids", []),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            validated=data.get("validated", False),
            validation_count=data.get("validation_count", 0),
            invalidation_count=data.get("invalidation_count", 0),
            metadata=data.get("metadata", {}),
        )

    def __repr__(self) -> str:
        return (
            f"Insight(id={self.insight_id}, "
            f"category={self.category.value}, confidence={self.confidence:.2f})"
        )
