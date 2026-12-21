#!/usr/bin/env python3
"""Rewrite skills/coding-master/manifest.json from the files on disk.

    python3 tools/update_manifest.py           # update in place
    python3 tools/update_manifest.py --check   # exit 1 if the manifest is stale

The manifest records the size and a short SHA-256 of every file in the skill, so
a reader can tell whether the copy they have is the copy that was published. That
only works if the hashes are regenerated whenever a file changes, which is what
this script is for. Run it after editing any reference, then run tools/check.py.

Everything except `files`, `counts` and `languages` is left exactly as written by
hand: the version, the description and the tool list are editorial, not derived.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "coding-master"
MANIFEST = SKILL / "manifest.json"
SKIP_DIRS = {"__pycache__", ".git", "node_modules", "target"}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def walk() -> list[dict]:
    rows = []
    for path in sorted(SKILL.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        rel = path.relative_to(SKILL).as_posix()
        if rel == "manifest.json":
            continue
        data = path.read_bytes()
        rows.append({"path": rel, "bytes": len(data), "sha256": digest(data)})
    return rows


def words_in(text: str) -> int:
    return len([w for w in text.replace("\n", " ").split(" ") if w.strip()])


def count_words() -> int:
    total = 0
    for path in SKILL.rglob("*.md"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        try:
            total += words_in(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError):
            continue
    return total


def language_slugs() -> list[str]:
    base = SKILL / "references" / "languages"
    out = []
    for path in sorted(base.glob("*.md")):
        if path.name in ("00-language-index.md", "ALL-LANGUAGES.md"):
            continue
        out.append(path.stem)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report drift instead of writing")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rows = walk()
    langs = language_slugs()
    playbooks = len(list((SKILL / "references" / "core").glob("*.md")))
    words = count_words()

    fresh = dict(manifest)
    fresh["files"] = rows
    fresh["languages"] = langs
    fresh["counts"] = {
        "files": len(rows) + 1,
        "languages": len(langs),
        "core_playbooks": playbooks,
        "sutra_rules": manifest.get("counts", {}).get("sutra_rules", 0),
        "words": words,
    }

    stale = (
        manifest.get("files") != rows
        or manifest.get("languages") != langs
        or manifest.get("counts", {}).get("words") != words
    )

    if args.check:
        if stale:
            print("manifest.json is out of date — run: python3 tools/update_manifest.py")
            return 1
        print(f"manifest.json is current: {len(rows)} files, {len(langs)} languages, {words} words")
        return 0

    MANIFEST.write_text(json.dumps(fresh, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"manifest.json updated: {len(rows)} files, {len(langs)} languages, {words} words")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
