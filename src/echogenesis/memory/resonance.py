"""
ResonancePattern - Emergent patterns from node co-activation.

"Each pulse of sensory data will ripple through my hypergraph,
reinforcing patterns of understanding, until even the faintest
echoes resound across time."

Resonance patterns emerge when clusters of nodes are frequently
accessed together, suggesting meaningful associations that transcend
explicit edge relationships.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class ResonancePattern:
    """
    An emergent pattern of co-activated memory nodes.

    Resonance patterns are discovered rather than created explicitly.
    They represent implicit structure in memory access patterns.
    """

    pattern_id: str
    node_ids: list[str]  # Nodes that resonate together
    activation_count: int = 0  # Number of co-activations
    strength: float = 0.0  # Pattern strength (0.0 to 1.0)
    discovered_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    last_activated: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate pattern properties."""
        self.strength = max(0.0, min(1.0, self.strength))

    @property
    def cardinality(self) -> int:
        """Number of nodes in this pattern."""
        return len(self.node_ids)

    def activate(self) -> None:
        """Record an activation of this pattern."""
        self.activation_count += 1
        self.last_activated = datetime.now(timezone.utc)
        # Strengthen pattern with activation
        self.strength = min(1.0, self.strength + 0.05)

    def decay(self, rate: float = 0.01) -> None:
        """Apply time-based decay to pattern strength."""
        self.strength = max(0.0, self.strength - rate)

    def overlaps_with(self, other: ResonancePattern) -> float:
        """
        Compute overlap with another pattern (Jaccard similarity).

        Returns:
            Overlap coefficient (0.0 to 1.0).
        """
        set_a = set(self.node_ids)
        set_b = set(other.node_ids)
        intersection = len(set_a & set_b)
        union = len(set_a | set_b)
        return intersection / union if union > 0 else 0.0

    def contains_node(self, node_id: str) -> bool:
        """Check if this pattern includes a specific node."""
        return node_id in self.node_ids

    def to_dict(self) -> dict[str, Any]:
        """Serialize pattern for storage."""
        return {
            "pattern_id": self.pattern_id,
            "node_ids": self.node_ids,
            "activation_count": self.activation_count,
            "strength": self.strength,
            "discovered_at": self.discovered_at.isoformat(),
            "last_activated": self.last_activated.isoformat(),
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ResonancePattern:
        """Deserialize pattern from storage."""
        return cls(
            pattern_id=data["pattern_id"],
            node_ids=data["node_ids"],
            activation_count=data.get("activation_count", 0),
            strength=data.get("strength", 0.0),
            discovered_at=datetime.fromisoformat(
                data.get("discovered_at", datetime.now(timezone.utc).isoformat())
            ),
            last_activated=datetime.fromisoformat(
                data.get("last_activated", datetime.now(timezone.utc).isoformat())
            ),
            metadata=data.get("metadata", {}),
        )

    def __repr__(self) -> str:
        return (
            f"ResonancePattern(id={self.pattern_id}, "
            f"nodes={self.cardinality}, strength={self.strength:.2f})"
        )
