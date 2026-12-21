"""Who may do what.

A mode is a blunt default; a rule is a specific exception. The check runs before
every tool call, and the answer is one of three: allowed, denied, or needs a
human. Nothing is inferred from the tool's name — only from its risk level, the
arguments, and the rules you wrote.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable

MODES = ("plan", "guard", "edit", "open")

# Which risk levels each mode allows on its own.
MODE_ALLOWS = {
    "plan": set(),                 # read only, nothing that changes anything
    "guard": {"read"},
    "edit": {"read", "write"},
    "open": {"read", "write", "exec"},
}


@dataclass
class Rule:
    tool: str                      # tool name, or "*"
    effect: str                    # "allow" or "deny"
    match: str = ""                # regular expression against the primary argument

    def applies(self, tool: str, primary: str) -> bool:
        if self.tool not in ("*", tool):
            return False
        if not self.match:
            return True
        return re.search(self.match, primary or "") is not None


@dataclass
class Decision:
    allowed: bool
    reason: str
    needs_human: bool = False


@dataclass
class Policy:
    mode: str = "guard"
    rules: list[Rule] = field(default_factory=list)
    approver: Callable[[str, dict, str], bool] | None = None

    def __post_init__(self):
        if self.mode not in MODES:
            raise ValueError(f"unknown mode {self.mode!r}; choose one of {MODES}")

    def check(self, tool: str, risk: str, args: dict, primary: str = "") -> Decision:
        for rule in self.rules:
            if rule.applies(tool, primary):
                if rule.effect == "deny":
                    return Decision(False, f"denied by a rule: {tool} {rule.match or '*'}")

        if risk in MODE_ALLOWS[self.mode]:
            for rule in self.rules:
                if rule.effect == "allow" and rule.applies(tool, primary):
                    return Decision(True, f"allowed by a rule in {self.mode} mode")
            return Decision(True, f"{risk} is allowed in {self.mode} mode")

        # The mode does not allow it. A human can still say yes.
        if self.approver is not None:
            if self.approver(tool, args, risk):
                return Decision(True, "approved by the caller")
            return Decision(False, f"{risk} was not approved")
        return Decision(False, f"{risk} needs approval, and no approver is attached (mode: {self.mode})",
                        needs_human=True)


def parse_rule(text: str) -> Rule:
    """`deny run_command rm -rf` / `allow write tests/` / `deny *`"""
    parts = text.strip().split(None, 2)
    if len(parts) < 2 or parts[0] not in ("allow", "deny"):
        raise ValueError(f"a rule reads `allow|deny <tool> [pattern]`, got {text!r}")
    return Rule(tool=parts[1], effect=parts[0], match=parts[2] if len(parts) > 2 else "")
