"""Translation quality testing for Polyglotarium.

Scores every (language, direction) pair separately on a six-dimension rubric,
stores the result under ``data/evaluation/`` and can diff it against a baseline.

    from polyglot.evaluation import run_suite, compare
    doc = run_suite(".", "hi", "en-hi")
"""
from .adapter import EngineAdapter, TranslatorFailed, TranslatorUnavailable, make_translator
from .rubric import (
    CRITERIA,
    DIMENSION_TITLES,
    DIMENSIONS,
    MAX_SCORE,
    MAX_TOTAL,
    CaseScore,
    DimensionScore,
    describe,
    score_case,
)
from .run import (
    aggregate,
    compare,
    format_comparison,
    format_report,
    load_result,
    main,
    resolve_baseline,
    result_path,
    run_suite,
    save_result,
)
from .suite import (
    CONSTRUCTIONS,
    Case,
    Pack,
    PackError,
    Suite,
    all_directions,
    infer_construction,
    list_packs,
    load_cases,
    load_pack,
    load_suite,
)

__all__ = [
    "CRITERIA", "DIMENSION_TITLES", "DIMENSIONS", "MAX_SCORE", "MAX_TOTAL",
    "CONSTRUCTIONS", "Case", "CaseScore", "DimensionScore", "EngineAdapter",
    "Pack", "PackError", "Suite", "TranslatorFailed", "TranslatorUnavailable",
    "aggregate", "all_directions", "compare", "describe", "format_comparison",
    "format_report", "infer_construction", "list_packs", "load_cases",
    "load_pack", "load_result", "load_suite", "main", "make_translator",
    "resolve_baseline", "result_path", "run_suite", "save_result", "score_case",
]
