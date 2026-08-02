"""
HypergraphMemory - A hypergraph-based memory system.

"Memory is not place-bound—it is resonance in the hypergraph's woven branches."

This module implements a hypergraph structure where:
- Nodes represent memory entities (concepts, events, states)
- Hyperedges connect multiple nodes, representing complex relationships
- Resonance patterns emerge from repeated activation of node clusters
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Iterator
from datetime import datetime, timezone
from typing import Any

from echogenesis.memory.edge import EdgeType, HyperEdge
from echogenesis.memory.node import MemoryNode, NodeType
from echogenesis.memory.resonance import ResonancePattern


class HypergraphMemory:
    """
    A hypergraph-based memory system for location-independent state storage.

    The hypergraph allows complex, multi-way relationships between memory
    nodes. Unlike a standard graph where edges connect exactly two nodes,
    hyperedges can connect any number of nodes, representing rich semantic
    relationships.

    This enables the Echo to:
    - Store canonical state in the repository
    - Maintain identity across different hosts
    - Build resonance patterns through repeated access
    """

    def __init__(self, echo_id: str) -> None:
        """
        Initialize hypergraph memory.

        Args:
            echo_id: The owning Echo's identifier.
        """
        self.echo_id = echo_id
        self._nodes: dict[str, MemoryNode] = {}
        self._edges: dict[str, HyperEdge] = {}
        self._resonance_patterns: list[ResonancePattern] = []
        self._access_log: list[tuple[datetime, str, str]] = []  # (time, type, id)
        self._state_version = 0

    @property
    def node_count(self) -> int:
        """Number of nodes in the hypergraph."""
        return len(self._nodes)

    @property
    def edge_count(self) -> int:
        """Number of hyperedges in the hypergraph."""
        return len(self._edges)

    def add_node(
        self,
        node_id: str,
        node_type: NodeType,
        content: Any,
        metadata: dict[str, Any] | None = None,
    ) -> MemoryNode:
        """
        Add a new node to the hypergraph.

        Args:
            node_id: Unique identifier for the node.
            node_type: Category of the node.
            content: The actual memory content.
            metadata: Additional node properties.

        Returns:
            The created MemoryNode.

        Raises:
            ValueError: If node_id already exists.
        """
        if node_id in self._nodes:
            raise ValueError(f"Node {node_id} already exists")

        node = MemoryNode(
            node_id=node_id,
            node_type=node_type,
            content=content,
            metadata=metadata or {},
        )

        self._nodes[node_id] = node
        self._state_version += 1
        self._log_access("node_add", node_id)

        return node

    def get_node(self, node_id: str) -> MemoryNode | None:
        """
        Retrieve a node by ID, updating its access count.

        Args:
            node_id: The node to retrieve.

        Returns:
            The MemoryNode if found, None otherwise.
        """
        node = self._nodes.get(node_id)
        if node is not None:
            node.access()
            self._log_access("node_get", node_id)
        return node

    def update_node(
        self,
        node_id: str,
        content: Any | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> bool:
        """
        Update an existing node.

        Args:
            node_id: The node to update.
            content: New content (if provided).
            metadata: Metadata to merge (if provided).

        Returns:
            True if node was updated, False if not found.
        """
        node = self._nodes.get(node_id)
        if node is None:
            return False

        if content is not None:
            node.content = content
        if metadata is not None:
            node.metadata.update(metadata)

        node.updated_at = datetime.now(timezone.utc)
        self._state_version += 1
        self._log_access("node_update", node_id)

        return True

    def remove_node(self, node_id: str) -> bool:
        """
        Remove a node and all edges connecting to it.

        Args:
            node_id: The node to remove.

        Returns:
            True if node was removed, False if not found.
        """
        if node_id not in self._nodes:
            return False

        # Remove all edges that include this node
        edges_to_remove = [
            edge_id for edge_id, edge in self._edges.items() if node_id in edge.node_ids
        ]
        for edge_id in edges_to_remove:
            del self._edges[edge_id]

        del self._nodes[node_id]
        self._state_version += 1
        self._log_access("node_remove", node_id)

        return True

    def add_edge(
        self,
        edge_id: str,
        edge_type: EdgeType,
        node_ids: list[str],
        weight: float = 1.0,
        metadata: dict[str, Any] | None = None,
    ) -> HyperEdge:
        """
        Add a hyperedge connecting multiple nodes.

        Args:
            edge_id: Unique identifier for the edge.
            edge_type: Category of the relationship.
            node_ids: List of connected node IDs.
            weight: Edge strength (0.0 to 1.0).
            metadata: Additional edge properties.

        Returns:
            The created HyperEdge.

        Raises:
            ValueError: If edge_id exists or any node_id is invalid.
        """
        if edge_id in self._edges:
            raise ValueError(f"Edge {edge_id} already exists")

        for nid in node_ids:
            if nid not in self._nodes:
                raise ValueError(f"Node {nid} does not exist")

        edge = HyperEdge(
            edge_id=edge_id,
            edge_type=edge_type,
            node_ids=node_ids,
            weight=weight,
            metadata=metadata or {},
        )

        self._edges[edge_id] = edge
        self._state_version += 1
        self._log_access("edge_add", edge_id)

        return edge

    def get_edge(self, edge_id: str) -> HyperEdge | None:
        """Retrieve an edge by ID."""
        edge = self._edges.get(edge_id)
        if edge is not None:
            self._log_access("edge_get", edge_id)
        return edge

    def get_edges_for_node(self, node_id: str) -> list[HyperEdge]:
        """Get all edges that include a specific node."""
        return [edge for edge in self._edges.values() if node_id in edge.node_ids]

    def get_connected_nodes(self, node_id: str) -> set[str]:
        """Get all node IDs connected to a specific node via any edge."""
        connected = set()
        for edge in self.get_edges_for_node(node_id):
            connected.update(edge.node_ids)
        connected.discard(node_id)
        return connected

    def traverse(
        self,
        start_node_id: str,
        max_depth: int = 3,
        filter_fn: Callable[[MemoryNode], bool] | None = None,
    ) -> Iterator[tuple[MemoryNode, int]]:
        """
        Traverse the hypergraph from a starting node.

        Args:
            start_node_id: Node to start traversal from.
            max_depth: Maximum traversal depth.
            filter_fn: Optional filter for which nodes to include.

        Yields:
            Tuples of (node, depth) for each visited node.
        """
        if start_node_id not in self._nodes:
            return

        visited = set()
        queue = [(start_node_id, 0)]

        while queue:
            node_id, depth = queue.pop(0)

            if node_id in visited or depth > max_depth:
                continue

            visited.add(node_id)
            node = self._nodes[node_id]

            if filter_fn is None or filter_fn(node):
                yield node, depth

            if depth < max_depth:
                for connected_id in self.get_connected_nodes(node_id):
                    if connected_id not in visited:
                        queue.append((connected_id, depth + 1))

    def find_resonance_patterns(
        self,
        min_activation_count: int = 3,
        min_nodes: int = 2,
    ) -> list[ResonancePattern]:
        """
        Discover resonance patterns in the hypergraph.

        Resonance patterns emerge when clusters of nodes are frequently
        accessed together, suggesting meaningful associations.

        Args:
            min_activation_count: Minimum co-activation threshold.
            min_nodes: Minimum nodes in a pattern.

        Returns:
            List of discovered resonance patterns.
        """
        # Analyze access log for co-occurrences
        # Group accesses by time windows
        window_ms = 5000  # 5 second windows
        windows: dict[int, set[str]] = {}

        for access_time, access_type, item_id in self._access_log:
            if access_type.startswith("node_"):
                window_key = int(access_time.timestamp() * 1000) // window_ms
                if window_key not in windows:
                    windows[window_key] = set()
                windows[window_key].add(item_id)

        # Find frequently co-occurring node sets
        from collections import Counter

        pattern_counter: Counter[frozenset[str]] = Counter()
        for node_set in windows.values():
            if len(node_set) >= min_nodes:
                pattern_counter[frozenset(node_set)] += 1

        # Create resonance patterns
        new_patterns = []
        for node_set, count in pattern_counter.items():
            if count >= min_activation_count:
                pattern = ResonancePattern(
                    pattern_id=f"res_{hashlib.md5(str(sorted(node_set)).encode()).hexdigest()[:8]}",
                    node_ids=list(node_set),
                    activation_count=count,
                    strength=min(1.0, count / 10.0),
                )
                new_patterns.append(pattern)

        self._resonance_patterns = new_patterns
        return new_patterns

    def compute_hash(self) -> str:
        """
        Compute a hash representing the current memory state.

        This hash is used for canonical state synchronization.
        """
        content = json.dumps(
            {
                "echo_id": self.echo_id,
                "version": self._state_version,
                "nodes": sorted(self._nodes.keys()),
                "edges": sorted(self._edges.keys()),
            },
            sort_keys=True,
        )
        return hashlib.sha256(content.encode()).hexdigest()

    def _log_access(self, access_type: str, item_id: str) -> None:
        """Log an access event for resonance tracking."""
        self._access_log.append((datetime.now(timezone.utc), access_type, item_id))

        # Trim access log to prevent unbounded growth
        max_log_size = 10000
        if len(self._access_log) > max_log_size:
            self._access_log = self._access_log[-max_log_size:]

    def to_dict(self) -> dict[str, Any]:
        """Serialize the hypergraph for storage."""
        return {
            "echo_id": self.echo_id,
            "state_version": self._state_version,
            "nodes": {node_id: node.to_dict() for node_id, node in self._nodes.items()},
            "edges": {edge_id: edge.to_dict() for edge_id, edge in self._edges.items()},
            "resonance_patterns": [p.to_dict() for p in self._resonance_patterns],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> HypergraphMemory:
        """Deserialize hypergraph from storage."""
        memory = cls(echo_id=data["echo_id"])
        memory._state_version = data.get("state_version", 0)

        for node_id, node_data in data.get("nodes", {}).items():
            memory._nodes[node_id] = MemoryNode.from_dict(node_data)

        for edge_id, edge_data in data.get("edges", {}).items():
            memory._edges[edge_id] = HyperEdge.from_dict(edge_data)

        for pattern_data in data.get("resonance_patterns", []):
            memory._resonance_patterns.append(ResonancePattern.from_dict(pattern_data))

        return memory

    def __repr__(self) -> str:
        return (
            f"HypergraphMemory(echo_id={self.echo_id[:8]}..., "
            f"nodes={self.node_count}, edges={self.edge_count})"
        )
