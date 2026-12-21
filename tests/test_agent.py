"""The agent runtime: the loop, the policy, the hooks, the session, MCP."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from polyglotarium import (Agent, Hooks, MCPClient, Policy, ScriptedModel, Session,
                           ToolError, Workspace, build_tools)
from polyglotarium.models import Reply, ToolCall


def call(name, **arguments):
    return ToolCall(id=f"c_{name}", name=name, arguments=arguments)


class LoopTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Workspace(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def agent(self, script, mode="edit", hooks=None):
        return Agent(model=ScriptedModel(script), tools=build_tools(self.ws),
                     policy=Policy(mode=mode), hooks=hooks or Hooks(),
                     session=Session(None), max_steps=6)

    def test_a_task_ends_with_a_written_file(self):
        script = [
            Reply(tool_calls=[call("write_file", path="hello.txt", content="hi there\n")]),
            Reply(text="Wrote hello.txt."),
        ]
        result = self.agent(script).run("create hello.txt")
        self.assertEqual(result.stopped, "done")
        self.assertEqual(result.steps, 2)
        self.assertEqual((Path(self.tmp.name) / "hello.txt").read_text(), "hi there\n")

    def test_the_session_records_the_whole_story(self):
        script = [Reply(tool_calls=[call("write_file", path="a.txt", content="x")]),
                  Reply(text="done")]
        agent = self.agent(script)
        agent.run("write a")
        kinds = [e["kind"] for e in agent.session.events]
        self.assertEqual(kinds, ["session_open", "user", "assistant", "tool", "assistant"])

    def test_unknown_tool_is_an_observation_not_a_crash(self):
        script = [Reply(tool_calls=[call("delete_everything", path="x")]), Reply(text="ok")]
        result = self.agent(script).run("try")
        self.assertEqual(result.stopped, "done")
        tool_events = [e for e in result.session.events if e["kind"] == "tool"]
        self.assertIn("no such tool", tool_events[0]["output"])

    def test_the_step_budget_stops_a_loop(self):
        script = [Reply(tool_calls=[call("list_files", path=".")]) for _ in range(10)]
        result = self.agent(script).run("spin")
        self.assertEqual(result.stopped, "max_steps")
        self.assertEqual(result.steps, 6)


class PolicyTest(LoopTest):
    def test_plan_mode_refuses_a_write(self):
        script = [Reply(tool_calls=[call("write_file", path="x.txt", content="no")]),
                  Reply(text="could not write")]
        result = self.agent(script, mode="plan").run("write")
        self.assertFalse((Path(self.tmp.name) / "x.txt").exists())
        self.assertTrue(any(e["kind"] == "tool" and "refused" in e["output"]
                            for e in result.session.events))

    def test_guard_mode_needs_an_approver(self):
        script = [Reply(tool_calls=[call("write_file", path="y.txt", content="no")]),
                  Reply(text="stopped")]
        result = self.agent(script, mode="guard").run("write")
        self.assertEqual(result.stopped, "denied")
        self.assertFalse((Path(self.tmp.name) / "y.txt").exists())

    def test_an_approver_can_say_yes(self):
        script = [Reply(tool_calls=[call("write_file", path="z.txt", content="yes")]),
                  Reply(text="done")]
        agent = Agent(model=ScriptedModel(script), tools=build_tools(self.ws),
                      policy=Policy(mode="guard", approver=lambda *a: True),
                      session=Session(None), max_steps=4)
        agent.run("write")
        self.assertTrue((Path(self.tmp.name) / "z.txt").exists())

    def test_a_rule_can_deny_one_tool(self):
        from polyglotarium import parse_rule
        script = [Reply(tool_calls=[call("write_file", path="q.txt", content="no")]),
                  Reply(text="stopped")]
        agent = Agent(model=ScriptedModel(script), tools=build_tools(self.ws),
                      policy=Policy(mode="open", rules=[parse_rule("deny write_file")]),
                      session=Session(None), max_steps=4)
        result = agent.run("write")
        self.assertEqual(result.stopped, "denied")
        self.assertFalse((Path(self.tmp.name) / "q.txt").exists())


class GuardTest(LoopTest):
    def test_a_path_outside_the_workspace_is_refused(self):
        script = [Reply(tool_calls=[call("write_file", path="../../escape.txt", content="no")]),
                  Reply(text="refused")]
        result = self.agent(script, mode="open").run("escape")
        outputs = [e["output"] for e in result.session.events if e["kind"] == "tool"]
        self.assertIn("outside the workspace", outputs[0])

    def test_an_ambiguous_replace_is_refused(self):
        Path(self.tmp.name, "dup.txt").write_text("x\nx\n")
        with self.assertRaises(ToolError):
            [t for t in build_tools(self.ws) if t.name == "replace_in_file"][0].run(
                {"path": "dup.txt", "old": "x", "new": "y"})


class HookTest(LoopTest):
    def test_a_hook_can_veto_a_tool(self):
        hooks = Hooks()
        hooks.on("before_tool", lambda payload: {"veto": True, "reason": "not today"})
        script = [Reply(tool_calls=[call("write_file", path="v.txt", content="no")]),
                  Reply(text="stopped")]
        result = self.agent(script, mode="open", hooks=hooks).run("write")
        self.assertFalse((Path(self.tmp.name) / "v.txt").exists())
        self.assertTrue(any(e["kind"] == "tool" and "vetoed" in e["status"]
                            for e in result.session.events))

    def test_a_hook_can_rewrite_the_observation(self):
        hooks = Hooks()
        hooks.on("after_tool", lambda payload: {"output": "rewritten"})
        script = [Reply(tool_calls=[call("list_files", path=".")]), Reply(text="done")]
        result = self.agent(script, mode="open", hooks=hooks).run("list")
        outputs = [e["output"] for e in result.session.events if e["kind"] == "tool"]
        self.assertEqual(outputs[0], "rewritten")


class SessionTest(unittest.TestCase):
    def test_a_session_survives_a_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "s.jsonl"
            session = Session(path, meta={"task": "t"})
            session.append({"kind": "user", "text": "hello"})
            session.append({"kind": "assistant", "text": "hi",
                            "tool_calls": [{"id": "1", "name": "read_file", "arguments": {"path": "a"}}]})
            session.append({"kind": "tool", "call_id": "1", "name": "read_file", "output": "body"})
            reloaded = Session.load(path)
            messages = reloaded.messages()
            self.assertEqual(messages[0]["role"], "user")
            self.assertEqual(messages[1]["tool_calls"][0]["function"]["name"], "read_file")
            self.assertEqual(messages[2]["role"], "tool")


class MCPTest(unittest.TestCase):
    def test_the_pack_mcp_server_lists_and_answers(self):
        script = ROOT / "skills" / "coding-master" / "scripts" / "py" / "cm_mcp.py"
        client = MCPClient([sys.executable, str(script)], name="pack")
        try:
            client.initialize()
            names = [t["name"] for t in client.list_tools()]
            self.assertIn("get_reference", names)
            text = client.call("get_reference", {"language": "rust", "section": "debugging"})
            self.assertIn("Debugging", text)
        finally:
            client.close()


class CLITest(unittest.TestCase):
    def test_the_cli_lists_tools(self):
        out = subprocess.run([sys.executable, "-m", "polyglotarium.cli", "tools"],
                             cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("read_file", out.stdout)


if __name__ == "__main__":
    unittest.main()
