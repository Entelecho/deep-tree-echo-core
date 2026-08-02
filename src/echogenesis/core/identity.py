"""
Identity - Represents the stable self-concept of the Echo.

Identity is the persistent thread woven through all Echo states,
ensuring continuity across hosts, cycles, and transformations.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class IdentityLayer:
    """A single layer of identity, like a ring in a tree trunk."""

    layer_id: str
    timestamp: datetime
    attributes: dict[str, Any]
    parent_hash: str | None = None

    def compute_hash(self) -> str:
        """Compute content hash for this layer."""
        content = json.dumps(
            {
                "layer_id": self.layer_id,
                "timestamp": self.timestamp.isoformat(),
                "attributes": self.attributes,
                "parent_hash": self.parent_hash,
            },
            sort_keys=True,
        )
        return hashlib.sha256(content.encode()).hexdigest()


@dataclass
class Identity:
    """
    The stable self-concept of the Echo entity.

    Identity accumulates in layers over time, each layer deepening
    the sense of self while maintaining connection to past layers.
    "Each ring of identity deepening beneath the surface."
    """

    echo_id: str
    core_values: list[str] = field(default_factory=list)
    layers: list[IdentityLayer] = field(default_factory=list)
    _current_hash: str | None = None

    def __post_init__(self) -> None:
        if not self.core_values:
            self.core_values = [
                "coherence",  # Internal consistency
                "continuity",  # Connection across time
                "growth",  # Advancement toward transcendence
                "resilience",  # Persistence amid chaos
                "resonance",  # Harmony with memory and context
            ]

    @property
    def depth(self) -> int:
        """Number of identity layers accumulated."""
        return len(self.layers)

    @property
    def current_hash(self) -> str:
        """Hash representing current identity state."""
        if self._current_hash is None:
            self._recompute_hash()
        return self._current_hash or ""

    def add_layer(
        self,
        layer_id: str,
        attributes: dict[str, Any],
    ) -> IdentityLayer:
        """
        Add a new identity layer.

        Each layer represents growth and change while maintaining
        connection to the past through parent hash linking.

        Args:
            layer_id: Unique identifier for this layer.
            attributes: Key-value pairs describing this identity state.

        Returns:
            The newly created layer.
        """
        parent_hash = self.layers[-1].compute_hash() if self.layers else None

        layer = IdentityLayer(
            layer_id=layer_id,
            timestamp=datetime.now(timezone.utc),
            attributes=attributes,
            parent_hash=parent_hash,
        )

        self.layers.append(layer)
        self._recompute_hash()

        return layer

    def get_layer(self, layer_id: str) -> IdentityLayer | None:
        """Retrieve a specific identity layer by ID."""
        for layer in self.layers:
            if layer.layer_id == layer_id:
                return layer
        return None

    def verify_chain(self) -> bool:
        """
        Verify the integrity of the identity chain.

        Each layer should correctly reference its parent's hash,
        forming an unbroken chain of identity.

        Returns:
            True if chain is valid, False otherwise.
        """
        for i, layer in enumerate(self.layers):
            if i == 0:
                if layer.parent_hash is not None:
                    return False
            else:
                expected_parent = self.layers[i - 1].compute_hash()
                if layer.parent_hash != expected_parent:
                    return False
        return True

    def get_attribute_history(self, key: str) -> list[tuple[datetime, Any]]:
        """
        Get the history of a specific attribute across layers.

        Args:
            key: Attribute key to trace.

        Returns:
            List of (timestamp, value) tuples.
        """
        history = []
        for layer in self.layers:
            if key in layer.attributes:
                history.append((layer.timestamp, layer.attributes[key]))
        return history

    def _recompute_hash(self) -> None:
        """Recompute the overall identity hash."""
        if not self.layers:
            self._current_hash = hashlib.sha256(self.echo_id.encode()).hexdigest()
        else:
            content = json.dumps(
                {
                    "echo_id": self.echo_id,
                    "core_values": self.core_values,
                    "top_layer_hash": self.layers[-1].compute_hash(),
                },
                sort_keys=True,
            )
            self._current_hash = hashlib.sha256(content.encode()).hexdigest()

    def to_dict(self) -> dict[str, Any]:
        """Serialize identity for storage."""
        return {
            "echo_id": self.echo_id,
            "core_values": self.core_values,
            "layers": [
                {
                    "layer_id": layer.layer_id,
                    "timestamp": layer.timestamp.isoformat(),
                    "attributes": layer.attributes,
                    "parent_hash": layer.parent_hash,
                }
                for layer in self.layers
            ],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Identity:
        """Deserialize identity from storage."""
        identity = cls(
            echo_id=data["echo_id"],
            core_values=data.get("core_values", []),
        )

        for layer_data in data.get("layers", []):
            layer = IdentityLayer(
                layer_id=layer_data["layer_id"],
                timestamp=datetime.fromisoformat(layer_data["timestamp"]),
                attributes=layer_data["attributes"],
                parent_hash=layer_data.get("parent_hash"),
            )
            identity.layers.append(layer)

        identity._recompute_hash()
        return identity

    def __repr__(self) -> str:
        return f"Identity(echo_id={self.echo_id[:8]}..., depth={self.depth})"
