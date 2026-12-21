"""The command line: `poly`.

    poly run "add a retry to the uploader" --workspace . --mode edit
    poly tools
    poly mcp -- python3 skills/coding-master/scripts/py/cm_mcp.py
    poly replay .poly/sessions/2026-12-21T10-00-00.jsonl

`run` needs a model endpoint: set POLY_BASE_URL, POLY_API_KEY and POLY_MODEL.
`tools`, `mcp` and `replay` need nothing.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from .delegate import make_delegate_tool
from .hooks import Hooks
from .mcp import MCPClient, MCPError
from .models import HTTPModel, ModelError, ScriptedModel
from .policy import Policy, parse_rule
from .runtime import Agent
from .session import Session
from .tools import ToolError, Workspace, build_tools


def _session_path(workspace: Path) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")
    return workspace / ".poly" / "sessions" / f"{stamp}.jsonl"


def cmd_run(args) -> int:
    workspace = Workspace(args.workspace, allow_sensitive=args.allow_sensitive_files)
    tools = build_tools(workspace, allow_exec=True)

    rules = []
    for raw in args.rule or []:
        try:
            rules.append(parse_rule(raw))
        except ValueError as exc:
            print(f"poly: {exc}", file=sys.stderr)
            return 2
    policy = Policy(mode=args.mode, rules=rules)

    if args.model == "scripted":
        model = ScriptedModel([])
    else:
        try:
            model = HTTPModel()
        except ModelError as exc:
            print(f"poly: {exc}", file=sys.stderr)
            return 2

    hooks = Hooks()
    session = Session(args.session or _session_path(workspace.root),
                      meta={"task": args.task, "mode": args.mode})
    agent = Agent(model=model, tools=tools, policy=policy, hooks=hooks,
                  session=session, max_steps=args.max_steps)

    delegate = make_delegate_tool(agent)
    if delegate is not None:
        agent.tools.append(delegate)
        agent._by_name[delegate.name] = delegate

    for event in agent.stream(args.task):
        kind = event.get("kind")
        if kind == "assistant" and event.get("text"):
            print(event["text"])
        elif kind == "assistant" and event.get("tool_calls"):
            print(f"· calling {', '.join(event['tool_calls'])}")
        elif kind == "tool":
            head = event["output"].splitlines()[0] if event["output"] else ""
            print(f"  → {event['name']}: {head[:160]}")
        elif kind == "denied":
            print(f"  ✗ {event['name']} refused — {event['reason']}")
        elif kind == "_result":
            result = event["result"]
            print(f"\n[{result.stopped} in {result.steps} step(s)]  session: {session.path}")
            return 0 if result.stopped == "done" else 1
    return 0


def cmd_tools(args) -> int:
    workspace = Workspace(args.workspace, allow_sensitive=args.allow_sensitive_files)
    for tool in build_tools(workspace, allow_exec=True):
        print(f"{tool.name:16} {tool.risk:6} {tool.description}")
    return 0


def cmd_mcp(args) -> int:
    command = args.command
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        print("poly mcp -- <command to start the server>", file=sys.stderr)
        return 2
    try:
        with MCPClient(command, name=args.name) as client:
            server = client._server
            print(f"server: {server.get('name', '?')} {server.get('version', '')}".strip())
            for spec in client.list_tools():
                print(f"  {spec['name']:24} {(spec.get('description') or '')[:80]}")
    except MCPError as exc:
        print(f"poly: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_replay(args) -> int:
    path = Path(args.session)
    if not path.is_file():
        print(f"poly: no such session: {path}", file=sys.stderr)
        return 2
    session = Session.load(path)
    for event in session.events:
        kind = event.get("kind")
        if kind == "user":
            print(f"USER  {event.get('text', '')[:200]}")
        elif kind == "assistant":
            names = [c["name"] for c in event.get("tool_calls") or []]
            print(f"AGENT {event.get('text', '')[:200]}" + (f"  [calls: {', '.join(names)}]" if names else ""))
        elif kind == "tool":
            print(f"TOOL  {event.get('name')} → {str(event.get('output', ''))[:160]}")
        elif kind == "error":
            print(f"ERROR {event.get('text')}")
    print(json.dumps(session.summary(), indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="poly", description="Polyglotarium Agent")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="give the agent a task")
    run.add_argument("task")
    run.add_argument("--workspace", default=".")
    run.add_argument("--mode", default="guard", choices=["plan", "guard", "edit", "open"])
    run.add_argument("--rule", action="append", help="`allow|deny <tool> [pattern]`, repeatable")
    run.add_argument("--max-steps", type=int, default=24)
    run.add_argument("--session", default=None)
    run.add_argument("--allow-sensitive-files", action="store_true",
                     help="allow access to credential files such as .env and private keys")
    run.add_argument("--model", default="http", choices=["http", "scripted"])
    run.set_defaults(func=cmd_run)

    tools = sub.add_parser("tools", help="list the built-in tools")
    tools.add_argument("--workspace", default=".")
    tools.add_argument("--allow-sensitive-files", action="store_true",
                       help="include credential files in tool access and listings")
    tools.set_defaults(func=cmd_tools)

    mcp = sub.add_parser("mcp", help="list the tools of an MCP server")
    mcp.add_argument("command", nargs=argparse.REMAINDER)
    mcp.add_argument("--name", default="mcp")
    mcp.set_defaults(func=cmd_mcp)

    replay = sub.add_parser("replay", help="read a session transcript")
    replay.add_argument("session")
    replay.set_defaults(func=cmd_replay)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
