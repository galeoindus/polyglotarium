"""Append-only transcripts with secret-aware persistence and replay."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from .safety import redact_sensitive


class Session:
    def __init__(self, path: str | Path | None = None, meta: dict | None = None):
        self.path = Path(path) if path else None
        self.events: list[dict] = []
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.meta = redact_sensitive(meta or {})
        self.append({"kind": "session_open", "meta": self.meta})

    def append(self, event: dict) -> dict:
        # Redact only the transcript copy; the live tool call itself is untouched.
        safe_event = redact_sensitive(event)
        safe_event = {"ts": round(time.time(), 3), **safe_event}
        self.events.append(safe_event)
        if self.path:
            flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND
            fd = os.open(self.path, flags, 0o600)
            try:
                if os.name == "posix":
                    os.chmod(self.path, 0o600)
                with os.fdopen(fd, "a", encoding="utf-8") as fh:
                    fd = -1
                    fh.write(json.dumps(safe_event, ensure_ascii=False) + "\n")
            finally:
                if fd >= 0:
                    os.close(fd)
        return safe_event

    def messages(self) -> list[dict]:
        """Rebuild a model-facing transcript from already-redacted events."""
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
                         "function": {"name": c["name"], "arguments": json.dumps(c["arguments"])} }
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
            for number, line in enumerate(fh, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    session.events.append(redact_sensitive(json.loads(line)))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"invalid session JSON on line {number}: {exc.msg}") from None
        return session

    def summary(self) -> dict:
        counts: dict[str, int] = {}
        for event in self.events:
            counts[event.get("kind", "?")] = counts.get(event.get("kind", "?"), 0) + 1
        return {"events": len(self.events), "kinds": counts, "path": str(self.path) if self.path else None}
