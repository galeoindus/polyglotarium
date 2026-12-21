"""Polyglotarium tools — the hands of the agent.

Every tool is a plain function with a JSON schema, a risk level and a name the
model calls. Nothing here is clever: a tool reads, writes, searches or runs one
command, and it refuses to leave the workspace it was given.

Risk levels drive the policy, not the tool:

    read   — looks at the workspace
    write  — changes the workspace
    exec   — runs a process

The workspace root is resolved once, at construction, and every path a tool
touches is checked against it afterwards.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

MAX_OUTPUT = 40_000
SKIP_DIRS = {".git", "node_modules", "target", "dist", "build", ".venv", "venv",
             "__pycache__", ".idea", ".mypy_cache", ".pytest_cache", "vendor"}


class ToolError(Exception):
    """The tool refused or failed. The message is shown to the model as-is."""


@dataclass
class Tool:
    name: str
    description: str
    schema: dict
    risk: str
    handler: Callable[[dict], str]
    primary: str = ""          # the argument the policy rules match against
    meta: dict = field(default_factory=dict)

    def spec(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.schema,
        }

    def run(self, args: dict) -> str:
        return self.handler(args or {})


class Workspace:
    """A directory the agent may touch, and the guard that keeps it there."""

    def __init__(self, root: str | os.PathLike):
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise ToolError(f"workspace is not a directory: {self.root}")

    def resolve(self, raw: str) -> Path:
        if not isinstance(raw, str) or not raw.strip():
            raise ToolError("a path is required")
        candidate = Path(raw)
        target = (self.root / candidate).resolve() if not candidate.is_absolute() else candidate.resolve()
        try:
            target.relative_to(self.root)
        except ValueError:
            raise ToolError(
                f"refusing to touch {raw!r}: it is outside the workspace ({self.root})") from None
        return target

    def relative(self, path: Path) -> str:
        try:
            return str(path.relative_to(self.root))
        except ValueError:
            return str(path)


def _clip(text: str) -> str:
    if len(text) <= MAX_OUTPUT:
        return text
    return text[:MAX_OUTPUT] + f"\n… truncated ({len(text) - MAX_OUTPUT} more characters)"


def _iter_files(ws: Workspace, start: Path):
    for dirpath, dirnames, filenames in os.walk(start):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".git")]
        for name in filenames:
            yield Path(dirpath) / name


def build_tools(ws: Workspace, allow_exec: bool = True) -> list[Tool]:
    """The built-in set. `allow_exec` is a blunt switch for read-only sessions."""

    def read_file(args: dict) -> str:
        path = ws.resolve(args.get("path", ""))
        if not path.is_file():
            raise ToolError(f"no such file: {args.get('path')}")
        start = max(1, int(args.get("start") or 1))
        limit = int(args.get("limit") or 400)
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        chunk = lines[start - 1:start - 1 + limit]
        head = f"{ws.relative(path)} ({len(lines)} lines, showing {start}-{start + len(chunk) - 1})\n"
        return _clip(head + "\n".join(f"{i + start:>5}| {line}" for i, line in enumerate(chunk)))

    def write_file(args: dict) -> str:
        path = ws.resolve(args.get("path", ""))
        content = args.get("content")
        if not isinstance(content, str):
            raise ToolError("content must be a string")
        path.parent.mkdir(parents=True, exist_ok=True)
        existed = path.exists()
        path.write_text(content, encoding="utf-8")
        verb = "updated" if existed else "created"
        return f"{verb} {ws.relative(path)} ({len(content.splitlines())} lines)"

    def replace_in_file(args: dict) -> str:
        path = ws.resolve(args.get("path", ""))
        old = args.get("old")
        new = args.get("new")
        if not isinstance(old, str) or not isinstance(new, str) or not old:
            raise ToolError("old and new must be non-empty strings")
        if not path.is_file():
            raise ToolError(f"no such file: {args.get('path')}")
        text = path.read_text(encoding="utf-8")
        hits = text.count(old)
        if hits == 0:
            raise ToolError("the old text does not appear in the file; read it again before editing")
        if hits > 1 and not args.get("all"):
            raise ToolError(f"the old text appears {hits} times; pass all=true or use a longer anchor")
        path.write_text(text.replace(old, new) if args.get("all") else text.replace(old, new, 1),
                        encoding="utf-8")
        return f"replaced {hits if args.get('all') else 1} occurrence(s) in {ws.relative(path)}"

    def list_files(args: dict) -> str:
        pattern = args.get("pattern") or "*"
        start = ws.resolve(args.get("path") or ".")
        found = []
        for path in _iter_files(ws, start):
            if path.match(pattern) if pattern != "*" else True:
                found.append(ws.relative(path))
            if len(found) >= 400:
                found.append("… more files not shown")
                break
        return _clip("\n".join(found) if found else f"no files matching {pattern!r}")

    def search(args: dict) -> str:
        pattern = args.get("pattern")
        if not isinstance(pattern, str) or not pattern:
            raise ToolError("pattern is required")
        try:
            rx = re.compile(pattern)
        except re.error as exc:
            raise ToolError(f"bad regular expression: {exc}") from None
        start = ws.resolve(args.get("path") or ".")
        hits = []
        for path in _iter_files(ws, start):
            try:
                if path.stat().st_size > 2_000_000:
                    continue
                for n, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    if rx.search(line):
                        hits.append(f"{ws.relative(path)}:{n}: {line.strip()[:160]}")
                        if len(hits) >= 200:
                            break
            except OSError:
                continue
            if len(hits) >= 200:
                break
        return _clip("\n".join(hits) if hits else "no match")

    def run_command(args: dict) -> str:
        if not allow_exec:
            raise ToolError("this session is read-only; commands are disabled")
        command = args.get("command")
        if not isinstance(command, str) or not command.strip():
            raise ToolError("command is required")
        timeout = min(int(args.get("timeout") or 120), 600)
        try:
            proc = subprocess.run(
                shlex.split(command), cwd=ws.root, capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError:
            raise ToolError(f"command not found: {command.split()[0]}") from None
        except subprocess.TimeoutExpired:
            raise ToolError(f"command timed out after {timeout}s: {command}")
        out = (proc.stdout or "") + (("\n[stderr]\n" + proc.stderr) if proc.stderr else "")
        return _clip(f"exit {proc.returncode}\n{out.strip()}")

    tools = [
        Tool("read_file", "Read a text file, with line numbers. Use start and limit for long files.",
             {"type": "object", "properties": {"path": {"type": "string"},
                                               "start": {"type": "integer"},
                                               "limit": {"type": "integer"}},
              "required": ["path"]}, "read", read_file, primary="path"),
        Tool("write_file", "Create or overwrite a file with the given content.",
             {"type": "object", "properties": {"path": {"type": "string"},
                                               "content": {"type": "string"}},
              "required": ["path", "content"]}, "write", write_file, primary="path"),
        Tool("replace_in_file", "Replace an exact piece of text in a file. Fails if the anchor is missing or ambiguous.",
             {"type": "object", "properties": {"path": {"type": "string"}, "old": {"type": "string"},
                                               "new": {"type": "string"}, "all": {"type": "boolean"}},
              "required": ["path", "old", "new"]}, "write", replace_in_file, primary="path"),
        Tool("list_files", "List files under a directory, optionally filtered by a glob pattern.",
             {"type": "object", "properties": {"path": {"type": "string"}, "pattern": {"type": "string"}}},
             "read", list_files, primary="path"),
        Tool("search", "Search file contents with a regular expression. Returns file:line: text.",
             {"type": "object", "properties": {"pattern": {"type": "string"}, "path": {"type": "string"}},
              "required": ["pattern"]}, "read", search, primary="path"),
    ]
    if allow_exec:
        tools.append(Tool("run_command", "Run one shell command in the workspace and return its output.",
                          {"type": "object", "properties": {"command": {"type": "string"},
                                                            "timeout": {"type": "integer"}},
                           "required": ["command"]}, "exec", run_command, primary="command"))
    return tools


def tool_result(text: str, is_error: bool = False) -> str:
    """Tool output is always a string; the flag travels with it for the transcript."""
    return json.dumps({"ok": not is_error, "output": text}, ensure_ascii=False)
