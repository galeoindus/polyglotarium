"""Test hooks for grammar rules.

A rule without a hook is a rule nobody checks. Every rule in the registry must
name one, as ``"module:attribute"``, and :func:`resolve_hook` must be able to
import it — otherwise the rule is rejected at registration time.

A hook is a plain callable::

    hook(rule: dict, source: str | None = None, target: str | None = None) -> bool

Returning ``False`` means "this rule does not hold for the data I was given".
``polyglot validate`` only checks that hooks resolve; the test suite and
``polyglot learn rules --check`` actually run them.
"""

from __future__ import annotations

import importlib
from typing import Any, Callable

Hook = Callable[..., bool]


class HookError(LookupError):
    """Raised when a test hook reference cannot be resolved."""


def _example(rule: dict[str, Any]) -> dict[str, Any]:
    example = rule.get("example") or {}
    return example if isinstance(example, dict) else {}


def nonempty_pair(rule: dict[str, Any], source: str | None = None, target: str | None = None) -> bool:
    """The rule must carry a usable example pair (or a usable translation pair)."""

    example = _example(rule)
    src = source if source is not None else example.get("source", "")
    tgt = target if target is not None else example.get("target", "")
    return bool(str(src).strip()) and bool(str(tgt).strip())


def id_matches_scope(rule: dict[str, Any], source: str | None = None, target: str | None = None) -> bool:
    """The rule id must be prefixed with its scope language, so ids stay greppable."""

    rule_id = str(rule.get("id", ""))
    language = str((rule.get("scope") or {}).get("language", ""))
    return bool(language) and rule_id.split(".", 1)[0] == language


def scope_matches_module(rule: dict[str, Any], source: str | None = None, target: str | None = None) -> bool:
    """The second segment of the id must agree with ``scope.module``."""

    parts = str(rule.get("id", "")).split(".")
    module = str((rule.get("scope") or {}).get("module", ""))
    if len(parts) < 3 or not module:
        return False
    return parts[1] == module


def script_pair(rule: dict[str, Any], source: str | None = None, target: str | None = None) -> bool:
    """The example pair must show two *different* writing systems.

    A "translation" whose two sides are written in the same script is almost
    always a copy-paste slip, so the hook refuses it.
    """

    from .schema import detect_script

    example = _example(rule)
    src = str(source if source is not None else example.get("source", ""))
    tgt = str(target if target is not None else example.get("target", ""))
    if not src.strip() or not tgt.strip():
        return False
    src_scripts = detect_script(src)
    tgt_scripts = detect_script(tgt)
    if not src_scripts or not tgt_scripts:
        return True
    return src_scripts != tgt_scripts


def serialises_cleanly(rule: dict[str, Any], source: str | None = None, target: str | None = None) -> bool:
    """The rule must survive a JSON round-trip unchanged (no tuples, sets, ...)."""

    import json

    try:
        return json.loads(json.dumps(rule, ensure_ascii=False)) == rule
    except (TypeError, ValueError):
        return False


HOOKS: dict[str, Hook] = {
    "polyglot.learning.hooks:nonempty_pair": nonempty_pair,
    "polyglot.learning.hooks:id_matches_scope": id_matches_scope,
    "polyglot.learning.hooks:scope_matches_module": scope_matches_module,
    "polyglot.learning.hooks:script_pair": script_pair,
    "polyglot.learning.hooks:serialises_cleanly": serialises_cleanly,
}


def resolve_hook(reference: str) -> Hook:
    """Resolve ``"module:attribute"`` to a callable.

    Raises :class:`HookError` with an actionable message when the reference is
    malformed, the module cannot be imported, or the attribute is missing or
    not callable.
    """

    if not isinstance(reference, str) or ":" not in reference:
        raise HookError(
            f"test hook {reference!r} must look like 'module:attribute', "
            "e.g. polyglot.learning.hooks:nonempty_pair"
        )
    module_name, _, attr = reference.partition(":")
    if not module_name or not attr:
        raise HookError(f"test hook {reference!r} is missing its module or attribute part")
    try:
        module = importlib.import_module(module_name)
    except ImportError as exc:
        raise HookError(f"cannot import module {module_name!r} for test hook {reference!r}: {exc}") from exc
    try:
        candidate = getattr(module, attr)
    except AttributeError as exc:
        raise HookError(
            f"module {module_name!r} has no attribute {attr!r} (test hook {reference!r})"
        ) from exc
    if not callable(candidate):
        raise HookError(f"test hook {reference!r} resolves to a non-callable {type(candidate).__name__}")
    return candidate


def available_hooks() -> dict[str, str]:
    """The built-in hooks, with a one-line description each."""

    return {
        "polyglot.learning.hooks:nonempty_pair": "example pair must have non-empty source and target",
        "polyglot.learning.hooks:id_matches_scope": "rule id must be prefixed with its scope language",
        "polyglot.learning.hooks:scope_matches_module": "second id segment must equal scope.module",
        "polyglot.learning.hooks:script_pair": "example sides must be in different writing systems",
        "polyglot.learning.hooks:serialises_cleanly": "rule must survive a JSON round-trip",
    }
