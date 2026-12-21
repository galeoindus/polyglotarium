#!/usr/bin/env python3
"""cm_mcp.py — a Model Context Protocol server for the Coding Master pack.

It speaks MCP over stdio (newline-delimited JSON-RPC 2.0) and exposes the pack to
a coding agent: the language references, the playbooks, the scanner, the Sutra
engine and a repo map. Standard library only, no network, nothing leaves the
machine.

    python3 cm_mcp.py            # speaks MCP on stdin/stdout

Register it with an MCP client, for example:

    {
      "mcpServers": {
        "polyglotarium": {
          "command": "python3",
          "args": ["/path/to/skills/coding-master/scripts/py/cm_mcp.py"]
        }
      }
    }

Diagnostics go to stderr; stdout carries protocol messages only.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = HERE.parent.parent
LANG_DIR = PACK / "references" / "languages"
CORE_DIR = PACK / "references" / "core"
RULES_DIR = PACK / "language" / "sutra" / "rules"
VERSION = "1.0.0"
PROTOCOL = "2024-11-05"

TOOLS = [
    {
        "name": "list_languages",
        "description": "List the 60 programming-language references in the pack.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "get_reference",
        "description": "Read a language reference, or one section of it. Sections: poster, snapshot, project structure, toolchain, idioms, top defects, debugging, error decoder, performance, security, review checklist.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "language": {"type": "string", "description": "slug, e.g. rust, python, csharp-dotnet"},
                "section": {"type": "string", "description": "optional section heading"},
            },
            "required": ["language"],
            "additionalProperties": False,
        },
    },
    {
        "name": "list_playbooks",
        "description": "List the cross-cutting playbooks (debugging, security, concurrency, APK analysis, and so on).",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "get_playbook",
        "description": "Read one playbook in full.",
        "inputSchema": {
            "type": "object",
            "properties": {"name": {"type": "string", "description": "e.g. debugging-playbook"}},
            "required": ["name"],
            "additionalProperties": False,
        },
    },
    {
        "name": "scan",
        "description": "Run the repository census and defect scan over a path. Returns findings with file, line, severity, hint and the pattern that matched.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "directory to scan"},
                "severity": {"type": "string", "enum": ["high", "med", "low"]},
                "diff": {"type": "string", "description": "optional git ref; only report changed lines"},
            },
            "required": ["path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "sutra",
        "description": "Run the 91 Sutra rules over a path and return findings with the message and the exact fix.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "directory to scan"},
                "fail_on": {"type": "string", "enum": ["high", "med", "low"]},
            },
            "required": ["path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "repo_map",
        "description": "Summarise a repository: file counts by extension, entry points, manifests and the largest directories.",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "directory to map"}},
            "required": ["path"],
            "additionalProperties": False,
        },
    },
]

SKIP = {".git", "node_modules", "target", "dist", "build", ".venv", "venv", "__pycache__", ".idea", "vendor"}


def tool_list_languages(_args: dict) -> str:
    names = sorted(p.stem for p in LANG_DIR.glob("*.md") if not p.stem.startswith("00-") and p.stem != "ALL-LANGUAGES")
    return "\n".join(names)


def _split_sections(text: str) -> dict[str, str]:
    parts: dict[str, str] = {}
    current = "intro"
    buf: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            parts[current] = "\n".join(buf).strip()
            current = line[3:].strip().lower()
            buf = [line]
        else:
            buf.append(line)
    parts[current] = "\n".join(buf).strip()
    return parts


def tool_get_reference(args: dict) -> str:
    slug = re.sub(r"[^a-z0-9-]", "", str(args.get("language", "")).lower())
    path = LANG_DIR / f"{slug}.md"
    if not path.exists():
        close = [p.stem for p in LANG_DIR.glob(f"{slug[:3]}*.md")][:5]
        return f"No reference for {slug!r}. Close matches: {', '.join(close) or 'none'}. Use list_languages."
    text = path.read_text(encoding="utf-8")
    section = str(args.get("section", "") or "").strip().lower()
    if not section:
        return text
    sections = _split_sections(text)
    for key, body in sections.items():
        if section in key:
            return body
    return f"No section {section!r} in {slug}. Sections: {', '.join(k for k in sections if k != 'intro')}."


def tool_list_playbooks(_args: dict) -> str:
    return "\n".join(sorted(p.stem for p in CORE_DIR.glob("*.md")))


def tool_get_playbook(args: dict) -> str:
    name = re.sub(r"[^a-z0-9-]", "", str(args.get("name", "")).lower())
    path = CORE_DIR / f"{name}.md"
    if not path.exists():
        return f"No playbook {name!r}. Use list_playbooks."
    return path.read_text(encoding="utf-8")


def _run(args: list[str]) -> str:
    proc = subprocess.run([sys.executable, *args], capture_output=True, text=True, timeout=240)
    if proc.returncode not in (0, 1):
        return f"tool failed ({proc.returncode}): {(proc.stderr or proc.stdout)[:800]}"
    return proc.stdout or proc.stderr


def tool_scan(args: dict) -> str:
    cmd = [str(HERE / "cm_scan.py"), str(args.get("path", ".")), "--format", "json", "--max-findings", "400"]
    if args.get("severity"):
        cmd += ["--severity", str(args["severity"])]
    if args.get("diff"):
        cmd += ["--diff", str(args["diff"])]
    out = _run(cmd)
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        return out[:4000]
    findings = data.get("findings", [])[:120]
    lines = [f"{data.get('total_files', 0)} files, {len(data.get('findings', []))} findings.", ""]
    for f in findings:
        lines.append(f"- [{f['severity']}] {f['file']}:{f['line']} — {f['hint']}")
    if len(data.get("findings", [])) > len(findings):
        lines.append(f"… {len(data['findings']) - len(findings)} more not shown.")
    return "\n".join(lines)


def tool_sutra(args: dict) -> str:
    rules = sorted(str(p) for p in RULES_DIR.glob("*.sutra"))
    cmd = [str(HERE / "sutra.py"), *rules, "--root", str(args.get("path", ".")), "--json"]
    if args.get("fail_on"):
        cmd += ["--fail-on", str(args["fail_on"])]
    out = _run(cmd)
    try:
        findings = json.loads(out)
    except json.JSONDecodeError:
        return out[:4000]
    lines = [f"{len(findings)} findings.", ""]
    for f in findings[:120]:
        lines.append(f"- [{f['severity']}] {f['rule']} {f['file']}:{f['line']} — {f['message']}")
        if f.get("fix"):
            lines.append(f"  fix: {f['fix']}")
    return "\n".join(lines)


def tool_repo_map(args: dict) -> str:
    root = Path(str(args.get("path", ".")))
    if not root.is_dir():
        return f"Not a directory: {root}"
    by_ext: dict[str, int] = {}
    dirs: dict[str, int] = {}
    entry, manifests = [], []
    total = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        for name in filenames:
            total += 1
            ext = name.rsplit(".", 1)[-1].lower() if "." in name else "(none)"
            by_ext[ext] = by_ext.get(ext, 0) + 1
            rel_dir = os.path.relpath(dirpath, root)
            dirs[rel_dir] = dirs.get(rel_dir, 0) + 1
            if name in ("main.py", "index.js", "main.go", "Main.java", "Cargo.toml", "package.json", "go.mod", "pom.xml", "build.gradle", "pyproject.toml", "Dockerfile"):
                manifests.append(os.path.join(rel_dir, name).lstrip("./"))
    top_ext = sorted(by_ext.items(), key=lambda kv: -kv[1])[:10]
    top_dirs = sorted(dirs.items(), key=lambda kv: -kv[1])[:10]
    lines = [f"{total} files under {root}", "", "By extension:"]
    lines += [f"- {e}: {c}" for e, c in top_ext]
    lines += ["", "Largest directories:"]
    lines += [f"- {d}: {c}" for d, c in top_dirs]
    if manifests:
        lines += ["", "Entry points and manifests:"]
        lines += [f"- {m}" for m in sorted(set(manifests))[:15]]
    return "\n".join(lines)


HANDLERS = {
    "list_languages": tool_list_languages,
    "get_reference": tool_get_reference,
    "list_playbooks": tool_list_playbooks,
    "get_playbook": tool_get_playbook,
    "scan": tool_scan,
    "sutra": tool_sutra,
    "repo_map": tool_repo_map,
}


def handle(msg: dict):
    method = msg.get("method")
    mid = msg.get("id")

    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": PROTOCOL,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "polyglotarium-coding-master", "version": VERSION},
        }}
    if method in ("notifications/initialized", "notifications/cancelled"):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params") or {}
        name = params.get("name")
        fn = HANDLERS.get(name)
        if fn is None:
            return {"jsonrpc": "2.0", "id": mid,
                    "error": {"code": -32602, "message": f"unknown tool: {name}"}}
        try:
            text = fn(params.get("arguments") or {})
        except Exception as exc:  # a tool must never kill the server
            text = f"tool error: {type(exc).__name__}: {exc}"
        return {"jsonrpc": "2.0", "id": mid,
                "result": {"content": [{"type": "text", "text": text}], "isError": False}}
    if mid is None:
        return None
    return {"jsonrpc": "2.0", "id": mid,
            "error": {"code": -32601, "message": f"method not found: {method}"}}


def main() -> int:
    print(f"cm_mcp: {len(TOOLS)} tools, pack at {PACK}", file=sys.stderr)
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            print("cm_mcp: ignoring a line that is not JSON", file=sys.stderr)
            continue
        reply = handle(msg)
        if reply is not None:
            sys.stdout.write(json.dumps(reply) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
