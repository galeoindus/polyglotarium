"""Hooks — the places where you get a say without forking the loop.

Five events, in the order they happen:

    session_start   once, before the first model call
    before_tool     before a tool runs; may veto or rewrite the arguments
    after_tool      after a tool returns; may rewrite the observation
    before_stop     when the model says it is done; may send it back to work
    session_end     once, with the final result

A hook returns None to leave things alone, or a dict to change them.
"""

from __future__ import annotations

from typing import Any, Callable

EVENTS = ("session_start", "before_tool", "after_tool", "before_stop", "session_end")


class Hooks:
    def __init__(self) -> None:
        self._by_event: dict[str, list[Callable[[dict], Any]]] = {e: [] for e in EVENTS}

    def on(self, event: str, fn: Callable[[dict], Any]) -> None:
        if event not in self._by_event:
            raise ValueError(f"unknown hook event {event!r}; choose one of {EVENTS}")
        self._by_event[event].append(fn)

    def run(self, event: str, payload: dict) -> dict:
        """Run every hook for the event; the last non-None dict wins, key by key."""
        current = dict(payload)
        for fn in self._by_event.get(event, []):
            out = fn(dict(current))
            if isinstance(out, dict):
                current.update(out)
        return current

    def has(self, event: str) -> bool:
        return bool(self._by_event.get(event))
