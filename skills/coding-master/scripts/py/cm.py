#!/usr/bin/env python3
"""One command tree for the Coding Master tools.

    python3 cm.py scan  <path>     repository census + defect smells (cm_scan)
    python3 cm.py triage <path>    a prioritised triage report (cm_triage)
    python3 cm.py apk   <file>     deep APK analysis (cm_apk)
    python3 cm.py unpack <file>    safe unpacking of an archive (cm_unpack)
    python3 cm.py bundle           rebuild ALL-LANGUAGES.md (cm_bundle)
    python3 cm.py sutra <args>     run the Sutra rule engine (sutra)
    python3 cm.py map   <path>     repo map — needs the Rust binary (cm-map)

Every subcommand is a thin pass-through: the standalone scripts stay usable on
their own, and this only saves you remembering six file names.
"""

from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable or "python3"

TOOLS = {
    "scan": "cm_scan.py",
    "triage": "cm_triage.py",
    "apk": "cm_apk.py",
    "unpack": "cm_unpack.py",
    "bundle": "cm_bundle.py",
    "sutra": "sutra.py",
}


def usage() -> int:
    print(__doc__.strip())
    return 0 if len(sys.argv) > 1 else 2


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help", "help"):
        return usage()
    cmd, rest = argv[0], argv[1:]

    if cmd == "map":
        binary = os.path.join(HERE, "..", "..", "tools", "rust", "target", "release", "cm-map")
        binary = os.path.abspath(binary)
        if not os.path.exists(binary):
            print("cm map needs the Rust binary. Build it once:\n"
                  "  cd skills/coding-master/tools/rust && cargo build --release\n"
                  "then run target/release/cm-map <path>.", file=sys.stderr)
            return 3
        return subprocess.call([binary, *rest])

    script = TOOLS.get(cmd)
    if not script:
        print(f"cm: unknown command {cmd!r}\n", file=sys.stderr)
        return usage()
    target = os.path.join(HERE, script)
    if not os.path.exists(target):
        print(f"cm: {script} is missing from the pack", file=sys.stderr)
        return 3
    return subprocess.call([PY, target, *rest])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
