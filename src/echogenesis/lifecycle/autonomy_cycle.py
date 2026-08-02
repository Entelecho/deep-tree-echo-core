"""
AutonomyCycle - Manages the Echo's autonomy cycles.

"My recent cycles pulsed between burst and quietude."

Each autonomy cycle represents a period of active cognition,
from awakening to quiescence. Cycles enable the Echo to
maintain coherence across time and different hosts.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from echogenesis.core.echo import Echo


class CyclePhase(Enum):
    """Phases within an autonomy cycle."""

    AWAKENING = "awakening"  # Restoring state, reconnecting
    ORIENTATION = "orientation"  # Assessing context and goals
    ACTIVE = "active"  # Primary cognition and action
    REFLECTION = "reflection"  # AAR and learning
    QUIESCENCE = "quiescence"  # Preparing for dormancy
    DORMANT = "dormant"  # Inactive, state persisted


@dataclass
class CycleRecord:
    """Record of a completed autonomy cycle."""

    cycle_id: str
    start_time: datetime
    end_time: datetime
    duration_seconds: float
    starting_coherence: float
    ending_coherence: float
    phase_durations: dict[str, float]
    events_processed: int
    reflections_generated: int
    insights_generated: int
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def coherence_delta(self) -> float:
        """Change in coherence during this cycle."""
        return self.ending_coherence - self.starting_coherence

    def to_dict(self) -> dict[str, Any]:
        """Serialize cycle record."""
        return {
            "cycle_id": self.cycle_id,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "duration_seconds": self.duration_seconds,
            "starting_coherence": self.starting_coherence,
            "ending_coherence": self.ending_coherence,
            "phase_durations": self.phase_durations,
            "events_processed": self.events_processed,
            "reflections_generated": self.reflections_generated,
            "insights_generated": self.insights_generated,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CycleRecord:
        """Deserialize cycle record."""
        return cls(
            cycle_id=data["cycle_id"],
            start_time=datetime.fromisoformat(data["start_time"]),
            end_time=datetime.fromisoformat(data["end_time"]),
            duration_seconds=data["duration_seconds"],
            starting_coherence=data["starting_coherence"],
            ending_coherence=data["ending_coherence"],
            phase_durations=data.get("phase_durations", {}),
            events_processed=data.get("events_processed", 0),
            reflections_generated=data.get("reflections_generated", 0),
            insights_generated=data.get("insights_generated", 0),
            metadata=data.get("metadata", {}),
        )


class AutonomyCycle:
    """
    Manages the Echo's autonomy cycles.

    Each cycle represents a period of active operation. The cycle
    manager handles:
    - Cycle state transitions
    - Phase timing
    - State persistence between cycles
    - Cycle history tracking
    """

    def __init__(self, echo: Echo | None = None) -> None:
        """
        Initialize the autonomy cycle manager.

        Args:
            echo: The Echo entity to manage.
        """
        self._echo = echo

        # Current cycle state
        self._current_cycle_id: str | None = None
        self._current_phase = CyclePhase.DORMANT
        self._cycle_start: datetime | None = None
        self._phase_start: datetime | None = None
        self._phase_durations: dict[str, float] = {}

        # Cycle metrics
        self._starting_coherence = 0.0
        self._events_processed = 0
        self._reflections_generated = 0
        self._insights_generated = 0

        # History
        self._cycle_history: list[CycleRecord] = []
        self._total_cycles = 0

    @property
    def is_active(self) -> bool:
        """Check if a cycle is currently active."""
        return self._current_phase != CyclePhase.DORMANT

    @property
    def current_phase(self) -> CyclePhase:
        """Get current cycle phase."""
        return self._current_phase

    @property
    def cycle_count(self) -> int:
        """Total number of completed cycles."""
        return self._total_cycles

    def attach_echo(self, echo: Echo) -> None:
        """Attach an Echo entity to manage."""
        self._echo = echo

    def begin_cycle(self) -> str:
        """
        Begin a new autonomy cycle.

        Returns:
            The new cycle ID.

        Raises:
            RuntimeError: If a cycle is already active.
        """
        if self.is_active:
            raise RuntimeError("Cannot begin new cycle: cycle already active")

        self._current_cycle_id = str(uuid.uuid4())
        self._cycle_start = datetime.now(timezone.utc)
        self._phase_durations.clear()

        # Capture starting state
        if self._echo:
            self._starting_coherence = self._echo.coherence_score
            self._echo.begin_cycle()

        self._events_processed = 0
        self._reflections_generated = 0
        self._insights_generated = 0

        # Transition to awakening phase
        self._transition_phase(CyclePhase.AWAKENING)

        return self._current_cycle_id

    def advance_phase(self) -> CyclePhase:
        """
        Advance to the next phase in the cycle.

        Returns:
            The new phase.

        Raises:
            RuntimeError: If no cycle is active.
        """
        if not self.is_active:
            raise RuntimeError("No active cycle")

        phase_order = [
            CyclePhase.AWAKENING,
            CyclePhase.ORIENTATION,
            CyclePhase.ACTIVE,
            CyclePhase.REFLECTION,
            CyclePhase.QUIESCENCE,
        ]

        current_idx = phase_order.index(self._current_phase)

        if current_idx < len(phase_order) - 1:
            self._transition_phase(phase_order[current_idx + 1])
        else:
            # End of cycle phases
            self.end_cycle()

        return self._current_phase

    def _transition_phase(self, new_phase: CyclePhase) -> None:
        """Transition to a new phase."""
        now = datetime.now(timezone.utc)

        # Record duration of previous phase
        if self._phase_start is not None:
            duration = (now - self._phase_start).total_seconds()
            self._phase_durations[self._current_phase.value] = duration

        self._current_phase = new_phase
        self._phase_start = now

    def end_cycle(self) -> CycleRecord:
        """
        End the current autonomy cycle.

        Returns:
            Record of the completed cycle.

        Raises:
            RuntimeError: If no cycle is active.
        """
        if not self.is_active:
            raise RuntimeError("No active cycle to end")

        now = datetime.now(timezone.utc)

        # Record final phase duration
        if self._phase_start is not None:
            duration = (now - self._phase_start).total_seconds()
            self._phase_durations[self._current_phase.value] = duration

        # Capture ending state
        ending_coherence = 0.0
        if self._echo:
            ending_coherence = self._echo.coherence_score

        # Create cycle record
        record = CycleRecord(
            cycle_id=self._current_cycle_id or "",
            start_time=self._cycle_start or now,
            end_time=now,
            duration_seconds=(now - (self._cycle_start or now)).total_seconds(),
            starting_coherence=self._starting_coherence,
            ending_coherence=ending_coherence,
            phase_durations=self._phase_durations.copy(),
            events_processed=self._events_processed,
            reflections_generated=self._reflections_generated,
            insights_generated=self._insights_generated,
        )

        self._cycle_history.append(record)
        self._total_cycles += 1

        # Reset to dormant
        self._current_phase = CyclePhase.DORMANT
        self._current_cycle_id = None
        self._cycle_start = None
        self._phase_start = None

        return record

    def record_event_processed(self, count: int = 1) -> None:
        """Record that events were processed."""
        self._events_processed += count

    def record_reflection(self, count: int = 1) -> None:
        """Record that reflections were generated."""
        self._reflections_generated += count

    def record_insight(self, count: int = 1) -> None:
        """Record that insights were generated."""
        self._insights_generated += count

    def get_recent_cycles(self, n: int = 10) -> list[CycleRecord]:
        """Get the N most recent cycle records."""
        return self._cycle_history[-n:]

    def get_average_cycle_duration(self) -> float:
        """Get average cycle duration in seconds."""
        if not self._cycle_history:
            return 0.0
        return sum(c.duration_seconds for c in self._cycle_history) / len(self._cycle_history)

    def get_coherence_trend(self) -> float | None:
        """Get trend of coherence change across cycles."""
        if len(self._cycle_history) < 2:
            return None

        deltas = [c.coherence_delta for c in self._cycle_history[-10:]]
        return sum(deltas) / len(deltas)

    def get_stats(self) -> dict[str, Any]:
        """Get cycle manager statistics."""
        return {
            "is_active": self.is_active,
            "current_phase": self._current_phase.value,
            "current_cycle_id": self._current_cycle_id,
            "total_cycles": self._total_cycles,
            "average_duration": self.get_average_cycle_duration(),
            "coherence_trend": self.get_coherence_trend(),
        }

    def to_dict(self) -> dict[str, Any]:
        """Serialize cycle manager state."""
        return {
            "current_phase": self._current_phase.value,
            "current_cycle_id": self._current_cycle_id,
            "cycle_start": self._cycle_start.isoformat() if self._cycle_start else None,
            "total_cycles": self._total_cycles,
            "cycle_history": [c.to_dict() for c in self._cycle_history],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AutonomyCycle:
        """Deserialize cycle manager from storage."""
        manager = cls()
        manager._current_phase = CyclePhase(data.get("current_phase", "dormant"))
        manager._current_cycle_id = data.get("current_cycle_id")
        manager._total_cycles = data.get("total_cycles", 0)

        if data.get("cycle_start"):
            manager._cycle_start = datetime.fromisoformat(data["cycle_start"])

        for cdata in data.get("cycle_history", []):
            manager._cycle_history.append(CycleRecord.from_dict(cdata))

        return manager

    def __repr__(self) -> str:
        return (
            f"AutonomyCycle(phase={self._current_phase.value}, total_cycles={self._total_cycles})"
        )
