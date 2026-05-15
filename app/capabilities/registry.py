from __future__ import annotations

from typing import Any, Callable, Awaitable

# capability_name -> async handler(input_dict) -> result_dict
_registry: dict[str, Callable[[dict[str, Any]], Awaitable[dict[str, Any]]]] = {}


def register(name: str):
    """Decorator to register a capability handler."""

    def decorator(fn: Callable[[dict[str, Any]], Awaitable[dict[str, Any]]]):
        _registry[name] = fn
        return fn

    return decorator


def get_handler(name: str):
    return _registry.get(name)


def list_capabilities() -> list[str]:
    return list(_registry.keys())
