"""Compile language-packs/packs/*.json into the public/knowledge artifacts.

The per-language files under language-packs/packs/ are the single source of
truth. This script validates every pack against
schemas/language-pack.schema.json and writes the two files the browser reads:

  public/knowledge/language-pack-details.json  - full packs (modules, pitfalls)
  public/knowledge/language-packs-index.json   - small index for listings

Run it after editing any pack:

    python3 language-packs/build_catalog.py

The security workflow runs the same command and then
`git diff --exit-code public/knowledge/`, so a pack edit that was not compiled
fails the build.
"""
from __future__ import annotations

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schemas" / "language-pack.schema.json"
PACKS_DIR = ROOT / "language-packs" / "packs"
OUT_DIR = ROOT / "public" / "knowledge"
DETAILS_PATH = OUT_DIR / "language-pack-details.json"
INDEX_PATH = OUT_DIR / "language-packs-index.json"
CATALOG_VERSION = "2.0"


def _index_entry(pack: dict) -> dict:
    return {
        "id": pack["id"],
        "name": pack["name"],
        "version": pack["version"],
        "family": pack["family"],
        "extensions": pack["extensions"],
        "iconSvgId": pack["iconSvgId"],
        "paradigms": pack["paradigms"],
        "detailLevel": pack["detailLevel"],
        "coverage": pack["coverage"],
        "moduleCount": len(pack["modules"]),
        "ruleCount": len(pack["securityPitfalls"]),
    }


def build() -> int:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)

    all_packs: list[dict] = []
    index_entries: list[dict] = []
    seen_ids: set[str] = set()
    errors: list[str] = []

    for pack_file in sorted(PACKS_DIR.glob("*.json")):
        data = json.loads(pack_file.read_text(encoding="utf-8"))
        for error in validator.iter_errors(data):
            path = "/".join(str(p) for p in error.absolute_path) or "(root)"
            errors.append(f"{pack_file.name}: {path}: {error.message}")
        pack_id = data.get("id")
        if pack_id in seen_ids:
            errors.append(f"{pack_file.name}: duplicate pack id {pack_id!r}")
        if pack_file.stem != pack_id:
            errors.append(f"{pack_file.name}: file name must match the pack id {pack_id!r}")
        seen_ids.add(pack_id)
        all_packs.append(data)
        index_entries.append(_index_entry(data))

    if errors:
        raise SystemExit("Language pack validation failed:\n  " + "\n  ".join(errors))

    all_packs.sort(key=lambda p: p["id"])
    index_entries.sort(key=lambda p: p["id"])

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DETAILS_PATH.write_text(
        json.dumps(
            {"version": CATALOG_VERSION, "count": len(all_packs), "packs": all_packs},
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    INDEX_PATH.write_text(
        json.dumps(
            {"version": CATALOG_VERSION, "count": len(index_entries), "languages": index_entries},
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    deep = sum(1 for p in all_packs if p["detailLevel"] == "deep")
    print(f"Compiled {len(all_packs)} language packs ({deep} deep, {len(all_packs) - deep} catalog).")
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
