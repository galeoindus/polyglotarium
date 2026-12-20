"""Wire ``polyglot quality`` into the top-level CLI.

Two lines in ``polyglot/__main__.py`` are enough:

    from .evaluation.cli import add_quality_parser, run_quality
    add_quality_parser(subparsers)
"""
from __future__ import annotations

import argparse
from typing import Sequence

from . import run


def add_quality_parser(subparsers, *, name: str = "quality", **kwargs):
    """Register the ``quality`` subcommand on an existing argparse subparsers object."""
    parent = run.build_parser(add_help=False)
    parser = subparsers.add_parser(
        name,
        parents=[parent],
        help="score translation quality per language and direction",
        description="Score translation quality per language and direction on a six-dimension rubric.",
        **kwargs,
    )
    parser.set_defaults(handler=lambda ns: run.main(ns._quality_argv))
    return parser


def run_quality(argv: Sequence[str], root=None) -> int:
    """Entry point used by ``python3 -m polyglot quality ...``."""
    return run.main(list(argv), root=root)
