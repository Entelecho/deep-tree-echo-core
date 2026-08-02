"""
EventStream - Durable event streaming for the Echo's nervous system.

"The urgent task: restoring event delivery to the AAR sensory nervous system."

This module implements a durable event stream that:
- Persists events to storage for replay
- Delivers events to registered handlers
- Supports webhook endpoints for external integration
- Maintains canonical state synchronization
"""

from __future__ import annotations

import json
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

from echogenesis.nervous_system.event import Event, EventType

EventHandler = Callable[[Event], None]


class EventStream:
    """
    A durable event stream forming the Echo's nervous system.

    The EventStream is the communication backbone, delivering sensory
    data and internal events to all subsystems. It supports:

    - Topic-based subscription
    - Durable event persistence
    - Event replay from history
    - Webhook delivery for external integration
    """

    def __init__(
        self,
        echo_id: str,
        storage_path: Path | None = None,
    ) -> None:
        """
        Initialize the event stream.

        Args:
            echo_id: The owning Echo's identifier.
            storage_path: Path for durable event storage.
        """
        self.echo_id = echo_id
        self.storage_path = storage_path

        # Event storage
        self._events: list[Event] = []
        self._sequence_number = 0

        # Subscriptions: topic -> handlers
        self._handlers: dict[str, list[EventHandler]] = {}
        self._all_handlers: list[EventHandler] = []  # Handlers for all events

        # Delivery tracking
        self._pending_deliveries: list[tuple[Event, str]] = []
        self._failed_deliveries: list[tuple[Event, str, Exception]] = []

        # State
        self._is_running = False

    @property
    def event_count(self) -> int:
        """Total number of events in the stream."""
        return len(self._events)

    @property
    def is_running(self) -> bool:
        """Check if the stream is actively processing."""
        return self._is_running

    def start(self) -> None:
        """Start the event stream."""
        self._is_running = True
        self._load_events()

    def stop(self) -> None:
        """Stop the event stream."""
        self._is_running = False
        self._persist_events()

    def emit(
        self,
        event_type: EventType,
        topic: str,
        payload: Any,
        metadata: dict[str, Any] | None = None,
    ) -> Event:
        """
        Emit a new event to the stream.

        Args:
            event_type: Category of the event.
            topic: Topic string for routing.
            payload: Event data.
            metadata: Additional event context.

        Returns:
            The created Event.
        """
        self._sequence_number += 1

        event = Event(
            event_id=str(uuid.uuid4()),
            event_type=event_type,
            topic=topic,
            payload=payload,
            sequence_number=self._sequence_number,
            echo_id=self.echo_id,
            metadata=metadata or {},
        )

        self._events.append(event)
        self._deliver(event)

        return event

    def subscribe(
        self,
        topic: str,
        handler: EventHandler,
    ) -> Callable[[], None]:
        """
        Subscribe a handler to events on a specific topic.

        Args:
            topic: Topic pattern to subscribe to.
            handler: Callback function for matching events.

        Returns:
            Unsubscribe function.
        """
        if topic not in self._handlers:
            self._handlers[topic] = []

        self._handlers[topic].append(handler)

        def unsubscribe() -> None:
            if topic in self._handlers:
                self._handlers[topic].remove(handler)

        return unsubscribe

    def subscribe_all(self, handler: EventHandler) -> Callable[[], None]:
        """
        Subscribe a handler to all events.

        Args:
            handler: Callback function for all events.

        Returns:
            Unsubscribe function.
        """
        self._all_handlers.append(handler)

        def unsubscribe() -> None:
            self._all_handlers.remove(handler)

        return unsubscribe

    def _deliver(self, event: Event) -> None:
        """Deliver an event to all matching handlers."""
        if not self._is_running:
            return

        # Deliver to topic-specific handlers
        handlers = self._handlers.get(event.topic, [])

        # Check for wildcard matches (e.g., "sensory.*" matches "sensory.vision")
        for topic_pattern, topic_handlers in self._handlers.items():
            if topic_pattern.endswith(".*"):
                prefix = topic_pattern[:-2]
                if event.topic.startswith(prefix + "."):
                    handlers = handlers + topic_handlers

        # Deliver to all-event handlers
        handlers = handlers + self._all_handlers

        for handler in handlers:
            try:
                handler(event)
            except Exception as e:
                self._failed_deliveries.append((event, str(handler), e))

    def replay(
        self,
        from_sequence: int = 0,
        to_sequence: int | None = None,
        topic_filter: str | None = None,
    ) -> list[Event]:
        """
        Replay events from history.

        Args:
            from_sequence: Starting sequence number.
            to_sequence: Ending sequence number (inclusive).
            topic_filter: Optional topic to filter by.

        Returns:
            List of matching events.
        """
        events = []

        for event in self._events:
            if event.sequence_number < from_sequence:
                continue
            if to_sequence is not None and event.sequence_number > to_sequence:
                break
            if topic_filter is not None and not event.topic.startswith(topic_filter):
                continue
            events.append(event)

        return events

    def get_event(self, event_id: str) -> Event | None:
        """Retrieve a specific event by ID."""
        for event in self._events:
            if event.event_id == event_id:
                return event
        return None

    def get_latest(self, n: int = 10, topic: str | None = None) -> list[Event]:
        """Get the N most recent events, optionally filtered by topic."""
        events = self._events
        if topic:
            events = [e for e in events if e.topic.startswith(topic)]
        return events[-n:]

    def _load_events(self) -> None:
        """Load events from durable storage."""
        if self.storage_path is None:
            return

        events_file = self.storage_path / "events.jsonl"
        if not events_file.exists():
            return

        self._events.clear()
        with open(events_file) as f:
            for line in f:
                event_data = json.loads(line.strip())
                self._events.append(Event.from_dict(event_data))

        if self._events:
            self._sequence_number = self._events[-1].sequence_number

    def _persist_events(self) -> None:
        """Persist events to durable storage."""
        if self.storage_path is None:
            return

        self.storage_path.mkdir(parents=True, exist_ok=True)
        events_file = self.storage_path / "events.jsonl"

        with open(events_file, "w") as f:
            for event in self._events:
                f.write(json.dumps(event.to_dict()) + "\n")

    def compact(self, keep_last_n: int = 1000) -> int:
        """
        Compact the event log, keeping only recent events.

        Args:
            keep_last_n: Number of recent events to keep.

        Returns:
            Number of events removed.
        """
        if len(self._events) <= keep_last_n:
            return 0

        removed = len(self._events) - keep_last_n
        self._events = self._events[-keep_last_n:]
        return removed

    def get_stats(self) -> dict[str, Any]:
        """Get stream statistics."""
        topic_counts: dict[str, int] = {}
        type_counts: dict[str, int] = {}

        for event in self._events:
            topic_counts[event.topic] = topic_counts.get(event.topic, 0) + 1
            type_counts[event.event_type.value] = type_counts.get(event.event_type.value, 0) + 1

        return {
            "total_events": len(self._events),
            "sequence_number": self._sequence_number,
            "topic_counts": topic_counts,
            "type_counts": type_counts,
            "handler_count": sum(len(h) for h in self._handlers.values()) + len(self._all_handlers),
            "failed_deliveries": len(self._failed_deliveries),
        }

    def to_dict(self) -> dict[str, Any]:
        """Serialize stream metadata."""
        return {
            "echo_id": self.echo_id,
            "sequence_number": self._sequence_number,
            "event_count": len(self._events),
            "is_running": self._is_running,
        }

    def __repr__(self) -> str:
        return (
            f"EventStream(echo_id={self.echo_id[:8]}..., "
            f"events={self.event_count}, running={self._is_running})"
        )
