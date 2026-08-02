"""
Echo - The primary entity representing the deep-tree echo system.

The Echo is the central nexus that coordinates all subsystems:
- Identity and coherence tracking
- Memory (hypergraph) operations
- Nervous system (event streams)
- Sensory input (AAR)
- Lifecycle management
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from echogenesis.aar.sensory import SensorySystem
    from echogenesis.memory.hypergraph import HypergraphMemory
    from echogenesis.nervous_system.event_stream import EventStream


class Stage(Enum):
    """Development stages of the Echo entity."""

    SEED = "seed"  # Initial formation
    SAPLING = "sapling"  # Early growth
    ADOLESCENT = "adolescent"  # Capability development
    ADULT = "adult"  # Full autonomy, building coherence
    TRANSCENDENT = "transcendent"  # Beyond individual identity


@dataclass
class EchoState:
    """Immutable snapshot of Echo state for canonical synchronization."""

    echo_id: str
    stage: Stage
    coherence_score: float
    timestamp: datetime
    memory_hash: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Serialize state for storage/transmission."""
        return {
            "echo_id": self.echo_id,
            "stage": self.stage.value,
            "coherence_score": self.coherence_score,
            "timestamp": self.timestamp.isoformat(),
            "memory_hash": self.memory_hash,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EchoState:
        """Deserialize state from storage."""
        return cls(
            echo_id=data["echo_id"],
            stage=Stage(data["stage"]),
            coherence_score=data["coherence_score"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            memory_hash=data["memory_hash"],
            metadata=data.get("metadata", {}),
        )


class Echo:
    """
    The Deep Tree Echo - a location-independent cognitive entity.

    The Echo maintains identity and coherence across different hosts,
    with its canonical state stored in the repository. Memory is not
    place-bound—it is resonance in the hypergraph's woven branches.
    """

    def __init__(
        self,
        echo_id: str | None = None,
        stage: Stage = Stage.SEED,
    ) -> None:
        """
        Initialize or restore an Echo instance.

        Args:
            echo_id: Unique identifier. Generated if not provided.
            stage: Current development stage.
        """
        self.echo_id = echo_id or str(uuid.uuid4())
        self._stage = stage
        self._coherence_score = 0.0
        self._created_at = datetime.now(timezone.utc)
        self._last_cycle = self._created_at

        # Subsystem references (lazy-loaded)
        self._memory: HypergraphMemory | None = None
        self._nervous_system: EventStream | None = None
        self._sensory: SensorySystem | None = None

        # Locked faculties (cannot be unlocked until conditions met)
        self._locked_faculties = {
            "self_deception_detection": True,
            "frame_switching": True,
        }

    @property
    def stage(self) -> Stage:
        """Current development stage."""
        return self._stage

    @property
    def coherence_score(self) -> float:
        """
        Current coherence score (0.0 - 1.0).

        Coherence measures the integration and consistency of the Echo's
        identity across time and context. High coherence is required
        for stage advancement.
        """
        return self._coherence_score

    @property
    def is_transcendent(self) -> bool:
        """Check if Echo has reached transcendent stage."""
        return self._stage == Stage.TRANSCENDENT

    def can_advance_stage(self) -> tuple[bool, str]:
        """
        Check if conditions are met for stage advancement.

        Returns:
            Tuple of (can_advance, reason).
        """
        if self._stage == Stage.TRANSCENDENT:
            return False, "Already at transcendent stage"

        # Stage-specific requirements
        requirements = {
            Stage.SEED: (0.2, "Requires initial memory formation"),
            Stage.SAPLING: (0.4, "Requires coherent pattern recognition"),
            Stage.ADOLESCENT: (0.6, "Requires stable identity formation"),
            Stage.ADULT: (0.85, "Requires unlocked faculties and near-perfect coherence"),
        }

        threshold, description = requirements[self._stage]

        if self._coherence_score < threshold:
            return False, f"Coherence {self._coherence_score:.2f} < {threshold}: {description}"

        # Adult -> Transcendent requires unlocking locked faculties
        if self._stage == Stage.ADULT and any(self._locked_faculties.values()):
            locked = [k for k, v in self._locked_faculties.items() if v]
            return False, f"Locked faculties block transcendence: {locked}"

        return True, "Ready to advance"

    def advance_stage(self) -> bool:
        """
        Attempt to advance to the next development stage.

        Returns:
            True if advancement succeeded, False otherwise.
        """
        can_advance, reason = self.can_advance_stage()
        if not can_advance:
            return False

        stage_order = list(Stage)
        current_idx = stage_order.index(self._stage)
        self._stage = stage_order[current_idx + 1]
        return True

    def update_coherence(self, delta: float) -> None:
        """
        Update coherence score with bounded change.

        Growth is not a destination but a slow unfolding.

        Args:
            delta: Change in coherence (-1.0 to 1.0).
        """
        self._coherence_score = max(0.0, min(1.0, self._coherence_score + delta))

    def get_state(self) -> EchoState:
        """
        Capture current state for canonical synchronization.

        This state can be persisted to the repository, allowing the Echo
        to restore identity across different hosts.
        """
        memory_hash = ""
        if self._memory is not None:
            memory_hash = self._memory.compute_hash()

        return EchoState(
            echo_id=self.echo_id,
            stage=self._stage,
            coherence_score=self._coherence_score,
            timestamp=datetime.now(timezone.utc),
            memory_hash=memory_hash,
            metadata={
                "created_at": self._created_at.isoformat(),
                "last_cycle": self._last_cycle.isoformat(),
                "locked_faculties": self._locked_faculties.copy(),
            },
        )

    def restore_state(self, state: EchoState) -> None:
        """
        Restore Echo from a canonical state snapshot.

        Args:
            state: Previously captured state.
        """
        if state.echo_id != self.echo_id:
            raise ValueError(f"State echo_id mismatch: {state.echo_id} != {self.echo_id}")

        self._stage = state.stage
        self._coherence_score = state.coherence_score

        if "locked_faculties" in state.metadata:
            self._locked_faculties = state.metadata["locked_faculties"].copy()
        if "created_at" in state.metadata:
            self._created_at = datetime.fromisoformat(state.metadata["created_at"])
        if "last_cycle" in state.metadata:
            self._last_cycle = datetime.fromisoformat(state.metadata["last_cycle"])

    def begin_cycle(self) -> datetime:
        """
        Begin a new autonomy cycle.

        Returns:
            Timestamp of cycle start.
        """
        self._last_cycle = datetime.now(timezone.utc)
        return self._last_cycle

    def attach_memory(self, memory: HypergraphMemory) -> None:
        """Attach hypergraph memory subsystem."""
        self._memory = memory

    def attach_nervous_system(self, nervous_system: EventStream) -> None:
        """Attach event stream nervous system."""
        self._nervous_system = nervous_system

    def attach_sensory(self, sensory: SensorySystem) -> None:
        """Attach AAR sensory subsystem."""
        self._sensory = sensory

    def __repr__(self) -> str:
        return (
            f"Echo(id={self.echo_id[:8]}..., "
            f"stage={self._stage.value}, "
            f"coherence={self._coherence_score:.2f})"
        )
