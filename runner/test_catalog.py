import hashlib
import json
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_language_packs_match_schema_and_have_unique_ids():
    schema = json.loads((ROOT / "schemas/language-pack.schema.json").read_text())
    validator = jsonschema.Draft202012Validator(schema)
    pack_files = sorted((ROOT / "language-packs/packs").glob("*.json"))
    assert len(pack_files) == 60
    ids = []
    for pack_file in pack_files:
        pack = json.loads(pack_file.read_text())
        errors = [e.message for e in validator.iter_errors(pack)]
        assert not errors, f"{pack_file.name}: {errors}"
        assert pack_file.stem == pack["id"]
        ids.append(pack["id"])
    assert len(ids) == len(set(ids))


def test_compiled_language_catalog_is_in_sync_with_packs():
    before = {
        p: (ROOT / p).read_text()
        for p in ("public/knowledge/language-pack-details.json", "public/knowledge/language-packs-index.json")
    }
    subprocess.run([sys.executable, str(ROOT / "language-packs/build_catalog.py")], check=True, cwd=ROOT)
    for path, old in before.items():
        assert (ROOT / path).read_text() == old, f"{path} is stale - run language-packs/build_catalog.py"


def test_language_catalog_shape():
    details = json.loads((ROOT / "public/knowledge/language-pack-details.json").read_text())
    assert details["count"] == 60
    assert len(details["packs"]) == 60
    deep = [p for p in details["packs"] if p["detailLevel"] == "deep"]
    assert len(deep) == 9
    for pack in deep:
        assert len(pack["modules"]) >= 4
        assert len(pack["securityPitfalls"]) >= 2
        for pitfall in pack["securityPitfalls"]:
            assert pitfall["cwe"].startswith("CWE-")
    index = json.loads((ROOT / "public/knowledge/language-packs-index.json").read_text())
    assert index["count"] == 60
    assert {entry["id"] for entry in index["languages"]} == {p["id"] for p in details["packs"]}


def test_defect_catalog_matches_schema_and_active_count():
    schema = json.loads((ROOT / "schemas/defect-rule.schema.json").read_text())
    catalog = json.loads((ROOT / "public/knowledge/defect-rules.json").read_text())
    assert catalog["count"] == 94
    ids = [r["id"] for r in catalog["rules"]]
    assert len(ids) == len(set(ids))
    for rule in catalog["rules"]:
        jsonschema.validate(rule, schema)
    active = [r for r in catalog["rules"] if r["implementation_status"] == "Rust Worker"]
    assert len(active) == 18


def test_knowledge_playbook_count():
    catalog = json.loads((ROOT / "public/knowledge/index.json").read_text())
    assert len(catalog["documents"]) == 14
    assert len({d["id"] for d in catalog["documents"]}) == 14


def test_brand_assets_are_locked():
    """The owl logo and favicon are immutable brand assets - see brand/brand-lock.json."""
    lock = json.loads((ROOT / "brand/brand-lock.json").read_text())
    assert {a["path"] for a in lock["assets"]} == {"public/assets/owl-logo.png", "public/assets/favicon.png"}
    for asset in lock["assets"]:
        path = ROOT / asset["path"]
        assert path.is_file(), f"{asset['path']} was removed - the brand lock forbids deleting it"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest == asset["sha256"], f"{asset['path']} changed - the owl logo and favicon are locked"
        assert path.stat().st_size == asset["bytes"]


@pytest.mark.parametrize("page", ["public/index.html"])
def test_brand_logo_is_referenced_by_the_page(page):
    html = (ROOT / page).read_text()
    assert "/assets/owl-logo.png" in html
    assert "/assets/favicon.png" in html
