"""Delegation — a child agent with a narrower job.

A subagent is not a separate program. It is the same loop with fewer tools, a
smaller step budget and its own transcript, so the parent can hand off "find
every caller of this function" without the parent's context filling up with the
answer.
"""

from __future__ import annotations

from .runtime import Agent, Result
from .tools import Tool, ToolError

MAX_DEPTH = 2


def make_delegate_tool(parent: Agent, depth: int = 0) -> Tool | None:
    """A `delegate` tool the model can call. Returns None past the depth limit."""

    if depth >= MAX_DEPTH:
        return None

    def run(args: dict) -> str:
        task = args.get("task")
        if not isinstance(task, str) or not task.strip():
            raise ToolError("a task is required")
        wanted = args.get("tools")
        child = spawn(parent, task, wanted, depth + 1,
                      max_steps=int(args.get("max_steps") or 10))
        return f"{child.stopped} after {child.steps} step(s)\n\n{child.text}"

    return Tool(
        name="delegate",
        description=("Hand a self-contained job to a child agent with its own transcript. "
                     "Give it one task, say which tools it may use, and use the answer — do not "
                     "redo its work in this conversation."),
        schema={
            "type": "object",
            "properties": {
                "task": {"type": "string"},
                "tools": {"type": "array", "items": {"type": "string"}},
                "max_steps": {"type": "integer"},
            },
            "required": ["task"],
        },
        risk="exec",
        handler=run,
        primary="task",
    )


def spawn(parent: Agent, task: str, tool_names=None, depth: int = 1,
          max_steps: int = 10) -> Result:
    """Run one child task with a subset of the parent's tools."""
    allowed = set(tool_names) if tool_names else None
    tools = [t for t in parent.tools if t.name != "delegate" and (allowed is None or t.name in allowed)]
    if not tools:
        raise ToolError("no tools left for the child after filtering")

    child_tool = make_delegate_tool(parent, depth)
    if child_tool is not None:
        tools.append(child_tool)

    child = Agent(
        model=parent.model,
        tools=tools,
        policy=parent.policy,
        hooks=parent.hooks,
        session=parent.session.__class__(path=None, meta={"parent": str(parent.session.path or "memory")}),
        max_steps=max_steps,
        name=f"{parent.name}/sub{depth}",
    )
    return child.run(task)
