"""
Serialization utilities for echogenesis.

Provides consistent serialization/deserialization across all components.
"""

from __future__ import annotations

import json
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, TypeVar

T = TypeVar("T")


class EchoJSONEncoder(json.JSONEncoder):
    """Custom JSON encoder for Echo types."""

    def default(self, obj: Any) -> Any:
        if isinstance(obj, datetime):
            return {"__datetime__": obj.isoformat()}
        if isinstance(obj, Enum):
            return {"__enum__": f"{obj.__class__.__name__}.{obj.value}"}
        if isinstance(obj, Path):
            return {"__path__": str(obj)}
        if hasattr(obj, "to_dict"):
            return {"__class__": obj.__class__.__name__, "data": obj.to_dict()}
        return super().default(obj)


def echo_json_decoder(obj: dict[str, Any]) -> Any:
    """Custom JSON decoder hook for Echo types."""
    if "__datetime__" in obj:
        return datetime.fromisoformat(obj["__datetime__"])
    if "__path__" in obj:
        return Path(obj["__path__"])
    return obj


def serialize(obj: Any, pretty: bool = False) -> str:
    """
    Serialize an object to JSON string.

    Args:
        obj: Object to serialize.
        pretty: Whether to format with indentation.

    Returns:
        JSON string.
    """
    return json.dumps(
        obj,
        cls=EchoJSONEncoder,
        indent=2 if pretty else None,
        sort_keys=True,
    )


def deserialize(data: str) -> Any:
    """
    Deserialize a JSON string to object.

    Args:
        data: JSON string.

    Returns:
        Deserialized object.
    """
    return json.loads(data, object_hook=echo_json_decoder)


def save_to_file(obj: Any, path: Path) -> None:
    """
    Save an object to a JSON file.

    Args:
        obj: Object to save.
        path: File path.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        f.write(serialize(obj, pretty=True))


def load_from_file(path: Path) -> Any:
    """
    Load an object from a JSON file.

    Args:
        path: File path.

    Returns:
        Loaded object.
    """
    with open(path) as f:
        return deserialize(f.read())
