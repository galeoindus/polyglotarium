"""Small, boring, atomic JSON helpers shared by the engine and the learner.

Every write in Polyglotarium goes through :func:`write_json` so that a crash
half-way through a promotion can never leave a live pack truncated.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import Any


class PackFormatError(ValueError):
    """Raised when a JSON file on disk is not the shape we expect."""


def read_json(path: str | os.PathLike[str], default: Any = None) -> Any:
    """Read a JSON file. Return ``default`` when it is missing."""

    p = Path(path)
    if not p.exists():
        return default
    with p.open("r", encoding="utf-8") as fh:
        try:
            return json.load(fh)
        except json.JSONDecodeError as exc:  # pragma: no cover - defensive
            raise PackFormatError(f"{p}: invalid JSON ({exc})") from exc


def write_json(path: str | os.PathLike[str], payload: Any) -> Path:
    """Write JSON atomically (temp file in the same directory + ``os.replace``)."""

    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(p.parent), prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp_name, p)
    except BaseException:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise
    return p


def canonical_json(payload: Any) -> str:
    """A stable serialisation used for hashing and idempotency checks."""

    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(payload: Any) -> str:
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def deep_copy(payload: Any) -> Any:
    return json.loads(json.dumps(payload, ensure_ascii=False))


def ensure_dir(path: str | os.PathLike[str]) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p
