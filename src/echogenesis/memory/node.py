"""
MemoryNode - A single node in the hypergraph memory system.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class NodeType(Enum):
    """Categories of memory nodes."""

    CONCEPT = "concept"  # Abstract concepts
    EVENT = "event"  # Temporal events
    STATE = "state"  # State snapshots
    ENTITY = "entity"  # Named entities
    RELATION = "relation"  # Relationship descriptors
    NARRATIVE = "narrative"  # Self-narrative elements
    SENSORY = "sensory"  # Sensory input records
    ACTION = "action"  # Action records
    GOAL = "goal"  # Goals and intentions
    REFLECTION = "reflection"  # Self-reflection records


@dataclass
class MemoryNode:
    """
    A node in the hypergraph representing a memory unit.

    Each node contains:
    - Content: The actual memory data
    - Type: Category of the memory
    - Activation metrics: How often/recently accessed
    - Metadata: Additional properties
    """

    node_id: str
    node_type: NodeType
    content: Any
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    access_count: int = 0
    last_accessed: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def access(self) -> None:
        """Record an access to this node."""
        self.access_count += 1
        self.last_accessed = datetime.now(timezone.utc)

    @property
    def activation_strength(self) -> float:
        """
        Compute activation strength based on access patterns.

        Combines recency and frequency of access.
        """
        # Time decay factor
        age_seconds = (datetime.now(timezone.utc) - self.last_accessed).total_seconds()
        recency = 1.0 / (1.0 + age_seconds / 86400)  # Decay over days

        # Frequency factor (logarithmic)
        import math

        frequency = math.log2(1 + self.access_count) / 10.0
        frequency = min(1.0, frequency)

        return 0.6 * recency + 0.4 * frequency

    def to_dict(self) -> dict[str, Any]:
        """Serialize node for storage."""
        return {
            "node_id": self.node_id,
            "node_type": self.node_type.value,
            "content": self.content,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "access_count": self.access_count,
            "last_accessed": self.last_accessed.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MemoryNode:
        """Deserialize node from storage."""
        return cls(
            node_id=data["node_id"],
            node_type=NodeType(data["node_type"]),
            content=data["content"],
            metadata=data.get("metadata", {}),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
            access_count=data.get("access_count", 0),
            last_accessed=datetime.fromisoformat(data.get("last_accessed", data["created_at"])),
        )

    def __repr__(self) -> str:
        return f"MemoryNode(id={self.node_id}, type={self.node_type.value})"
