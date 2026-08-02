"""Tests for the hypergraph memory system."""

import pytest
from echogenesis.memory.hypergraph import HypergraphMemory
from echogenesis.memory.node import MemoryNode, NodeType
from echogenesis.memory.edge import HyperEdge, EdgeType


class TestHypergraphMemory:
    """Test cases for HypergraphMemory."""
    
    def test_memory_creation(self) -> None:
        """Test creating a HypergraphMemory instance."""
        memory = HypergraphMemory(echo_id="test-echo")
        assert memory.echo_id == "test-echo"
        assert memory.node_count == 0
        assert memory.edge_count == 0
    
    def test_add_node(self) -> None:
        """Test adding nodes to the hypergraph."""
        memory = HypergraphMemory(echo_id="test")
        
        node = memory.add_node(
            node_id="node1",
            node_type=NodeType.CONCEPT,
            content={"name": "test concept"},
        )
        
        assert memory.node_count == 1
        assert node.node_id == "node1"
        assert node.node_type == NodeType.CONCEPT
    
    def test_duplicate_node_raises(self) -> None:
        """Test that duplicate node IDs raise an error."""
        memory = HypergraphMemory(echo_id="test")
        memory.add_node("node1", NodeType.CONCEPT, "content")
        
        with pytest.raises(ValueError, match="already exists"):
            memory.add_node("node1", NodeType.CONCEPT, "other content")
    
    def test_get_node(self) -> None:
        """Test retrieving nodes."""
        memory = HypergraphMemory(echo_id="test")
        memory.add_node("node1", NodeType.EVENT, {"event": "test"})
        
        node = memory.get_node("node1")
        assert node is not None
        assert node.content["event"] == "test"
        
        # Non-existent node
        assert memory.get_node("nonexistent") is None
    
    def test_add_edge(self) -> None:
        """Test adding hyperedges."""
        memory = HypergraphMemory(echo_id="test")
        memory.add_node("a", NodeType.CONCEPT, "A")
        memory.add_node("b", NodeType.CONCEPT, "B")
        memory.add_node("c", NodeType.CONCEPT, "C")
        
        edge = memory.add_edge(
            edge_id="edge1",
            edge_type=EdgeType.ASSOCIATION,
            node_ids=["a", "b", "c"],
            weight=0.8,
        )
        
        assert memory.edge_count == 1
        assert edge.cardinality == 3
        assert edge.weight == 0.8
    
    def test_edge_requires_valid_nodes(self) -> None:
        """Test that edges require valid node IDs."""
        memory = HypergraphMemory(echo_id="test")
        memory.add_node("a", NodeType.CONCEPT, "A")
        
        with pytest.raises(ValueError, match="does not exist"):
            memory.add_edge("edge1", EdgeType.ASSOCIATION, ["a", "invalid"])
    
    def test_get_connected_nodes(self) -> None:
        """Test getting connected nodes."""
        memory = HypergraphMemory(echo_id="test")
        memory.add_node("a", NodeType.CONCEPT, "A")
        memory.add_node("b", NodeType.CONCEPT, "B")
        memory.add_node("c", NodeType.CONCEPT, "C")
        memory.add_edge("e1", EdgeType.ASSOCIATION, ["a", "b"])
        memory.add_edge("e2", EdgeType.ASSOCIATION, ["a", "c"])
        
        connected = memory.get_connected_nodes("a")
        assert connected == {"b", "c"}
    
    def test_remove_node_removes_edges(self) -> None:
        """Test that removing a node removes its edges."""
        memory = HypergraphMemory(echo_id="test")
        memory.add_node("a", NodeType.CONCEPT, "A")
        memory.add_node("b", NodeType.CONCEPT, "B")
        memory.add_edge("e1", EdgeType.ASSOCIATION, ["a", "b"])
        
        assert memory.edge_count == 1
        memory.remove_node("a")
        assert memory.node_count == 1
        assert memory.edge_count == 0
    
    def test_serialization(self) -> None:
        """Test hypergraph serialization."""
        memory = HypergraphMemory(echo_id="test")
        memory.add_node("n1", NodeType.CONCEPT, "content")
        
        data = memory.to_dict()
        restored = HypergraphMemory.from_dict(data)
        
        assert restored.echo_id == "test"
        assert restored.node_count == 1
        assert restored.get_node("n1") is not None


class TestMemoryNode:
    """Test cases for MemoryNode."""
    
    def test_node_access_tracking(self) -> None:
        """Test that node accesses are tracked."""
        node = MemoryNode(
            node_id="test",
            node_type=NodeType.CONCEPT,
            content="test content",
        )
        
        assert node.access_count == 0
        node.access()
        assert node.access_count == 1
        node.access()
        assert node.access_count == 2
    
    def test_activation_strength(self) -> None:
        """Test activation strength computation."""
        node = MemoryNode(
            node_id="test",
            node_type=NodeType.CONCEPT,
            content="test",
        )
        
        # Fresh node should have some activation
        initial_strength = node.activation_strength
        assert 0 < initial_strength <= 1.0
        
        # Accessing should affect frequency component
        for _ in range(5):
            node.access()
        
        # Strength should still be bounded
        assert 0 < node.activation_strength <= 1.0


class TestHyperEdge:
    """Test cases for HyperEdge."""
    
    def test_edge_requires_minimum_nodes(self) -> None:
        """Test that edges require at least 2 nodes."""
        with pytest.raises(ValueError, match="at least 2"):
            HyperEdge(
                edge_id="e1",
                edge_type=EdgeType.ASSOCIATION,
                node_ids=["single"],
            )
    
    def test_edge_weight_bounds(self) -> None:
        """Test that edge weight is bounded."""
        edge = HyperEdge(
            edge_id="e1",
            edge_type=EdgeType.ASSOCIATION,
            node_ids=["a", "b"],
            weight=1.5,  # Over max
        )
        assert edge.weight == 1.0
        
        edge2 = HyperEdge(
            edge_id="e2",
            edge_type=EdgeType.ASSOCIATION,
            node_ids=["a", "b"],
            weight=-0.5,  # Under min
        )
        assert edge2.weight == 0.0
    
    def test_strengthen_weaken(self) -> None:
        """Test edge strengthening and weakening."""
        edge = HyperEdge(
            edge_id="e1",
            edge_type=EdgeType.ASSOCIATION,
            node_ids=["a", "b"],
            weight=0.5,
        )
        
        edge.strengthen(0.2)
        assert edge.weight == pytest.approx(0.7)
        
        edge.weaken(0.3)
        assert edge.weight == pytest.approx(0.4)
