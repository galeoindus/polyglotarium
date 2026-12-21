"""The loop.

One task in, a transcript out. The model is asked what to do; if it asks for a
tool, the policy decides, the hooks get a say, the tool runs, and the answer goes
back to the model. That repeats until the model stops asking, the step budget
runs out, or a tool is refused and the loop is told to stop.

Every step is written to the session, so the transcript on disk is the whole
story — not a summary of it.
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field

from .hooks import Hooks
from .models import Model, ModelError, Reply
from .policy import Decision, Policy
from .session import Session
from .tools import Tool, ToolError

DEFAULT_SYSTEM = """You are a coding agent working inside one workspace.

Rules of the job:
- Read before you write. A file you have not opened is a file you do not know.
- One change at a time, then check it: run the test, the build, or the command.
- If a tool is refused, do not route around it. Say what you needed and why.
- When you are done, state what changed, what you checked, and what you did not check.

Answer with tool calls until the work is actually finished, then answer in prose.
"""


@dataclass
class Result:
    text: str
    steps: int
    stopped: str                      # done | max_steps | denied | error
    usage: dict = field(default_factory=dict)
    session: Session | None = None

    def as_dict(self) -> dict:
        return {"text": self.text, "steps": self.steps, "stopped": self.stopped, "usage": self.usage}


class Agent:
    def __init__(self, model: Model, tools: list[Tool], policy: Policy | None = None,
                 hooks: Hooks | None = None, session: Session | None = None,
                 max_steps: int = 24, system_prompt: str = DEFAULT_SYSTEM,
                 name: str = "poly"):
        self.model = model
        self.tools = list(tools)
        self.policy = policy or Policy(mode="guard")
        self.hooks = hooks or Hooks()
        self.session = session or Session()
        if not isinstance(max_steps, int) or isinstance(max_steps, bool) or not 1 <= max_steps <= 500:
            raise ValueError("max_steps must be an integer between 1 and 500")
        names = [t.name for t in self.tools]
        if any(not isinstance(n, str) or not n for n in names):
            raise ValueError("every tool must have a non-empty string name")
        if len(names) != len(set(names)):
            raise ValueError("tool names must be unique")
        self.max_steps = max_steps
        self.system_prompt = system_prompt
        self.name = name
        self._by_name = {t.name: t for t in self.tools}

    # ------------------------------------------------------------------ run

    def run(self, task: str) -> Result:
        """Drain the event stream and return the result."""
        result = None
        for event in self.stream(task):
            if event.get("kind") == "_result":
                result = event["result"]
        return result or Result(text="", steps=0, stopped="error", session=self.session)

    def stream(self, task: str):
        """Yield every event as it happens, then one final `_result` event."""
        self.hooks.run("session_start", {"task": task, "agent": self.name})
        self.session.append({"kind": "user", "text": task, "agent": self.name})

        messages = [{"role": "system", "content": self.system_prompt}] + self.session.messages()
        specs = [t.spec() for t in self.tools]
        steps = 0
        usage: dict = {}
        last_text = ""

        for step in range(1, self.max_steps + 1):
            steps = step
            try:
                reply: Reply = self.model.complete(messages, specs)
            except ModelError as exc:
                self.session.append({"kind": "error", "text": str(exc)})
                yield {"kind": "error", "text": str(exc)}
                yield {"kind": "_result", "result": Result(str(exc), steps, "error", usage, self.session)}
                return

            for key, value in (reply.usage or {}).items():
                if isinstance(value, (int, float)):
                    usage[key] = usage.get(key, 0) + value

            last_text = reply.text or last_text
            self.session.append({
                "kind": "assistant",
                "text": reply.text,
                "tool_calls": [{"id": c.id, "name": c.name, "arguments": c.arguments} for c in reply.tool_calls],
                "step": step,
            })
            yield {"kind": "assistant", "text": reply.text, "step": step,
                   "tool_calls": [c.name for c in reply.tool_calls]}

            if not reply.tool_calls:
                verdict = self.hooks.run("before_stop", {"text": reply.text, "steps": steps})
                nudge = verdict.get("nudge")
                if nudge:
                    self.session.append({"kind": "user", "text": str(nudge)})
                    messages = [{"role": "system", "content": self.system_prompt}] + self.session.messages()
                    continue
                self.hooks.run("session_end", {"text": reply.text, "steps": steps})
                yield {"kind": "stop", "text": reply.text, "steps": steps}
                yield {"kind": "_result",
                       "result": Result(reply.text, steps, "done", usage, self.session)}
                return

            for call in reply.tool_calls:
                tool = self._by_name.get(call.name)
                if tool is None:
                    output = f"no such tool: {call.name}. Available: {', '.join(sorted(self._by_name))}"
                    self._record(call, output, "unknown_tool")
                    yield {"kind": "tool", "name": call.name, "output": output, "ok": False}
                    continue

                if not isinstance(call.arguments, dict):
                    output = "refused: tool arguments must be a JSON object"
                    self._record(call, output, "tool_error")
                    yield {"kind": "tool", "name": call.name, "output": output, "ok": False}
                    continue
                decision: Decision = self.policy.check(
                    tool.name, tool.risk, call.arguments, str(call.arguments.get(tool.primary, "")))
                if not decision.allowed:
                    # A refusal ends the run. The model is not invited to route
                    # around a policy; the person who set the policy is told.
                    output = f"refused: {decision.reason}"
                    self._record(call, output, "denied")
                    yield {"kind": "denied", "name": call.name, "reason": decision.reason}
                    self.hooks.run("session_end", {"text": output, "steps": steps})
                    yield {"kind": "_result",
                           "result": Result(output, steps, "denied", usage, self.session)}
                    return

                try:
                    payload = self.hooks.run("before_tool", {
                        "tool": tool.name, "risk": tool.risk, "args": copy.deepcopy(call.arguments), "decision": decision.reason})
                except Exception as exc:
                    output = f"tool hook failed closed: {type(exc).__name__}: {exc}"
                    self._record(call, output, "hook_error")
                    yield {"kind": "denied", "name": call.name, "reason": output}
                    self.hooks.run("session_end", {"text": output, "steps": steps})
                    yield {"kind": "_result", "result": Result(output, steps, "denied", usage, self.session)}
                    return
                if payload.get("veto"):
                    output = f"refused by a hook: {payload.get('reason') or 'no reason given'}"
                    self._record(call, output, "vetoed")
                    yield {"kind": "denied", "name": call.name, "reason": output}
                    self.hooks.run("session_end", {"text": output, "steps": steps})
                    yield {"kind": "_result", "result": Result(output, steps, "denied", usage, self.session)}
                    return
                updated_args = payload.get("args")
                if updated_args is not None:
                    if not isinstance(updated_args, dict):
                        output = "refused: a before_tool hook returned non-object arguments"
                        self._record(call, output, "hook_error")
                        yield {"kind": "denied", "name": call.name, "reason": output}
                        self.hooks.run("session_end", {"text": output, "steps": steps})
                        yield {"kind": "_result", "result": Result(output, steps, "denied", usage, self.session)}
                        return
                    if updated_args != call.arguments:
                        rewritten_decision = self.policy.check(
                            tool.name, tool.risk, updated_args,
                            str(updated_args.get(tool.primary, "")))
                        if not rewritten_decision.allowed:
                            output = f"refused after hook argument rewrite: {rewritten_decision.reason}"
                            self._record(call, output, "denied_after_hook")
                            yield {"kind": "denied", "name": call.name, "reason": output}
                            self.hooks.run("session_end", {"text": output, "steps": steps})
                            yield {"kind": "_result", "result": Result(output, steps, "denied", usage, self.session)}
                            return
                    call.arguments = updated_args

                try:
                    output = tool.run(call.arguments)
                    ok = True
                except ToolError as exc:
                    output, ok = str(exc), False
                except Exception as exc:                      # a tool must not kill the loop
                    output, ok = f"{type(exc).__name__}: {exc}", False

                after = self.hooks.run("after_tool", {"tool": tool.name, "output": output, "ok": ok})
                if isinstance(after.get("output"), str):
                    output = after["output"]

                self._record(call, output, "tool" if ok else "tool_error")
                yield {"kind": "tool", "name": call.name, "output": output, "ok": ok}

            messages = [{"role": "system", "content": self.system_prompt}] + self.session.messages()

        self.hooks.run("session_end", {"text": last_text, "steps": steps})
        yield {"kind": "stop", "text": last_text, "steps": steps, "reason": "max_steps"}
        yield {"kind": "_result", "result": Result(last_text, steps, "max_steps", usage, self.session)}

    # --------------------------------------------------------------- helpers

    def _record(self, call, output: str, kind: str) -> None:
        self.session.append({"kind": "tool", "call_id": call.id, "name": call.name,
                             "arguments": call.arguments, "output": output, "status": kind})

    def tool_names(self) -> list[str]:
        return sorted(self._by_name)

    def describe(self) -> dict:
        return {"agent": self.name, "model": getattr(self.model, "name", "model"),
                "mode": self.policy.mode, "tools": self.tool_names(), "max_steps": self.max_steps}
