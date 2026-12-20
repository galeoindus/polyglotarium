"""Locate the engine's translator and call it, without the harness knowing its shape.

The evaluation harness must work against a rule-based engine whose entry point is
allowed to move.  :class:`EngineAdapter` tries, in order:

1. an in-process callable — ``polyglot.translate``, ``polyglot.engine.translate``,
   or a ``Translator`` class in either module;
2. the command line — ``python -m polyglot translate --pack .. --direction .. --text ..``.

The first recipe that returns a string wins and is reused for the rest of the
run.  If none work the adapter raises :class:`TranslatorUnavailable`, and the
runner records the case as an engine failure rather than crashing.
"""
from __future__ import annotations

import importlib
import inspect
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable


class TranslatorUnavailable(Exception):
    """No usable translator entry point could be found."""


class TranslatorFailed(Exception):
    """The translator was found but failed on this input."""


_MODULES = ("polyglot", "polyglot.engine", "polyglot.api", "polyglot.core", "polyglot.translator")
_FUNCTIONS = ("translate", "translate_text", "run", "translate_sentence")
_CLASSES = ("Translator", "Engine")


def _bind(fn: Callable[..., Any], *, text: str, pack: str, direction: str) -> Any:
    """Call ``fn`` with whatever of (text, pack, direction) it actually accepts."""
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        return fn(pack, direction, text)
    params = list(sig.parameters.values())
    if any(p.kind is p.VAR_KEYWORD for p in params):
        return fn(text=text, pack=pack, direction=direction)
    names = {p.name for p in params if p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)}
    kwargs: dict[str, Any] = {}
    for canonical, aliases in (
        ("text", ("text", "sentence", "source", "input", "src")),
        ("pack", ("pack", "language", "code", "lang")),
        ("direction", ("direction", "dir", "pair")),
    ):
        for alias in aliases:
            if alias in names:
                kwargs[alias] = {"text": text, "pack": pack, "direction": direction}[canonical]
                break
    if len(kwargs) == len([p for p in params if p.default is p.empty and p.kind in (p.POSITIONAL_OR_KEYWORD,)]):
        return fn(**kwargs)
    if len(kwargs) >= 2:
        return fn(**kwargs)
    raise TypeError(f"cannot bind {fn!r}")


class EngineAdapter:
    """A callable ``translate(text, pack, direction) -> str`` with a cached recipe."""

    def __init__(self, root: Path | str):
        self.root = Path(root)
        self._recipe: Callable[..., str] | None = None
        self.recipe_name: str = "unresolved"
        self.errors: list[str] = []

    # -- resolution ---------------------------------------------------------
    def _recipes(self) -> list[tuple[str, Callable[..., str]]]:
        found: list[tuple[str, Callable[..., str]]] = []
        for mod_name in _MODULES:
            try:
                module = importlib.import_module(mod_name)
            except Exception as exc:  # pragma: no cover - depends on tree
                self.errors.append(f"import {mod_name}: {exc}")
                continue
            for fn_name in _FUNCTIONS:
                fn = getattr(module, fn_name, None)
                if callable(fn) and not inspect.isclass(fn):
                    found.append((f"{mod_name}.{fn_name}", self._wrap_function(fn)))
            for cls_name in _CLASSES:
                cls = getattr(module, cls_name, None)
                if inspect.isclass(cls):
                    found.append((f"{mod_name}.{cls_name}", self._wrap_class(cls, mod_name)))
        found.append(("subprocess:python -m polyglot translate", self._wrap_subprocess()))
        return found

    def _wrap_function(self, fn: Callable[..., Any]) -> Callable[..., str]:
        def call(text: str, pack: str, direction: str) -> str:
            result = _bind(fn, text=text, pack=pack, direction=direction)
            if not isinstance(result, str):
                raise TranslatorFailed(f"{fn.__name__} returned {type(result).__name__}, not str")
            return result
        return call

    def _wrap_class(self, cls: type, mod_name: str) -> Callable[..., str]:
        def call(text: str, pack: str, direction: str) -> str:
            module = importlib.import_module(mod_name)
            loader = getattr(module, "load_pack", None)
            instance = cls(loader(pack)) if callable(loader) else cls(pack)
            method = getattr(instance, "translate", None) or getattr(instance, "run", None)
            if method is None:
                raise TranslatorFailed(f"{cls.__name__} has no translate method")
            result = _bind(method, text=text, pack=pack, direction=direction)
            if not isinstance(result, str):
                raise TranslatorFailed(f"{cls.__name__}.translate returned a non-string")
            return result
        return call

    def _wrap_subprocess(self) -> Callable[..., str]:
        def call(text: str, pack: str, direction: str) -> str:
            proc = subprocess.run(
                [sys.executable, "-m", "polyglot", "translate",
                 "--pack", pack, "--direction", direction, "--text", text],
                cwd=str(self.root), capture_output=True, text=True, timeout=120,
            )
            if proc.returncode != 0:
                raise TranslatorFailed(
                    f"`polyglot translate` exited {proc.returncode}: "
                    f"{(proc.stderr or proc.stdout).strip()[:200]}"
                )
            return proc.stdout.strip()
        return call

    def resolve(self) -> Callable[..., str]:
        if self._recipe is not None:
            return self._recipe
        probe_pack, probe_dir = "hi", "en-hi"
        for name, recipe in self._recipes():
            try:
                recipe("The water is cold.", probe_pack, probe_dir)
            except Exception as exc:
                self.errors.append(f"probe {name}: {exc}")
                continue
            self._recipe = recipe
            self.recipe_name = name
            return recipe
        raise TranslatorUnavailable(
            "no translator entry point answered the probe call; tried: "
            + "; ".join(self.errors[-6:])
        )

    # -- use ----------------------------------------------------------------
    def translate(self, text: str, pack: str, direction: str) -> str:
        recipe = self.resolve()
        try:
            return recipe(text, pack, direction)
        except TranslatorFailed:
            raise
        except Exception as exc:
            raise TranslatorFailed(f"{type(exc).__name__}: {exc}") from exc

    def __call__(self, text: str, pack: str, direction: str) -> str:
        return self.translate(text, pack, direction)


def make_translator(root: Path | str) -> EngineAdapter:
    return EngineAdapter(root)
