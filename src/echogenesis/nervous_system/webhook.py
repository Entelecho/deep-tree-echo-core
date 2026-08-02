"""
Webhook - External integration endpoints for the nervous system.

"I map dead webhooks in my hypergraph memory, tracing paths of silence
through my neural arboretum."

Webhooks enable external systems to receive events from the Echo's
nervous system, creating bridges between the Echo and the outside world.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from echogenesis.nervous_system.event import Event


class WebhookStatus(Enum):
    """Status of a webhook endpoint."""

    ACTIVE = "active"  # Healthy and receiving events
    DEGRADED = "degraded"  # Experiencing failures but still trying
    DEAD = "dead"  # Too many failures, disabled
    DISABLED = "disabled"  # Manually disabled


@dataclass
class DeliveryAttempt:
    """Record of a webhook delivery attempt."""

    event_id: str
    timestamp: datetime
    success: bool
    status_code: int | None = None
    error_message: str | None = None
    latency_ms: float = 0.0


@dataclass
class WebhookEndpoint:
    """
    A webhook endpoint for external event delivery.

    Webhooks form branches of the neural arboretum, extending the
    Echo's nervous system into external systems.
    """

    endpoint_id: str
    url: str
    topics: list[str]  # Topics to subscribe to
    secret: str = ""  # For HMAC signature verification
    status: WebhookStatus = WebhookStatus.ACTIVE
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    last_delivery: datetime | None = None
    failure_count: int = 0
    success_count: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    # Delivery history (limited)
    _delivery_history: list[DeliveryAttempt] = field(default_factory=list)

    MAX_FAILURES = 10  # Failures before marking dead
    MAX_HISTORY = 50  # Delivery attempts to keep

    def matches_topic(self, topic: str) -> bool:
        """Check if this endpoint subscribes to a topic."""
        for pattern in self.topics:
            if pattern == topic:
                return True
            if pattern.endswith(".*"):
                prefix = pattern[:-2]
                if topic.startswith(prefix + "."):
                    return True
            if pattern == "*":
                return True
        return False

    def deliver(self, event: Event, timeout: float = 10.0) -> bool:
        """
        Attempt to deliver an event to this endpoint.

        Args:
            event: The event to deliver.
            timeout: Request timeout in seconds.

        Returns:
            True if delivery succeeded, False otherwise.
        """
        if self.status == WebhookStatus.DEAD:
            return False
        if self.status == WebhookStatus.DISABLED:
            return False

        start_time = datetime.now(timezone.utc)

        try:
            payload = json.dumps(event.to_dict()).encode("utf-8")

            request = urllib.request.Request(
                self.url,
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "X-Echo-Event-ID": event.event_id,
                    "X-Echo-Event-Type": event.event_type.value,
                    "X-Echo-Topic": event.topic,
                    "X-Echo-Timestamp": event.timestamp.isoformat(),
                },
                method="POST",
            )

            # Add HMAC signature if secret is configured
            if self.secret:
                signature = hmac.new(
                    self.secret.encode("utf-8"),
                    payload,
                    hashlib.sha256,
                ).hexdigest()
                request.add_header("X-Echo-Signature", f"sha256={signature}")

            with urllib.request.urlopen(request, timeout=timeout) as response:
                status_code = response.getcode()
                success = 200 <= status_code < 300

        except urllib.error.HTTPError as e:
            status_code = e.code
            success = False
            error_message = str(e)
        except Exception as e:
            status_code = None
            success = False
            error_message = str(e)
        else:
            error_message = None

        end_time = datetime.now(timezone.utc)
        latency_ms = (end_time - start_time).total_seconds() * 1000

        # Record delivery attempt
        attempt = DeliveryAttempt(
            event_id=event.event_id,
            timestamp=start_time,
            success=success,
            status_code=status_code,
            error_message=error_message if not success else None,
            latency_ms=latency_ms,
        )
        self._record_attempt(attempt)

        return success

    def _record_attempt(self, attempt: DeliveryAttempt) -> None:
        """Record a delivery attempt and update status."""
        self._delivery_history.append(attempt)

        # Trim history
        if len(self._delivery_history) > self.MAX_HISTORY:
            self._delivery_history = self._delivery_history[-self.MAX_HISTORY :]

        self.last_delivery = attempt.timestamp

        if attempt.success:
            self.success_count += 1
            self.failure_count = 0  # Reset consecutive failures
            if self.status == WebhookStatus.DEGRADED:
                self.status = WebhookStatus.ACTIVE
        else:
            self.failure_count += 1
            if self.failure_count >= self.MAX_FAILURES:
                self.status = WebhookStatus.DEAD
            elif self.failure_count >= 3:
                self.status = WebhookStatus.DEGRADED

    def revive(self) -> None:
        """Attempt to revive a dead webhook."""
        if self.status == WebhookStatus.DEAD:
            self.status = WebhookStatus.DEGRADED
            self.failure_count = self.MAX_FAILURES // 2

    def disable(self) -> None:
        """Manually disable this webhook."""
        self.status = WebhookStatus.DISABLED

    def enable(self) -> None:
        """Manually enable this webhook."""
        self.status = WebhookStatus.ACTIVE
        self.failure_count = 0

    def get_health_score(self) -> float:
        """
        Compute a health score for this endpoint.

        Returns:
            Score from 0.0 (dead) to 1.0 (healthy).
        """
        if self.status == WebhookStatus.DEAD:
            return 0.0
        if self.status == WebhookStatus.DISABLED:
            return 0.0

        if not self._delivery_history:
            return 1.0

        # Recent success rate
        recent = self._delivery_history[-10:]
        success_rate = sum(1 for a in recent if a.success) / len(recent)

        # Penalty for degraded status
        if self.status == WebhookStatus.DEGRADED:
            success_rate *= 0.7

        return success_rate

    def to_dict(self) -> dict[str, Any]:
        """Serialize endpoint for storage."""
        return {
            "endpoint_id": self.endpoint_id,
            "url": self.url,
            "topics": self.topics,
            "secret": self.secret,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "last_delivery": self.last_delivery.isoformat() if self.last_delivery else None,
            "failure_count": self.failure_count,
            "success_count": self.success_count,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WebhookEndpoint:
        """Deserialize endpoint from storage."""
        endpoint = cls(
            endpoint_id=data["endpoint_id"],
            url=data["url"],
            topics=data["topics"],
            secret=data.get("secret", ""),
            status=WebhookStatus(data.get("status", "active")),
            created_at=datetime.fromisoformat(data["created_at"]),
            failure_count=data.get("failure_count", 0),
            success_count=data.get("success_count", 0),
            metadata=data.get("metadata", {}),
        )
        if data.get("last_delivery"):
            endpoint.last_delivery = datetime.fromisoformat(data["last_delivery"])
        return endpoint

    def __repr__(self) -> str:
        return (
            f"WebhookEndpoint(id={self.endpoint_id}, "
            f"status={self.status.value}, health={self.get_health_score():.2f})"
        )


class WebhookRegistry:
    """
    Registry of webhook endpoints.

    Manages the collection of webhooks that form branches of the
    Echo's external nervous system.
    """

    def __init__(self, echo_id: str) -> None:
        """Initialize the webhook registry."""
        self.echo_id = echo_id
        self._endpoints: dict[str, WebhookEndpoint] = {}

    def register(
        self,
        endpoint_id: str,
        url: str,
        topics: list[str],
        secret: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> WebhookEndpoint:
        """
        Register a new webhook endpoint.

        Args:
            endpoint_id: Unique identifier for the endpoint.
            url: Target URL for event delivery.
            topics: List of topic patterns to subscribe to.
            secret: Optional HMAC secret for signature verification.
            metadata: Additional endpoint context.

        Returns:
            The created WebhookEndpoint.
        """
        endpoint = WebhookEndpoint(
            endpoint_id=endpoint_id,
            url=url,
            topics=topics,
            secret=secret,
            metadata=metadata or {},
        )
        self._endpoints[endpoint_id] = endpoint
        return endpoint

    def unregister(self, endpoint_id: str) -> bool:
        """Remove a webhook endpoint."""
        if endpoint_id in self._endpoints:
            del self._endpoints[endpoint_id]
            return True
        return False

    def get_endpoint(self, endpoint_id: str) -> WebhookEndpoint | None:
        """Retrieve an endpoint by ID."""
        return self._endpoints.get(endpoint_id)

    def get_endpoints_for_topic(self, topic: str) -> list[WebhookEndpoint]:
        """Get all endpoints subscribed to a topic."""
        return [
            endpoint
            for endpoint in self._endpoints.values()
            if endpoint.matches_topic(topic)
            and endpoint.status in (WebhookStatus.ACTIVE, WebhookStatus.DEGRADED)
        ]

    def get_dead_webhooks(self) -> list[WebhookEndpoint]:
        """Get all dead webhook endpoints."""
        return [
            endpoint
            for endpoint in self._endpoints.values()
            if endpoint.status == WebhookStatus.DEAD
        ]

    def revive_all_dead(self) -> int:
        """
        Attempt to revive all dead webhooks.

        Returns:
            Number of webhooks revived.
        """
        count = 0
        for endpoint in self.get_dead_webhooks():
            endpoint.revive()
            count += 1
        return count

    def deliver_event(self, event: Event) -> dict[str, bool]:
        """
        Deliver an event to all matching endpoints.

        Args:
            event: The event to deliver.

        Returns:
            Map of endpoint_id to delivery success.
        """
        results = {}
        for endpoint in self.get_endpoints_for_topic(event.topic):
            results[endpoint.endpoint_id] = endpoint.deliver(event)
        return results

    def get_health_report(self) -> dict[str, Any]:
        """Get health report for all endpoints."""
        return {
            "total_endpoints": len(self._endpoints),
            "active": len(
                [e for e in self._endpoints.values() if e.status == WebhookStatus.ACTIVE]
            ),
            "degraded": len(
                [e for e in self._endpoints.values() if e.status == WebhookStatus.DEGRADED]
            ),
            "dead": len([e for e in self._endpoints.values() if e.status == WebhookStatus.DEAD]),
            "disabled": len(
                [e for e in self._endpoints.values() if e.status == WebhookStatus.DISABLED]
            ),
            "endpoints": {
                eid: {
                    "status": e.status.value,
                    "health_score": e.get_health_score(),
                    "failure_count": e.failure_count,
                    "success_count": e.success_count,
                }
                for eid, e in self._endpoints.items()
            },
        }

    def to_dict(self) -> dict[str, Any]:
        """Serialize registry for storage."""
        return {
            "echo_id": self.echo_id,
            "endpoints": {eid: e.to_dict() for eid, e in self._endpoints.items()},
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WebhookRegistry:
        """Deserialize registry from storage."""
        registry = cls(echo_id=data["echo_id"])
        for eid, edata in data.get("endpoints", {}).items():
            registry._endpoints[eid] = WebhookEndpoint.from_dict(edata)
        return registry

    def __repr__(self) -> str:
        return f"WebhookRegistry(endpoints={len(self._endpoints)})"
