"""The learning log: an append-only record of everything that was proposed.

``data/learning-log.json`` is the audit trail. Each event records one of:

``staged``
    A proposal passed validation and now waits in ``packs/<code>/staging/``.

``rejected``
    A proposal failed validation. The reasons are stored, not discarded.

``promoted``
    A proposal was written into the live lexicon or grammar files.

The log is never rewritten in place — it is read, appended to, and written back
atomically, so a crash cannot lose earlier events.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .. import paths
from ..packio import read_json, write_json

SCHEMA_VERSION = 1
EVENTS = ("staged", "rejected", "promoted")


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def empty_log() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "description": (
            "Append-only audit trail of Language Learning & Expansion proposals. "
            "Every staged, rejected and promoted addition is recorded here with "
            "who proposed it, what it was, and why."
        ),
        "updated_at": None,
        "events": [],
    }


class LearningLog:
    """Read/append access to ``data/learning-log.json``."""

    def __init__(self, path: str | os.PathLike[str] | None = None) -> None:
        self.path = Path(path) if path is not None else paths.LEARNING_LOG_FILE

    # -- io --------------------------------------------------------------
    def load(self) -> dict[str, Any]:
        payload = read_json(self.path, default=None)
        if not payload:
            return empty_log()
        payload.setdefault("schema_version", SCHEMA_VERSION)
        payload.setdefault("events", [])
        return payload

    def save(self, payload: dict[str, Any]) -> Path:
        payload["updated_at"] = utcnow()
        return write_json(self.path, payload)

    # -- events ----------------------------------------------------------
    def events(self) -> list[dict[str, Any]]:
        return self.load().get("events", [])

    def append(self, event: dict[str, Any]) -> dict[str, Any]:
        if event.get("event") not in EVENTS:
            raise ValueError(f"unknown event type {event.get('event')!r}; expected one of {EVENTS}")
        payload = self.load()
        record = dict(event)
        record.setdefault("at", utcnow())
        payload.setdefault("events", []).append(record)
        self.save(payload)
        return record

    def filter(
        self,
        event: str | None = None,
        pack: str | None = None,
        proposal_id: str | None = None,
    ) -> list[dict[str, Any]]:
        out = []
        for record in self.events():
            if event is not None and record.get("event") != event:
                continue
            if pack is not None and record.get("pack") != pack:
                continue
            if proposal_id is not None and record.get("proposal_id") != proposal_id:
                continue
            out.append(record)
        return out

    def has(self, proposal_id: str, event: str) -> bool:
        return bool(self.filter(event=event, proposal_id=proposal_id))

    def proposal_ids(self, event: str | None = None) -> set[str]:
        return {r["proposal_id"] for r in self.filter(event=event) if r.get("proposal_id")}

    def last_rejection(self, proposal_id: str) -> dict[str, Any] | None:
        matches = self.filter(event="rejected", proposal_id=proposal_id)
        return matches[-1] if matches else None


def record_summary(kind: str, payload: dict[str, Any]) -> str:
    """A one-line human description of what a proposal actually adds."""

    if kind == "word":
        return f"word {payload.get('lemma', '?')!r} ({payload.get('pos', '?')}) → {payload.get('concept', '?')}"
    if kind == "sense":
        return f"sense {payload.get('gloss_en', '?')!r} on {payload.get('lemma', '?')} ({payload.get('pos', '?')})"
    if kind == "example":
        return f"example on {payload.get('lemma', '?')} ({payload.get('pos', '?')})"
    if kind == "rule":
        return f"rule {payload.get('id', '?')}"
    if kind == "exception":
        return f"exception {payload.get('id', '?')} to {payload.get('rule', '?')}"
    return kind


def summarise(events: Iterable[dict[str, Any]]) -> dict[str, int]:
    counts = {"staged": 0, "rejected": 0, "promoted": 0}
    for record in events:
        name = record.get("event")
        if name in counts:
            counts[name] += 1
    return counts
