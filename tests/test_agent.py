"""The agent runtime: the loop, the policy, the hooks, the session, MCP."""

import json
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from polyglotarium import (Agent, Hooks, MCPClient, Policy, ScriptedModel, Session,
                           ToolError, Workspace, build_tools, parse_rule)
from polyglotarium.delegate import spawn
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

    def test_plan_mode_allows_read_only_tools(self):
        Path(self.tmp.name, "visible.txt").write_text("visible")
        result = self.agent([Reply(tool_calls=[call("read_file", path="visible.txt")]),
                             Reply(text="read it")], mode="plan").run("inspect")
        self.assertEqual(result.stopped, "done")
        self.assertTrue(any(e.get("status") == "tool" for e in result.session.events if e["kind"] == "tool"))

    def test_explicit_allow_rule_overrides_mode_but_deny_wins(self):
        allowed = Policy(mode="guard", rules=[parse_rule("allow write_file")])
        self.assertTrue(allowed.check("write_file", "write", {"path": "x"}, "x").allowed)
        denied = Policy(mode="open", rules=[parse_rule("allow write_file"), parse_rule("deny write_file private")])
        self.assertFalse(denied.check("write_file", "write", {"path": "private/a"}, "private/a").allowed)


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

    def test_sensitive_files_and_git_are_blocked_by_default(self):
        Path(self.tmp.name, ".env").write_text("SECRET=not-for-the-model")
        Path(self.tmp.name, ".env.example").write_text("SECRET=replace-me")
        with self.assertRaisesRegex(ToolError, "sensitive path"):
            Workspace(self.tmp.name).resolve(".env")
        with self.assertRaisesRegex(ToolError, "sensitive path"):
            Workspace(self.tmp.name).resolve(".git/config")
        self.assertTrue(Workspace(self.tmp.name, allow_sensitive=True).resolve(".env").is_file())
        output = [t for t in build_tools(Workspace(self.tmp.name)) if t.name == "list_files"][0].run({"path": "."})
        self.assertNotIn("\n.env\n", "\n" + output + "\n")
        self.assertIn(".env.example", output)

    def test_tool_schema_rejects_missing_or_wrong_typed_arguments(self):
        reader = [t for t in build_tools(self.ws) if t.name == "read_file"][0]
        with self.assertRaisesRegex(ToolError, "missing required"):
            reader.run({})
        with self.assertRaisesRegex(ToolError, "must be string"):
            reader.run({"path": 42})
        with self.assertRaisesRegex(ToolError, "between 1 and 2000"):
            reader.run({"path": "x", "limit": 5000})

    def test_agent_rejects_duplicate_tools_and_invalid_step_budget(self):
        tools = build_tools(self.ws)
        with self.assertRaisesRegex(ValueError, "unique"):
            Agent(ScriptedModel([]), tools + [tools[0]])
        with self.assertRaisesRegex(ValueError, "max_steps"):
            Agent(ScriptedModel([]), tools, max_steps=0)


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

    def test_hook_rewrite_is_rechecked_against_deny_rules(self):
        hooks = Hooks()
        hooks.on("before_tool", lambda payload: {"args": {**payload["args"], "path": "blocked/secret.txt"}})
        script = [Reply(tool_calls=[call("write_file", path="safe.txt", content="no")]),
                  Reply(text="should not continue")]
        agent = Agent(model=ScriptedModel(script), tools=build_tools(self.ws),
                      policy=Policy(mode="open", rules=[parse_rule("deny write_file blocked")]),
                      hooks=hooks, session=Session(None), max_steps=4)
        result = agent.run("write")
        self.assertEqual(result.stopped, "denied")
        self.assertFalse(Path(self.tmp.name, "blocked/secret.txt").exists())

    def test_hook_veto_stops_the_run(self):
        hooks = Hooks()
        hooks.on("before_tool", lambda payload: {"veto": True, "reason": "safety review"})
        result = self.agent([Reply(tool_calls=[call("list_files", path=".")]), Reply(text="not reached")],
                            mode="open", hooks=hooks).run("inspect")
        self.assertEqual(result.stopped, "denied")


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

    def test_session_redacts_secrets_before_disk_and_model_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "private.jsonl"
            session = Session(path)
            session.append({"kind": "user", "text": "Authorization: Bearer abcdefghijklmnop"})
            session.append({"kind": "assistant", "text": "API_KEY=supersecretvalue"})
            raw = path.read_text()
            self.assertNotIn("abcdefghijklmnop", raw)
            self.assertNotIn("supersecretvalue", raw)
            replay = json.dumps(session.messages())
            self.assertNotIn("supersecretvalue", replay)
            if os.name == "posix":
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)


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

    def test_mcp_response_timeout_is_enforced(self):
        client = MCPClient([sys.executable, "-c", "import time; time.sleep(1)"], timeout=0.05)
        try:
            with self.assertRaisesRegex(Exception, "did not reply within"):
                client._send("initialize")
        finally:
            client.close()


class DelegationTest(unittest.TestCase):
    def test_an_explicit_empty_tool_list_does_not_expand_permissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Agent(ScriptedModel([]), build_tools(Workspace(tmp)),
                           policy=Policy(mode="open"), session=Session(None))
            with self.assertRaisesRegex(ToolError, "no tools left"):
                spawn(parent, "do not do anything", tool_names=[])

    def test_none_means_default_child_tools(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Agent(ScriptedModel([Reply(text="done")]), build_tools(Workspace(tmp)),
                           policy=Policy(mode="open"), session=Session(None))
            result = spawn(parent, "say done", tool_names=None)
            self.assertEqual(result.stopped, "done")

    def test_nested_delegate_cannot_recover_tools_excluded_from_child(self):
        with tempfile.TemporaryDirectory() as tmp:
            model = ScriptedModel([
                Reply(tool_calls=[call("delegate", task="try a write", tools=["write_file"])]),
                Reply(text="nested request refused"),
            ])
            parent = Agent(model, build_tools(Workspace(tmp)), policy=Policy(mode="open"),
                           session=Session(None))
            result = spawn(parent, "inspect only", tool_names=["read_file"])
            self.assertEqual(result.stopped, "done")
            self.assertFalse(Path(tmp, "should-not-exist.txt").exists())


class CommandTest(unittest.TestCase):
    def test_command_output_is_bounded_in_memory(self):
        with tempfile.TemporaryDirectory() as tmp:
            tool = [t for t in build_tools(Workspace(tmp)) if t.name == "run_command"][0]
            command = shlex.join([sys.executable, "-c", "print('x' * 60000)"])
            output = tool.run({"command": command})
            self.assertIn("stdout truncated", output)
            self.assertLess(len(output), 42_000)

    def test_command_timeout_kills_the_process(self):
        with tempfile.TemporaryDirectory() as tmp:
            tool = [t for t in build_tools(Workspace(tmp)) if t.name == "run_command"][0]
            command = shlex.join([sys.executable, "-c", "import time; time.sleep(5)"])
            with self.assertRaisesRegex(ToolError, "timed out"):
                tool.run({"command": command, "timeout": 1})


class CLITest(unittest.TestCase):
    def test_the_cli_lists_tools(self):
        out = subprocess.run([sys.executable, "-m", "polyglotarium.cli", "tools"],
                             cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("read_file", out.stdout)


if __name__ == "__main__":
    unittest.main()
