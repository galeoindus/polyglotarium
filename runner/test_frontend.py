"""Guards for the static frontend and the new edge/API surface.

These tests are intentionally cheap and deterministic: they read files,
parse JSON and (when node is available) syntax-check the browser modules.
No network access, no builds, no timestamps.
"""

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

CSS_HREFS = ("/css/00-tokens.css", "/css/01-reset.css", "/css/02-layout.css", "/css/03-components.css", "/css/04-themes.css", "/css/05-refinement.css")

API_FUNCTIONS = (
    "functions/api/health.js",
    "functions/api/analyze.js",
    "functions/api/chat.js",
)


def _read(path: str) -> str:
    """Read a repo file, failing with a readable message when it is absent."""
    target = ROOT / path
    assert target.is_file(), f"{path} is missing"
    return target.read_text(encoding="utf-8")


def _exports(source: str, name: str) -> bool:
    """True when `source` exports `name` (function, const/let/var or export list)."""
    patterns = (
        rf"export\s+(?:async\s+)?function\s*\*?\s*{re.escape(name)}\b",
        rf"export\s+(?:const|let|var)\s+{re.escape(name)}\b",
        rf"export\s*\{{[^}}]*\b{re.escape(name)}\b[^}}]*\}}",
    )
    return any(re.search(p, source) for p in patterns)


def _has_element_id(html: str, element_id: str) -> bool:
    """True when some HTML tag carries id="<element_id>" (single or double quotes)."""
    pattern = rf"<[a-zA-Z][^>]*\bid=[\"']{re.escape(element_id)}[\"']"
    return re.search(pattern, html) is not None


def _script_tags(html: str):
    return re.findall(r"<script\b[^>]*>", html, flags=re.IGNORECASE)


def test_index_html_links_all_stylesheets():
    html = _read("public/index.html")
    for href in CSS_HREFS:
        assert href in html, f"public/index.html does not link {href}"
    for href in CSS_HREFS:
        assert (ROOT / "public" / href.lstrip("/")).is_file(), f"public{href} does not exist"


def test_index_html_loads_main_js_as_module():
    html = _read("public/index.html")
    module_scripts = [
        tag
        for tag in _script_tags(html)
        if re.search(r"\btype=[\"']module[\"']", tag) and re.search(r"\bsrc=[\"']/js/main\.js[\"']", tag)
    ]
    assert module_scripts, 'public/index.html must load /js/main.js with type="module"'
    assert (ROOT / "public/js/main.js").is_file(), "public/js/main.js is missing"


def test_index_html_has_theme_toggle_control():
    html = _read("public/index.html")
    assert _has_element_id(html, "theme-toggle"), 'public/index.html must contain a control with id="theme-toggle"'


def test_index_html_references_brand_assets():
    html = _read("public/index.html")
    assert "/assets/owl-logo.png" in html, "public/index.html must reference /assets/owl-logo.png"
    assert "/assets/favicon.png" in html, "public/index.html must reference /assets/favicon.png"


@pytest.mark.parametrize(
    "module_path, export_names",
    [
        ("public/js/theme.js", ("initTheme", "toggleTheme")),
        ("public/js/engine.js", ("analyzeSnippet",)),
    ],
)
def test_public_js_module_exists_and_exports_expected_symbols(module_path, export_names):
    source = _read(module_path)
    missing = [name for name in export_names if not _exports(source, name)]
    assert not missing, f"{module_path} does not export: {', '.join(missing)}"


@pytest.mark.parametrize("function_path", API_FUNCTIONS)
def test_api_function_modules_exist(function_path):
    target = ROOT / function_path
    assert target.is_file(), f"{function_path} is missing"
    assert target.stat().st_size > 0, f"{function_path} is empty"


@pytest.mark.parametrize(
    "knowledge_path, count_key, list_key, expected",
    [
        ("public/knowledge/language-pack-details.json", "count", "packs", 60),
        ("public/knowledge/language-packs-index.json", "count", "languages", 60),
        ("public/knowledge/defect-rules.json", "count", "rules", 94),
    ],
)
def test_compiled_knowledge_catalog_counts(knowledge_path, count_key, list_key, expected):
    data = json.loads(_read(knowledge_path))
    assert isinstance(data, dict), f"{knowledge_path} must contain a JSON object"
    assert data[count_key] == expected, f"{knowledge_path} count should be {expected}"
    assert len(data[list_key]) == expected, f"{knowledge_path} should list {expected} entries"


def test_compiled_knowledge_index_has_fourteen_documents():
    data = json.loads(_read("public/knowledge/index.json"))
    assert isinstance(data, dict), "public/knowledge/index.json must contain a JSON object"
    assert len(data["documents"]) == 14
    assert len({d["id"] for d in data["documents"]}) == 14, "index.json document ids must be unique"


def test_brand_lock_hashes_match_the_actual_images():
    lock = json.loads(_read("brand/brand-lock.json"))
    locked = {asset["path"]: asset for asset in lock["assets"]}
    assert set(locked) == {"public/assets/owl-logo.png", "public/assets/favicon.png"}
    for path, asset in locked.items():
        image = ROOT / path
        assert image.is_file(), f"{path} was removed - the brand lock forbids deleting it"
        assert hashlib.sha256(image.read_bytes()).hexdigest() == asset["sha256"], (
            f"{path} changed - it no longer matches brand/brand-lock.json"
        )
        assert image.stat().st_size == asset["bytes"], f"{path} size no longer matches brand/brand-lock.json"


def test_public_js_files_pass_node_syntax_check():
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed; skipping frontend syntax check")

    js_files = sorted((ROOT / "public/js").rglob("*.js"))
    assert js_files, "no JavaScript files found under public/js"

    failures = []
    for js_file in js_files:
        result = subprocess.run(
            [node, "--check", str(js_file)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if result.returncode != 0:
            relative = js_file.relative_to(ROOT).as_posix()
            failures.append(f"{relative}: {(result.stderr or result.stdout).strip()}")

    assert not failures, "node --check failed for:\n" + "\n".join(failures)


def test_repository_scanner_exposes_connection_state_and_disables_unavailable_scans():
    html = _read("public/index.html")
    for element_id in ("repo-connection-banner", "repo-connection-title", "repo-connection-detail", "repo-check-btn", "repo-runner-badge"):
        assert _has_element_id(html, element_id), f"Repository scanner is missing {element_id}"
    assert re.search(r'<button[^>]*id="repo-submit"[^>]*disabled', html), "Scan submission must start disabled until the runner health check passes"


def test_repository_health_reports_runner_configuration_without_exposing_secrets():
    source = _read("functions/api/health.js")
    assert "repository_scanner" in source
    assert "installed_scanners" in source
    assert "ANALYSIS_RUNNER_TOKEN" in source
    assert "Authorization: `Bearer ${token}`" in source
    assert "repositoryRunnerStatus" in source


def test_navigation_uses_a_validated_hash_route():
    source = _read("public/js/components/Header.js")
    assert "window.location.hash" in source
    assert "window.addEventListener('popstate'" in source
    assert "const VIEWS = new Set" in source
