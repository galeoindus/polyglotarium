"""Learning & Expansion for Polyglotarium.

Everything that *changes* a language pack goes through this package:

``intake``
    Stage a proposed addition in ``packs/<code>/staging/``, validate it against
    the pack schema and the concept layer, then promote it into the live files.

``rules``
    A registry for grammar rules and exceptions. Every rule carries an id, a
    scope, an example pair and a test hook, so an added rule cannot be
    invisible to the test suite.

``report``
    What was learned per language: counts by module, staged vs promoted vs
    rejected, with reasons.

The invariant the package exists to protect: **nothing enters a live pack
without a validation pass**, and every promotion is recorded with who, what
and why in ``data/learning-log.json``.
"""

from .hooks import available_hooks, resolve_hook  # noqa: F401
from .intake import Intake, PromotionResult, StagingResult  # noqa: F401
from .log import LearningLog  # noqa: F401
from .report import LearningReport  # noqa: F401
from .rules import Rule, RuleExists, RuleRegistry, RuleValidationError  # noqa: F401
from .schema import KINDS, MODULE_FOR_KIND, POS_TAGS, ProposalIssue, detect_script  # noqa: F401

__all__ = [
    "Intake",
    "StagingResult",
    "PromotionResult",
    "LearningLog",
    "LearningReport",
    "Rule",
    "RuleRegistry",
    "RuleExists",
    "RuleValidationError",
    "ProposalIssue",
    "KINDS",
    "MODULE_FOR_KIND",
    "POS_TAGS",
    "detect_script",
    "resolve_hook",
    "available_hooks",
]
