"""Polyglotarium — an offline, rule-based translation engine with self-contained packs.

Quick start::

    from polyglot import Translator

    t = Translator()                       # loads packs/hi
    t.translate("She reads a book.").text  # 'वह एक किताब पढ़ती है।'
    t.translate("मैं ठीक हूँ।").text          # 'I am fine.'
"""

from __future__ import annotations

__version__ = "2.0.0"
__all__ = ["Translator", "Translation", "Pack", "EnglishToHindi", "HindiToEnglish",
           "__version__"]

from .engine import Translation, Translator
from .grammar_en_hi import EnglishToHindi
from .grammar_hi_en import HindiToEnglish
from .pack import Pack
