"""MasterCode Owl isolated repository scanner.

Security properties:
- only HTTPS GitHub/GitLab repositories are accepted;
- partial clone + tree metadata inspection avoids eagerly downloading every blob;
- only bounded source/configuration blobs are materialized;
- checked-out repository code, build scripts and package hooks are never executed;
- analyzers are optional, independently timed, and always report explicit status;
- findings are leads for human review, not confirmed vulnerabilities;
- triage records require a written rationale and never silently delete findings.
"""
from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
import hashlib
import json
import os
import re
import shutil
import sqlite3
import tempfile
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Literal, Optional
from urllib.parse import urlparse

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

APP_VERSION = "0.4.0"
GIB = 1024 ** 3
TOKEN = os.getenv("RUNNER_TOKEN", "")
STATE_DB = Path(os.getenv("STATE_DB", "/data/mastercode_owl.sqlite3"))
MAX_TREE_ENTRIES = int(os.getenv("MAX_TREE_ENTRIES", "500000"))
MAX_TREE_OUTPUT_BYTES = int(os.getenv("MAX_TREE_OUTPUT_BYTES", str(128 * 1024 * 1024)))
MAX_QUEUED_SCANS = int(os.getenv("MAX_QUEUED_SCANS", "10"))
SCAN_CONCURRENCY = max(1, int(os.getenv("SCAN_CONCURRENCY", "1")))
MAX_FILE_BYTES = int(os.getenv("MAX_FILE_BYTES", str(50 * 1024 * 1024)))
MAX_REPORT_BYTES = int(os.getenv("MAX_REPORT_BYTES", str(128 * 1024 * 1024)))
MAX_SHARD_BYTES = int(os.getenv("MAX_SHARD_BYTES", str(512 * 1024 * 1024)))
MAX_SHARD_FILES = int(os.getenv("MAX_SHARD_FILES", "10000"))
DEFAULT_MAX_SOURCE_BYTES = int(os.getenv("MAX_SOURCE_BYTES", str(20 * GIB)))
SCAN_TIMEOUT = int(os.getenv("SCAN_TIMEOUT", "3600"))
CLONE_TIMEOUT = int(os.getenv("CLONE_TIMEOUT", "1800"))
IGNORE_DIRS = {
    ".git", "node_modules", "vendor", "target", "dist", "build", ".venv", "venv",
    "__pycache__", ".next", "coverage", "out", "Pods", "DerivedData", ".gradle",
    ".terraform", "bower_components", "site-packages", ".idea", ".cache",
}
BINARY_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz", ".7z",
    ".rar", ".mp4", ".mov", ".mp3", ".wav", ".woff", ".woff2", ".ttf", ".otf",
    ".exe", ".dll", ".so", ".dylib", ".class", ".jar", ".war", ".wasm", ".pyc",
    ".o", ".a", ".bin", ".db", ".sqlite", ".psd", ".ai", ".sketch", ".blend",
}
EXTENSIONS = {
    ".rs":"Rust", ".py":"Python", ".js":"JavaScript", ".mjs":"JavaScript", ".cjs":"JavaScript", ".jsx":"JavaScript",
    ".ts":"TypeScript", ".tsx":"TypeScript", ".go":"Go", ".java":"Java", ".kt":"Kotlin", ".kts":"Kotlin",
    ".c":"C", ".h":"C/C++", ".cc":"C++", ".cpp":"C++", ".cxx":"C++", ".hpp":"C++", ".cs":"C#", ".fs":"F#",
    ".php":"PHP", ".rb":"Ruby", ".swift":"Swift", ".m":"Objective-C", ".scala":"Scala", ".clj":"Clojure",
    ".ex":"Elixir", ".exs":"Elixir", ".erl":"Erlang", ".hs":"Haskell", ".ml":"OCaml", ".lua":"Lua", ".pl":"Perl",
    ".r":"R", ".jl":"Julia", ".dart":"Dart", ".html":"HTML", ".htm":"HTML", ".css":"CSS", ".scss":"CSS",
    ".sql":"SQL", ".v":"V / Verilog", ".sh":"Shell", ".bash":"Shell", ".ps1":"PowerShell", ".yaml":"YAML", ".yml":"YAML", ".json":"JSON",
    ".toml":"TOML", ".xml":"XML", ".sol":"Solidity", ".move":"Move", ".graphql":"GraphQL", ".proto":"Protobuf",
    ".tf":"Terraform", ".jsonnet":"Jsonnet", ".sv":"SystemVerilog", ".f":"Fortran", ".for":"Fortran", ".f90":"Fortran", ".f95":"Fortran", ".f03":"Fortran",
    ".cbl":"COBOL", ".cob":"COBOL", ".cpy":"COBOL", ".adb":"Ada", ".ads":"Ada", ".asm":"Assembly", ".s":"Assembly", ".zig":"Zig", ".nim":"Nim", ".nims":"Nim", ".cr":"Crystal",
    ".groovy":"Groovy", ".gvy":"Groovy", ".gy":"Groovy", ".gsh":"Groovy", ".d":"D", ".odin":"Odin", ".abap":"ABAP", ".pls":"PL/SQL", ".plsql":"PL/SQL", ".qs":"Q#", ".vh":"Verilog", ".cls":"Apex", ".trigger":"Apex", ".rego":"Rego",
}
MANIFESTS = {
    "Cargo.toml":"Rust", "Cargo.lock":"Rust lockfile", "pyproject.toml":"Python", "requirements.txt":"Python", "poetry.lock":"Python lockfile", "Pipfile":"Python", "Pipfile.lock":"Python lockfile",
    "package.json":"JavaScript/TypeScript", "package-lock.json":"Node lockfile", "pnpm-lock.yaml":"Node lockfile", "yarn.lock":"Node lockfile", "go.mod":"Go", "go.sum":"Go lockfile",
    "pom.xml":"Java/Maven", "build.gradle":"JVM/Gradle", "build.gradle.kts":"Kotlin/Gradle", "composer.json":"PHP", "composer.lock":"PHP lockfile", "Gemfile":"Ruby", "Gemfile.lock":"Ruby lockfile",
    "Package.swift":"Swift", "pubspec.yaml":"Dart/Flutter", "mix.exs":"Elixir", "rebar.config":"Erlang", "CMakeLists.txt":"C/C++", "Makefile":"Native build", "Dockerfile":"Container",
    "docker-compose.yml":"Container orchestration", "terraform.tf":"Terraform", "requirements-dev.txt":"Python", "uv.lock":"Python lockfile", "bun.lockb":"Bun lockfile", "bun.lock":"Bun lockfile",
}
TEXT_SPECIAL_NAMES = set(MANIFESTS) | {"Dockerfile", ".gitleaks.toml", ".semgrepignore", ".gitignore", ".dockerignore", "Makefile", "Justfile"}

@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Queue rows survive process restarts in SQLite. Jobs interrupted mid-scan
    # are restarted from the beginning; shard-level checkpoints are a later
    # distributed-worker enhancement, not falsely presented as implemented.
    with db_connect() as con:
        rows = con.execute("SELECT job_id,body_json FROM scan_jobs WHERE status IN ('queued','running') ORDER BY created_at").fetchall()
        con.execute("UPDATE scan_jobs SET status='queued',stage='recovered-after-restart',progress=0,updated_at=? WHERE status IN ('queued','running')", (utc_now(),))
    for row in rows:
        try:
            schedule_job(row['job_id'], ScanRequest.model_validate_json(row['body_json']))
        except Exception:
            with db_connect() as con:
                con.execute("UPDATE scan_jobs SET status='failed',stage='recovery-failed',error='Stored scan request could not be reloaded.',updated_at=? WHERE job_id=?", (utc_now(), row['job_id']))
    yield


app = FastAPI(title="MasterCode Owl Analysis Runner", version=APP_VERSION, lifespan=lifespan)
scan_semaphore = asyncio.Semaphore(SCAN_CONCURRENCY)
background_tasks: set[asyncio.Task] = set()

class ScanRequest(BaseModel):
    repo_url: str = Field(min_length=12, max_length=500)
    branch: Optional[str] = Field(default=None, max_length=120)
    profile: Literal["quick", "standard", "deep"] = "standard"
    max_source_bytes: Optional[int] = Field(default=None, ge=10 * 1024 * 1024, le=20 * GIB)

class TriageRequest(BaseModel):
    fingerprint: str = Field(min_length=32, max_length=64)
    verdict: Literal["needs-review", "false-positive", "accepted-risk", "confirmed"]
    rationale: str = Field(min_length=20, max_length=1500)
    expires_at: Optional[str] = Field(default=None, max_length=10)

PROFILE_BUDGETS = {"quick": 250 * 1024 * 1024, "standard": 2 * GIB, "deep": 20 * GIB}


def source_budget_for(profile: str, requested: Optional[int] = None) -> int:
    # A custom cap can reduce a profile's budget, never silently increase it.
    return min(PROFILE_BUDGETS[profile], requested or PROFILE_BUDGETS[profile], DEFAULT_MAX_SOURCE_BYTES)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def db_connect() -> sqlite3.Connection:
    STATE_DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(STATE_DB, timeout=30)
    con.row_factory = sqlite3.Row
    return con


def init_db() -> None:
    with db_connect() as con:
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("""CREATE TABLE IF NOT EXISTS scan_jobs (
            job_id TEXT PRIMARY KEY, status TEXT NOT NULL, stage TEXT NOT NULL,
            progress INTEGER NOT NULL, body_json TEXT NOT NULL, report_json TEXT,
            error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS finding_triage (
            fingerprint TEXT PRIMARY KEY, verdict TEXT NOT NULL, rationale TEXT NOT NULL,
            expires_at TEXT, updated_at TEXT NOT NULL
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS finding_triage_history (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT, fingerprint TEXT NOT NULL,
            verdict TEXT NOT NULL, rationale TEXT NOT NULL, expires_at TEXT,
            created_at TEXT NOT NULL
        )""")
        con.execute("CREATE INDEX IF NOT EXISTS idx_triage_history_fingerprint ON finding_triage_history(fingerprint,event_id)")


init_db()


def auth(authorization: Optional[str]) -> None:
    if not TOKEN:
        raise HTTPException(status_code=503, detail="Runner is not configured: set RUNNER_TOKEN")
    if authorization != f"Bearer {TOKEN}":
        raise HTTPException(status_code=401, detail="Invalid runner token")


def validate_repo_url(url: str) -> str:
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname
        port = parsed.port  # Access can raise ValueError for malformed ports.
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Repository URL is malformed")
    if parsed.scheme != "https" or hostname not in {"github.com", "gitlab.com"}:
        raise HTTPException(status_code=400, detail="Only HTTPS GitHub or GitLab public repositories are accepted")
    if parsed.username or parsed.password or port:
        raise HTTPException(status_code=400, detail="Credentials and custom ports are not accepted in repository URLs")
    if parsed.query or parsed.fragment:
        raise HTTPException(status_code=400, detail="Query strings and fragments are not accepted in repository URLs")
    parts = [p for p in parsed.path.strip("/").split("/") if p]
    if len(parts) != 2 or any(p in {".", ".."} for p in parts):
        raise HTTPException(status_code=400, detail="Expected a repository root URL like https://github.com/owner/name")
    owner, repo = parts[0], parts[1].removesuffix(".git")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", owner) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", repo):
        raise HTTPException(status_code=400, detail="Unsupported repository path")
    # GitLab nested groups are intentionally not accepted in this first public-repo adapter.
    return f"https://{hostname}/{owner}/{repo}.git"


def safe_relative_path(raw: str) -> Optional[PurePosixPath]:
    if "\\" in raw or "\x00" in raw:
        return None
    p = PurePosixPath(raw)
    if p.is_absolute() or not p.parts or any(part in {"", ".", ".."} for part in p.parts):
        return None
    if any(part in IGNORE_DIRS for part in p.parts[:-1]):
        return None
    return p


def is_scan_candidate(path: PurePosixPath) -> bool:
    name = path.name
    suffix = path.suffix.lower()
    if suffix in BINARY_SUFFIXES:
        return False
    if name in TEXT_SPECIAL_NAMES or name.endswith((".nimble", ".gpr", ".sln", ".csproj", ".fsproj")):
        return True
    return suffix in EXTENSIONS or suffix in {".lock", ".ini", ".cfg", ".conf", ".properties", ".env.example", ".md", ".rst"}


def parse_ls_tree(payload: bytes) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for record in payload.split(b"\0"):
        if not record or b"\t" not in record:
            continue
        meta, path_raw = record.split(b"\t", 1)
        parts = meta.split(b" ", 3)
        if len(parts) != 4:
            continue
        mode, kind, oid, size_raw = parts
        if kind != b"blob" or mode in {b"120000", b"160000"}:
            continue
        try:
            size = int(size_raw)
            # Reject non-UTF-8 names rather than silently changing their paths.
            path = path_raw.decode("utf-8", "strict")
        except (ValueError, UnicodeDecodeError):
            continue
        safe = safe_relative_path(path)
        if safe is None:
            continue
        entries.append({"path": safe.as_posix(), "oid": oid.decode("ascii"), "bytes": size})
    return entries


async def _read_capped(reader: asyncio.StreamReader, limit: int) -> bytes:
    """Drain a subprocess pipe fully while retaining only a bounded prefix."""
    chunks: list[bytes] = []
    retained = 0
    while True:
        chunk = await reader.read(64 * 1024)
        if not chunk:
            break
        if retained < limit:
            keep = chunk[: limit - retained]
            chunks.append(keep)
            retained += len(keep)
    return b"".join(chunks)


async def run_process(args: list[str], cwd: Optional[str] = None, timeout: int = SCAN_TIMEOUT,
                      stdout_limit: int = 12 * 1024 * 1024) -> tuple[int, str, str, int]:
    home = Path("/tmp/runner-home")
    home.mkdir(parents=True, exist_ok=True)
    env = {
        "PATH": os.getenv("PATH", "/usr/local/bin:/usr/bin:/bin"), "HOME": str(home),
        "TMPDIR": os.getenv("TMPDIR", "/work"),
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_ALLOW_PROTOCOL": "https",
        "LC_ALL": "C.UTF-8", "NO_COLOR": "1",
    }
    start = asyncio.get_running_loop().time()
    proc = await asyncio.create_subprocess_exec(*args, cwd=cwd, env=env,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    assert proc.stdout and proc.stderr
    stdout_task = asyncio.create_task(_read_capped(proc.stdout, stdout_limit))
    stderr_task = asyncio.create_task(_read_capped(proc.stderr, 2_000_000))
    try:
        await asyncio.wait_for(proc.wait(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        await asyncio.gather(stdout_task, stderr_task, return_exceptions=True)
        raise TimeoutError(f"Process exceeded {timeout} second time limit")
    stdout, stderr = await asyncio.gather(stdout_task, stderr_task)
    elapsed = int((asyncio.get_running_loop().time() - start) * 1000)
    # surrogateescape lets Git tree bytes round-trip exactly for path parsing.
    return proc.returncode, stdout.decode("utf-8", "surrogateescape"), stderr.decode("utf-8", "replace"), elapsed


async def materialize_blobs(repo: Path, selected: list[dict[str, Any]], destination: Path) -> tuple[int, int]:
    """Stream selected blobs from a partial clone without holding a large blob in memory."""
    if not selected:
        return 0, 0
    proc = await asyncio.create_subprocess_exec(
        "git", "-C", str(repo), "cat-file", "--batch",
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
    )
    materialized = 0
    bytes_written = 0
    completed = False
    try:
        for entry in selected:
            assert proc.stdin and proc.stdout
            proc.stdin.write((entry["oid"] + "\n").encode("ascii"))
            await proc.stdin.drain()
            header = await asyncio.wait_for(proc.stdout.readline(), timeout=CLONE_TIMEOUT)
            fields = header.strip().split()
            if len(fields) != 3 or fields[1] != b"blob":
                continue
            try:
                blob_size = int(fields[2])
            except ValueError:
                continue
            target_size = int(entry["bytes"])
            # Refuse inconsistent or oversized responses; the git tree metadata is the budget authority.
            if blob_size != target_size or blob_size > MAX_FILE_BYTES:
                remaining = blob_size
                while remaining > 0:
                    chunk = await proc.stdout.readexactly(min(1024 * 1024, remaining))
                    remaining -= len(chunk)
                await proc.stdout.readexactly(1)
                continue
            out_path = destination / entry["path"]
            out_path.parent.mkdir(parents=True, exist_ok=True)
            remaining = blob_size
            with out_path.open("wb") as handle:
                while remaining > 0:
                    chunk = await proc.stdout.readexactly(min(1024 * 1024, remaining))
                    handle.write(chunk)
                    remaining -= len(chunk)
                handle.flush()
            await proc.stdout.readexactly(1)  # cat-file record separator
            materialized += 1
            bytes_written += blob_size
        completed = True
    finally:
        if proc.stdin and not proc.stdin.is_closing():
            proc.stdin.close()
        if not completed and proc.returncode is None:
            proc.kill()
        try:
            await asyncio.wait_for(proc.wait(), timeout=30)
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()
    return materialized, bytes_written


def fingerprint_finding(rule_id: str, path: str, line: Optional[int], title: str) -> str:
    stable = "|".join([rule_id or "unknown", path or "", str(line or 0), re.sub(r"\s+", " ", title or "").strip().lower()])
    return hashlib.sha256(stable.encode("utf-8", "replace")).hexdigest()


def normalize_severity(value: Any) -> str:
    v = str(value or "medium").lower()
    if v in {"critical", "high", "medium", "low", "info"}:
        return v
    return {"error":"high", "warning":"medium", "note":"low", "unknown":"medium"}.get(v, "medium")


def make_finding(scanner: str, rule_id: str, severity: Any, title: str, message: str,
                 path: str = "", line: Optional[int] = None, confidence: str = "medium") -> dict[str, Any]:
    rule_id = str(rule_id or f"{scanner}.unknown")[:200]
    title = str(title or "Potential issue")[:300]
    safe_message = str(message or title)[:1200]
    finding = {
        "scanner": scanner, "rule_id": rule_id, "severity": normalize_severity(severity),
        "title": title, "message": safe_message, "path": str(path or "")[:1000],
        "line": int(line) if isinstance(line, (int, float)) and int(line) > 0 else None,
        "confidence": confidence if confidence in {"high", "medium", "low"} else "medium",
        "status": "needs-review",
        "review_note": "Scanner output is a lead, not proof. Verify the code path and exploitability.",
    }
    finding["fingerprint"] = fingerprint_finding(rule_id, finding["path"], finding["line"], title)
    return finding


def parse_semgrep(payload: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for row in payload.get("results", []) or []:
        extra = row.get("extra") or {}
        metadata = extra.get("metadata") or {}
        start = row.get("start") or {}
        out.append(make_finding("semgrep", row.get("check_id"), extra.get("severity"),
            metadata.get("shortDescription") or row.get("check_id"), extra.get("message"),
            row.get("path", ""), start.get("line"),
            "high" if str(metadata.get("confidence", "")).lower() == "high" else "medium"))
    return out


def parse_gitleaks(payload: Any) -> list[dict[str, Any]]:
    out = []
    for row in payload if isinstance(payload, list) else []:
        # Never include `Secret`, `Match`, or raw line content in stored/displayed report fields.
        out.append(make_finding("gitleaks", row.get("RuleID"), "critical", "Potential secret detected",
            "A credential-like pattern matched. The secret value is intentionally redacted; rotate it if confirmed.",
            row.get("File", ""), row.get("StartLine"), "high"))
    return out


def parse_trivy(payload: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for result in payload.get("Results", []) or []:
        target = result.get("Target", "")
        for key, scanner_name in [("Vulnerabilities", "trivy-vulnerability"), ("Misconfigurations", "trivy-misconfig"), ("Secrets", "trivy-secret"), ("Licenses", "trivy-license")]:
            for row in result.get(key, []) or []:
                rule = row.get("VulnerabilityID") or row.get("ID") or row.get("PkgName") or key
                title = row.get("Title") or row.get("Message") or row.get("PkgName") or str(rule)
                message = row.get("Description") or row.get("Message") or title
                # Secret values are omitted; titles/messages are also sanitized for secret scanner rows.
                if key == "Secrets":
                    title, message = "Potential secret detected", "A secret pattern matched. Value redacted; verify locally and rotate if confirmed."
                out.append(make_finding(scanner_name, rule, row.get("Severity"), title, message,
                    target, row.get("StartLine") or row.get("PrimaryURLLineNumber"), "medium"))
    return out


def parse_osv(payload: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for result in payload.get("results", []) or []:
        source = result.get("source") or {}
        path = source.get("path", "")
        for pkg in result.get("packages", []) or []:
            for vuln in pkg.get("vulnerabilities", []) or []:
                aliases = vuln.get("aliases") or []
                rule = vuln.get("id") or (aliases[0] if aliases else "OSV.UNKNOWN")
                out.append(make_finding("osv-scanner", rule, "high", vuln.get("summary") or rule,
                    vuln.get("details") or "Known dependency vulnerability reported by OSV-Scanner.", path, None, "high"))
    return out


def parse_checkov(payload: Any) -> list[dict[str, Any]]:
    out = []
    rows = payload if isinstance(payload, list) else [payload]
    for group in rows:
        for row in (group or {}).get("results", {}).get("failed_checks", []) or []:
            out.append(make_finding("checkov", row.get("check_id"), row.get("severity") or "medium",
                row.get("check_name") or row.get("check_id"), row.get("description") or row.get("check_name") or "Infrastructure policy check failed.",
                row.get("file_path", ""), row.get("file_line_range", [None])[0], "medium"))
    return out


def parse_bandit(payload: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for row in payload.get("results", []) or []:
        out.append(make_finding("bandit", row.get("test_id"), row.get("issue_severity"), row.get("test_name"),
            row.get("issue_text"), row.get("filename", ""), row.get("line_number"),
            "high" if str(row.get("issue_confidence", "")).upper() == "HIGH" else "medium"))
    return out


def parse_ruff(payload: Any) -> list[dict[str, Any]]:
    out = []
    for row in payload if isinstance(payload, list) else []:
        loc = row.get("location") or {}
        out.append(make_finding("ruff", row.get("code"), "low", row.get("message"), row.get("message"),
            row.get("filename", ""), (loc.get("row") or 0), "high"))
    return out


def parse_shellcheck(payload: Any) -> list[dict[str, Any]]:
    out = []
    for row in payload if isinstance(payload, list) else []:
        out.append(make_finding("shellcheck", f"SC{row.get('code', 'UNKNOWN')}", row.get("level", "medium"),
            row.get("message", "Shell script diagnostic"), row.get("message", "Shell script diagnostic"),
            row.get("file", ""), row.get("line"), "high"))
    return out


def apply_triage(findings: list[dict[str, Any]]) -> None:
    fingerprints = [f["fingerprint"] for f in findings]
    if not fingerprints:
        return
    now = datetime.now(timezone.utc).date().isoformat()
    with db_connect() as con:
        for finding in findings:
            row = con.execute("SELECT verdict,rationale,expires_at FROM finding_triage WHERE fingerprint=?", (finding["fingerprint"],)).fetchone()
            if row and (not row["expires_at"] or row["expires_at"] >= now):
                finding["status"] = row["verdict"]
                finding["triage_rationale"] = row["rationale"]
                finding["triage_expires_at"] = row["expires_at"]


def tool_status(name: str, status: str, detail: str, duration_ms: int = 0, findings_count: int = 0) -> dict[str, Any]:
    return {"name": name, "status": status, "detail": detail[:600], "duration_ms": duration_ms, "findings_count": findings_count}


async def run_analyzers(root: Path, rules_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    findings: list[dict[str, Any]] = []
    tools: list[dict[str, Any]] = []
    has_python = any(root.rglob("*.py"))
    has_workflows = (root / ".github" / "workflows").exists()
    has_iac = any(root.rglob("*.tf")) or any(root.rglob("Dockerfile")) or any(root.rglob("*.yaml"))
    has_manifests = any(p.is_file() and p.name in MANIFESTS for p in root.rglob("*"))

    async def run_json_tool(name: str, binary: str, args: list[str], parser, relevant: bool = True,
                            timeout: int = SCAN_TIMEOUT, report_path: Optional[Path] = None) -> None:
        exe = shutil.which(binary)
        if not exe:
            tools.append(tool_status(name, "not-installed", f"{binary} is not installed in this runner image."))
            return
        if not relevant:
            tools.append(tool_status(name, "skipped", "No matching project files were detected."))
            return
        cmd = [exe, *args]
        if report_path:
            try:
                report_path.unlink(missing_ok=True)
            except OSError:
                pass
            cmd = [str(x).replace("{report}", str(report_path)) for x in cmd]
        try:
            rc, stdout, stderr, ms = await run_process(cmd, timeout=timeout)
            if report_path and report_path.exists():
                report_size = report_path.stat().st_size
                if report_size > MAX_REPORT_BYTES:
                    raise ValueError(f"Analyzer report exceeded the {MAX_REPORT_BYTES}-byte report budget")
                raw = report_path.read_text(errors="replace")
            else:
                raw = stdout
            if not raw.strip():
                raise ValueError(f"{name} returned no parseable result (exit code {rc})")
            payload = json.loads(raw)
            parsed = parser(payload)
            findings.extend(parsed)
            status = "completed" if rc in (0, 1) else "error"
            detail = "Analyzer completed; findings need review." if status == "completed" else (stderr or f"Exit code {rc}")
            tools.append(tool_status(name, status, detail, ms, len(parsed)))
        except TimeoutError as exc:
            tools.append(tool_status(name, "timed-out", str(exc)))
        except (json.JSONDecodeError, OSError, ValueError, asyncio.IncompleteReadError) as exc:
            tools.append(tool_status(name, "error", f"Could not parse analyzer output: {exc}"))

    semgrep_rules = rules_path if rules_path.exists() else None
    if shutil.which("semgrep") and semgrep_rules:
        await run_json_tool("Semgrep SAST", "semgrep", ["scan", "--json", "--quiet", "--config", str(semgrep_rules), "--no-git-ignore", str(root)], parse_semgrep)
    else:
        tools.append(tool_status("Semgrep SAST", "not-installed" if not shutil.which("semgrep") else "not-configured", "Install Semgrep and ship the local rule pack to enable this scanner."))

    trivy_report = root.parent / "trivy-report.json"
    await run_json_tool("Trivy repo", "trivy", ["repo", "--quiet", "--format", "json", "--scanners", "vuln,misconfig,secret,license", "--output", "{report}", str(root)], parse_trivy, True, report_path=trivy_report)

    gitleaks_report = root.parent / "gitleaks-report.json"
    await run_json_tool("Gitleaks secrets", "gitleaks", ["dir", "--report-format", "json", "--report-path", "{report}", "--redact", str(root)], parse_gitleaks, True, report_path=gitleaks_report)

    await run_json_tool("OSV dependency scan", "osv-scanner", ["scan", "source", "-r", "--format", "json", str(root)], parse_osv, has_manifests, timeout=SCAN_TIMEOUT, report_path=None)

    await run_json_tool("Checkov IaC", "checkov", ["-d", str(root), "-o", "json"], parse_checkov, has_iac)
    await run_json_tool("Bandit Python SAST", "bandit", ["-r", str(root), "-f", "json"], parse_bandit, has_python)
    await run_json_tool("Ruff Python lint", "ruff", ["check", "--output-format", "json", str(root)], parse_ruff, has_python)

    shell_files = [str(p) for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".sh", ".bash"}][:2000]
    if shutil.which("shellcheck") and shell_files:
        rc, stdout, stderr, ms = await run_process([shutil.which("shellcheck"), "--format=json", *shell_files], timeout=SCAN_TIMEOUT)
        try:
            parsed = parse_shellcheck(json.loads(stdout or "[]"))
            findings.extend(parsed)
            tools.append(tool_status("ShellCheck", "completed" if rc in (0, 1) else "error", "Shell scripts statically checked.", ms, len(parsed)))
        except json.JSONDecodeError:
            tools.append(tool_status("ShellCheck", "error", (stderr or "Invalid JSON output")[-500:]))
    elif not shutil.which("shellcheck"):
        tools.append(tool_status("ShellCheck", "not-installed", "Install shellcheck to lint shell scripts."))
    else:
        tools.append(tool_status("ShellCheck", "skipped", "No shell scripts found in this shard."))

    # Workflow security tools are static-only and do not execute any workflow steps.
    if shutil.which("zizmor"):
        wf_dir = root / ".github" / "workflows"
        if has_workflows:
            rc, stdout, stderr, ms = await run_process([shutil.which("zizmor"), "--format", "sarif", str(wf_dir)], timeout=SCAN_TIMEOUT)
            try:
                payload = json.loads(stdout or "{}")
                for result in payload.get("runs", [{}])[0].get("results", []) or []:
                    loc = (((result.get("locations") or [{}])[0].get("physicalLocation") or {}))
                    region = loc.get("region") or {}
                    findings.append(make_finding("zizmor", result.get("ruleId"), "medium", result.get("message", {}).get("text"), result.get("message", {}).get("text"),
                        (loc.get("artifactLocation") or {}).get("uri", ""), region.get("startLine"), "medium"))
                tools.append(tool_status("zizmor workflow audit", "completed" if rc in (0, 1) else "error", "Workflow static audit completed; inspect each result.", ms, len(payload.get("runs", [{}])[0].get("results", []) or [])))
            except (json.JSONDecodeError, IndexError, AttributeError):
                tools.append(tool_status("zizmor workflow audit", "error", (stderr or "Invalid SARIF output")[-500:]))
        else:
            tools.append(tool_status("zizmor workflow audit", "skipped", "No .github/workflows directory."))
    else:
        tools.append(tool_status("zizmor workflow audit", "not-installed", "Install zizmor to inspect GitHub Actions workflow risks."))

    if shutil.which("actionlint"):
        wf_dir = root / ".github" / "workflows"
        if has_workflows:
            rc, stdout, stderr, ms = await run_process([shutil.which("actionlint"), "-oneline", str(wf_dir)], timeout=SCAN_TIMEOUT)
            rows = [line for line in stdout.splitlines() if line.strip()]
            for row in rows[:500]:
                match = re.match(r"(.+?):(\d+):\d+:\s*(.*)", row)
                if match:
                    findings.append(make_finding("actionlint", "GHA.SYNTAX", "medium", "Workflow syntax or expression issue", match.group(3), match.group(1), int(match.group(2)), "high"))
            tools.append(tool_status("actionlint", "completed" if rc in (0, 1) else "error", "GitHub Actions workflow lint completed.", ms, len(rows)))
        else:
            tools.append(tool_status("actionlint", "skipped", "No .github/workflows directory."))
    else:
        tools.append(tool_status("actionlint", "not-installed", "Install actionlint to validate workflow syntax."))

    # Deduplicate identical findings from overlapping analyzers without hiding tool provenance.
    dedup: dict[str, dict[str, Any]] = {}
    for finding in findings:
        key = finding["fingerprint"]
        if key in dedup:
            scanners = set(dedup[key].get("also_reported_by", []))
            scanners.add(finding["scanner"])
            dedup[key]["also_reported_by"] = sorted(scanners)
        else:
            dedup[key] = finding
    final = list(dedup.values())
    apply_triage(final)
    return final, tools


def get_job(job_id: str) -> Optional[dict[str, Any]]:
    with db_connect() as con:
        row = con.execute("SELECT * FROM scan_jobs WHERE job_id=?", (job_id,)).fetchone()
    if not row:
        return None
    result = dict(row)
    result["report"] = json.loads(result.pop("report_json")) if result.get("report_json") else None
    result["request"] = json.loads(result.pop("body_json"))
    return result


def update_job(job_id: str, status: str, stage: str, progress: int,
               report: Optional[dict[str, Any]] = None, error: Optional[str] = None) -> None:
    with db_connect() as con:
        con.execute("UPDATE scan_jobs SET status=?,stage=?,progress=?,report_json=?,error=?,updated_at=? WHERE job_id=?",
            (status, stage, progress, json.dumps(report) if report is not None else None, error, utc_now(), job_id))


async def scan_repository(job_id: str, body: ScanRequest) -> dict[str, Any]:
    clone_url = validate_repo_url(body.repo_url)
    if body.branch and (body.branch.startswith("-") or ".." in body.branch or "//" in body.branch or not re.fullmatch(r"[A-Za-z0-9._/-]{1,120}", body.branch)):
        raise HTTPException(status_code=400, detail="Branch contains unsupported characters")
    source_budget = source_budget_for(body.profile, body.max_source_bytes)

    update_job(job_id, "running", "partial-clone", 5)
    with tempfile.TemporaryDirectory(prefix="mastercode-owl-") as temp:
        temp_path = Path(temp)
        repo = temp_path / "git-metadata"
        root = temp_path / "workspace"
        root.mkdir()
        clone_args = ["git", "-c", "core.hooksPath=/dev/null", "-c", "protocol.file.allow=never", "clone", "--filter=blob:none", "--depth", "1", "--no-checkout", "--no-tags", "--single-branch"]
        if body.branch:
            clone_args += ["--branch", body.branch]
        clone_args += [clone_url, str(repo)]
        rc, out, err, clone_ms = await run_process(clone_args, timeout=CLONE_TIMEOUT)
        if rc != 0:
            raise HTTPException(status_code=422, detail=f"Could not fetch repository metadata. Confirm URL/branch/visibility. {((err or out)[-1200:])}")
        promisor_rc, promisor_value, _, _ = await run_process(["git", "-C", str(repo), "config", "--get", "remote.origin.promisor"], timeout=15)
        filter_rc, filter_value, _, _ = await run_process(["git", "-C", str(repo), "config", "--get", "remote.origin.partialclonefilter"], timeout=15)
        partial_clone_effective = promisor_rc == 0 and promisor_value.strip().lower() == "true" and filter_rc == 0 and filter_value.strip() == "blob:none"
        partial_clone_warning = "" if partial_clone_effective else "Remote did not confirm blob:none partial-clone filtering; Git may have fetched more data than expected."
        tree_rc, tree_out, tree_err, tree_ms = await run_process(["git", "-C", str(repo), "ls-tree", "-r", "-l", "-z", "HEAD"], timeout=CLONE_TIMEOUT, stdout_limit=MAX_TREE_OUTPUT_BYTES)
        if tree_rc != 0:
            raise HTTPException(status_code=422, detail=f"Could not inspect repository tree: {(tree_err or tree_out)[-1000:]}")
        if len(tree_out.encode("utf-8", "surrogateescape")) >= MAX_TREE_OUTPUT_BYTES:
            raise HTTPException(status_code=413, detail=f"Repository tree listing exceeded {MAX_TREE_OUTPUT_BYTES} bytes; use a smaller or partitioned repository scan.")
        all_entries = parse_ls_tree(tree_out.encode("utf-8", "surrogateescape"))
        if len(all_entries) > MAX_TREE_ENTRIES:
            raise HTTPException(status_code=413, detail=f"Repository has more than {MAX_TREE_ENTRIES} tree entries; raise MAX_TREE_ENTRIES or use CI runner shards.")

        counts = Counter()
        manifests = []
        selected: list[dict[str, Any]] = []
        skipped = Counter()
        repo_tree_bytes = 0
        selected_bytes = 0
        for entry in all_entries:
            repo_tree_bytes += entry["bytes"]
            path = PurePosixPath(entry["path"])
            name = path.name
            lang = "Dockerfile" if name == "Dockerfile" else EXTENSIONS.get(path.suffix.lower())
            if lang:
                counts[lang] += 1
            if name in MANIFESTS or name.endswith((".nimble", ".gpr", ".sln", ".csproj", ".fsproj")):
                manifests.append({"path": entry["path"], "type": MANIFESTS.get(name, "project manifest")})
            if not is_scan_candidate(path):
                skipped["binary-or-unrecognized"] += 1
                continue
            if entry["bytes"] > MAX_FILE_BYTES:
                skipped["file-over-limit"] += 1
                continue
            if selected_bytes + entry["bytes"] > source_budget:
                skipped["source-budget-exceeded"] += 1
                continue
            selected.append(entry)
            selected_bytes += entry["bytes"]
            if len(selected) >= MAX_TREE_ENTRIES:
                skipped["file-count-limit"] += 1
                break

        # Put project manifests and workflow/configuration files early so the first
        # shard includes project context. Remaining source files are streamed in
        # bounded shards; no single workspace needs the full 20 GB source budget.
        def priority(entry: dict[str, Any]) -> tuple[int, str]:
            p = PurePosixPath(entry["path"])
            return (0 if p.name in TEXT_SPECIAL_NAMES or p.name in MANIFESTS or ".github/workflows" in entry["path"] else 1, entry["path"])
        selected.sort(key=priority)
        shards: list[list[dict[str, Any]]] = []
        current: list[dict[str, Any]] = []
        current_bytes = 0
        for entry in selected:
            if current and (current_bytes + entry["bytes"] > MAX_SHARD_BYTES or len(current) >= MAX_SHARD_FILES):
                shards.append(current)
                current, current_bytes = [], 0
            current.append(entry)
            current_bytes += entry["bytes"]
        if current:
            shards.append(current)
        if not shards:
            shards = [[]]

        update_job(job_id, "running", "materializing-first-shard", 24)
        rules = Path(__file__).parent.parent / "rules" / "semgrep.yml"
        all_findings: list[dict[str, Any]] = []
        tool_aggregate: dict[str, dict[str, Any]] = {}
        materialized_count = 0
        materialized_bytes = 0
        for shard_index, shard in enumerate(shards, start=1):
            shard_root = temp_path / f"workspace-shard-{shard_index:05d}"
            shard_root.mkdir()
            count, byte_count = await materialize_blobs(repo, shard, shard_root)
            materialized_count += count
            materialized_bytes += byte_count
            progress = 24 + int((shard_index - 1) / max(1, len(shards)) * 65)
            update_job(job_id, "running", f"analyzing-shard-{shard_index}-of-{len(shards)}", progress)
            shard_findings, shard_tools = await run_analyzers(shard_root, rules)
            all_findings.extend(shard_findings)
            for tool in shard_tools:
                agg = tool_aggregate.setdefault(tool["name"], {"name": tool["name"], "status": "not-installed", "detail": "", "duration_ms": 0, "findings_count": 0, "runs": 0, "failures": 0, "successes": 0, "timed_out": 0})
                agg["runs"] += 1
                agg["duration_ms"] += int(tool.get("duration_ms", 0))
                agg["findings_count"] += int(tool.get("findings_count", 0))
                agg["detail"] = tool.get("detail", "")
                if tool["status"] in {"error", "timed-out"}:
                    agg["failures"] += 1
                    if tool["status"] == "timed-out":
                        agg["timed_out"] += 1
                elif tool["status"] == "completed":
                    agg["successes"] += 1
                elif tool["status"] == "skipped" and agg["status"] == "not-installed":
                    agg["status"] = "skipped"
            shutil.rmtree(shard_root, ignore_errors=True)

        # Deduplicate the same issue reported by overlapping tools or adjacent shards.
        dedup: dict[str, dict[str, Any]] = {}
        for finding in all_findings:
            key = finding["fingerprint"]
            if key in dedup:
                scanners = set(dedup[key].get("also_reported_by", []))
                scanners.add(finding["scanner"])
                dedup[key]["also_reported_by"] = sorted(scanners)
            else:
                dedup[key] = finding
        findings = list(dedup.values())
        apply_triage(findings)
        tools = []
        for agg in tool_aggregate.values():
            if agg["failures"]:
                agg["status"] = "partial" if agg["successes"] else ("timed-out" if agg["timed_out"] == agg["failures"] else "error")
            elif agg["successes"]:
                agg["status"] = "completed"
            agg["detail"] = f"{agg['detail']} Runs: {agg['runs']}; successful: {agg['successes']}; failed/timed out: {agg['failures']}."[:600]
            agg.pop("runs", None)
            agg.pop("failures", None)
            agg.pop("successes", None)
            agg.pop("timed_out", None)
            tools.append(agg)
        # The temporary clone is intentionally removed after the report is persisted.
        update_job(job_id, "running", "finalizing-report", 94)
        commit_rc, commit_sha, _, _ = await run_process(["git", "-C", str(repo), "rev-parse", "HEAD"], timeout=30)
        commit = commit_sha.strip() if commit_rc == 0 else "unresolved"
        summary = Counter(f["severity"] for f in findings)
        status_counts = Counter(t["status"] for t in tools)
        report = {
            "ok": True,
            "scan_id": job_id,
            "repository": body.repo_url,
            "branch": body.branch or "default branch",
            "commit_sha": commit,
            "profile": body.profile,
            "inventory": {
                "tree_entries": len(all_entries), "files_materialized": materialized_count,
                "source_bytes_materialized": materialized_bytes, "source_budget_bytes": source_budget,
                "repository_tree_bytes": repo_tree_bytes, "files_skipped": dict(skipped),
                "analysis_shards": len(shards), "max_shard_bytes": MAX_SHARD_BYTES,
                "partial_clone_requested": True,
                "partial_clone_effective": partial_clone_effective,
                "partial_clone_warning": partial_clone_warning,
            },
            "languages": [{"name": k, "files": v} for k, v in counts.most_common()],
            "manifests": manifests[:1000],
            "tools": tools,
            "tool_summary": dict(status_counts),
            "findings": findings[:10000],
            "summary": {"total": len(findings), "critical": summary["critical"], "high": summary["high"],
                        "medium": summary["medium"], "low": summary["low"],
                        "needs_review": sum(1 for f in findings if f["status"] == "needs-review"),
                        "false_positive_reviewed": sum(1 for f in findings if f["status"] == "false-positive"),
                        "confirmed_by_reviewer": sum(1 for f in findings if f["status"] == "confirmed")},
            "coverage": {
                "tree_inspection": "completed", "selected_source_analysis": "completed",
                "history_scan": "not-run", "build_and_tests": "not-run",
                "source_budget_reached": bool(skipped.get("source-budget-exceeded")),
                "scanner_failures": status_counts.get("error", 0) + status_counts.get("timed-out", 0),
            },
            "execution_policy": "Repository source, build scripts, tests, workflows and package install hooks were not executed. Only static scanners were invoked.",
            "quality_notice": "Findings require human verification. A scanner match is not a confirmed vulnerability; no findings do not prove the repository is safe.",
            "limitations": [
                "Only the selected commit tree was inspected; full Git history is not scanned by this runner.",
                "Cross-file whole-program reasoning can be weaker across separate shards; use CodeQL/compiler jobs for language-aware interprocedural analysis.",
                "Only scanners installed in this runner image can execute; every missing scanner is listed explicitly.",
                "Compiled-language semantic analysis requires CodeQL/compiler toolchains in GitHub Actions or a dedicated runner image.",
                "Large source trees may be capped by the selected profile and configured source-byte budget.",
            ],
            "timings_ms": {"clone_metadata": clone_ms, "tree_listing": tree_ms},
        }
        return report


async def run_job(job_id: str, body: ScanRequest) -> None:
    try:
        async with scan_semaphore:
            update_job(job_id, "running", "waiting-for-scan-capacity", 2)
            report = await scan_repository(job_id, body)
            update_job(job_id, "completed", "complete", 100, report=report)
    except HTTPException as exc:
        update_job(job_id, "failed", "failed", 100, error=str(exc.detail))
    except Exception as exc:
        # Do not leak stack traces, local paths, or environment details to the API response.
        update_job(job_id, "failed", "failed", 100, error=f"Scan failed safely: {type(exc).__name__}: {str(exc)[:400]}")


def schedule_job(job_id: str, body: ScanRequest) -> None:
    task = asyncio.create_task(run_job(job_id, body))
    background_tasks.add(task)
    task.add_done_callback(background_tasks.discard)


@app.get("/health")
def health():
    binaries = ["semgrep", "trivy", "gitleaks", "osv-scanner", "checkov", "bandit", "ruff", "shellcheck", "zizmor", "actionlint"]
    return {"ok": True, "service": "mastercode-owl-runner", "version": APP_VERSION,
            "partial_clone": True, "partial_clone_requested": True, "max_source_bytes": DEFAULT_MAX_SOURCE_BYTES,
            "max_tree_entries": MAX_TREE_ENTRIES, "max_tree_output_bytes": MAX_TREE_OUTPUT_BYTES,
            "max_queued_scans": MAX_QUEUED_SCANS, "scan_concurrency": SCAN_CONCURRENCY,
            "installed_scanners": {name: shutil.which(name) is not None for name in binaries}}


@app.post("/scan", status_code=202)
async def scan(body: ScanRequest, authorization: Optional[str] = Header(default=None)):
    auth(authorization)
    validate_repo_url(body.repo_url)
    job_id = str(uuid.uuid4())
    now = utc_now()
    with db_connect() as con:
        outstanding = con.execute("SELECT COUNT(*) FROM scan_jobs WHERE status IN ('queued','running')").fetchone()[0]
        if outstanding >= MAX_QUEUED_SCANS:
            raise HTTPException(status_code=429, detail="Scan queue is full. Retry after an active scan completes.")
        con.execute("INSERT INTO scan_jobs(job_id,status,stage,progress,body_json,created_at,updated_at) VALUES(?,?,?,?,?,?,?)",
                    (job_id, "queued", "queued", 0, body.model_dump_json(), now, now))
    schedule_job(job_id, body)
    return JSONResponse(status_code=202, content={"ok": True, "job_id": job_id, "status": "queued", "progress": 0,
        "message": "Scan queued. Poll the job endpoint for progress and results.", "poll_url": f"/jobs/{job_id}"})


@app.get("/jobs/{job_id}")
def scan_job(job_id: str, authorization: Optional[str] = Header(default=None)):
    auth(authorization)
    row = get_job(job_id)
    if not row:
        raise HTTPException(status_code=404, detail="Scan job not found")
    response = {"ok": row["status"] != "failed", "job_id": job_id, "status": row["status"],
        "stage": row["stage"], "progress": row["progress"], "created_at": row["created_at"], "updated_at": row["updated_at"]}
    if row["report"] is not None:
        response["report"] = row["report"]
    if row["error"]:
        response["error"] = row["error"]
    return response


@app.post("/triage")
def triage(body: TriageRequest, authorization: Optional[str] = Header(default=None)):
    auth(authorization)
    if not re.fullmatch(r"[0-9a-f]{64}", body.fingerprint):
        raise HTTPException(status_code=400, detail="Fingerprint must be a 64-character SHA-256 hex digest")
    if body.expires_at:
        try:
            datetime.strptime(body.expires_at, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=400, detail="expires_at must use YYYY-MM-DD")
    with db_connect() as con:
        now = utc_now()
        con.execute("INSERT INTO finding_triage_history(fingerprint,verdict,rationale,expires_at,created_at) VALUES(?,?,?,?,?)",
                    (body.fingerprint, body.verdict, body.rationale.strip(), body.expires_at, now))
        con.execute("INSERT INTO finding_triage(fingerprint,verdict,rationale,expires_at,updated_at) VALUES(?,?,?,?,?) "
                    "ON CONFLICT(fingerprint) DO UPDATE SET verdict=excluded.verdict,rationale=excluded.rationale,expires_at=excluded.expires_at,updated_at=excluded.updated_at",
                    (body.fingerprint, body.verdict, body.rationale.strip(), body.expires_at, now))
    return {"ok": True, "fingerprint": body.fingerprint, "verdict": body.verdict,
            "message": "Review saved in the audit history. The original finding remains visible."}


@app.get("/triage/{fingerprint}")
def triage_history(fingerprint: str, authorization: Optional[str] = Header(default=None)):
    auth(authorization)
    if not re.fullmatch(r"[0-9a-f]{64}", fingerprint):
        raise HTTPException(status_code=400, detail="Fingerprint must be a 64-character SHA-256 hex digest")
    with db_connect() as con:
        rows = con.execute("SELECT verdict,rationale,expires_at,created_at FROM finding_triage_history WHERE fingerprint=? ORDER BY event_id DESC LIMIT 100", (fingerprint,)).fetchall()
    return {"ok": True, "fingerprint": fingerprint, "events": [dict(row) for row in rows]}
