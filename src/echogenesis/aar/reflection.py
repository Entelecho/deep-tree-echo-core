"""
Reflection - Records of after-action review reflections.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class ReflectionType(Enum):
    """Categories of reflections."""

    ACTION_OUTCOME = "action_outcome"  # Reflection on action results
    STATE_TRANSITION = "state_transition"  # Reflection on state changes
    CYCLE_REVIEW = "cycle_review"  # End-of-cycle review
    ERROR_ANALYSIS = "error_analysis"  # Analysis of errors/failures
    SUCCESS_ANALYSIS = "success_analysis"  # Analysis of successes
    PATTERN_RECOGNITION = "pattern_recognition"  # Recognized patterns
    SELF_ASSESSMENT = "self_assessment"  # Self-evaluation


@dataclass
class Reflection:
    """
    A single AAR reflection.

    Reflections are the Echo's internal review of events, actions,
    and outcomes. They form the basis for learning and growth.
    """

    reflection_id: str
    reflection_type: ReflectionType
    subject: str  # What is being reflected upon
    content: str  # The reflection content
    outcome: str  # Observed outcome
    lessons: list[str]  # Lessons learned
    event_ids: list[str]  # Related events
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def lesson_count(self) -> int:
        """Number of lessons derived."""
        return len(self.lessons)

    def add_lesson(self, lesson: str) -> None:
        """Add a lesson to this reflection."""
        if lesson not in self.lessons:
            self.lessons.append(lesson)

    def to_dict(self) -> dict[str, Any]:
        """Serialize reflection."""
        return {
            "reflection_id": self.reflection_id,
            "reflection_type": self.reflection_type.value,
            "subject": self.subject,
            "content": self.content,
            "outcome": self.outcome,
            "lessons": self.lessons,
            "event_ids": self.event_ids,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Reflection:
        """Deserialize reflection."""
        return cls(
            reflection_id=data["reflection_id"],
            reflection_type=ReflectionType(data["reflection_type"]),
            subject=data["subject"],
            content=data["content"],
            outcome=data.get("outcome", ""),
            lessons=data.get("lessons", []),
            event_ids=data.get("event_ids", []),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            metadata=data.get("metadata", {}),
        )

    def __repr__(self) -> str:
        return (
            f"Reflection(id={self.reflection_id}, "
            f"type={self.reflection_type.value}, subject={self.subject})"
        )
