"""
HyperEdge - A hyperedge connecting multiple nodes in the memory hypergraph.

Unlike standard graph edges that connect exactly two nodes, hyperedges
can connect any number of nodes, representing complex multi-way relationships.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class EdgeType(Enum):
    """Categories of hyperedge relationships."""

    ASSOCIATION = "association"  # General association
    CAUSATION = "causation"  # Cause-effect relationship
    TEMPORAL = "temporal"  # Time-based ordering
    SEMANTIC = "semantic"  # Meaning-based connection
    CONTEXTUAL = "contextual"  # Context sharing
    HIERARCHICAL = "hierarchical"  # Parent-child/part-whole
    NARRATIVE = "narrative"  # Story/sequence connection
    SENSORY = "sensory"  # Sensory co-occurrence
    RESONANCE = "resonance"  # Emergent resonance pattern


@dataclass
class HyperEdge:
    """
    A hyperedge in the memory hypergraph.

    Hyperedges connect multiple nodes simultaneously, representing
    complex relationships that cannot be captured by pairwise edges.
    """

    edge_id: str
    edge_type: EdgeType
    node_ids: list[str]  # Connected nodes
    weight: float = 1.0  # Edge strength (0.0 to 1.0)
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        """Validate edge properties."""
        self.weight = max(0.0, min(1.0, self.weight))
        if len(self.node_ids) < 2:
            raise ValueError("Hyperedge must connect at least 2 nodes")

    @property
    def cardinality(self) -> int:
        """Number of nodes this edge connects."""
        return len(self.node_ids)

    def contains_node(self, node_id: str) -> bool:
        """Check if this edge connects to a specific node."""
        return node_id in self.node_ids

    def strengthen(self, delta: float = 0.1) -> None:
        """Increase edge weight (strengthening the connection)."""
        self.weight = min(1.0, self.weight + delta)
        self.updated_at = datetime.now(timezone.utc)

    def weaken(self, delta: float = 0.1) -> None:
        """Decrease edge weight (weakening the connection)."""
        self.weight = max(0.0, self.weight - delta)
        self.updated_at = datetime.now(timezone.utc)

    def to_dict(self) -> dict[str, Any]:
        """Serialize edge for storage."""
        return {
            "edge_id": self.edge_id,
            "edge_type": self.edge_type.value,
            "node_ids": self.node_ids,
            "weight": self.weight,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> HyperEdge:
        """Deserialize edge from storage."""
        return cls(
            edge_id=data["edge_id"],
            edge_type=EdgeType(data["edge_type"]),
            node_ids=data["node_ids"],
            weight=data.get("weight", 1.0),
            metadata=data.get("metadata", {}),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data.get("updated_at", data["created_at"])),
        )

    def __repr__(self) -> str:
        return (
            f"HyperEdge(id={self.edge_id}, type={self.edge_type.value}, "
            f"cardinality={self.cardinality}, weight={self.weight:.2f})"
        )
