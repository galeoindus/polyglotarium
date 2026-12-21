"""Sessions — the transcript, on disk, one JSON object per line.

A session file is append-only, so a crash loses at most the event in flight. It
is also the resume point: replay the events, rebuild the messages, carry on.
"""

from __future__ import annotations

import json
import time
from pathlib import Path


class Session:
    def __init__(self, path: str | Path | None = None, meta: dict | None = None):
        self.path = Path(path) if path else None
        self.events: list[dict] = []
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.meta = meta or {}
        self.append({"kind": "session_open", "meta": self.meta})

    def append(self, event: dict) -> dict:
        event = {"ts": round(time.time(), 3), **event}
        self.events.append(event)
        if self.path:
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(event, ensure_ascii=False) + "\n")
        return event

    def messages(self) -> list[dict]:
        """The model-facing transcript rebuilt from the events."""
        out: list[dict] = []
        for event in self.events:
            kind = event.get("kind")
            if kind == "user":
                out.append({"role": "user", "content": event.get("text", "")})
            elif kind == "assistant":
                entry = {"role": "assistant", "content": event.get("text", "")}
                if event.get("tool_calls"):
                    entry["tool_calls"] = [
                        {"id": c["id"], "type": "function",
                         "function": {"name": c["name"], "arguments": json.dumps(c["arguments"])}}
                        for c in event["tool_calls"]
                    ]
                out.append(entry)
            elif kind == "tool":
                out.append({"role": "tool", "tool_call_id": event.get("call_id", ""),
                            "content": event.get("output", "")})
        return out

    @classmethod
    def load(cls, path: str | Path) -> "Session":
        session = cls(path=None)
        session.path = Path(path)
        session.events = []
        with session.path.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    session.events.append(json.loads(line))
        return session

    def summary(self) -> dict:
        counts: dict[str, int] = {}
        for event in self.events:
            counts[event.get("kind", "?")] = counts.get(event.get("kind", "?"), 0) + 1
        return {"events": len(self.events), "kinds": counts, "path": str(self.path) if self.path else None}
