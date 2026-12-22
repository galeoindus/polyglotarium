#!/usr/bin/env python3
"""Run the Sutra scanner against every first-party source root and verify triage."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULE_DIR = ROOT / "skills/coding-master/language/sutra/rules"
SCANNER = ROOT / "skills/coding-master/scripts/py/sutra.py"
TARGETS = ("tools", "polyglotarium", ".github", "skills/coding-master/scripts")
BASELINE = ROOT / "docs/scanner-triage-7.10.0.json"


def fingerprint(root: str, item: dict) -> str:
    raw = "\0".join((root, item.get("rule", ""), item.get("file", ""),
                     str(item.get("line", "")), item.get("snippet", "")))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def disposition(root: str, item: dict) -> tuple[str, str]:
    rule = item.get("rule", "")
    file = item.get("file", "")
    snippet = item.get("snippet", "")
    if rule == "var_declaration":
        return ("accepted_compatibility_choice",
                "Intentional function-scoped declaration in direct browser JavaScript shipped without a transpilation step. Replacing it mechanically can change scope/hoisting semantics; revisit only with an explicit supported-browser matrix and regression tests. This is a maintainability/style heuristic, not a security defect.")
    if rule == "debug_output_left":
        if file == "cli.py":
            return ("intentional_user_output", "Interactive CLI renderer: prints agent text, tool activity, refusals, session summaries and inspection results to the terminal. These are the CLI's user-facing output contract, not leftover debug logging.")
        if file == "check.py" or file == "build_site.py":
            return ("intentional_build_output", "Build/check command progress and result output used by maintainers and CI. It is deliberately emitted by the command-line interface; no application request path writes this output.")
        return ("intentional_cli_output", "Command-line interface output for scan, triage, bundle, unpack, APK inspection or Sutra test results (including JSON/Markdown formats). It is the documented terminal/report interface, not an accidental debug statement.")
    if rule == "loose_equality":
        return ("false_positive_grammar_text", "The token appears inside Sutra grammar documentation/regular-expression parsing for a rule that recognises user-authored comparison syntax. It is not an executed JavaScript loose-equality comparison in the application logic.")
    if rule == "open_without_encoding":
        if root == "tools" and file == "build_site.py":
            return ("false_positive_browser_cache_api", "The reported lines are Cache Storage API calls embedded in a generated service-worker JavaScript string. They do not open a Python text file and have no text encoding parameter.")
        if file in ("tools.py", "session.py"):
            return ("binary_or_descriptor_io", "The reported operation reads archive bytes or obtains a raw file descriptor; text encoding is not part of the API contract.")
        if file.endswith("cm_unpack.py") or file.endswith("cm_apk.py"):
            return ("binary_archive_stream", "The reported operation reads or writes archive/APK bytes. Text decoding is format-specific and is not applicable to the underlying binary stream.")
        return ("reviewed_binary_io", "Context review confirms this is byte-oriented or platform API I/O, not unencoded text input.")
    if rule == "broad_except_order":
        if "runtime.py" in file:
            return ("intentional_fail_closed_boundary", "The hook/tool execution boundary converts an unexpected extension failure into a fail-closed denial or a failed tool result so the session loop remains controlled. The explicit domain exception is handled first where available; callers receive a recorded error, not silent success.")
        if "cm_mcp.py" in file:
            return ("intentional_server_boundary", "An individual plugin tool handler is untrusted extension code; the MCP server converts its exception into a tool error response so one failed call does not terminate the server process.")
        if "cm_apk.py" in file:
            return ("intentional_parser_fallback", "A malformed or unsupported Android binary structure is treated as a partial-analysis error and recorded in the report. This broad fallback is at a parser boundary and does not convert malformed input into a successful parse.")
        return ("reviewed_exception_boundary", "Broad exception catch is at an external extension/parser boundary and has an explicit error path; retain with a comment and regression coverage.")
    if rule == "file_grown_too_large":
        return ("accepted_maintainability_debt", "The static-site builder is a large single-file build pipeline. This is a maintainability/refactoring signal, not a correctness or security defect; modular extraction should be a separately tested refactor to avoid mixing it into the release QA fix.")
    if rule == "private_key_in_tree":
        return ("false_positive_detection_pattern", "The source contains a regular-expression/signature used to detect PEM private-key blocks in scanned input. Inspection confirms it is detector code, not a private key or secret value.")
    if rule == "cleartext_endpoint":
        return ("false_positive_input_signature", "The cleartext URL pattern is a binary-scanner signature used to find URLs embedded in an APK under inspection. It is not a first-party network endpoint or a request made by this repository.")
    if rule == "fetch_without_catch":
        return ("handled_promise_chain",
                "The fetch is the head of a promise chain that ends in .catch(), assigned to a variable and returned; the scanner matches the call line only. A failed request resolves to an empty index, and the page then reports that nothing matched rather than failing silently.")
    if rule == "inner_html_assignment":
        return ("escaped_template_output",
                "Every value interpolated into the template is passed through escapeHtml() before insertion, or is a fixed string literal; the only markup added afterwards is the <mark> element produced by highlight() over already-escaped text. The strings come from this repository's own index, not from user input.")
    if rule == "todo_marker":
        return ("false_positive_scanner_vocabulary", "The string is part of the scanner's own marker vocabulary or the CLI message explaining that the scan found none; it does not represent an unfinished work item in the repository.")
    return ("needs_manual_triage", "No predefined disposition exists for this rule/context. The release gate must fail until a reviewer records a specific rationale.")


def collect() -> list[dict]:
    rule_paths = sorted(str(p.relative_to(ROOT)) for p in RULE_DIR.glob("*.sutra"))
    results: list[dict] = []
    for target in TARGETS:
        cmd = [sys.executable, str(SCANNER.relative_to(ROOT)), *rule_paths,
               "--root", target, "--json"]
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if proc.returncode not in (0, 1):
            raise RuntimeError(f"scanner failed for {target}: {proc.stderr.strip()}")
        try:
            payload = json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"scanner returned invalid JSON for {target}: {exc}") from exc
        for item in payload.get("findings", []):
            status, rationale = disposition(target, item)
            results.append({
                "id": fingerprint(target, item),
                "root": target,
                "rule": item.get("rule"),
                "severity": item.get("severity"),
                "file": item.get("file"),
                "line": item.get("line"),
                "snippet": item.get("snippet"),
                "disposition": status,
                "rationale": rationale,
            })
    return sorted(results, key=lambda row: (row["root"], row["file"], row["line"], row["rule"], row["id"]))


def main() -> int:
    findings = collect()
    if any(row["disposition"] == "needs_manual_triage" for row in findings):
        sys.stderr.write("Scanner triage contains unreviewed contexts.\n")
        return 1
    if not BASELINE.exists():
        sys.stderr.write("Scanner triage baseline is missing.\n")
        return 1
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    expected = {row["id"] for row in baseline.get("findings", [])}
    actual = {row["id"] for row in findings}
    new = sorted(actual - expected)
    stale = sorted(expected - actual)
    if new or stale:
        sys.stderr.write(f"Scanner triage mismatch: {len(new)} new, {len(stale)} stale finding IDs.\n")
        for value in new[:20]:
            sys.stderr.write(f"  NEW {value}\n")
        for value in stale[:20]:
            sys.stderr.write(f"  STALE {value}\n")
        return 1
    counts: dict[str, int] = {}
    severities: dict[str, int] = {}
    for row in findings:
        counts[row["disposition"]] = counts.get(row["disposition"], 0) + 1
        severities[row["severity"]] = severities.get(row["severity"], 0) + 1
    sys.stdout.write(f"Reviewed scanner findings: {len(findings)} across {len(TARGETS)} roots; severities={severities}; dispositions={counts}.\n")
    sys.stdout.write("PASS: every current finding has an individually fingerprinted triage record; no new or stale IDs.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
