"""Hindi → English grammar transfer.

The reverse direction: read the SOV clause, recover the verb's tense from the
auxiliary and the participle, turn postpositions back into prepositions, and
emit English SVO with articles and verb agreement.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import morphology as morph
from .lexicon import Entry, Lexicon
from .script import normalize
from .tokenizer import tokenize_hi

POSTPOSITIONS = {
    "में": "in", "पर": "on", "से": "from", "को": "", "तक": "until",
    "का": "of", "की": "of", "के": "of", "ने": "",
    "साथ": "with", "लिए": "for", "पास": "near", "बाद": "after",
    "पहले": "before", "नीचे": "under", "ऊपर": "above", "सामने": "in front of",
    "पीछे": "behind", "बीच": "between", "बारे": "about", "द्वारा": "by",
    "जैसा": "like", "बिना": "without", "अंदर": "inside", "बाहर": "outside",
    "ओर": "towards", "तरफ़": "towards", "जरिए": "through", "ख़िलाफ़": "against",
}

WH_MAP = {
    "क्या": "what", "कौन": "who", "किसे": "whom", "किसका": "whose",
    "कहाँ": "where", "कब": "when", "क्यों": "why", "कैसे": "how",
    "कितना": "how much", "कितने": "how many", "कौन-सा": "which",
}

COPULA = {"हूँ", "है", "हैं", "हो", "था", "थी", "थे", "थीं", "होगा", "होगी",
          "होंगे", "होऊँगा", "होऊँगी", "होता", "होती", "होते"}

COPULA_TENSE = {
    "हूँ": "present", "है": "present", "हैं": "present", "हो": "present",
    "था": "past", "थी": "past", "थे": "past", "थीं": "past",
    "होगा": "future", "होगी": "future", "होंगे": "future",
    "होऊँगा": "future", "होऊँगी": "future",
}

SPECIAL_MARKERS = {"पसंद": "like", "चाहिए": "want", "ज़रूरत": "need", "ज़रुरत": "need"}

PRONOUN_EN = {
    ("1", "sg"): "I", ("1", "pl"): "we",
    ("2", "sg"): "you", ("2", "pl"): "you",
    ("3", "sg", "m"): "he", ("3", "sg", "f"): "she", ("3", "sg"): "it",
    ("3", "pl"): "they",
}

IRREGULAR_PAST = {
    "be": ("was", "been"), "have": ("had", "had"), "do": ("did", "done"),
    "go": ("went", "gone"), "say": ("said", "said"), "make": ("made", "made"),
    "take": ("took", "taken"), "come": ("came", "come"), "see": ("saw", "seen"),
    "get": ("got", "got"), "give": ("gave", "given"), "tell": ("told", "told"),
    "think": ("thought", "thought"), "buy": ("bought", "bought"),
    "bring": ("brought", "brought"), "find": ("found", "found"),
    "eat": ("ate", "eaten"), "drink": ("drank", "drunk"), "sleep": ("slept", "slept"),
    "write": ("wrote", "written"), "read": ("read", "read"), "run": ("ran", "run"),
    "sit": ("sat", "sat"), "speak": ("spoke", "spoken"), "know": ("knew", "known"),
    "meet": ("met", "met"), "send": ("sent", "sent"), "keep": ("kept", "kept"),
    "leave": ("left", "left"), "feel": ("felt", "felt"), "hear": ("heard", "heard"),
    "hold": ("held", "held"), "lose": ("lost", "lost"), "pay": ("paid", "paid"),
    "put": ("put", "put"), "sell": ("sold", "sold"),
    "understand": ("understood", "understood"), "wear": ("wore", "worn"),
    "win": ("won", "won"), "teach": ("taught", "taught"), "catch": ("caught", "caught"),
    "fight": ("fought", "fought"), "fly": ("flew", "flown"), "drive": ("drove", "driven"),
    "break": ("broke", "broken"), "choose": ("chose", "chosen"),
    "begin": ("began", "begun"), "forget": ("forgot", "forgotten"),
    "grow": ("grew", "grown"), "throw": ("threw", "thrown"),
    "build": ("built", "built"), "become": ("became", "become"),
    "rise": ("rose", "risen"), "sing": ("sang", "sung"), "swim": ("swam", "swum"),
    "show": ("showed", "shown"), "lead": ("led", "led"), "feed": ("fed", "fed"),
    "hide": ("hid", "hidden"), "ride": ("rode", "ridden"), "steal": ("stole", "stolen"),
    "sink": ("sank", "sunk"), "lie": ("lay", "lain"), "lay": ("laid", "laid"),
    "fall": ("fell", "fallen"), "wake": ("woke", "woken"), "hang": ("hung", "hung"),
    "shake": ("shook", "shaken"), "burst": ("burst", "burst"), "weep": ("wept", "wept"),
    "smile": ("smiled", "smiled"), "climb": ("climbed", "climbed"),
    "like": ("liked", "liked"), "want": ("wanted", "wanted"), "need": ("needed", "needed"),
    "love": ("loved", "loved"), "hope": ("hoped", "hoped"),
}

MOTION_VERBS = {"go", "come", "arrive", "return", "travel", "fly", "run",
                "walk", "climb", "leave", "move", "drive"}

MASS_HINTS = {"water", "milk", "tea", "coffee", "rice", "money", "food", "music",
              "news", "paper", "salt", "sugar", "oil", "bread", "hair", "blood"}


def third_person(form: str) -> str:
    if form == "be":
        return "is"
    if form == "have":
        return "has"
    if form == "do":
        return "does"
    if form == "go":
        return "goes"
    if form.endswith(("s", "sh", "ch", "x", "z", "o")):
        return form + "es"
    if form.endswith("y") and len(form) > 1 and form[-2] not in "aeiou":
        return form[:-1] + "ies"
    return form + "s"


def past_of(form: str) -> str:
    if form in IRREGULAR_PAST:
        return IRREGULAR_PAST[form][0]
    if form.endswith("e"):
        return form + "d"
    if form.endswith("y") and len(form) > 1 and form[-2] not in "aeiou":
        return form[:-1] + "ied"
    return form + "ed"


def participle_of(form: str) -> str:
    if form in IRREGULAR_PAST:
        return IRREGULAR_PAST[form][1]
    return past_of(form)


def gerund_of(form: str) -> str:
    if form == "be":
        return "being"
    if form.endswith("ie"):
        return form[:-2] + "ying"
    if form.endswith("e") and not form.endswith("ee"):
        return form[:-1] + "ing"
    return form + "ing"


def plural_en(word: str) -> str:
    irregular = {"person": "people", "child": "children", "man": "men",
                 "woman": "women", "foot": "feet", "tooth": "teeth",
                 "mouse": "mice", "knife": "knives", "leaf": "leaves",
                 "fish": "fish", "sheep": "sheep"}
    if word in irregular:
        return irregular[word]
    if word.endswith("y") and len(word) > 1 and word[-2] not in "aeiou":
        return word[:-1] + "ies"
    if word.endswith(("s", "sh", "ch", "x", "z")):
        return word + "es"
    return word + "s"


@dataclass
class Chunk:
    words: list[str]
    postposition: str | None = None
    entry: Entry | None = None
    number: str = "sg"
    gender: str = "m"
    pronoun: dict | None = None
    count: int | None = None
    proper: bool = False
    adjective: Entry | None = None
    possessor: dict | None = None
    particle: str | None = None

    def is_empty(self) -> bool:
        return not (self.entry or self.pronoun or self.proper or self.adjective or self.count)


@dataclass
class ParsedHindi:
    subject: Chunk | None = None
    objects: list[Chunk] = field(default_factory=list)
    verb: Entry | None = None
    verb_lemma: str = "be"
    tense: str = "present_simple"
    negative: bool = False
    question: str | None = None
    predicate: Chunk | None = None
    adverbs: list[str] = field(default_factory=list)
    modal: str | None = None
    compound: dict | None = None
    verb_gender: str | None = None


class HindiToEnglish:
    def __init__(self, lexicon: Lexicon, pronouns_by_hi: dict, proper_nouns: dict | None = None,
                 discourse: dict | None = None):
        self.lex = lexicon
        self.pronouns_by_hi = pronouns_by_hi
        self.proper_nouns = proper_nouns or {}
        self.discourse = None
        self.compounds = {}
        for row in (discourse or {}).get("compound_verbs", []):
            self.compounds[(row["stem"], row["vector"])] = row
        self.proper_nouns_hi = {
            deva: en.title() for en, deva in self.proper_nouns.items()
        }
        self.notes: list[str] = []
        self.last_subject = None
        self.participles = self._index_participles()

    def _index_participles(self) -> dict[str, list[dict]]:
        out: dict[str, list[dict]] = {}
        for e in self.lex.entries:
            if e.pos != "verb":
                continue
            verb = e.as_verb()
            root = verb["root"]
            for gender in morph.GENDERS:
                for number in morph.NUMBERS:
                    forms = {
                        "habitual": morph.habitual(root, gender, number),
                        "progressive": morph.progressive(root, gender, number),
                        "perfective": morph.perfective(verb, gender, number),
                        "infinitive": e.hi,
                    }
                    for kind, form in forms.items():
                        out.setdefault(form, []).append(
                            {"entry": e, "kind": kind, "gender": gender, "number": number}
                        )
        return out

    # ------------------------------------------------------------------
    def translate(self, sentence: str, speaker_gender: str = "m") -> tuple[str, list[str]]:
        self.notes = []
        words = [t.text for t in tokenize_hi(normalize(sentence)) if t.kind == "word"]
        if not words:
            return "", []
        parsed = self.parse(words)
        return self.render(parsed, speaker_gender), self.notes

    # ------------------------------------------------------------------
    def parse(self, words: list[str]) -> ParsedHindi:
        parsed = ParsedHindi()
        if words and words[0] == "क्या" and len(words) > 1:
            parsed.question = "yesno"
            words = words[1:]
        for w in words:
            if w in WH_MAP and w != "क्या":
                parsed.question = WH_MAP[w]
                words = [x for x in words if x != w]
                break
        parsed.negative = "नहीं" in words or "मत" in words
        words = [w for w in words if w not in ("नहीं", "मत")]

        special = None
        for w in list(words):
            if w in SPECIAL_MARKERS:
                special = SPECIAL_MARKERS[w]
                words.remove(w)
                break
        if special == "like" and "पसंद" in words:
            words.remove("पसंद")

        # verb group at the end
        verb_words: list[str] = []
        while words and self._is_verbish(words[-1]) and len(verb_words) < 4:
            verb_words.insert(0, words.pop())

        # compound verb: bare stem + vector (सो गया, पढ़ ली, खा लिया, रो पड़ी)
        if words and verb_words:
            for pos, candidate in enumerate(verb_words):
                vector = self._vector_of(candidate)
                if not vector:
                    continue
                stem = words[-1] if pos == 0 else verb_words[pos - 1]
                if (stem, vector) not in self.compounds:
                    continue
                tense_from_vector = self._read_verb_group(verb_words)[1]
                parsed.compound = self.compounds[(stem, vector)]
                parsed.tense = tense_from_vector
                stem_entry = self.lex.by_root.get(stem)
                if stem_entry is not None:
                    parsed.verb = stem_entry
                    parsed.verb_lemma = stem_entry.en
                if pos == 0:
                    words.pop()
                else:
                    verb_words = verb_words[pos + 1:]
                if pos == 0:
                    verb_words = []
                break
        # "खेल रहे हैं" — the bare root before रहा/रही/रहे is the main verb
        if verb_words and verb_words[0] in ("रहा", "रही", "रहे") and words:
            root_entry = self.lex.by_root.get(words[-1])
            if root_entry is not None:
                words.pop()
                copula_tense = COPULA_TENSE.get(verb_words[-1], "present")
                parsed.verb = root_entry
                parsed.verb_lemma = root_entry.en
                parsed.tense = ("present_continuous" if copula_tense == "present"
                                else "past_continuous" if copula_tense == "past"
                                else "future_continuous")
                verb_words = []
        # "पढ़ सकता हूँ" — the bare root before सकता is the main verb
        if verb_words and verb_words[0].startswith("सक") and words:
            root = words[-1]
            root_entry = self.lex.by_root.get(root)
            if root_entry is not None:
                words.pop()
                parsed.modal = "can"
                parsed.verb = root_entry
                parsed.verb_lemma = root_entry.en
                parsed.tense = "present_simple" if COPULA_TENSE.get(verb_words[-1], "present") == "present" else "past_simple"
                verb_words = []
        gender_sink = [None]
        parsed.verb, parsed.tense = (self._read_verb_group(verb_words, gender_sink)
                                     if verb_words else (parsed.verb, parsed.tense))
        parsed.verb_gender = gender_sink[0]
        if special:
            entry, _ = self.lex.lookup_en(special)
            parsed.verb = entry
            parsed.verb_lemma = special
            parsed.tense = "present_simple" if parsed.tense.startswith("present") else parsed.tense
            self.notes.append(f"rebuilt '{special}' from a Hindi pattern verb")
        else:
            parsed.verb_lemma = parsed.verb.en if parsed.verb else "be"

        chunks = self._chunk(words)
        for chunk in chunks:
            if chunk.is_empty():
                continue
            if chunk.entry is not None and chunk.entry.pos == "adv":
                adverb = chunk.entry.en
                if adverb == "tomorrow" and parsed.tense.startswith("past"):
                    adverb = "yesterday"
                elif adverb == "yesterday" and parsed.tense.startswith("future"):
                    adverb = "tomorrow"
                if chunk.particle == "ही":
                    adverb = "only " + adverb
                elif chunk.particle == "भी":
                    adverb = adverb + " too"
                parsed.adverbs.append(adverb)
                continue
            if chunk.adjective is not None and parsed.subject is not None:
                parsed.predicate = chunk
                continue
            if parsed.subject is None and chunk.postposition in (None, "ने"):
                parsed.subject = chunk
                continue
            parsed.objects.append(chunk)
        if parsed.subject is None and parsed.objects:
            parsed.subject = parsed.objects.pop(0)
        if parsed.subject is None and self.last_subject is not None:
            parsed.subject = self.last_subject
            self.notes.append("subject carried over from the previous sentence")
        if parsed.subject is not None:
            self.last_subject = parsed.subject
        return parsed

    VECTOR_ROOTS = {"जाना": "जा", "लेना": "ले", "देना": "दे", "डालना": "डाल",
                    "बैठना": "बैठ", "पड़ना": "पड़", "उठना": "उठ", "रखना": "रख", "आना": "आ"}

    def _vector_forms(self) -> dict[str, str]:
        """Every inflected form of every light verb → the vector it belongs to."""
        if getattr(self, "_vectors", None) is not None:
            return self._vectors
        table: dict[str, str] = {}
        for vector, root in self.VECTOR_ROOTS.items():
            entry = self.lex.verb_by_hi(vector)
            if entry is not None:
                # the pack already knows this verb: use its real paradigm
                for form, rows in self.lex.verb_forms.items():
                    if any(r["entry"] is entry for r in rows):
                        table.setdefault(form.split()[0], vector)
                table.setdefault(root, vector)
                continue
            fake = {"hi": vector, "root": root,
                    "perfective": {"m_sg": root + "ा", "f_sg": root + "ी",
                                   "m_pl": root + "े", "f_pl": root + "ी"}}
            for tense in ("past_simple", "present_simple", "future_simple",
                          "present_perfect", "past_perfect"):
                for gender in ("m", "f"):
                    for number in ("sg", "pl"):
                        for person in ("1", "2", "3"):
                            form = morph.conjugate(fake, tense, person, gender, number)
                            table.setdefault(form.split()[0], vector)
            table.setdefault(root, vector)
        self._vectors = table
        return table

    def _vector_of(self, form: str) -> str | None:
        """Which light verb this form belongs to, if any."""
        return self._vector_forms().get(form)

    def _is_verbish(self, word: str) -> bool:
        return (
            word in COPULA
            or word in ("रहा", "रही", "रहे", "सकता", "सकती", "सकते", "चाहिए")
            or self.lex.verb_form(word) is not None
            or word in self.participles
            or word in self._vector_forms()
        )

    def _read_verb_group(self, group: list[str], parsed_gender: list | None = None) -> tuple[Entry | None, str]:
        if parsed_gender is None:
            parsed_gender = [None]
        if not group:
            return None, "present_simple"
        aux = group[-1] if group[-1] in COPULA else None
        body = group[:-1] if aux else group
        copula_tense = COPULA_TENSE.get(aux) if aux else None

        for i, w in enumerate(body):
            if w in ("रहा", "रही", "रहे") and i > 0:
                info = self._participle_info(body[i - 1])
                if info:
                    tense = {"present": "present_continuous", "past": "past_continuous",
                             "future": "future_continuous"}.get(copula_tense, "present_continuous")
                    parsed_gender[0] = info.get("gender")
                    return info["entry"], tense

        for w in reversed(body):
            info = self._participle_info(w)
            if info:
                parsed_gender[0] = info.get("gender")
            if info:
                kind = info["kind"]
                if kind == "habitual":
                    if copula_tense == "past":
                        return info["entry"], "past_habitual"
                    return info["entry"], "present_simple"
                if kind == "perfective":
                    if copula_tense == "present":
                        return info["entry"], "present_perfect"
                    if copula_tense == "past":
                        return info["entry"], "past_perfect"
                    return info["entry"], "past_simple"
                if kind == "infinitive":
                    return info["entry"], "present_simple"
            row = self.lex.verb_form(w)
            if row:
                return row["entry"], row["tense"]
        if aux:
            return None, {"present": "present_simple", "past": "past_simple",
                          "future": "future_simple"}.get(copula_tense, "present_simple")
        return None, "present_simple"

    def _participle_info(self, word: str) -> dict | None:
        rows = self.participles.get(word)
        return rows[0] if rows else None

    PARTICLES = {"ही": "only", "भी": "also", "तो": "", "तक": "even"}

    def _chunk(self, words: list[str]) -> list[Chunk]:
        chunks: list[Chunk] = []
        cur: list[str] = []
        pending_particle: list[str] = []
        for w in words:
            if w in POSTPOSITIONS and cur:
                chunks.append(self._make_chunk(cur, w))
                cur = []
                continue
            if w in ("और", "लेकिन", "या"):
                if cur:
                    chunks.append(self._make_chunk(cur, None))
                    cur = []
                continue
            if cur and self.lex.lookup_hi(w)[0] is not None \
                    and self.lex.lookup_hi(w)[0].pos == "noun" \
                    and any(self.lex.lookup_hi(x)[0] is not None
                            and self.lex.lookup_hi(x)[0].pos == "noun" for x in cur):
                chunks.append(self._make_chunk(cur, None))
                cur = []
            if w in self.pronouns_by_hi and not self._is_genitive_form(w):
                if cur:
                    chunks.append(self._make_chunk(cur, None))
                    cur = []
                chunks.append(self._make_chunk([w], None))
                continue
            if w in self.PARTICLES and cur:
                pending_particle.append(w)
                chunk = self._make_chunk(cur, None)
                chunk.particle = w
                chunks.append(chunk)
                cur = []
                continue
            cur.append(w)
        if cur:
            chunks.append(self._make_chunk(cur, None))
        return chunks

    def _is_genitive_form(self, word: str) -> bool:
        row = self.pronouns_by_hi.get(word)
        if not row:
            return False
        forms = row.get("forms", {})
        return any(forms.get(k) == word for k in ("gen_m_sg", "gen_f_sg", "gen_m_pl", "gen_f_pl"))

    def _make_chunk(self, words: list[str], postp: str | None) -> Chunk:
        chunk = Chunk(words=list(words), postposition=postp)
        for w in words:
            if w.isdigit():
                chunk.count = int(w)
            elif w == "एक":
                chunk.count = 1
        for w in words:
            if w in self.pronouns_by_hi:
                if self._is_genitive_form(w) and len(words) > 1:
                    chunk.possessor = self.pronouns_by_hi[w]
                    continue
                chunk.pronoun = self.pronouns_by_hi[w]
                chunk.gender = chunk.pronoun.get("gender", "m")
                chunk.number = chunk.pronoun.get("number", "sg")
                return chunk
        content = [w for w in words if w not in ("एक", "वह", "यह", "ये", "वे", "इस", "उस", "कुछ", "सब", "हर")]
        if not content:
            return chunk
        head = content[-1]
        entry, tag = self.lex.lookup_hi(head)
        if entry is None:
            chunk.proper = True
            return chunk
        if entry.pos == "adj":
            chunk.adjective = entry
            return chunk
        if entry.pos == "adv":
            chunk.entry = entry
            return chunk
        chunk.entry = entry
        if entry.pos == "noun":
            chunk.gender = entry.gender
            chunk.number = "pl" if tag == "inflected" or head != entry.hi else entry.number
        return chunk

    # ------------------------------------------------------------------
    def render(self, parsed: ParsedHindi, speaker_gender: str = "m") -> str:
        subject_en, person, number = self._subject(parsed, speaker_gender)
        lemma = parsed.verb_lemma

        if parsed.verb is not None and parsed.verb.en != lemma:
            lemma = parsed.verb.en

        tail = ""
        if parsed.compound is not None:
            phrase = parsed.compound["en"]
            lemma, _, tail = phrase.partition(" ")
            tense = parsed.tense if parsed.tense != "present_simple" or tail else parsed.tense
            self.notes.append(f"compound verb: {parsed.compound['hi']} → {phrase}")
        verb_phrase = self._english_verb(lemma, parsed.tense, person, number, parsed.negative)
        if tail:
            verb_phrase = verb_phrase + " " + tail
        if parsed.modal == "can":
            verb_phrase = ("can not " if parsed.negative else "can ") + lemma

        parts: list[str] = []
        if parsed.question and parsed.question != "yesno":
            parts.append(parsed.question)
            if lemma == "be":
                parts.append(verb_phrase)
                parts.append(subject_en)
            else:
                do = "does" if (person == "3" and number == "sg") else ("do" if parsed.tense.startswith("present") else "did")
                parts.append(do)
                parts.append(subject_en)
                parts.append(lemma)
            parts.extend([self._chunk_en(c, subject=False, motion=lemma in MOTION_VERBS)
                          for c in parsed.objects])
            sentence = " ".join(p for p in parts if p).strip()
            sentence = sentence[0].upper() + sentence[1:] + "?"
            return sentence
        parts.append(subject_en)
        parts.append(verb_phrase)

        motion = lemma in MOTION_VERBS
        for chunk in parsed.objects:
            text = self._chunk_en(chunk, subject=False, motion=motion)
            if text:
                parts.append(text)
        if parsed.predicate is not None and parsed.predicate.adjective is not None:
            parts.append(parsed.predicate.adjective.en)
        parts.extend(parsed.adverbs)

        sentence = " ".join(p for p in parts if p).strip()
        if not sentence:
            return ""
        sentence = sentence[0].upper() + sentence[1:]
        sentence += "?" if parsed.question else "."
        return sentence

    def _subject(self, parsed: ParsedHindi, speaker_gender: str) -> tuple[str, str, str]:
        subj = parsed.subject
        if subj is None:
            return "it", "3", "sg"
        if subj.pronoun:
            person = subj.pronoun.get("person", "3")
            number = subj.pronoun.get("number", "sg")
            surface = subj.words[0] if subj.words else ""
            if parsed.verb is None and surface in ("यह", "ये"):
                return "this", person, number
            if parsed.verb is None and surface in ("वह", "वे"):
                return "that", person, number
            if person == "3":
                gender = subj.pronoun.get("gender", "m")
                if surface in ("वह", "वे") and parsed.verb_gender:
                    gender = parsed.verb_gender
                word = PRONOUN_EN.get(("3", number, gender)) or PRONOUN_EN.get((3, number)) or "they"
            else:
                word = PRONOUN_EN.get((person, number), "they")
            return word, person, number
        return self._chunk_en(subj, subject=True), "3", subj.number

    def _chunk_en(self, chunk: Chunk, subject: bool = False, motion: bool = False) -> str:
        text = self._chunk_en_plain(chunk, subject, motion)
        if chunk.particle:
            word = self.PARTICLES.get(chunk.particle, "")
            if word == "only":
                return "only " + text
            if word == "also":
                return text + " too"
            if word == "even":
                return "even " + text
        return text

    def _chunk_en_plain(self, chunk: Chunk, subject: bool = False, motion: bool = False) -> str:
        if chunk.pronoun:
            return self._pronoun_en(chunk.pronoun, subject)

        if chunk.entry is None and chunk.proper:
            surface = " ".join(chunk.words)
            name = self.proper_nouns_hi.get(surface)
            if name is None:
                name = self.proper_nouns.get(surface.lower())
            if name is None:
                from .transliterate import to_iast
                self.notes.append(f"proper noun romanised: {surface}")
                name = to_iast(surface).capitalize()
            if motion and chunk.postposition is None:
                name = "to " + name
            return name

        if chunk.adjective is not None:
            return chunk.adjective.en

        prep = POSTPOSITIONS.get(chunk.postposition or "", "")
        if (chunk.postposition is None and motion and chunk.possessor is None
                and (chunk.proper or (chunk.entry is not None and "place" in chunk.entry.tags))):
            prep = "to"
        words: list[str] = []
        if chunk.possessor is not None:
            words.append(self._possessive_en(chunk.possessor))
        if chunk.count is not None:
            words.append("a" if chunk.count == 1 else str(chunk.count))
        if chunk.entry is not None:
            english = chunk.entry.en
            if chunk.number == "pl":
                english = plural_en(english)
            elif chunk.count is None and chunk.possessor is None and english not in MASS_HINTS \
                    and chunk.entry.pos == "noun":
                english = "the " + english
            words.append(english)
        if prep:
            words.insert(0, prep)
        return " ".join(words)

    def _pronoun_en(self, row: dict, subject: bool = True) -> str:
        forms = row.get("en", [])
        if "this" in forms:
            return "this"
        if "that" in forms:
            return "that"
        person = row.get("person", "3")
        number = row.get("number", "sg")
        if person == "3":
            gender = row.get("gender", "m")
            word = PRONOUN_EN.get(("3", number, gender)) or PRONOUN_EN.get(("3", number)) or "they"
        else:
            word = PRONOUN_EN.get((person, number), "they")
        if not subject:
            return {"I": "me", "he": "him", "she": "her", "they": "them",
                    "we": "us", "it": "it", "you": "you", "this": "this",
                    "that": "that"}.get(word, word)
        return word

    @staticmethod
    def _possessive_en(row: dict) -> str:
        for form in row.get("en", []):
            if form in ("my", "your", "his", "her", "its", "our", "their"):
                return form
        return "its"

    def _english_verb(self, lemma: str, tense: str, person: str, number: str, negative: bool) -> str:
        is_third = person == "3" and number == "sg"
        if lemma == "be":
            if tense.startswith("future"):
                return f"will {'not ' if negative else ''}be"
            if tense == "past_simple" or tense.startswith("past"):
                base = "was" if number == "sg" else "were"
            else:
                base = "is" if is_third else ("am" if person == "1" and number == "sg" else "are")
            if negative:
                return base + " not"
            return base
        if tense == "past_habitual":
            if negative:
                return "did not use to " + lemma
            return "used to " + lemma
        if tense == "present_simple":
            if negative:
                return ("does not " if is_third else "do not ") + lemma
            return third_person(lemma) if is_third else lemma
        if tense == "present_continuous":
            aux = "is" if is_third else ("am" if person == "1" and number == "sg" else "are")
            return f"{aux} {'not ' if negative else ''}{gerund_of(lemma)}"
        if tense == "present_perfect":
            aux = "has" if is_third else "have"
            return f"{aux} {'not ' if negative else ''}{participle_of(lemma)}"
        if tense == "past_simple":
            if negative:
                return "did not " + lemma
            return past_of(lemma)
        if tense == "past_continuous":
            aux = "was" if number == "sg" else "were"
            return f"{aux} {'not ' if negative else ''}{gerund_of(lemma)}"
        if tense == "past_perfect":
            return f"had {'not ' if negative else ''}{participle_of(lemma)}"
        if tense == "future_simple":
            return f"will {'not ' if negative else ''}{lemma}"
        if tense == "future_continuous":
            return f"will {'not ' if negative else ''}be {gerund_of(lemma)}"
        return lemma
