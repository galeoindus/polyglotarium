"""``python3 -m polyglot.evaluation`` — the harness, usable without touching the CLI."""
from __future__ import annotations

import sys

from .run import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
