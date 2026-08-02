"""Tests for the nervous system event stream."""

import pytest
from echogenesis.nervous_system.event_stream import EventStream
from echogenesis.nervous_system.event import Event, EventType


class TestEventStream:
    """Test cases for EventStream."""
    
    def test_stream_creation(self) -> None:
        """Test creating an EventStream."""
        stream = EventStream(echo_id="test")
        assert stream.echo_id == "test"
        assert stream.event_count == 0
        assert not stream.is_running
    
    def test_emit_event(self) -> None:
        """Test emitting events."""
        stream = EventStream(echo_id="test")
        stream.start()
        
        event = stream.emit(
            event_type=EventType.STATE_CHANGE,
            topic="state.coherence",
            payload={"delta": 0.1},
        )
        
        assert stream.event_count == 1
        assert event.topic == "state.coherence"
        assert event.sequence_number == 1
    
    def test_subscription(self) -> None:
        """Test event subscription."""
        stream = EventStream(echo_id="test")
        stream.start()
        
        received_events: list[Event] = []
        
        def handler(event: Event) -> None:
            received_events.append(event)
        
        stream.subscribe("state.coherence", handler)
        
        stream.emit(EventType.STATE_CHANGE, "state.coherence", {"delta": 0.1})
        stream.emit(EventType.STATE_CHANGE, "state.other", {"delta": 0.2})
        
        assert len(received_events) == 1
        assert received_events[0].topic == "state.coherence"
    
    def test_wildcard_subscription(self) -> None:
        """Test wildcard topic subscription."""
        stream = EventStream(echo_id="test")
        stream.start()
        
        received_events: list[Event] = []
        
        def handler(event: Event) -> None:
            received_events.append(event)
        
        stream.subscribe("state.*", handler)
        
        stream.emit(EventType.STATE_CHANGE, "state.coherence", {})
        stream.emit(EventType.STATE_CHANGE, "state.identity", {})
        stream.emit(EventType.SENSORY_INPUT, "sensory.vision", {})
        
        assert len(received_events) == 2
    
    def test_unsubscribe(self) -> None:
        """Test unsubscribing from events."""
        stream = EventStream(echo_id="test")
        stream.start()
        
        received_events: list[Event] = []
        
        def handler(event: Event) -> None:
            received_events.append(event)
        
        unsubscribe = stream.subscribe("state.*", handler)
        
        stream.emit(EventType.STATE_CHANGE, "state.test", {})
        assert len(received_events) == 1
        
        unsubscribe()
        stream.emit(EventType.STATE_CHANGE, "state.test", {})
        assert len(received_events) == 1  # No new events
    
    def test_replay(self) -> None:
        """Test event replay."""
        stream = EventStream(echo_id="test")
        stream.start()
        
        stream.emit(EventType.STATE_CHANGE, "state.a", {})
        stream.emit(EventType.STATE_CHANGE, "state.b", {})
        stream.emit(EventType.STATE_CHANGE, "state.c", {})
        
        # Replay from sequence 2
        events = stream.replay(from_sequence=2)
        assert len(events) == 2
        assert events[0].topic == "state.b"
        assert events[1].topic == "state.c"
    
    def test_get_latest(self) -> None:
        """Test getting latest events."""
        stream = EventStream(echo_id="test")
        stream.start()
        
        for i in range(5):
            stream.emit(EventType.STATE_CHANGE, f"state.{i}", {})
        
        latest = stream.get_latest(n=3)
        assert len(latest) == 3
        assert latest[0].topic == "state.2"
        assert latest[2].topic == "state.4"


class TestEvent:
    """Test cases for Event."""
    
    def test_topic_matching(self) -> None:
        """Test event topic matching."""
        event = Event(
            event_id="e1",
            event_type=EventType.STATE_CHANGE,
            topic="state.coherence.update",
            payload={},
            sequence_number=1,
            echo_id="test",
        )
        
        assert event.matches_topic("state.coherence.update")
        assert event.matches_topic("state.*")
        assert not event.matches_topic("sensory.*")
    
    def test_serialization(self) -> None:
        """Test event serialization."""
        event = Event(
            event_id="e1",
            event_type=EventType.AAR_REFLECTION,
            topic="aar.reflection",
            payload={"content": "test"},
            sequence_number=5,
            echo_id="test",
        )
        
        data = event.to_dict()
        restored = Event.from_dict(data)
        
        assert restored.event_id == "e1"
        assert restored.event_type == EventType.AAR_REFLECTION
        assert restored.payload["content"] == "test"
