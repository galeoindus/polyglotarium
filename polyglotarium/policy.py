"""Who may do what.

Modes are defaults. Explicit deny rules always win; an explicit allow rule is
an intentional exception to the mode, and human approval is the final fallback.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable

MODES = ("plan", "guard", "edit", "open")
MODE_ALLOWS = {
    "plan": {"read"},
    "guard": {"read"},
    "edit": {"read", "write"},
    "open": {"read", "write", "exec"},
}


@dataclass
class Rule:
    tool: str
    effect: str
    match: str = ""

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
        for rule in self.rules:
            if rule.effect not in ("allow", "deny"):
                raise ValueError(f"invalid rule effect {rule.effect!r}")
            if rule.match:
                try:
                    re.compile(rule.match)
                except re.error as exc:
                    raise ValueError(f"invalid policy rule pattern {rule.match!r}: {exc}") from None

    def check(self, tool: str, risk: str, args: dict, primary: str = "") -> Decision:
        for rule in self.rules:
            if rule.effect == "deny" and rule.applies(tool, primary):
                return Decision(False, f"denied by a rule: {tool} {rule.match or '*'}")
        for rule in self.rules:
            if rule.effect == "allow" and rule.applies(tool, primary):
                return Decision(True, f"explicitly allowed by a rule in {self.mode} mode")
        if risk in MODE_ALLOWS[self.mode]:
            return Decision(True, f"{risk} is allowed in {self.mode} mode")
        if self.approver is not None:
            if self.approver(tool, args, risk):
                return Decision(True, "approved by the caller")
            return Decision(False, f"{risk} was not approved")
        return Decision(False, f"{risk} needs approval, and no approver is attached (mode: {self.mode})",
                        needs_human=True)


def parse_rule(text: str) -> Rule:
    """Parse ``deny run_command rm -rf``, ``allow write_file docs/``, or ``deny *``."""
    parts = text.strip().split(None, 2)
    if len(parts) < 2 or parts[0] not in ("allow", "deny") or not parts[1]:
        raise ValueError(f"a rule reads `allow|deny <tool> [pattern]`, got {text!r}")
    match = parts[2] if len(parts) > 2 else ""
    if len(match) > 512:
        raise ValueError("policy patterns may not exceed 512 characters")
    if match:
        try:
            re.compile(match)
        except re.error as exc:
            raise ValueError(f"invalid policy pattern: {exc}") from None
    return Rule(tool=parts[1], effect=parts[0], match=match)
