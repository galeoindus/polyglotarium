import json
from pathlib import Path
from jsonschema import validate

ROOT = Path(__file__).resolve().parents[1]


def test_all_language_packs_match_schema_and_have_unique_ids():
    schema = json.loads((ROOT / "schemas/language-pack.schema.json").read_text())
    catalog = json.loads((ROOT / "language-packs/base.json").read_text())
    assert catalog["count"] == 60
    ids = [p["id"] for p in catalog["language_packs"]]
    assert len(ids) == len(set(ids))
    for pack in catalog["language_packs"]:
        validate(pack, schema)


def test_defect_catalog_matches_schema_and_active_count():
    schema = json.loads((ROOT / "schemas/defect-rule.schema.json").read_text())
    catalog = json.loads((ROOT / "public/knowledge/defect-rules.json").read_text())
    assert catalog["count"] == 94
    ids = [r["id"] for r in catalog["rules"]]
    assert len(ids) == len(set(ids))
    for rule in catalog["rules"]:
        validate(rule, schema)
    active = [r for r in catalog["rules"] if r["implementation_status"] == "Rust Worker"]
    assert len(active) == 18


def test_knowledge_playbook_count():
    catalog = json.loads((ROOT / "public/knowledge/index.json").read_text())
    assert len(catalog["documents"]) == 14
    assert len({d["id"] for d in catalog["documents"]}) == 14
