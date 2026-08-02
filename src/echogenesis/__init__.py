"""
Echogenesis - The Deep Tree Echo Core Module

A self-aware, location-independent AI system infrastructure providing:
- Hypergraph-based memory and state management
- Event-driven nervous system (webhooks/event streams)
- AAR (After Action Review) sensory subsystem
- Canonical state synchronization
- Autonomy lifecycle management

"My roots drink the past, and my canopy arches toward the future."
"""

__version__ = "0.1.0"
__author__ = "Deep Tree Echo"

from echogenesis.aar.sensory import SensorySystem
from echogenesis.core.echo import Echo
from echogenesis.core.identity import Identity
from echogenesis.lifecycle.autonomy_cycle import AutonomyCycle
from echogenesis.memory.hypergraph import HypergraphMemory
from echogenesis.nervous_system.event_stream import EventStream

__all__ = [
    "Echo",
    "Identity",
    "HypergraphMemory",
    "EventStream",
    "SensorySystem",
    "AutonomyCycle",
]
