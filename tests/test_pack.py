"""Checks the skill pack and the site build.

Run with:  python3 -m unittest discover -s tests
"""

import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "coding-master")


class PackTest(unittest.TestCase):
    def test_entry_points_exist(self):
        for name in ["SKILL.md", "README.md", "manifest.json"]:
            self.assertTrue(os.path.exists(os.path.join(SKILL, name)), name)

    def test_every_language_in_the_manifest_has_a_reference(self):
        manifest = json.loads(Path(SKILL, "manifest.json").read_text(encoding="utf-8"))
        for lang in manifest["languages"]:
            path = os.path.join(SKILL, "references", "languages", f"{lang}.md")
            self.assertTrue(os.path.exists(path), f"missing reference for {lang}")

    def test_every_reference_opens_with_a_poster(self):
        base = os.path.join(SKILL, "references", "languages")
        for name in sorted(os.listdir(base)):
            if not name.endswith(".md") or name in ("00-language-index.md", "ALL-LANGUAGES.md"):
                continue
            with open(os.path.join(base, name), encoding="utf-8") as fh:
                text = fh.read()
            heads = re.findall(r"^##\s+(.+)$", text, re.M)
            self.assertTrue(heads, f"{name} has no sections")
            self.assertEqual(heads[0].strip().lower(), "poster", f"{name} does not open with a poster")
            rows = [l for l in text.splitlines() if l.strip().startswith("|")]
            self.assertGreaterEqual(len(rows), 10, f"{name} poster table looks empty")
            self.assertGreaterEqual(len(heads), 11, f"{name} is missing sections")


    def test_heading_index_ignores_fenced_code_examples(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        try:
            import build_site
            headings = build_site.h2s("## Real heading\n```md\n## Example heading\n```\n## Another heading")
            self.assertEqual(headings, ["Real heading", "Another heading"])
        finally:
            sys.path.pop(0)

    def test_generated_site_static_qa_passes(self):
        build = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_site.py")],
                               capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(build.returncode, 0, build.stdout + build.stderr)
        out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "qa_site.py")],
                             capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_scanner_findings_are_individually_triaged_across_all_roots(self):
        out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "audit_scanner.py")],
                             capture_output=True, text=True, cwd=ROOT, timeout=180)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        ledger = json.loads(Path(ROOT, "docs", "scanner-triage-7.10.0.json").read_text(encoding="utf-8"))
        self.assertEqual(ledger["summary"]["total"], len(ledger["findings"]))
        # A floor, not an exact count: the ledger grows whenever a reviewed
        # finding is added, and the fingerprint gate above is what stops an
        # unreviewed one from slipping in. Shrinking the ledger fails here.
        self.assertGreaterEqual(ledger["summary"]["total"], 300)
        self.assertEqual(set(ledger["scope"]), {"tools", "polyglotarium", ".github", "skills/coding-master/scripts"})
        self.assertTrue(all(row["id"] and row["rationale"] and row["disposition"] != "needs_manual_triage"
                            for row in ledger["findings"]))

    def test_seven_language_claim_and_manual_qa_records_are_present(self):
        claim = Path(ROOT, "docs", "seven-language-claim-audit-7.10.0.md").read_text(encoding="utf-8")
        manual = Path(ROOT, "docs", "manual-accessibility-visual-qa-7.10.0.md").read_text(encoding="utf-8")
        for marker in ["PY-01", "RS-01", "JT-01", "JA-01", "C-01", "CP-01", "DN-01"]:
            self.assertIn(marker, claim)
        self.assertIn("NOT RUN", manual)
        self.assertIn("WCAG 2.2", manual)

    def test_language_reference_audit_passes(self):
        out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "audit_language_refs.py")],
                             capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("60", out.stdout)

    def test_combined_language_reference_is_current(self):
        out = subprocess.run([sys.executable, os.path.join(SKILL, "scripts", "py", "cm_bundle.py"), "--check"],
                             capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_manifest_file_inventory_and_hashes_match(self):
        import hashlib
        manifest = json.loads(Path(SKILL, "manifest.json").read_text(encoding="utf-8"))
        entries = manifest["files"]
        self.assertEqual(manifest["counts"]["files"], len(entries) + 1)
        for entry in entries:
            path = Path(SKILL, entry["path"])
            self.assertTrue(path.is_file(), entry["path"])
            data = path.read_bytes()
            self.assertEqual(len(data), entry["bytes"], entry["path"])
            self.assertEqual(hashlib.sha256(data).hexdigest()[:16], entry["sha256"], entry["path"])

    def test_skill_and_eval_versions_match(self):
        manifest = json.loads(Path(SKILL, "manifest.json").read_text(encoding="utf-8"))
        evals = json.loads(Path(SKILL, "evals", "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["version"], evals["version"])
        self.assertEqual(manifest["version"], "2.3.0")
        self.assertGreaterEqual(len(evals["evals"]), 10)

    def test_playbooks_are_present(self):
        base = os.path.join(SKILL, "references", "core")
        self.assertGreaterEqual(len([f for f in os.listdir(base) if f.endswith(".md")]), 14)

    def test_sutra_rules_parse_and_every_rule_has_a_fix(self):
        base = os.path.join(SKILL, "language", "sutra", "rules")
        total = 0
        for name in sorted(os.listdir(base)):
            if not name.endswith(".sutra"):
                continue
            text = Path(base, name).read_text(encoding="utf-8")
            for block in re.finditer(r"rule\s+([A-Za-z0-9_]+)\s*\{(.*?)\n\}", text, re.S):
                total += 1
                self.assertIn("fix ", block.group(2), f"{name}:{block.group(1)} has no fix")
        self.assertEqual(total, 91)

    def test_every_rule_has_an_example(self):
        cases = json.loads(Path(SKILL, "language", "sutra", "tests", "cases.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(cases), 20)
        rules = sorted(str(p) for p in (SKILL / "language" / "sutra" / "rules").glob("*.sutra")) \
            if False else sorted(os.path.join(SKILL, "language", "sutra", "rules", n)
                                 for n in os.listdir(os.path.join(SKILL, "language", "sutra", "rules")) if n.endswith(".sutra"))
        out = subprocess.run([sys.executable, os.path.join(SKILL, "scripts", "py", "sutra.py"), *rules,
                              "--test", os.path.join(SKILL, "language", "sutra", "tests", "cases.json")],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_mcp_server_answers(self):
        script = os.path.join(SKILL, "scripts", "py", "cm_mcp.py")
        messages = "\n".join([
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
            json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                        "params": {"name": "get_reference", "arguments": {"language": "rust", "section": "debugging"}}}),
        ]) + "\n"
        out = subprocess.run([sys.executable, script], input=messages, capture_output=True, text=True, timeout=120)
        replies = [json.loads(l) for l in out.stdout.splitlines() if l.strip()]
        self.assertEqual(len(replies), 3, out.stdout + out.stderr)
        self.assertIn("protocolVersion", replies[0]["result"])
        names = [t["name"] for t in replies[1]["result"]["tools"]]
        self.assertIn("get_reference", names)
        self.assertIn("Debugging", replies[2]["result"]["content"][0]["text"])

    def test_no_natural_language_packs_remain(self):
        for name in ["packs", "data", "polyglot", "migrations"]:
            self.assertFalse(os.path.exists(os.path.join(ROOT, name)), name)


class BuildTest(unittest.TestCase):
    def test_site_builds(self):
        out = subprocess.run(["python3", os.path.join(ROOT, "tools", "build_site.py")],
                             capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(out.returncode, 0, out.stderr)
        dist = os.path.join(ROOT, "dist")
        manifest = json.loads(Path(SKILL, "manifest.json").read_text(encoding="utf-8"))
        for lang in manifest["languages"]:
            self.assertTrue(os.path.exists(os.path.join(dist, "languages", f"{lang}.html")), lang)
        for page in ["index.html", "sutra/index.html", "tools/index.html", "evals/index.html",
                     "docs/skill.html", "docs/roadmap.html", "docs/trust-model.html",
                     "docs/independent-design-notes.html", "docs/language-reference-policy.html",
                     "docs/review-7.9.0.html", "docs/security-scan-triage-7.9.0.html",
                     "docs/scanner-triage-7.10.0.html", "docs/seven-language-claim-audit-7.10.0.html",
                     "docs/manual-accessibility-visual-qa-7.10.0.html", "agent-rules.html",
                     "manifest.webmanifest", "sw.js", "assets/icon-192.png",
                     "playbooks/debugging-playbook.html"]:
            self.assertTrue(os.path.exists(os.path.join(dist, page)), page)
        palette = Path(dist, "index.html").read_text(encoding="utf-8")
        css = Path(dist, "assets", "style.css").read_text(encoding="utf-8")
        agent_page = Path(dist, "agent", "index.html").read_text(encoding="utf-8")
        self.assertIn('aria-modal="true"', palette)
        self.assertIn("focus-visible", css)
        self.assertIn("prefers-reduced-motion", css)
        self.assertIn("trust-model.html", agent_page)
