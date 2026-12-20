"""English → Hindi grammar transfer.

A rule-based transfer stage, not a statistical one: the English clause is
segmented (subject · verb group · complements), tense and aspect are read off
the auxiliaries, the pieces are re-ordered into Hindi's SOV shape, case markers
and postpositions are attached, and the verb is inflected to agree.

Every rule that fires is recorded in ``notes`` so a translation can explain
itself.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import morphology as morph
from .lexicon import Entry, Lexicon
from .tokenizer import Token, lemma_en, tokenize_en

WH_WORDS = {
    "what": "क्या", "who": "कौन", "whom": "किसे", "whose": "किसका",
    "where": "कहाँ", "when": "कब", "why": "क्यों", "how": "कैसे",
    "which": "कौन-सा",
}

DETERMINERS = {"the", "a", "an", "this", "that", "these", "those", "some",
               "any", "every", "each", "all", "no", "my", "your", "his", "her",
               "its", "our", "their", "much", "many", "few", "little", "several"}

POSSESSIVES = {"my", "your", "his", "her", "its", "our", "their"}

AUXILIARIES = {"is", "am", "are", "was", "were", "be", "been", "being",
               "have", "has", "had", "do", "does", "did", "will", "shall",
               "would", "should", "can", "could", "may", "might", "must"}

MODALS = {"can", "could", "may", "might", "must", "should", "would", "will", "shall"}

COPULA_FORMS = {"is", "am", "are", "was", "were"}

NUMBER_VALUES = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
    "twenty": 20, "fifty": 50, "hundred": 100, "thousand": 1000, "million": 1000000,
}


@dataclass
class NP:
    """A noun phrase, before it is given a Hindi case."""

    kind: str = "noun"                 # noun | pron | number
    entry: Entry | None = None
    pronoun: dict | None = None
    det: str = ""
    possessive: "NP | None" = None
    adjs: list[Entry] = field(default_factory=list)
    number: str = "sg"
    gender: str = "m"
    person: str = "3"
    honorific: str = "neutral"
    proper: bool = False
    surface: str = ""
    count: int | None = None

    def is_empty(self) -> bool:
        return not (self.entry or self.pronoun or self.proper or self.adjs or self.count)


@dataclass
class PP:
    prep: str
    np: NP


@dataclass
class Clause:
    subject: NP | None = None
    verb: Entry | None = None
    tense: str = "present_simple"
    negative: bool = False
    question: str | None = None       # None | 'yesno' | the Hindi wh word
    imperative: bool = False
    objects: list[NP | PP] = field(default_factory=list)
    adverbs: list[str] = field(default_factory=list)
    predicate_np: NP | None = None    # copula complement
    predicate_adj: Entry | None = None
    predicate_pp: PP | None = None
    modal: str | None = None
    passive: bool = False
    copula: bool = False


class EnglishToHindi:
    def __init__(self, lexicon: Lexicon, pronouns: dict, prepositions: dict,
                 postpositions: dict | None = None, proper_nouns: dict | None = None):
        self.lex = lexicon
        self.pronouns = pronouns
        self.preps = prepositions
        self.postpositions = postpositions or {}
        self.proper_nouns = proper_nouns or {}
        self.notes: list[str] = []

    # ------------------------------------------------------------------
    def translate(self, sentence: str, gender: str = "m", honorific: str = "neutral") -> tuple[str, list[str]]:
        self.notes = []
        tokens = [t for t in tokenize_en(sentence) if t.kind == "word" or t.text in ("?", "!")]
        if not tokens:
            return "", []
        clause = self.parse(tokens)
        hindi = self.render(clause, gender, honorific)
        return hindi, self.notes

    # ------------------------------------------------------------------
    # parsing
    # ------------------------------------------------------------------
    def parse(self, tokens: list[Token]) -> Clause:
        clause = Clause()
        words = [t.lower for t in tokens if t.kind == "word"]
        if not words:
            return clause
        if any(t.text == "?" for t in tokens):
            clause.question = "क्या"
        if words[0] in WH_WORDS and (clause.question or len(words) <= 6):
            clause.question = WH_WORDS[words[0]]
            words = words[1:]
        if not words:
            return clause

        main_idx, start, end = self._find_verb_group(words)
        if main_idx is None:
            # no verb at all: nominal sentence
            clause.predicate_np = self._parse_np(words, 0)[0]
            clause.copula = True
            return clause

        main_word = words[main_idx]
        aux = [w for w in words[start:end] if w != main_word]
        entry, tag = self.lex.verb_en(main_word)
        if entry is None and main_word in AUXILIARIES:
            entry, tag = self.lex.lookup_en("be")
        if entry is None:
            self.notes.append(f"unknown verb: {main_word}")
        clause.verb = entry
        clause.negative = "not" in aux or "never" in words
        clause.tense, clause.modal, clause.passive = self._tense(aux, main_word, tag, entry)
        if clause.passive:
            self.notes.append("passive voice rendered as an active Hindi clause")

        # "is/am/are/was/were" as the only verb is a copula, not a habitual
        if entry is not None and entry.en == "be" and main_word in COPULA_FORMS \
                and not [a for a in aux if a != "not"]:
            clause.copula = True
            clause.tense = "past_simple" if main_word in ("was", "were") else "present_simple"

        pre_verb = [w for w in words[:start] if w not in ("please", "kindly", "just")]
        clause.imperative = (not pre_verb and clause.tense == "present_simple"
                             and not clause.copula)

        # subject: everything before the verb group
        if clause.imperative:
            subj_words: list[str] = []
        else:
            subj_words = words[:start]
        if subj_words:
            clause.subject = self._parse_np(subj_words, 0)[0]
        elif clause.question:
            # inversion: "where are you?" — the subject follows the verb
            subj_words = words[end:]
            if subj_words:
                clause.subject = self._parse_np(subj_words, 0)[0]
                end = len(words)
        if clause.subject is None or clause.subject.is_empty():
            clause.subject = self._default_subject()

        # complements
        rest = words[end:]
        i = 0
        while i < len(rest):
            w = rest[i]
            if w in self.preps:
                np_, i = self._parse_np(rest, i + 1)
                if np_.is_empty():
                    i += 1
                    continue
                comp = PP(w, np_)
                if clause.copula and clause.predicate_pp is None and not clause.objects:
                    clause.predicate_pp = comp
                else:
                    clause.objects.append(comp)
                continue
            entry, tag = self.lex.lookup_en(w)
            if entry is not None and entry.pos == "adv":
                clause.adverbs.append(entry.hi)
                i += 1
                continue
            np_, new_i = self._parse_np(rest, i)
            if new_i == i:
                i += 1
                continue
            i = new_i
            if np_.is_empty():
                continue
            if clause.copula and clause.predicate_np is None and not clause.objects:
                if np_.entry is None and np_.adjs and np_.kind == "noun":
                    clause.predicate_adj = np_.adjs[0]
                else:
                    clause.predicate_np = np_
            else:
                clause.objects.append(np_)
        return clause

    def _find_verb_group(self, words: list[str]) -> tuple[int | None, int, int]:
        """Locate the main verb, skipping an auxiliary that owns a later verb."""
        verb_at: list[int] = []
        for i, w in enumerate(words):
            entry, _ = self.lex.verb_en(w)
            if entry is not None:
                verb_at.append(i)
        main_idx: int | None = None
        for i in verb_at:
            w = words[i]
            if w in AUXILIARIES and any(j > i for j in verb_at):
                continue
            main_idx = i
            break
        if main_idx is None and verb_at:
            main_idx = verb_at[0]
        if main_idx is None:
            for i, w in enumerate(words):
                if w in AUXILIARIES:
                    main_idx = i
                    break
        if main_idx is None:
            return None, 0, 0

        start = main_idx
        while start > 0 and words[start - 1] in AUXILIARIES | {"not", "never", "just", "also"}:
            start -= 1
        end = main_idx + 1
        while end < len(words) and words[end] in AUXILIARIES | {"not"}:
            end += 1
        return main_idx, start, end

    def _tense(self, aux: list[str], main_word: str, tag: str, entry: Entry | None) -> tuple[str, str | None, bool]:
        has = set(aux)
        gerund = tag == "gerund" or main_word.endswith("ing")
        participle = tag in ("past", "participle")
        modal = next((m for m in MODALS if m in has), None)

        if "will" in has or "shall" in has:
            return ("future_continuous" if "be" in has else "future_simple"), modal, False
        if "had" in has:
            return ("past_continuous" if "been" in has else "past_perfect"), modal, False
        if "have" in has or "has" in has:
            return "present_perfect", modal, False
        if ("is" in has or "are" in has or "am" in has) and gerund:
            return "present_continuous", modal, False
        if ("was" in has or "were" in has) and gerund:
            return "past_continuous", modal, False
        if ("was" in has or "were" in has) and participle:
            return "past_simple", modal, True
        if ("is" in has or "are" in has or "am" in has) and participle:
            return "present_perfect", modal, True
        if "was" in has or "were" in has:
            return "past_simple", modal, False
        if "is" in has or "are" in has or "am" in has:
            return "present_simple", modal, False
        if "did" in has or participle or tag == "past":
            return "past_simple", modal, False
        return "present_simple", modal, False

    def _default_subject(self) -> NP:
        return NP(kind="pron", pronoun=self.pronouns.get("they"), person="3", number="pl")

    def _parse_np(self, words: list[str], i: int) -> tuple[NP, int]:
        np_ = NP()
        while i < len(words):
            w = words[i]
            if w in DETERMINERS:
                if w in ("this", "that", "these", "those"):
                    nxt = words[i + 1] if i + 1 < len(words) else ""
                    nxt_entry, _ = self.lex.lookup_en(nxt) if nxt else (None, "")
                    if not (nxt_entry is not None and nxt_entry.pos in ("noun", "adj")) and nxt not in self.pronouns:
                        row = self.pronouns.get(w)
                        if row is not None:
                            np_.kind = "pron"
                            np_.pronoun = row
                            np_.person = row.get("person", "3")
                            np_.number = "pl" if w in ("these", "those") else row.get("number", "sg")
                            np_.gender = row.get("gender", "m")
                            np_.honorific = row.get("honorific", "neutral")
                            np_.surface = w
                            i += 1
                            return np_, i
                if w in POSSESSIVES:
                    nxt = words[i + 1] if i + 1 < len(words) else ""
                    nxt_entry, _ = self.lex.lookup_en(nxt) if nxt else (None, "")
                    takes_noun = bool(nxt) and (
                        (nxt_entry is not None and nxt_entry.pos in ("noun", "adj"))
                        or nxt in self.pronouns
                    )
                    if not takes_noun and np_.is_empty():
                        # "I saw her" — pronoun object, not a possessive
                        row = self.pronouns.get(w)
                        if row:
                            np_.kind = "pron"
                            np_.pronoun = row
                            np_.person = row.get("person", "3")
                            np_.number = row.get("number", "sg")
                            np_.gender = row.get("gender", "m")
                            np_.honorific = row.get("honorific", "neutral")
                            np_.surface = w
                            i += 1
                            return np_, i
                    np_.possessive = NP(kind="pron", pronoun=self.pronouns.get(w))
                np_.det = w
                i += 1
                continue
            if w in self.pronouns:
                row = self.pronouns[w]
                np_.kind = "pron"
                np_.pronoun = row
                np_.person = row.get("person", "3")
                np_.number = row.get("number", "sg")
                np_.gender = row.get("gender", "m")
                np_.honorific = row.get("honorific", "neutral")
                np_.surface = w
                i += 1
                return np_, i
            if w.isdigit():
                np_.count = int(w)
                i += 1
                continue
            entry, tag = self.lex.lookup_en(w)
            if entry is None:
                if np_.is_empty():
                    np_.proper = True
                    np_.surface = w
                    np_.gender = "m"
                    i += 1
                    # multi-word proper names: "New Delhi"
                    while i < len(words) and self.lex.lookup_en(words[i])[0] is None and words[i] not in self.preps:
                        np_.surface += " " + words[i]
                        i += 1
                break
            if entry.pos == "adj":
                np_.adjs.append(entry)
                i += 1
                continue
            if entry.pos == "num":
                np_.count = NUMBER_VALUES.get(entry.en.lower(), np_.count or 1)
                i += 1
                continue
            if entry.pos == "noun":
                np_.entry = entry
                np_.gender = entry.gender
                np_.number = "pl" if tag == "plural" else entry.number
                np_.surface = w
                i += 1
                if i < len(words) and words[i] == "of":
                    inner, i = self._parse_np(words, i + 1)
                    if not inner.is_empty():
                        np_.possessive = inner
                return np_, i
            if entry.pos == "adv":
                break
            i += 1
        return np_, i

    # ------------------------------------------------------------------
    # generation
    # ------------------------------------------------------------------
    def render(self, clause: Clause, speaker_gender: str, honorific: str) -> str:
        special = self._render_special(clause, speaker_gender, honorific)
        if special:
            return special

        parts: list[str] = []
        if clause.question:
            parts.append(clause.question)

        ergative = False
        if clause.verb is not None and not clause.copula:
            ergative = (clause.verb.transitivity in ("transitive", "ditransitive")
                        and clause.tense in ("past_simple", "past_perfect", "present_perfect")
                        and not clause.imperative)

        if clause.subject is not None and not clause.imperative:
            parts.append(self.render_np(clause.subject, "erg" if ergative else "dir",
                                        speaker_gender, honorific))

        parts.extend(clause.adverbs)
        for comp in clause.objects:
            if isinstance(comp, PP):
                parts.append(self.render_pp(comp, speaker_gender, honorific))
            else:
                parts.append(self.render_np(comp, "dat" if self._needs_dat(comp) else "dir",
                                            speaker_gender, honorific))

        if clause.copula:
            predicate = ""
            if clause.predicate_pp is not None:
                predicate = self.render_pp(clause.predicate_pp, speaker_gender, honorific)
            elif clause.predicate_np is not None:
                predicate = self.render_np(clause.predicate_np, "dir", speaker_gender, honorific)
            elif clause.predicate_adj is not None:
                gender = speaker_gender if (clause.subject and clause.subject.person == "1") else (
                    clause.subject.gender if clause.subject else "m")
                number = clause.subject.number if clause.subject else "sg"
                predicate = morph.adjective(clause.predicate_adj.as_adj(), gender, number)
            if predicate:
                parts.append(predicate)
            if clause.negative:
                parts.append("नहीं")
            subj = clause.subject or NP()
            gender = speaker_gender if subj.person == "1" else subj.gender
            parts.append(morph.copula("past" if clause.tense.startswith("past") else "present",
                                      subj.person, gender, subj.number, subj.honorific))
            return self._join(parts)

        if clause.negative:
            parts.append("नहीं")
        if clause.verb is not None:
            parts.append(self._verb_phrase(clause, speaker_gender, honorific, ergative))
        return self._join(parts)

    def _needs_dat(self, np_: NP) -> bool:
        if np_.kind == "pron" and np_.pronoun:
            return True
        if np_.entry and "human" in np_.entry.tags:
            return True
        return False

    def _verb_phrase(self, clause: Clause, speaker_gender: str, honorific: str, ergative: bool) -> str:
        verb = clause.verb
        assert verb is not None
        subj = clause.subject or NP(kind="pron", person="3", number="sg", gender="m")
        gender = speaker_gender if subj.person == "1" else subj.gender
        number = subj.number
        person = subj.person
        hon = subj.honorific if subj.person in ("2", "3") else "neutral"

        obj_gender, obj_number = None, "sg"
        if ergative:
            for comp in reversed(clause.objects):
                target = comp.np if isinstance(comp, PP) else comp
                if target.entry:
                    obj_gender, obj_number = target.gender, target.number
                    break
            if obj_gender is None:
                obj_gender, obj_number = "m", "sg"

        if clause.imperative:
            level = "polite" if honorific == "polite" else "neutral"
            return morph.conjugate(verb.as_verb(), "imperative", honorific=level)

        if clause.modal in ("can", "could", "may", "might"):
            sak = {"hi": "सकना", "root": "सक",
                   "perfective": {"m_sg": "सका", "f_sg": "सकी", "m_pl": "सके", "f_pl": "सकी"}}
            main = morph.conjugate(verb.as_verb(), "imperative", honorific="intimate")
            aux = morph.conjugate(sak, "present_simple", person, gender, number, hon)
            return f"{main} {aux}"
        if clause.modal in ("must", "should"):
            main = morph.conjugate(verb.as_verb(), "imperative", honorific="intimate")
            return f"{main} चाहिए"
        if clause.modal == "would":
            return morph.conjugate(verb.as_verb(), "future_simple", person, gender, number, hon)

        return morph.conjugate(
            verb.as_verb(), clause.tense, person=person, gender=gender, number=number,
            honorific=hon, ergative=ergative,
            object_gender=obj_gender, object_number=obj_number,
        )

    def _render_special(self, clause: Clause, speaker_gender: str, honorific: str) -> str | None:
        verb = clause.verb
        subj = clause.subject
        if verb is None or subj is None or clause.copula:
            return None
        lemma = verb.en
        obj = clause.objects[0] if clause.objects else None
        if obj is None:
            return None
        target = obj.np if isinstance(obj, PP) else obj
        if target.is_empty():
            return None
        subj_dat = self.render_np(subj, "dat", speaker_gender, honorific)
        obj_txt = self.render_np(target, "dir", speaker_gender, honorific)
        neg = ["नहीं"] if clause.negative else []

        if lemma in ("like", "love", "enjoy", "prefer"):
            self.notes.append("dative experiencer: पसंद होना")
            return self._join([subj_dat, obj_txt, "पसंद"] + neg + ["है"])

        if lemma == "want":
            self.notes.append("चाहिए construction")
            return self._join([subj_dat, obj_txt] + neg + ["चाहिए"])

        if lemma == "need":
            self.notes.append("ज़रूरत construction")
            gen = morph.genitive(target.gender, target.number)
            return self._join([subj_dat, obj_txt, gen, "ज़रूरत"] + neg + ["है"])

        if lemma == "have" and clause.tense in ("present_simple", "past_simple", "present_perfect"):
            self.notes.append("possession uses के पास")
            poss = self._pronoun_gen(subj, "m", "pl") if subj.kind == "pron" else self.render_np(subj, "gen", speaker_gender, honorific)
            obj_gender = target.gender if target.entry else "m"
            obj_number = target.number if target.entry else "sg"
            if clause.tense.startswith("past"):
                cop = morph.copula("past", "3", obj_gender, obj_number)
            else:
                cop = morph.copula("present", "3", obj_gender, obj_number)
            return self._join([poss, "पास", obj_txt] + neg + [cop])
        return None

    def render_np(self, np_: NP, case: str, speaker_gender: str = "m", honorific: str = "neutral") -> str:
        if np_.kind == "pron" and np_.pronoun:
            return self._pronoun(np_, case)
        if np_.entry is None and np_.proper:
            key = np_.surface.lower()
            if key in self.proper_nouns:
                return self.proper_nouns[key]
            from .transliterate import english_to_devanagari
            self.notes.append(f"proper noun transliterated: {np_.surface}")
            return english_to_devanagari(np_.surface)

        words: list[str] = []
        if np_.possessive is not None:
            poss = np_.possessive
            if poss.pronoun is not None:
                words.append(self._pronoun_gen(poss, np_.gender, np_.number))
            elif poss.entry is not None:
                words.append(self.render_np(poss, "dir", speaker_gender, honorific))
                words.append(morph.genitive(np_.gender, np_.number))
            elif poss.proper:
                words.append(self.render_np(poss, "dir", speaker_gender, honorific))
                words.append(morph.genitive(np_.gender, np_.number))
        if np_.count is not None:
            words.append(str(np_.count))
        elif np_.det in ("a", "an"):
            words.append("एक")
        elif np_.det in ("some", "any"):
            words.append("कुछ")
        for adj in np_.adjs:
            words.append(morph.adjective(adj.as_adj(), np_.gender, np_.number))
        if np_.entry is not None:
            if case in ("obl", "dat"):
                words.append(morph.oblique(np_.entry.as_noun(), np_.number, np_.gender))
                if case == "dat":
                    words.append("को")
            elif np_.number == "pl":
                words.append(morph.plural(np_.entry.as_noun()))
            else:
                words.append(np_.entry.hi)
        return " ".join(w for w in words if w)

    def _pronoun(self, np_: NP, case: str) -> str:
        row = np_.pronoun or {}
        forms = row.get("forms", {})
        if case == "gen":
            return self._pronoun_gen(np_, "m", "sg")
        key = {"dir": "dir", "obl": "obl", "dat": "dat", "erg": "erg",
               "abl": "abl", "loc": "loc"}.get(case)
        if key and key in forms:
            return forms[key]
        return row.get("hi", "")

    @staticmethod
    def _pronoun_gen(np_: NP, gender: str, number: str) -> str:
        forms = (np_.pronoun or {}).get("forms", {})
        key = f"gen_{gender}_{number}"
        return forms.get(key) or forms.get("gen_m_sg", "")

    def render_pp(self, pp: PP, speaker_gender: str, honorific: str) -> str:
        prep = pp.prep
        if prep == "of":
            inner = self.render_np(pp.np, "dir", speaker_gender, honorific)
            return f"{inner} {morph.genitive(pp.np.gender, pp.np.number)}"
        postp = self.preps.get(prep, "में")
        # a destination that is a place name takes no postposition in Hindi
        if prep in ("to", "into") and (pp.np.proper or (pp.np.entry and "place" in pp.np.entry.tags)):
            return self.render_np(pp.np, "dir", speaker_gender, honorific)
        inner = self.render_np(pp.np, "obl", speaker_gender, honorific)
        return f"{inner} {postp}".strip()

    @staticmethod
    def _join(parts: list[str]) -> str:
        text = " ".join(p for p in parts if p and p.strip())
        return re.sub(r"\s+", " ", text).strip()
