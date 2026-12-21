"""Polyglotarium Agent — a small, own-brand agent runtime.

    from polyglotarium import Agent, Workspace, build_tools, Policy, ScriptedModel

It ships with the knowledge library: the tools read and write a workspace, the
policy decides what is allowed, and the Sutra scanner is one MCP server away.
"""

from .delegate import make_delegate_tool, spawn
from .hooks import Hooks
from .mcp import MCPClient, MCPError
from .models import HTTPModel, Model, ModelError, Reply, ScriptedModel, ToolCall
from .policy import Decision, Policy, Rule, parse_rule
from .runtime import Agent, Result
from .session import Session
from .tools import Tool, ToolError, Workspace, build_tools

__version__ = "1.0.0"

__all__ = [
    "Agent", "Result", "Workspace", "Tool", "ToolError", "build_tools",
    "Policy", "Rule", "Decision", "parse_rule", "Hooks",
    "Model", "ScriptedModel", "HTTPModel", "Reply", "ToolCall", "ModelError",
    "Session", "MCPClient", "MCPError", "spawn", "make_delegate_tool",
]
