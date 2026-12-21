"""A bounded newline-delimited JSON-RPC client for MCP stdio servers."""
from __future__ import annotations

import json
import queue
import subprocess
import threading
import time
from typing import Any

from .tools import Tool, ToolError

MAX_MCP_LINE = 4_000_000


class MCPError(Exception):
    pass


class MCPClient:
    def __init__(self, command: list[str], name: str = "mcp", timeout: int = 60):
        if not isinstance(command, list) or not command or any(not isinstance(x, str) for x in command):
            raise MCPError("MCP command must be a non-empty list of strings")
        if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or timeout <= 0 or timeout > 600:
            raise MCPError("MCP timeout must be between 0 and 600 seconds")
        self.name = name
        self.timeout = float(timeout)
        self._next_id = 0
        self._lock = threading.Lock()
        self._lines: queue.Queue[str | None] = queue.Queue()
        try:
            self.process = subprocess.Popen(
                command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", bufsize=1)
        except FileNotFoundError:
            raise MCPError(f"cannot start {command[0]!r}: not found") from None
        self._reader = threading.Thread(target=self._read_stdout, name=f"{name}-stdout", daemon=True)
        self._reader.start()
        self._server = {}
        self._tools: list[dict] = []

    def _read_stdout(self) -> None:
        try:
            if self.process.stdout is None:
                raise MCPError("MCP process stdout pipe is unavailable")
            while True:
                line = self.process.stdout.readline(MAX_MCP_LINE + 1)
                if not line:
                    break
                if len(line) > MAX_MCP_LINE:
                    self._lines.put("__MCP_LINE_TOO_LARGE__")
                    break
                self._lines.put(line)
        except (OSError, ValueError):
            pass
        finally:
            self._lines.put(None)

    def _send(self, method: str, params: dict | None = None, notify: bool = False) -> dict:
        with self._lock:
            message: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
            if params is not None:
                message["params"] = params
            if not notify:
                self._next_id += 1
                message["id"] = self._next_id
            if self.process.poll() is not None:
                raise MCPError("the MCP server process has exited")
            if self.process.stdin is None:
                raise MCPError("the server is not accepting input")
            encoded = json.dumps(message) + "\n"
            if len(encoded.encode("utf-8")) > MAX_MCP_LINE:
                raise MCPError(f"MCP request exceeds {MAX_MCP_LINE} bytes")
            try:
                self.process.stdin.write(encoded)
                self.process.stdin.flush()
            except (BrokenPipeError, OSError, ValueError):
                raise MCPError("could not write to the MCP server") from None
            if notify:
                return {}
            return self._read_reply(message["id"])

    def _read_reply(self, wanted_id: int) -> dict:
        deadline = time.monotonic() + self.timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise MCPError(f"MCP server did not reply within {self.timeout:g}s")
            try:
                line = self._lines.get(timeout=remaining)
            except queue.Empty:
                raise MCPError(f"MCP server did not reply within {self.timeout:g}s") from None
            if line is None:
                raise MCPError("the server closed the connection")
            if line == "__MCP_LINE_TOO_LARGE__":
                raise MCPError(f"MCP response line exceeds {MAX_MCP_LINE} bytes")
            line = line.strip()
            if not line:
                continue
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(message, dict) or message.get("id") != wanted_id:
                continue
            if "error" in message:
                error = message.get("error") or {}
                raise MCPError(str(error.get("message") or error))
            result = message.get("result") or {}
            if not isinstance(result, dict):
                raise MCPError("MCP response result must be an object")
            return result

    def initialize(self) -> dict:
        result = self._send("initialize", {
            "protocolVersion": "2024-11-05", "capabilities": {},
            "clientInfo": {"name": "polyglotarium", "version": "1.1.0"},
        })
        self._server = result.get("serverInfo") or {}
        self._send("notifications/initialized", None, notify=True)
        return self._server

    def list_tools(self) -> list[dict]:
        if self._tools:
            return self._tools
        result = self._send("tools/list")
        tools = result.get("tools") or []
        if not isinstance(tools, list):
            raise MCPError("MCP tools/list must return a list")
        self._tools = tools
        return self._tools

    def call(self, name: str, arguments: dict) -> str:
        result = self._send("tools/call", {"name": name, "arguments": arguments})
        content = result.get("content") or []
        parts = [c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text"]
        return "\n".join(parts) if parts else json.dumps(result, ensure_ascii=False)[:4000]

    def as_tools(self, risk: str = "exec") -> list[Tool]:
        tools = []
        for spec in self.list_tools():
            if not isinstance(spec, dict) or not isinstance(spec.get("name"), str):
                continue
            schema = spec.get("inputSchema") or {"type": "object", "properties": {}}
            if not isinstance(schema, dict):
                schema = {"type": "object", "properties": {}}
            props = schema.get("properties") or {}
            primary = next(iter(props), "") if isinstance(props, dict) else ""

            def handler(args: dict, _name=spec["name"]) -> str:
                return self.call(_name, args)

            tools.append(Tool(
                name=f"{self.name}__{spec['name']}",
                description=f"[{self.name}] {spec.get('description', '')}".strip(),
                schema=schema, risk=risk, handler=handler, primary=primary,
                meta={"mcp": self.name, "remote_name": spec["name"]},
            ))
        return tools

    def close(self) -> None:
        try:
            if self.process.stdin and not self.process.stdin.closed:
                self.process.stdin.close()
        except OSError:
            pass
        if self.process.poll() is None:
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
            except (OSError, subprocess.TimeoutExpired):
                try:
                    self.process.kill()
                except OSError:
                    pass
                try:
                    self.process.wait(timeout=5)
                except (OSError, subprocess.TimeoutExpired):
                    pass
        if self.process.stdout:
            try:
                self.process.stdout.close()
            except OSError:
                pass
        self._reader.join(timeout=1)

    def __enter__(self) -> "MCPClient":
        self.initialize()
        return self

    def __exit__(self, *exc) -> None:
        self.close()
