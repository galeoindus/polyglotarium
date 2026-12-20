"""Filesystem locations used by the engine and by ``polyglot.learning``.

Everything is resolved relative to the repository root so the package keeps
working when it is copied around, zipped, or imported from a test runner that
happens to sit in a different working directory.
"""

from __future__ import annotations

import os
from pathlib import Path

_ENV_ROOT = "POLYGLOTARIUM_ROOT"


def _looks_like_root(candidate: Path) -> bool:
    return (candidate / "packs").is_dir() and (candidate / "data").is_dir()


def find_root(start: str | os.PathLike[str] | None = None) -> Path:
    """Locate the repository root.

    Resolution order: ``$POLYGLOTARIUM_ROOT``, then ``start`` and its parents,
    then the parents of this file, then the current working directory.
    """

    env = os.environ.get(_ENV_ROOT)
    if env:
        root = Path(env).expanduser().resolve()
        if _looks_like_root(root):
            return root

    seeds: list[Path] = []
    if start is not None:
        seeds.append(Path(start).expanduser().resolve())
    seeds.append(Path(__file__).resolve().parent)
    seeds.append(Path.cwd().resolve())

    for seed in seeds:
        for candidate in (seed, *seed.parents):
            if _looks_like_root(candidate):
                return candidate

    # Fall back to the repository that contains this file.
    return Path(__file__).resolve().parent.parent


ROOT: Path = find_root()
PACKS_DIR: Path = ROOT / "packs"
DATA_DIR: Path = ROOT / "data"
DOCS_DIR: Path = ROOT / "docs"
TESTS_DIR: Path = ROOT / "tests"

CONCEPTS_FILE: Path = DATA_DIR / "concepts.json"
LANGUAGES_FILE: Path = DATA_DIR / "languages.json"
ARCHITECTURE_FILE: Path = DATA_DIR / "language-pack-architecture.json"
LEARNING_LOG_FILE: Path = DATA_DIR / "learning-log.json"


def pack_dir(code: str) -> Path:
    return PACKS_DIR / code


def staging_dir(code: str) -> Path:
    path = pack_dir(code) / "staging"
    path.mkdir(parents=True, exist_ok=True)
    return path


def rejected_dir(code: str) -> Path:
    return staging_dir(code) / "rejected"


def lexicon_file(code: str) -> Path:
    return pack_dir(code) / "lexicon.json"


def grammar_dir(code: str) -> Path:
    return pack_dir(code) / "grammar"


def rules_file(code: str) -> Path:
    return grammar_dir(code) / "rules.json"


def exceptions_file(code: str) -> Path:
    return grammar_dir(code) / "exceptions.json"


def profile_file(code: str) -> Path:
    return pack_dir(code) / "language-profile.json"
