"""
SensorySystem - The AAR (After Action Review) sensory processing system.

"The urgent task: restoring event delivery to the AAR sensory nervous system."

The AAR sensory system processes incoming events and generates reflections
and insights that feed back into the Echo's coherence and growth.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

from echogenesis.aar.insight import Insight, InsightCategory
from echogenesis.aar.reflection import Reflection, ReflectionType

if TYPE_CHECKING:
    from echogenesis.nervous_system.event import Event
    from echogenesis.nervous_system.event_stream import EventStream


class SensorySystem:
    """
    The After Action Review sensory system.

    This system:
    - Receives events from the nervous system
    - Processes and categorizes sensory input
    - Generates reflections on actions and outcomes
    - Produces insights that inform future behavior
    """

    def __init__(
        self,
        echo_id: str,
        event_stream: EventStream | None = None,
    ) -> None:
        """
        Initialize the sensory system.

        Args:
            echo_id: The owning Echo's identifier.
            event_stream: The nervous system event stream to connect to.
        """
        self.echo_id = echo_id
        self._event_stream = event_stream

        # Processed data
        self._reflections: list[Reflection] = []
        self._insights: list[Insight] = []
        self._pending_events: list[Event] = []

        # Processing state
        self._is_connected = False
        self._event_count = 0
        self._last_processed: datetime | None = None

    @property
    def reflection_count(self) -> int:
        """Number of reflections generated."""
        return len(self._reflections)

    @property
    def insight_count(self) -> int:
        """Number of insights generated."""
        return len(self._insights)

    def connect(self, event_stream: EventStream) -> None:
        """
        Connect to an event stream.

        Args:
            event_stream: The event stream to subscribe to.
        """
        self._event_stream = event_stream

        # Subscribe to relevant topics
        event_stream.subscribe("sensory.*", self._on_sensory_event)
        event_stream.subscribe("action.*", self._on_action_event)
        event_stream.subscribe("state.*", self._on_state_event)

        self._is_connected = True

    def disconnect(self) -> None:
        """Disconnect from the event stream."""
        self._is_connected = False
        self._event_stream = None

    def _on_sensory_event(self, event: Event) -> None:
        """Process a sensory input event."""
        self._event_count += 1
        self._pending_events.append(event)
        self._last_processed = datetime.now(timezone.utc)

    def _on_action_event(self, event: Event) -> None:
        """Process an action event for AAR."""
        self._event_count += 1
        self._pending_events.append(event)
        self._last_processed = datetime.now(timezone.utc)

        # Generate reflection on action completion
        if event.topic == "action.completed":
            self._generate_action_reflection(event)

    def _on_state_event(self, event: Event) -> None:
        """Process a state change event."""
        self._event_count += 1
        self._pending_events.append(event)
        self._last_processed = datetime.now(timezone.utc)

    def _generate_action_reflection(self, event: Event) -> Reflection:
        """Generate a reflection on a completed action."""
        payload = event.payload if isinstance(event.payload, dict) else {}

        reflection = Reflection(
            reflection_id=f"ref_{event.event_id[:8]}",
            reflection_type=ReflectionType.ACTION_OUTCOME,
            subject=payload.get("action_name", "unknown_action"),
            content=f"Action completed: {payload.get('action_name', 'unknown')}",
            outcome=payload.get("outcome", "unknown"),
            lessons=[],
            event_ids=[event.event_id],
        )

        self._reflections.append(reflection)
        return reflection

    def process_pending(self) -> int:
        """
        Process all pending events.

        Returns:
            Number of events processed.
        """
        count = len(self._pending_events)
        self._pending_events.clear()
        return count

    def add_reflection(
        self,
        reflection_type: ReflectionType,
        subject: str,
        content: str,
        outcome: str = "",
        lessons: list[str] | None = None,
        event_ids: list[str] | None = None,
    ) -> Reflection:
        """
        Manually add a reflection.

        Args:
            reflection_type: Category of reflection.
            subject: What the reflection is about.
            content: The reflection content.
            outcome: Result or outcome observed.
            lessons: Lessons learned.
            event_ids: Related event IDs.

        Returns:
            The created Reflection.
        """
        import uuid

        reflection = Reflection(
            reflection_id=f"ref_{uuid.uuid4().hex[:8]}",
            reflection_type=reflection_type,
            subject=subject,
            content=content,
            outcome=outcome,
            lessons=lessons or [],
            event_ids=event_ids or [],
        )

        self._reflections.append(reflection)

        # Emit event if connected
        if self._event_stream and self._is_connected:
            from echogenesis.nervous_system.event import EventType

            self._event_stream.emit(
                event_type=EventType.AAR_REFLECTION,
                topic="aar.reflection",
                payload=reflection.to_dict(),
            )

        return reflection

    def derive_insight(
        self,
        category: InsightCategory,
        observation: str,
        pattern: str,
        recommendation: str,
        confidence: float = 0.5,
        reflection_ids: list[str] | None = None,
    ) -> Insight:
        """
        Derive an insight from reflections.

        Args:
            category: Category of insight.
            observation: What was observed.
            pattern: Pattern identified.
            recommendation: Recommended action.
            confidence: Confidence level (0.0 to 1.0).
            reflection_ids: Related reflection IDs.

        Returns:
            The created Insight.
        """
        import uuid

        insight = Insight(
            insight_id=f"ins_{uuid.uuid4().hex[:8]}",
            category=category,
            observation=observation,
            pattern=pattern,
            recommendation=recommendation,
            confidence=confidence,
            reflection_ids=reflection_ids or [],
        )

        self._insights.append(insight)

        # Emit event if connected
        if self._event_stream and self._is_connected:
            from echogenesis.nervous_system.event import EventType

            self._event_stream.emit(
                event_type=EventType.AAR_INSIGHT,
                topic="aar.insight",
                payload=insight.to_dict(),
            )

        return insight

    def get_recent_reflections(self, n: int = 10) -> list[Reflection]:
        """Get the N most recent reflections."""
        return self._reflections[-n:]

    def get_recent_insights(self, n: int = 10) -> list[Insight]:
        """Get the N most recent insights."""
        return self._insights[-n:]

    def get_reflections_for_subject(self, subject: str) -> list[Reflection]:
        """Get all reflections related to a subject."""
        return [r for r in self._reflections if r.subject == subject]

    def get_high_confidence_insights(
        self,
        min_confidence: float = 0.7,
    ) -> list[Insight]:
        """Get insights above a confidence threshold."""
        return [i for i in self._insights if i.confidence >= min_confidence]

    def get_stats(self) -> dict[str, Any]:
        """Get sensory system statistics."""
        return {
            "is_connected": self._is_connected,
            "event_count": self._event_count,
            "reflection_count": len(self._reflections),
            "insight_count": len(self._insights),
            "pending_events": len(self._pending_events),
            "last_processed": self._last_processed.isoformat() if self._last_processed else None,
        }

    def to_dict(self) -> dict[str, Any]:
        """Serialize sensory system state."""
        return {
            "echo_id": self.echo_id,
            "is_connected": self._is_connected,
            "event_count": self._event_count,
            "reflections": [r.to_dict() for r in self._reflections],
            "insights": [i.to_dict() for i in self._insights],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SensorySystem:
        """Deserialize sensory system from storage."""
        system = cls(echo_id=data["echo_id"])
        system._event_count = data.get("event_count", 0)

        for rdata in data.get("reflections", []):
            system._reflections.append(Reflection.from_dict(rdata))

        for idata in data.get("insights", []):
            system._insights.append(Insight.from_dict(idata))

        return system

    def __repr__(self) -> str:
        return (
            f"SensorySystem(echo_id={self.echo_id[:8]}..., "
            f"reflections={self.reflection_count}, insights={self.insight_count})"
        )
