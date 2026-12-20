"""A registry for grammar rules and exceptions.

Design goal: **an added rule cannot be invisible.** Every rule carries

* an ``id`` of the form ``<language>.<module>.<name>``,
* a ``scope`` (language + grammar module),
* an ``example`` pair (source ⇄ target),
* a ``test_hook`` — a ``module:attribute`` reference to a callable that the
  test suite and ``python3 -m polyglot learn rules --check`` both execute.

Registration rejects a rule whose hook does not resolve, so a rule can never be
added without something that can fail when it breaks.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from .. import paths
from ..packio import read_json, write_json
from .hooks import HookError, resolve_hook
from .schema import RULE_ID_RE, RULE_STATUSES


class RuleValidationError(ValueError):
    """A rule payload is malformed. Carries the individual problems."""

    def __init__(self, problems: list[str]) -> None:
        self.problems = problems
        super().__init__("; ".join(problems))


class RuleExists(ValueError):
    """A rule with that id is already registered."""


@dataclass
class Rule:
    id: str
    scope: dict[str, Any]
    statement: str
    example: dict[str, str]
    test_hook: str
    status: str = "active"
    provenance: dict[str, Any] = field(default_factory=dict)

    # -- construction ----------------------------------------------------
    @classmethod
    def from_payload(
        cls, payload: dict[str, Any], provenance: dict[str, Any] | None = None
    ) -> "Rule":
        rule = cls(
            id=str(payload.get("id", "")).strip(),
            scope=dict(payload.get("scope") or {}),
            statement=str(payload.get("statement", "")).strip(),
            example={
                "source": str((payload.get("example") or {}).get("source", "")).strip(),
                "target": str((payload.get("example") or {}).get("target", "")).strip(),
            },
            test_hook=str(payload.get("test_hook", "")).strip(),
            status=str(payload.get("status", "active")),
            provenance=dict(provenance or payload.get("provenance") or {}),
        )
        problems = rule.problems()
        if problems:
            raise RuleValidationError(problems)
        return rule

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Rule":
        return cls(
            id=str(payload.get("id", "")),
            scope=dict(payload.get("scope") or {}),
            statement=str(payload.get("statement", "")),
            example=dict(payload.get("example") or {}),
            test_hook=str(payload.get("test_hook", "")),
            status=str(payload.get("status", "active")),
            provenance=dict(payload.get("provenance") or {}),
        )

    # -- validation ------------------------------------------------------
    def problems(self) -> list[str]:
        problems: list[str] = []
        if not RULE_ID_RE.match(self.id or ""):
            problems.append(
                f"id {self.id!r} must look like '<lang>.<module>.<name>', e.g. hi.case.ergative_ne"
            )
        if not self.scope.get("language"):
            problems.append("scope.language is required")
        if not self.scope.get("module"):
            problems.append("scope.module is required")
        if not self.statement:
            problems.append("statement is required")
        if not self.example.get("source") or not self.example.get("target"):
            problems.append("example needs both a source and a target")
        if self.status not in RULE_STATUSES:
            problems.append(f"status must be one of {', '.join(RULE_STATUSES)}")
        if not self.test_hook:
            problems.append("test_hook is required: a rule with no test is an invisible rule")
        else:
            try:
                resolve_hook(self.test_hook)
            except HookError as exc:
                problems.append(str(exc))
        if self.scope.get("language") and self.id and self.id.split(".", 1)[0] != self.scope["language"]:
            problems.append(
                f"id prefix {self.id.split('.', 1)[0]!r} disagrees with scope.language {self.scope['language']!r}"
            )
        return problems

    # -- serialisation ---------------------------------------------------
    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "scope": dict(self.scope),
            "statement": self.statement,
            "example": dict(self.example),
            "test_hook": self.test_hook,
            "status": self.status,
            "provenance": dict(self.provenance),
        }

    @property
    def module(self) -> str:
        return str(self.scope.get("module", ""))

    @property
    def language(self) -> str:
        return str(self.scope.get("language", ""))


@dataclass
class HookCheck:
    rule_id: str
    hook: str
    passed: bool
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {"rule": self.rule_id, "hook": self.hook, "passed": self.passed, "error": self.error}


class RuleRegistry:
    """Read/write access to ``packs/<code>/grammar/rules.json``."""

    def __init__(
        self,
        root: str | os.PathLike[str] | None = None,
        pack: str = "hi",
        path: str | os.PathLike[str] | None = None,
    ) -> None:
        self.root = Path(root) if root is not None else paths.ROOT
        self.pack = pack
        self.path = Path(path) if path is not None else (
            self.root / "packs" / pack / "grammar" / "rules.json"
        )

    # -- io --------------------------------------------------------------
    def _document(self) -> dict[str, Any]:
        payload = read_json(self.path, default=None)
        if not payload:
            return {"schema_version": 1, "language": self.pack, "rules": []}
        payload.setdefault("rules", [])
        return payload

    def save(self, rules: Iterable[Rule]) -> Path:
        document = self._document()
        document["rules"] = [r.to_dict() if isinstance(r, Rule) else dict(r) for r in rules]
        return write_json(self.path, document)

    # -- read ------------------------------------------------------------
    def rules(self) -> list[Rule]:
        return [Rule.from_dict(r) for r in self._document().get("rules", [])]

    def ids(self) -> set[str]:
        return {r.get("id") for r in self._document().get("rules", [])}

    def get(self, rule_id: str) -> Rule | None:
        for rule in self.rules():
            if rule.id == rule_id:
                return rule
        return None

    def by_module(self, module: str) -> list[Rule]:
        return [r for r in self.rules() if r.module == module]

    def modules(self) -> list[str]:
        return sorted({r.module for r in self.rules() if r.module})

    def exceptions(self) -> list[dict[str, Any]]:
        path = self.path.parent / "exceptions.json"
        payload = read_json(path, default=None) or {}
        return list(payload.get("exceptions", []))

    # -- write -----------------------------------------------------------
    def register(self, rule: Rule, save: bool = True) -> Rule:
        """Add a rule. Raises :class:`RuleExists` on a duplicate id."""

        problems = rule.problems()
        if problems:
            raise RuleValidationError(problems)
        if rule.id in self.ids():
            raise RuleExists(f"rule {rule.id!r} is already registered in {self.path}")
        rules = self.rules()
        rules.append(rule)
        if save:
            self.save(rules)
        return rule

    def unregister(self, rule_id: str, save: bool = True) -> bool:
        rules = self.rules()
        kept = [r for r in rules if r.id != rule_id]
        if len(kept) == len(rules):
            return False
        if save:
            self.save(kept)
        return True

    # -- verification ----------------------------------------------------
    def check(self) -> list[HookCheck]:
        """Run every rule's own test hook against its own example pair."""

        results: list[HookCheck] = []
        for rule in self.rules():
            try:
                hook = resolve_hook(rule.test_hook)
            except HookError as exc:
                results.append(HookCheck(rule.id, rule.test_hook, False, str(exc)))
                continue
            try:
                passed = bool(hook(rule.to_dict(), rule.example.get("source"), rule.example.get("target")))
                results.append(HookCheck(rule.id, rule.test_hook, passed))
            except Exception as exc:  # pragma: no cover - hook blew up
                results.append(HookCheck(rule.id, rule.test_hook, False, f"{type(exc).__name__}: {exc}"))
        return results

    def roundtrip(self) -> bool:
        """Save, reload and compare — used by tests and by ``learn rules``."""

        before = [r.to_dict() for r in self.rules()]
        self.save([Rule.from_dict(r) for r in before])
        after = [r.to_dict() for r in self.rules()]
        return before == after
