"""The discourse layer: clauses, connectives, converbs, light verbs, particles.

A single-clause engine translates a sentence; a translator of prose has to
translate a *chain* of clauses and keep the relations between them. This module
finds the joins and names them, so the transfer modules can translate each
clause and then put the relation back.

Everything it knows is data — ``packs/<code>/grammar/discourse.json`` — so a
second language can describe its own joins without touching this code.
"""

from __future__ import annotations

from dataclasses import dataclass, field

RELATIVE_STEMS = ("जो", "जिस", "जिन", "जिसने", "जिन्होंने", "जिसे", "जिन्हें",
                  "जिसका", "जिनका", "जहाँ", "जब", "जैसा", "जैसे", "जितना", "जितने")
CORRELATIVE_STEMS = ("वह", "वे", "उस", "उन", "उसने", "उन्होंने", "उसे", "उन्हें",
                     "उसका", "उनका", "वहाँ", "तब", "वैसा", "वैसे", "उतना", "उतने")

# English connectives that open a subordinate clause
EN_SUBORDINATORS = {
    "because": "क्योंकि", "although": "हालाँकि", "though": "हालाँकि",
    "when": "जब", "while": "जबकि", "if": "अगर", "unless": "जब तक",
    "after": "के बाद", "before": "से पहले", "since": "क्योंकि",
    "so": "इसलिए", "that": "कि", "until": "जब तक", "whereas": "जबकि",
}
EN_COORDINATORS = {"and": "और", "but": "लेकिन", "or": "या"}


@dataclass
class Span:
    """One clause of a longer sentence."""

    words: list[str]
    role: str = "main"          # main | relative | complement | converb | subordinate
    connective: str | None = None
    converb: str | None = None
    marker: str | None = None   # the relative or correlative word that opened it

    @property
    def text(self) -> str:
        return " ".join(self.words)


@dataclass
class Chain:
    spans: list[Span] = field(default_factory=list)
    kind: str = "single"        # single | coordinated | subordinated | relative | reported | converb

    def main(self) -> Span | None:
        for span in self.spans:
            if span.role == "main":
                return span
        return self.spans[0] if self.spans else None


class Discourse:
    def __init__(self, data: dict):
        self.data = data or {}
        self.connectives = {c["hi"]: c for c in self.data.get("connectives", [])}
        self.connectives_en = {}
        for c in self.data.get("connectives", []):
            self.connectives_en.setdefault(c["en"], c)
        self.light_verbs = {v["vector"]: v for v in self.data.get("light_verbs", [])}
        self.particles = {p["hi"]: p for p in self.data.get("particles", [])}
        self.converbs = sorted(self.data.get("converbs", []),
                               key=lambda c: -len(c["suffix"]))
        self.relatives = self.data.get("relative_correlatives", [])

    # ---- connective lookup -------------------------------------------
    def en_for(self, hi_word: str) -> str | None:
        row = self.connectives.get(hi_word)
        return row["en"] if row else None

    def hi_for(self, en_word: str) -> str | None:
        row = self.connectives_en.get(en_word)
        return row["hi"] if row else None

    # ---- light verbs --------------------------------------------------
    def split_light_verb(self, stem: str, vector: str) -> dict | None:
        row = self.light_verbs.get(vector)
        if row is None:
            return None
        return row

    def particle(self, word: str) -> dict | None:
        return self.particles.get(word)

    # ---- Hindi clause chain ------------------------------------------
    def split_hi(self, words: list[str]) -> Chain:
        words = [w for w in words if w not in ("।", "॥", ",", ";")]
        if not words:
            return Chain()

        # 0. negative converb: बिना … के / …-ए बिना
        for i, w in enumerate(words):
            if w == "बिना" and i < len(words) - 1:
                end = i + 1
                if end + 1 < len(words) and words[end + 1] == "के":
                    end += 1
                neg = Span(words[i:end + 1], role="converb", converb="बिना")
                return Chain([neg, Span(words[end + 1:], role="main")], "converb")

        # 1. converbs close the clause they are in — a chain keeps every one
        for i, w in enumerate(words):
            for conv in self.converbs:
                suffix = conv["suffix"]
                if w.endswith(suffix) and len(w) > len(suffix) + 1 and i < len(words) - 1:
                    head = w[: -len(suffix)]
                    first = Span(words[:i] + [head], role="converb", converb=suffix)
                    return Chain([first, Span(words[i + 1:], role="main")], "converb")

        # 2. relative-correlative: जो … , वह …
        for i, w in enumerate(words):
            if w in RELATIVE_STEMS or any(w.startswith(stem) for stem in ("जिस", "जिन", "जो")):
                for j in range(i + 1, len(words)):
                    if words[j] in CORRELATIVE_STEMS:
                        rel = Span(words[i:j], role="relative", marker=w)
                        main = Span(words[j:], role="main", marker=words[j])
                        return Chain([rel, main], "relative")
                break

        # 3. subordinating and coordinating connectives
        for i, w in enumerate(words):
            if w in self.connectives and 0 < i < len(words) - 1:
                row = self.connectives[w]
                if row["type"] == "complementiser":
                    return Chain([Span(words[:i], role="main"),
                                  Span(words[i + 1:], role="complement", connective=w)],
                                 "reported")
                left = Span(words[:i], role="subordinate" if row["clause"] == "hi-second" else "main",
                            connective=w)
                right = Span(words[i + 1:], role="main" if row["clause"] == "hi-second" else "subordinate")
                return Chain([left, right],
                             "subordinated" if row["type"] == "subordinating" else "coordinated")
        return Chain([Span(words, role="main")], "single")

    # ---- English clause chain ----------------------------------------
    def split_en(self, words: list[str]) -> Chain:
        if not words:
            return Chain()

        # reported speech and complements: "he said that …"
        for i, w in enumerate(words):
            if w == "that" and 0 < i < len(words) - 1:
                return Chain([Span(words[:i], role="main"),
                              Span(words[i + 1:], role="complement", connective="that")],
                             "reported")

        # subordinate clause first or second
        for i, w in enumerate(words):
            if w in EN_SUBORDINATORS and 0 < i < len(words) - 1:
                if i == 0:
                    return Chain([Span(words[1:], role="subordinate", connective=w),
                                  Span([], role="main")], "subordinated")
                return Chain([Span(words[:i], role="main"),
                              Span(words[i + 1:], role="subordinate", connective=w)],
                             "subordinated")

        # coordination
        for i, w in enumerate(words):
            if w in EN_COORDINATORS and 0 < i < len(words) - 1:
                return Chain([Span(words[:i], role="main", connective=w),
                              Span(words[i + 1:], role="main")], "coordinated")
        return Chain([Span(words, role="main")], "single")
