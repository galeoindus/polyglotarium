import asyncio
import json
import os
import pathlib
import subprocess
import tempfile

import pytest

# The runner stores job state under /data in its container; tests use a
# throwaway directory so the suite also runs on machines without /data.
os.environ.setdefault(
    "STATE_DB",
    str(pathlib.Path(tempfile.mkdtemp(prefix="owl-runner-test-")) / "state.sqlite3"),
)

from fastapi.testclient import TestClient  # noqa: E402
import main  # noqa: E402


def test_health_reports_scanner_capabilities():
    response = TestClient(main.app).get("/health")
    payload = response.json()
    assert response.status_code == 200
    assert payload["service"] == "mastercode-owl-runner"
    assert payload["partial_clone_requested"] is True
    assert payload["max_source_bytes"] >= main.PROFILE_BUDGETS["standard"]
    assert "trivy" in payload["installed_scanners"]
    assert "gitleaks" in payload["installed_scanners"]


def test_repository_url_validation_accepts_known_hosts():
    assert main.validate_repo_url("https://github.com/octocat/Hello-World") == "https://github.com/octocat/Hello-World.git"
    assert main.validate_repo_url("https://gitlab.com/group/project.git") == "https://gitlab.com/group/project.git"


@pytest.mark.parametrize("url", [
    "http://github.com/org/repo",
    "https://github.com.evil.invalid/org/repo",
    "https://user:pass@github.com/org/repo",
    "https://github.com/../repo",
    "https://github.com:8443/org/repo",
    "https://github.com:badport/org/repo",
    "https://github.com/org/repo/tree/main",
    "https://github.com/org/repo?tab=readme",
    "https://github.com/org/repo#readme",
])
def test_repository_url_validation_rejects_unsafe_urls(url):
    with pytest.raises(Exception):
        main.validate_repo_url(url)


def test_ls_tree_parser_reads_paths_sizes_and_ignores_symlinks():
    raw = (
        b"100644 blob abcdef0123456789 123\tsrc/main.rs\0"
        b"100755 blob 0123456789abcdef 45\t.github/workflows/ci.yml\0"
        b"120000 blob 9999999999999999 9\tlinked-file\0"
    )
    rows = main.parse_ls_tree(raw)
    assert len(rows) == 2
    assert rows[0]["path"] == "src/main.rs"
    assert rows[0]["bytes"] == 123


def test_safe_path_rejects_parent_and_absolute_paths():
    assert main.safe_relative_path("src/lib.rs") is not None
    assert main.safe_relative_path("../../etc/passwd") is None
    assert main.safe_relative_path("/etc/passwd") is None
    assert main.safe_relative_path("src\\..\\escape.rs") is None


def test_candidate_filter_skips_binary_and_vendor_paths():
    assert main.is_scan_candidate(pathlib.PurePosixPath("src/main.rs"))
    assert not main.is_scan_candidate(pathlib.PurePosixPath("assets/logo.png"))
    assert main.safe_relative_path("vendor/pkg/main.go") is None


def test_finding_fingerprint_is_stable_and_rule_sensitive():
    a = main.fingerprint_finding("R1", "src/a.rs", 12, "Bad thing")
    b = main.fingerprint_finding("R1", "src/a.rs", 12, "Bad thing")
    c = main.fingerprint_finding("R2", "src/a.rs", 12, "Bad thing")
    assert a == b
    assert a != c
    assert len(a) == 64


def test_gitleaks_parser_never_includes_secret_value():
    rows = main.parse_gitleaks([{"RuleID": "generic-api-key", "Secret": "TOP_SECRET_VALUE", "Match": "token=TOP_SECRET_VALUE", "File": "a.py", "StartLine": 4}])
    assert len(rows) == 1
    serialized = json.dumps(rows)
    assert "TOP_SECRET_VALUE" not in serialized
    assert rows[0]["path"] == "a.py"
    assert rows[0]["severity"] == "critical"


def test_scan_requires_configured_runner_token(monkeypatch):
    monkeypatch.setattr(main, "TOKEN", "")
    response = TestClient(main.app).post("/scan", json={"repo_url": "https://github.com/octocat/Hello-World"})
    assert response.status_code == 503


def test_triage_requires_rationale_and_saves_review(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "TOKEN", "test-token")
    monkeypatch.setattr(main, "STATE_DB", tmp_path / "triage.sqlite3")
    main.init_db()
    fp = "a" * 64
    client = TestClient(main.app)
    short = client.post("/triage", headers={"Authorization": "Bearer test-token"}, json={"fingerprint": fp, "verdict": "false-positive", "rationale": "not an issue"})
    assert short.status_code == 422
    ok = client.post("/triage", headers={"Authorization": "Bearer test-token"}, json={"fingerprint": fp, "verdict": "false-positive", "rationale": "Reviewed: value is a documented non-secret test fixture."})
    assert ok.status_code == 200
    reopen = client.post("/triage", headers={"Authorization": "Bearer test-token"}, json={"fingerprint": fp, "verdict": "needs-review", "rationale": "Reopened: additional source context changed the original conclusion."})
    assert reopen.status_code == 200
    row = main.db_connect().execute("SELECT verdict,rationale FROM finding_triage WHERE fingerprint=?", (fp,)).fetchone()
    assert row["verdict"] == "needs-review"
    history = client.get(f"/triage/{fp}", headers={"Authorization": "Bearer test-token"})
    assert history.status_code == 200
    assert [event["verdict"] for event in history.json()["events"]] == ["needs-review", "false-positive"]


def test_source_budget_never_exceeds_selected_profile():
    assert main.source_budget_for("quick", 20 * main.GIB) == main.PROFILE_BUDGETS["quick"]
    assert main.source_budget_for("standard", 100 * 1024 * 1024) == 100 * 1024 * 1024
    assert main.source_budget_for("deep") <= 20 * main.GIB


def test_run_process_caps_retained_stdout_and_creates_home(tmp_path):
    code = "import os; print('X' * 200); print(os.path.isdir(os.environ['HOME']))"
    rc, stdout, _stderr, _ms = asyncio.run(main.run_process(
        [os.sys.executable, "-c", code], stdout_limit=50
    ))
    assert rc == 0
    assert len(stdout) <= 50
    assert "X" * 10 in stdout
    assert pathlib.Path("/tmp/runner-home").is_dir()


def test_materialize_blobs_streams_a_local_git_blob(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.email", "scan-test@example.invalid"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.name", "Scanner Test"], check=True)
    source = repo / "src" / "module.py"
    source.parent.mkdir()
    source.write_text("print('safe fixture')\n")
    subprocess.run(["git", "-C", str(repo), "add", "src/module.py"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "fixture"], check=True)
    oid = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD:src/module.py"], text=True).strip()
    entry = {"oid": oid, "path": "src/module.py", "bytes": source.stat().st_size}
    output = tmp_path / "materialized"
    output.mkdir()
    count, size = asyncio.run(main.materialize_blobs(repo, [entry], output))
    assert count == 1
    assert size == entry["bytes"]
    assert (output / "src/module.py").read_text() == source.read_text()


def test_scan_queue_rejects_overflow(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "TOKEN", "queue-token")
    monkeypatch.setattr(main, "STATE_DB", tmp_path / "queue.sqlite3")
    monkeypatch.setattr(main, "MAX_QUEUED_SCANS", 1)
    main.init_db()
    now = main.utc_now()
    with main.db_connect() as con:
        con.execute("INSERT INTO scan_jobs(job_id,status,stage,progress,body_json,created_at,updated_at) VALUES(?,?,?,?,?,?,?)",
                    ("queued-job", "queued", "queued", 0, "{}", now, now))
    response = TestClient(main.app).post("/scan", headers={"Authorization": "Bearer queue-token"},
        json={"repo_url": "https://github.com/octocat/Hello-World"})
    assert response.status_code == 429
