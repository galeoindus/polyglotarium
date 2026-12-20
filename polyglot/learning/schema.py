"""Proposal schema: what may be staged, and the rules it must satisfy.

Nothing in this module touches the disk. It is pure shape-checking so that both
the intake pipeline and ``polyglot validate`` can agree on what "valid" means.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

KINDS = ("word", "sense", "example", "rule", "exception")

MODULE_FOR_KIND = {
    "word": "lexicon",
    "sense": "lexicon",
    "example": "examples",
    "rule": "grammar",
    "exception": "grammar",
}

POS_TAGS = ("noun", "verb", "adj", "adv", "pron", "postp", "particle", "num", "conj")

REGISTERS = ("neutral", "formal", "informal", "literary", "colloquial", "technical")

RULE_STATUSES = ("active", "proposed", "deprecated")

EXAMPLE_SOURCES = ("pack", "proposal")

MAX_TEXT = 200

#: Unicode ranges used to decide whether a lemma is written in the script the
#: pack declares. Ordered so that the first match wins; every range here is a
#: real block, no inference involved.
SCRIPT_RANGES: dict[str, tuple[tuple[int, int], ...]] = {
    "Latin": ((0x0041, 0x005A), (0x0061, 0x007A), (0x00C0, 0x024F), (0x1E00, 0x1EFF)),
    "Devanagari": ((0x0900, 0x097F), (0xA8E0, 0xA8FF)),
    "Bengali": ((0x0980, 0x09FF),),
    "Gurmukhi": ((0x0A00, 0x0A7F),),
    "Gujarati": ((0x0A80, 0x0AFF),),
    "Odia": ((0x0B00, 0x0B7F),),
    "Tamil": ((0x0B80, 0x0BFF),),
    "Telugu": ((0x0C00, 0x0C7F),),
    "Kannada": ((0x0C80, 0x0CFF),),
    "Malayalam": ((0x0D00, 0x0D7F),),
    "Sinhala": ((0x0D80, 0x0DFF),),
    "Thai": ((0x0E00, 0x0E7F),),
    "Arabic": ((0x0600, 0x06FF), (0x0750, 0x077F), (0xFB50, 0xFDFF)),
    "Meitei Mayek": ((0xABC0, 0xABFF),),
    "Ol Chiki": ((0x1C50, 0x1C7F),),
    "Japanese": ((0x3040, 0x30FF), (0x4E00, 0x9FFF)),
}

RULE_ID_RE = re.compile(r"^[a-z]{2,3}\.[a-z0-9_]+(\.[a-z0-9_]+)*$")


@dataclass(frozen=True)
class ProposalIssue:
    """A single reason a proposal was rejected."""

    code: str
    message: str
    field: str = ""

    def to_dict(self) -> dict[str, str]:
        return {"code": self.code, "message": self.message, "field": self.field}

    def __str__(self) -> str:
        suffix = f" ({self.field})" if self.field else ""
        return f"{self.code}: {self.message}{suffix}"


def detect_script(text: str) -> set[str]:
    """Return every writing system that has at least one letter in ``text``."""

    found: set[str] = set()
    for ch in text:
        code = ord(ch)
        for name, ranges in SCRIPT_RANGES.items():
            if any(lo <= code <= hi for lo, hi in ranges):
                found.add(name)
                break
    return found


def is_script_consistent(script: str, text: str) -> bool:
    found = detect_script(text)
    if not found:
        return True  # digits, punctuation, emoji only — nothing to contradict
    return found == {script}


def _text_ok(value: Any, field: str, issues: list[ProposalIssue], max_len: int = MAX_TEXT) -> None:
    if not isinstance(value, str) or not value.strip():
        issues.append(ProposalIssue("E_EMPTY_FIELD", f"'{field}' must be a non-empty string", field))
        return
    if value != value.strip():
        issues.append(ProposalIssue("E_WHITESPACE", f"'{field}' has leading/trailing whitespace", field))
    if len(value) > max_len:
        issues.append(
            ProposalIssue("E_TOO_LONG", f"'{field}' exceeds {max_len} characters", field)
        )


def check_lemma_shape(lemma: Any, pos: Any, issues: list[ProposalIssue]) -> None:
    _text_ok(lemma, "lemma", issues, max_len=64)
    if isinstance(lemma, str) and " " in lemma.strip():
        issues.append(
            ProposalIssue("E_LEMMA_HAS_SPACE", "a lemma must be a single word, not a phrase", "lemma")
        )
    if pos not in POS_TAGS:
        issues.append(
            ProposalIssue("E_BAD_POS", f"pos must be one of {', '.join(POS_TAGS)}", "pos")
        )


def check_example_shape(example: Any, issues: list[ProposalIssue], prefix: str = "example") -> None:
    if not isinstance(example, dict):
        issues.append(ProposalIssue("E_EXAMPLE_SHAPE", f"'{prefix}' must be an object", prefix))
        return
    _text_ok(example.get("text"), f"{prefix}.text", issues)
    _text_ok(example.get("translation_en"), f"{prefix}.translation_en", issues)
    source = example.get("source", "proposal")
    if source not in EXAMPLE_SOURCES:
        issues.append(
            ProposalIssue(
                "E_EXAMPLE_SOURCE",
                f"'{prefix}.source' must be one of {', '.join(EXAMPLE_SOURCES)} "
                "(use 'proposal' for a sentence you are proposing, 'pack' for one already in the pack)",
                f"{prefix}.source",
            )
        )


def check_rule_shape(payload: dict[str, Any], issues: list[ProposalIssue]) -> None:
    rule_id = payload.get("id")
    if not isinstance(rule_id, str) or not RULE_ID_RE.match(rule_id):
        issues.append(
            ProposalIssue(
                "E_RULE_ID",
                "rule id must look like '<lang>.<module>.<name>', e.g. hi.case.ergative_ne",
                "id",
            )
        )
    scope = payload.get("scope")
    if not isinstance(scope, dict):
        issues.append(ProposalIssue("E_RULE_SCOPE", "rule needs a scope object", "scope"))
    else:
        if not scope.get("language"):
            issues.append(ProposalIssue("E_RULE_SCOPE", "scope.language is required", "scope.language"))
        if not scope.get("module"):
            issues.append(ProposalIssue("E_RULE_SCOPE", "scope.module is required", "scope.module"))
    _text_ok(payload.get("statement"), "statement", issues, max_len=400)
    example = payload.get("example")
    if not isinstance(example, dict):
        issues.append(
            ProposalIssue(
                "E_RULE_EXAMPLE",
                "a rule must ship an example pair {source, target}",
                "example",
            )
        )
    else:
        _text_ok(example.get("source"), "example.source", issues)
        _text_ok(example.get("target"), "example.target", issues)
    hook = payload.get("test_hook")
    if not isinstance(hook, str) or ":" not in hook:
        issues.append(
            ProposalIssue(
                "E_RULE_HOOK",
                "test_hook must be a 'module:attribute' reference, e.g. polyglot.learning.hooks:nonempty_pair",
                "test_hook",
            )
        )
    if payload.get("status", "active") not in RULE_STATUSES:
        issues.append(
            ProposalIssue("E_RULE_STATUS", f"status must be one of {', '.join(RULE_STATUSES)}", "status")
        )
