"""An MCP client, in about a hundred lines.

The Model Context Protocol over stdio is newline-delimited JSON-RPC: write a
request, read a reply, keep the ids straight. This client does the three things a
client needs — initialise, list tools, call a tool — and turns the remote tools
into local ones so the agent cannot tell the difference.
"""

from __future__ import annotations

import json
import subprocess
from typing import Any

from .tools import Tool, ToolError


class MCPError(Exception):
    pass


class MCPClient:
    def __init__(self, command: list[str], name: str = "mcp", timeout: int = 60):
        self.name = name
        self.timeout = timeout
        self._next_id = 0
        try:
            self.process = subprocess.Popen(
                command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, text=True, bufsize=1)
        except FileNotFoundError:
            raise MCPError(f"cannot start {command[0]!r}: not found") from None
        self._server = {}
        self._tools: list[dict] = []

    # ---------------------------------------------------------------- protocol

    def _send(self, method: str, params: dict | None = None, notify: bool = False) -> dict:
        message: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            message["params"] = params
        if not notify:
            self._next_id += 1
            message["id"] = self._next_id
        if self.process.stdin is None:
            raise MCPError("the server is not accepting input")
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()
        if notify:
            return {}
        return self._read_reply(message["id"])

    def _read_reply(self, wanted_id: int) -> dict:
        if self.process.stdout is None:
            raise MCPError("the server is not sending output")
        while True:
            line = self.process.stdout.readline()
            if not line:
                raise MCPError("the server closed the connection")
            line = line.strip()
            if not line:
                continue
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue                       # a stray log line on stdout
            if message.get("id") != wanted_id:
                continue                       # a notification or an older reply
            if "error" in message:
                raise MCPError(str(message["error"].get("message") or message["error"]))
            return message.get("result") or {}

    # -------------------------------------------------------------------- api

    def initialize(self) -> dict:
        result = self._send("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "polyglotarium", "version": "1.0.0"},
        })
        self._server = result.get("serverInfo") or {}
        self._send("notifications/initialized", None, notify=True)
        return self._server

    def list_tools(self) -> list[dict]:
        if self._tools:
            return self._tools
        result = self._send("tools/list")
        self._tools = result.get("tools") or []
        return self._tools

    def call(self, name: str, arguments: dict) -> str:
        result = self._send("tools/call", {"name": name, "arguments": arguments})
        content = result.get("content") or []
        parts = [c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text"]
        return "\n".join(parts) if parts else json.dumps(result)[:4000]

    def as_tools(self, risk: str = "exec") -> list[Tool]:
        """Remote tools, wearing the same shape as the local ones."""
        tools = []
        for spec in self.list_tools():
            schema = spec.get("inputSchema") or {"type": "object", "properties": {}}
            props = schema.get("properties") or {}
            primary = next(iter(props), "")

            def handler(args: dict, _name=spec["name"]) -> str:
                return self.call(_name, args or {})

            tools.append(Tool(
                name=f"{self.name}__{spec['name']}",
                description=f"[{self.name}] {spec.get('description', '')}".strip(),
                schema=schema,
                risk=risk,
                handler=handler,
                primary=primary,
                meta={"mcp": self.name, "remote_name": spec["name"]},
            ))
        return tools

    def close(self) -> None:
        try:
            if self.process.stdin:
                self.process.stdin.close()
        except OSError:
            pass
        try:
            self.process.terminate()
            self.process.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            self.process.kill()

    def __enter__(self) -> "MCPClient":
        self.initialize()
        return self

    def __exit__(self, *exc) -> None:
        self.close()
