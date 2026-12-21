"""Local tools for the coding agent.

The workspace guard is a path boundary and an accidental-secret filter. It is
not a process sandbox: commands can still access whatever the OS user can access.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import signal
import subprocess
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from .safety import is_sensitive_path

MAX_OUTPUT = 40_000
MAX_READ_BYTES = 4_000_000
MAX_WRITE_BYTES = 8_000_000
MAX_SEARCH_PATTERN = 256
MAX_SEARCH_FILES = 2_000
SKIP_DIRS = {".git", "node_modules", "target", "dist", "build", ".venv", "venv",
             "__pycache__", ".idea", ".mypy_cache", ".pytest_cache", "vendor"}


class ToolError(Exception):
    """The tool refused or failed. The message is shown to the model as-is."""


def _validate_schema(value: Any, schema: dict, path: str = "arguments") -> None:
    """Validate the JSON-Schema subset used by built-in and remote tools."""
    if not isinstance(schema, dict):
        return
    expected = schema.get("type")
    checks = {
        "object": lambda x: isinstance(x, dict),
        "array": lambda x: isinstance(x, list),
        "string": lambda x: isinstance(x, str),
        "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
        "number": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool),
        "boolean": lambda x: isinstance(x, bool),
        "null": lambda x: x is None,
    }
    if expected in checks and not checks[expected](value):
        raise ToolError(f"{path} must be {expected}")
    if "enum" in schema and value not in schema["enum"]:
        raise ToolError(f"{path} must be one of the declared values")
    if isinstance(value, dict):
        missing = [key for key in schema.get("required", []) if key not in value]
        if missing:
            raise ToolError(f"{path} missing required field(s): {', '.join(map(str, missing))}")
        props = schema.get("properties") or {}
        if schema.get("additionalProperties") is False:
            extra = set(value) - set(props)
            if extra:
                raise ToolError(f"{path} has unsupported field(s): {', '.join(sorted(map(str, extra)))}")
        for key, child in props.items():
            if key in value:
                _validate_schema(value[key], child, f"{path}.{key}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0) or len(value) > schema.get("maxItems", 100_000):
            raise ToolError(f"{path} has an invalid number of items")
        if isinstance(schema.get("items"), dict):
            for index, child in enumerate(value):
                _validate_schema(child, schema["items"], f"{path}[{index}]")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", 10_000_000):
            raise ToolError(f"{path} has an invalid length")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        minimum, maximum = schema.get("minimum"), schema.get("maximum")
        if (minimum is not None and value < minimum) or (maximum is not None and value > maximum):
            if minimum is not None and maximum is not None:
                detail = f"between {minimum} and {maximum}"
            elif minimum is not None:
                detail = f"at least {minimum}"
            else:
                detail = f"at most {maximum}"
            raise ToolError(f"{path} must be {detail}")


@dataclass
class Tool:
    name: str
    description: str
    schema: dict
    risk: str
    handler: Callable[[dict], str]
    primary: str = ""
    meta: dict = field(default_factory=dict)

    def spec(self) -> dict:
        return {"name": self.name, "description": self.description, "input_schema": self.schema}

    def run(self, args: dict) -> str:
        if not isinstance(args, dict):
            raise ToolError("tool arguments must be a JSON object")
        _validate_schema(args, self.schema)
        return self.handler(args)


class Workspace:
    """A directory the agent may touch, and the guard that keeps it there."""

    def __init__(self, root: str | os.PathLike, allow_sensitive: bool = False):
        self.root = Path(root).resolve()
        self.allow_sensitive = bool(allow_sensitive)
        if not self.root.is_dir():
            raise ToolError(f"workspace is not a directory: {self.root}")

    def resolve(self, raw: str) -> Path:
        if not isinstance(raw, str) or not raw.strip():
            raise ToolError("a path is required")
        candidate = Path(raw)
        target = (self.root / candidate).resolve() if not candidate.is_absolute() else candidate.resolve()
        try:
            relative = target.relative_to(self.root)
        except ValueError:
            raise ToolError(f"refusing to touch {raw!r}: it is outside the workspace ({self.root})") from None
        if not self.allow_sensitive and is_sensitive_path(relative):
            raise ToolError(f"refusing to access a sensitive path: {raw!r}; pass allow_sensitive=True only when necessary")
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


def _bounded_capture(stream, cap: int) -> tuple[bytes, bool]:
    """Drain a child pipe fully while retaining only a bounded prefix."""
    parts: list[bytes] = []
    retained = 0
    truncated = False
    while True:
        chunk = stream.read(8192)
        if not chunk:
            break
        available = cap - retained
        if available > 0:
            piece = chunk[:available]
            parts.append(piece)
            retained += len(piece)
        if len(chunk) > available:
            truncated = True
    return b"".join(parts), truncated


def _iter_files(ws: Workspace, start: Path):
    visited = 0
    for dirpath, dirnames, filenames in os.walk(start, followlinks=False):
        parent = Path(dirpath)
        dirnames[:] = [d for d in dirnames
                       if d not in SKIP_DIRS and (ws.allow_sensitive or not is_sensitive_path(parent / d))]
        for name in filenames:
            path = parent / name
            if not ws.allow_sensitive and is_sensitive_path(path):
                continue
            yield path
            visited += 1
            if visited >= MAX_SEARCH_FILES:
                return


def build_tools(ws: Workspace, allow_exec: bool = True) -> list[Tool]:
    """Build the built-in tools. `allow_exec=False` disables process execution."""

    def read_file(args: dict) -> str:
        path = ws.resolve(args.get("path", ""))
        if not path.is_file():
            raise ToolError(f"no such file: {args.get('path')}")
        size = path.stat().st_size
        if size > MAX_READ_BYTES:
            raise ToolError(f"file is {size} bytes; maximum readable file size is {MAX_READ_BYTES} bytes")
        start = int(args.get("start", 1))
        limit = int(args.get("limit", 400))
        if start < 1 or not 1 <= limit <= 2_000:
            raise ToolError("start must be at least 1 and limit must be between 1 and 2000")
        with path.open("rb") as fh:
            raw = fh.read(MAX_READ_BYTES + 1)
        if len(raw) > MAX_READ_BYTES:
            raise ToolError(f"file grew beyond the {MAX_READ_BYTES}-byte read limit")
        lines = raw.decode("utf-8", errors="replace").splitlines()
        chunk = lines[start - 1:start - 1 + limit]
        shown_start = min(start, len(lines) + 1)
        head = f"{ws.relative(path)} ({len(lines)} lines, showing {shown_start}-{shown_start + len(chunk) - 1})\n"
        return _clip(head + "\n".join(f"{i + start:>5}| {line}" for i, line in enumerate(chunk)))

    def write_file(args: dict) -> str:
        path = ws.resolve(args.get("path", ""))
        content = args.get("content")
        if not isinstance(content, str):
            raise ToolError("content must be a string")
        if len(content.encode("utf-8")) > MAX_WRITE_BYTES:
            raise ToolError(f"content exceeds the {MAX_WRITE_BYTES}-byte write limit")
        path.parent.mkdir(parents=True, exist_ok=True)
        existed = path.exists()
        path.write_text(content, encoding="utf-8")
        return f"{'updated' if existed else 'created'} {ws.relative(path)} ({len(content.splitlines())} lines)"

    def replace_in_file(args: dict) -> str:
        path = ws.resolve(args.get("path", ""))
        old, new = args.get("old"), args.get("new")
        if not isinstance(old, str) or not isinstance(new, str) or not old:
            raise ToolError("old and new must be non-empty strings")
        if not path.is_file():
            raise ToolError(f"no such file: {args.get('path')}")
        if path.stat().st_size > MAX_WRITE_BYTES:
            raise ToolError(f"file exceeds the {MAX_WRITE_BYTES}-byte edit limit")
        text = path.read_text(encoding="utf-8")
        hits = text.count(old)
        if hits == 0:
            raise ToolError("the old text does not appear in the file; read it again before editing")
        if hits > 1 and not args.get("all"):
            raise ToolError(f"the old text appears {hits} times; pass all=true or use a longer anchor")
        updated = text.replace(old, new) if args.get("all") else text.replace(old, new, 1)
        if len(updated.encode("utf-8")) > MAX_WRITE_BYTES:
            raise ToolError(f"edited file would exceed the {MAX_WRITE_BYTES}-byte limit")
        path.write_text(updated, encoding="utf-8")
        return f"replaced {hits if args.get('all') else 1} occurrence(s) in {ws.relative(path)}"

    def list_files(args: dict) -> str:
        pattern = args.get("pattern") or "*"
        if len(pattern) > 256:
            raise ToolError("file glob may not exceed 256 characters")
        start = ws.resolve(args.get("path") or ".")
        if not start.is_dir():
            raise ToolError("list_files path must be a directory")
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
        if len(pattern) > MAX_SEARCH_PATTERN:
            raise ToolError(f"search pattern may not exceed {MAX_SEARCH_PATTERN} characters")
        try:
            rx = re.compile(pattern)
        except re.error as exc:
            raise ToolError(f"bad regular expression: {exc}") from None
        start = ws.resolve(args.get("path") or ".")
        if not start.is_dir():
            raise ToolError("search path must be a directory")
        hits = []
        for path in _iter_files(ws, start):
            try:
                if path.stat().st_size > 2_000_000:
                    continue
                with path.open(encoding="utf-8", errors="replace") as fh:
                    for n, line in enumerate(fh, 1):
                        if rx.search(line):
                            hits.append(f"{ws.relative(path)}:{n}: {line.strip()[:160]}")
                            if len(hits) >= 200:
                                break
            except (OSError, UnicodeError):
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
        try:
            timeout = int(args.get("timeout", 120))
        except (TypeError, ValueError):
            raise ToolError("timeout must be an integer between 1 and 600 seconds") from None
        if not 1 <= timeout <= 600:
            raise ToolError("timeout must be between 1 and 600 seconds")
        proc = None
        readers = []
        try:
            argv = shlex.split(command)
            if not argv:
                raise ToolError("command is required")
            proc = subprocess.Popen(
                argv, cwd=ws.root, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0,
                start_new_session=(os.name == "posix"),
            )
            captured: dict[str, tuple[bytes, bool]] = {}
            stream_limit = MAX_OUTPUT // 2 - 256
            readers = [
                threading.Thread(target=lambda: captured.__setitem__("stdout", _bounded_capture(proc.stdout, stream_limit)), daemon=True),
                threading.Thread(target=lambda: captured.__setitem__("stderr", _bounded_capture(proc.stderr, stream_limit)), daemon=True),
            ]
            for reader in readers:
                reader.start()

            def stop_process_group() -> None:
                if os.name == "posix":
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                elif proc.poll() is None:
                    proc.kill()

            try:
                returncode = proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                stop_process_group()
                proc.wait()
                for reader in readers:
                    reader.join(timeout=2)
                for stream in (proc.stdout, proc.stderr):
                    if stream and not stream.closed:
                        stream.close()
                raise ToolError(f"command timed out after {timeout}s: {command}") from None
            for reader in readers:
                reader.join(timeout=2)
            # A command that daemonises a child must not leave orphaned pipes
            # keeping the output readers alive after the command itself exits.
            if any(reader.is_alive() for reader in readers):
                stop_process_group()
                for reader in readers:
                    reader.join(timeout=1)
            for stream in (proc.stdout, proc.stderr):
                if stream and not stream.closed:
                    stream.close()
            stdout, out_cut = captured.get("stdout", (b"", False))
            stderr, err_cut = captured.get("stderr", (b"", False))
            out = stdout.decode("utf-8", errors="replace")
            err = stderr.decode("utf-8", errors="replace")
            if out_cut:
                out += "\n[stdout truncated at output limit]"
            if err_cut:
                err += "\n[stderr truncated at output limit]"
        except FileNotFoundError:
            raise ToolError(f"command not found: {argv[0] if 'argv' in locals() and argv else command.split()[0]}") from None
        except ValueError as exc:
            raise ToolError(f"invalid command: {exc}") from None
        combined = out + (("\n[stderr]\n" + err) if err else "")
        return _clip(f"exit {returncode}\n{combined.strip()}")

    tools = [
        Tool("read_file", "Read a text file, with line numbers. Use start and limit for long files.",
             {"type": "object", "properties": {"path": {"type": "string"},
                                                "start": {"type": "integer", "minimum": 1},
                                                "limit": {"type": "integer", "minimum": 1, "maximum": 2000}},
              "required": ["path"]}, "read", read_file, primary="path"),
        Tool("write_file", "Create or overwrite a file with the given content.",
             {"type": "object", "properties": {"path": {"type": "string"},
                                                "content": {"type": "string", "maxLength": MAX_WRITE_BYTES}},
              "required": ["path", "content"]}, "write", write_file, primary="path"),
        Tool("replace_in_file", "Replace an exact piece of text in a file. Fails if the anchor is missing or ambiguous.",
             {"type": "object", "properties": {"path": {"type": "string"}, "old": {"type": "string"},
                                                "new": {"type": "string"}, "all": {"type": "boolean"}},
              "required": ["path", "old", "new"]}, "write", replace_in_file, primary="path"),
        Tool("list_files", "List files under a directory, optionally filtered by a glob pattern.",
             {"type": "object", "properties": {"path": {"type": "string"}, "pattern": {"type": "string"}}},
             "read", list_files, primary="path"),
        Tool("search", "Search file contents with a regular expression. Returns file:line: text.",
             {"type": "object", "properties": {"pattern": {"type": "string", "maxLength": MAX_SEARCH_PATTERN},
                                                  "path": {"type": "string"}},
              "required": ["pattern"]}, "read", search, primary="path"),
    ]
    if allow_exec:
        tools.append(Tool("run_command", "Run one command in the workspace; this is not an OS sandbox.",
                          {"type": "object", "properties": {"command": {"type": "string"},
                                                               "timeout": {"type": "integer", "minimum": 1, "maximum": 600}},
                           "required": ["command"]}, "exec", run_command, primary="command"))
    return tools


def tool_result(text: str, is_error: bool = False) -> str:
    """Tool output is always a string; the flag travels with it for the transcript."""
    return json.dumps({"ok": not is_error, "output": text}, ensure_ascii=False)
