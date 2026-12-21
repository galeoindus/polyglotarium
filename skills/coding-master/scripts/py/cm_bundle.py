#!/usr/bin/env python3
"""cm_bundle.py — build one big ALL-LANGUAGES.md from the per-language references.

Some readers want a single file they can search, print or hand to a model in one
go. This produces it from the individual references so the two can never drift.

Usage
  python3 cm_bundle.py                    # writes references/languages/ALL-LANGUAGES.md
  python3 cm_bundle.py --out /tmp/all.md
  python3 cm_bundle.py --check            # is the bundle up to date? exit 1 if not
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HEADER = """# All languages — the complete reference in one file

Generated from `references/languages/*.md` by `scripts/py/cm_bundle.py`. Do not edit
this file by hand: edit the per-language file and regenerate, or the two will disagree.

{count} languages. Each section has the same twelve parts: poster, snapshot, project
structure, toolchain, idioms that matter, top defects, debugging, error decoder,
performance, security, review checklist, primary sources and version checks.

## Contents

{toc}

---
"""


def build(lang_dir: Path) -> str:
    files = sorted(p for p in lang_dir.glob("*.md")
                   if p.name not in ("00-language-index.md", "ALL-LANGUAGES.md"))
    parts, toc = [], []
    for i, path in enumerate(files, 1):
        body = path.read_text(encoding="utf-8").rstrip()
        # demote every heading one level so the file stays a single document
        lines = []
        for line in body.splitlines():
            if line.startswith("#"):
                lines.append("#" + line)
            else:
                lines.append(line)
        title = path.stem.replace("-", " ").title()
        toc.append(f"{i}. [{title}](#{i}-{path.stem})")
        parts.append(f'<a id="{i}-{path.stem}"></a>\n\n' + "\n".join(lines))
    return HEADER.format(count=len(files), toc="\n".join(toc)) + "\n\n---\n\n".join(parts) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Bundle the language references into one file.")
    ap.add_argument("--dir", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    here = Path(__file__).resolve()
    lang_dir = Path(args.dir) if args.dir else _find_lang_dir(here)
    if not lang_dir or not lang_dir.is_dir():
        print("cm_bundle: cannot find references/languages", file=sys.stderr)
        return 2

    out = Path(args.out) if args.out else lang_dir / "ALL-LANGUAGES.md"
    content = build(lang_dir)

    if args.check:
        existing = out.read_text(encoding="utf-8") if out.is_file() else ""
        if existing != content:
            print(f"cm_bundle: {out.name} is out of date — regenerate it")
            return 1
        print(f"cm_bundle: {out.name} is up to date")
        return 0

    out.write_text(content, encoding="utf-8")
    words = len(content.split())
    print(f"wrote {out} — {len(content):,} bytes, {words:,} words")
    return 0


def _find_lang_dir(start: Path) -> Path | None:
    for parent in start.parents:
        candidate = parent / "references" / "languages"
        if candidate.is_dir():
            return candidate
    return None


if __name__ == "__main__":
    sys.exit(main())
