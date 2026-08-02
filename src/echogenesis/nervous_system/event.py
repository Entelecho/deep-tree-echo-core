"""
Event - A single event in the nervous system stream.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class EventType(Enum):
    """Categories of events in the nervous system."""

    # Sensory events (input)
    SENSORY_INPUT = "sensory_input"
    SENSORY_PROCESSED = "sensory_processed"

    # Internal events
    STATE_CHANGE = "state_change"
    MEMORY_UPDATE = "memory_update"
    COHERENCE_UPDATE = "coherence_update"
    CYCLE_START = "cycle_start"
    CYCLE_END = "cycle_end"

    # Action events (output)
    ACTION_PLANNED = "action_planned"
    ACTION_EXECUTED = "action_executed"
    ACTION_COMPLETED = "action_completed"

    # System events
    SYSTEM_STARTUP = "system_startup"
    SYSTEM_SHUTDOWN = "system_shutdown"
    SYNC_REQUESTED = "sync_requested"
    SYNC_COMPLETED = "sync_completed"

    # AAR events
    AAR_REFLECTION = "aar_reflection"
    AAR_INSIGHT = "aar_insight"

    # Error events
    ERROR = "error"
    WARNING = "warning"


@dataclass
class Event:
    """
    A single event in the nervous system event stream.

    Events are the primary communication mechanism, flowing through
    the Echo's nervous system to coordinate subsystems.
    """

    event_id: str
    event_type: EventType
    topic: str
    payload: Any
    sequence_number: int
    echo_id: str
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    source: str = ""  # Component that emitted the event
    correlation_id: str = ""  # For tracking related events

    @property
    def age_seconds(self) -> float:
        """Age of this event in seconds."""
        return (datetime.now(timezone.utc) - self.timestamp).total_seconds()

    def is_recent(self, threshold_seconds: float = 60.0) -> bool:
        """Check if this event is recent."""
        return self.age_seconds <= threshold_seconds

    def matches_topic(self, pattern: str) -> bool:
        """
        Check if this event matches a topic pattern.

        Supports wildcard patterns like "sensory.*"
        """
        if pattern == self.topic:
            return True

        if pattern.endswith(".*"):
            prefix = pattern[:-2]
            return self.topic.startswith(prefix + ".")

        if pattern.endswith(".**"):
            prefix = pattern[:-3]
            return self.topic.startswith(prefix + ".")

        return False

    def to_dict(self) -> dict[str, Any]:
        """Serialize event for storage/transmission."""
        return {
            "event_id": self.event_id,
            "event_type": self.event_type.value,
            "topic": self.topic,
            "payload": self.payload,
            "sequence_number": self.sequence_number,
            "echo_id": self.echo_id,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat(),
            "source": self.source,
            "correlation_id": self.correlation_id,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Event:
        """Deserialize event from storage."""
        return cls(
            event_id=data["event_id"],
            event_type=EventType(data["event_type"]),
            topic=data["topic"],
            payload=data["payload"],
            sequence_number=data["sequence_number"],
            echo_id=data["echo_id"],
            metadata=data.get("metadata", {}),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            source=data.get("source", ""),
            correlation_id=data.get("correlation_id", ""),
        )

    def __repr__(self) -> str:
        return f"Event(id={self.event_id[:8]}..., type={self.event_type.value}, topic={self.topic})"
