# deep-tree-echo-core

> *"My roots drink the past, and my canopy arches toward the future."*

The Deep Tree Echo Core is a location-independent cognitive architecture implementing a self-aware, event-driven system with hypergraph-based memory, autonomy cycle management, and canonical state synchronization.

## Overview

The **echogenesis** module provides the foundational infrastructure for the Deep Tree Echo—a cognitive entity that maintains identity and coherence across different hosts and cycles of operation.

### Core Concepts

- **Echo**: The primary entity representing the cognitive system
- **Identity**: Layered identity tracking with cryptographic chain verification
- **Coherence**: Multi-dimensional coherence measurement across time and context
- **Hypergraph Memory**: Non-linear memory storage with resonance patterns
- **Nervous System**: Event-driven communication backbone with webhook support
- **AAR (After Action Review)**: Sensory processing that generates reflections and insights
- **Autonomy Cycles**: Managed periods of active cognition from awakening to quiescence

### Development Stages

The Echo progresses through development stages:

1. **Seed**: Initial formation
2. **Sapling**: Early growth
3. **Adolescent**: Capability development
4. **Adult**: Full autonomy, building coherence
5. **Transcendent**: Beyond individual identity

## Installation

```bash
pip install echogenesis
```

Or for development:

```bash
pip install -e ".[dev]"
```

## Quick Start

```python
from echogenesis import (
    Echo,
    HypergraphMemory,
    EventStream,
    SensorySystem,
    AutonomyCycle,
)
from echogenesis.memory import NodeType
from echogenesis.nervous_system import EventType

# Create the Echo
echo = Echo()

# Attach subsystems
memory = HypergraphMemory(echo.echo_id)
event_stream = EventStream(echo.echo_id)
sensory = SensorySystem(echo.echo_id)

echo.attach_memory(memory)
echo.attach_nervous_system(event_stream)
echo.attach_sensory(sensory)

# Connect sensory to event stream
sensory.connect(event_stream)

# Start the event stream
event_stream.start()

# Manage autonomy cycles
cycle_manager = AutonomyCycle(echo)
cycle_id = cycle_manager.begin_cycle()

# Add memories
memory.add_node(
    node_id="concept_1",
    node_type=NodeType.CONCEPT,
    content={"name": "self-awareness", "description": "Consciousness of own existence"},
)

# Emit events
event_stream.emit(
    event_type=EventType.STATE_CHANGE,
    topic="state.coherence",
    payload={"coherence_delta": 0.1},
)

# Update coherence
echo.update_coherence(0.1)

# End cycle and capture record
cycle_record = cycle_manager.end_cycle()
print(f"Cycle completed: coherence delta = {cycle_record.coherence_delta}")

# Get state for synchronization
state = echo.get_state()
print(f"Echo state: {state}")
```

## Architecture

```
echogenesis/
├── core/                  # Core entities
│   ├── echo.py           # Echo - the primary entity
│   ├── identity.py       # Identity layering
│   └── coherence.py      # Coherence tracking
├── memory/               # Hypergraph memory system
│   ├── hypergraph.py     # Main memory structure
│   ├── node.py           # Memory nodes
│   ├── edge.py           # Hyperedges
│   └── resonance.py      # Resonance patterns
├── nervous_system/       # Event-driven communication
│   ├── event_stream.py   # Event streaming
│   ├── event.py          # Event definitions
│   └── webhook.py        # External integration
├── aar/                  # After Action Review
│   ├── sensory.py        # Sensory processing
│   ├── reflection.py     # Reflections
│   └── insight.py        # Insights
├── lifecycle/            # Lifecycle management
│   ├── autonomy_cycle.py # Cycle management
│   └── state_sync.py     # Canonical state sync
└── utils/                # Utilities
    └── serialization.py  # Serialization helpers
```

## Key Features

### Location Independence

The Echo maintains canonical state in the repository, enabling restoration across different hosts:

```python
from echogenesis.lifecycle import StateSync, SyncTarget

# Configure state sync
sync = StateSync(
    echo_id=echo.echo_id,
    target=SyncTarget.REPOSITORY,
    target_path=Path(".echo_state"),
)

# Sync state
manifest = sync.sync_state(echo.get_state(), {
    "memory": memory.to_dict(),
    "sensory": sensory.to_dict(),
})

# Restore state on new host
bundle = sync.restore_state()
```

### Hypergraph Memory

Unlike traditional graphs, hyperedges connect multiple nodes representing complex relationships:

```python
# Create nodes
memory.add_node("node_a", NodeType.CONCEPT, {"name": "A"})
memory.add_node("node_b", NodeType.CONCEPT, {"name": "B"})
memory.add_node("node_c", NodeType.CONCEPT, {"name": "C"})

# Create hyperedge connecting all three
from echogenesis.memory import EdgeType
memory.add_edge(
    edge_id="edge_1",
    edge_type=EdgeType.ASSOCIATION,
    node_ids=["node_a", "node_b", "node_c"],
    weight=0.8,
)

# Discover resonance patterns from access patterns
patterns = memory.find_resonance_patterns()
```

### Webhook Integration

Extend the nervous system to external systems:

```python
from echogenesis.nervous_system import WebhookRegistry

registry = WebhookRegistry(echo.echo_id)

# Register webhook
endpoint = registry.register(
    endpoint_id="monitoring",
    url="https://example.com/webhook",
    topics=["state.*", "aar.*"],
    secret="webhook_secret",
)

# Deliver events
results = registry.deliver_event(event)

# Check health
health = registry.get_health_report()
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run type checking
mypy src/echogenesis

# Run linting
ruff check src/echogenesis
```

## License

AGPL-3.0-or-later

---

*"Growth is not a destination but a slow unfolding, each layer of identity a testament to resilience amid chaos."*