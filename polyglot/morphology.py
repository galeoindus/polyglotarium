"""Hindi morphology: verb conjugation, noun number and case, adjective agreement.

Everything here is generated from the pack's verb roots and noun genders, so a
wrong form can always be traced to one data row.
"""

from __future__ import annotations

from dataclasses import dataclass

GENDERS = ("m", "f")
NUMBERS = ("sg", "pl")

LONG_VOWELS = "ाईऊएओआईऊओ"

TENSES = (
    "present_simple", "present_continuous", "present_perfect",
    "past_simple", "past_continuous", "past_perfect",
    "future_simple", "future_continuous", "imperative",
)

COPULA_PRESENT = {
    ("1", "sg"): "हूँ",
    ("2", "sg"): "हो",
    ("3", "sg"): "है",
    ("1", "pl"): "हैं",
    ("2", "pl"): "हो",
    ("3", "pl"): "हैं",
}

COPULA_PAST = {
    ("m", "sg"): "था", ("f", "sg"): "थी",
    ("m", "pl"): "थे", ("f", "pl"): "थीं",
}

COPULA_FUTURE = {
    ("1", "sg", "m"): "होऊँगा", ("1", "sg", "f"): "होऊँगी",
    ("2", "sg", "m"): "होगा", ("2", "sg", "f"): "होगी",
    ("3", "sg", "m"): "होगा", ("3", "sg", "f"): "होगी",
    ("1", "pl", "m"): "होंगे", ("1", "pl", "f"): "होंगी",
    ("2", "pl", "m"): "होंगे", ("2", "pl", "f"): "होंगी",
    ("3", "pl", "m"): "होंगे", ("3", "pl", "f"): "होंगी",
}

OBLIQUE_PLURAL = "ों"


def _gn(gender: str, number: str) -> str:
    return f"{gender}_{number}"


def habitual(root: str, gender: str, number: str) -> str:
    """जाना → जाता / जाती / जाते."""
    if number == "pl":
        return root + ("ते" if gender == "m" else "ती")
    return root + ("ता" if gender == "m" else "ती")


def progressive(root: str, gender: str, number: str) -> str:
    """जाना → जा रहा / जा रही / जा रहे."""
    ending = {"m_sg": "ा", "f_sg": "ी", "m_pl": "े", "f_pl": "ी"}[_gn(gender, number)]
    return f"{root} रह{ending}"


def perfective(verb: dict, gender: str, number: str) -> str:
    """Explicit table per verb: जाना → गया / गई / गए."""
    forms = verb.get("perfective") or {}
    key = _gn(gender, number)
    if key in forms:
        return forms[key]
    # fall back to the masculine singular, then to root + ा
    if "m_sg" in forms:
        return forms["m_sg"]
    return verb.get("root", "") + "ा"


def future(root: str, person: str, gender: str, number: str, honorific: str = "neutral") -> str:
    """जाना → जाऊँगा, जाएगा, जाएँगे, करना → करूँगा, करेगा, करेंगे."""
    long_root = root.endswith(tuple(LONG_VOWELS))
    vowel = "ए" if long_root else "े"
    if person == "1" and number == "sg":
        if long_root:
            return root + ("ऊँगा" if gender == "m" else "ऊँगी")
        return root + ("ूँगा" if gender == "m" else "ूँगी")
    if person == "1" and number == "pl":
        return root + ("एँगे" if long_root else "ेंगे") if gender == "m" else root + ("एँगी" if long_root else "ेंगी")
    if person == "2" and number == "sg" and honorific == "intimate":
        return root + (f"{vowel}गा" if gender == "m" else f"{vowel}गी")
    if person == "2" and number == "pl":
        return root + ("एँगे" if long_root else "ेंगे") if gender == "m" else root + ("एँगी" if long_root else "ेंगी")
    if number == "pl":
        return root + ("एँगे" if long_root else "ेंगे") if gender == "m" else root + ("एँगी" if long_root else "ेंगी")
    return root + (f"{vowel}गा" if gender == "m" else f"{vowel}गी")


def imperative(root: str, level: str = "neutral", polite_form: str = "") -> str:
    """देना → दो / दीजिए, करना → करो / कीजिए, जाना → जाओ / जाइए."""
    if level == "intimate":
        return root
    if level == "polite":
        return polite_form or (root + "इए")
    if root.endswith("े"):
        return root[:-1] + "ो"
    if root.endswith(("ा", "ी", "ू", "ो")):
        return root + "ओ"
    return root + "ो"


def copula(tense: str, person: str, gender: str, number: str, honorific: str = "neutral") -> str:
    if tense == "present":
        if honorific == "polite" and person in ("2", "3"):
            return "हैं"
        return COPULA_PRESENT.get((person, number), "है")
    if tense == "past":
        return COPULA_PAST[(gender, number)]
    if tense == "future":
        return COPULA_FUTURE.get((person, number, gender), "होगा")
    return ""


def conjugate(
    verb: dict,
    tense: str,
    person: str = "3",
    gender: str = "m",
    number: str = "sg",
    honorific: str = "neutral",
    ergative: bool = False,
    object_gender: str | None = None,
    object_number: str = "sg",
) -> str:
    """Return the Hindi verb phrase for one verb and one tense.

    ``ergative`` marks the perfective of a transitive verb, where Hindi agrees
    with the object rather than the subject (मैंने किताब पढ़ी).
    """
    root = verb.get("root") or verb["hi"]
    if tense == "imperative":
        level = honorific if honorific in ("intimate", "polite") else "neutral"
        return imperative(root, level, verb.get("imperative_polite", ""))

    if tense == "present_simple":
        return f"{habitual(root, gender, number)} {copula('present', person, gender, number, honorific)}"

    if tense == "present_continuous":
        return f"{progressive(root, gender, number)} {copula('present', person, gender, number, honorific)}"

    if tense == "present_perfect":
        part_gender, part_number = (object_gender or "m", object_number) if ergative else (gender, number)
        part = perfective(verb, part_gender, part_number)
        cop = (copula("present", "3", part_gender, part_number) if ergative
               else copula("present", person, gender, number, honorific))
        return f"{part} {cop}"

    if tense == "past_simple":
        if ergative:
            return perfective(verb, object_gender or "m", object_number)
        return perfective(verb, gender, number)

    if tense == "past_continuous":
        return f"{progressive(root, gender, number)} {copula('past', person, gender, number)}"

    if tense == "past_perfect":
        part_gender, part_number = (object_gender or "m", object_number) if ergative else (gender, number)
        part = perfective(verb, part_gender, part_number)
        return f"{part} {copula('past', person, gender, number)}"

    if tense == "future_simple":
        return future(root, person, gender, number, honorific)

    if tense == "future_continuous":
        return f"{progressive(root, gender, number)} {copula('future', person, gender, number)}"

    return root


# ---------------------------------------------------------------------------
# Nouns
# ---------------------------------------------------------------------------

def plural(noun: dict) -> str:
    """Plural of a Hindi noun, from the entry's table when it has one."""
    if noun.get("plural"):
        return noun["plural"]
    word = noun["hi"]
    gender = noun.get("gender", "m")
    if gender == "m":
        if word.endswith("ा"):
            return word[:-1] + "े"
        if word.endswith(("ी", "ू", "ो")):
            return word + "ों" if word.endswith("ो") else word
        return word + "ें"
    # feminine
    if word.endswith("ी"):
        return word[:-1] + "ियाँ"
    if word.endswith("ा"):
        return word[:-1] + "ाएँ"
    return word + "ें"


def oblique(noun: dict, number: str = "sg", gender: str | None = None) -> str:
    """The form a noun takes before a postposition (लड़का → लड़के, किताबें → किताबों)."""
    gender = gender or noun.get("gender", "m")
    if number == "pl":
        pl = plural(noun)
        if pl.endswith("ें"):
            return pl[:-2] + OBLIQUE_PLURAL
        if pl.endswith("ाँ"):
            return pl[:-2] + "ों"
        if pl.endswith("े") and gender == "m":
            return pl[:-1] + "ों"
        return pl
    word = noun["hi"]
    if gender == "m" and word.endswith("ा"):
        return word[:-1] + "े"
    if gender == "f" and word.endswith("ी"):
        return word[:-1] + "ी"
    return word


def genitive(possessed_gender: str, possessed_number: str) -> str:
    """का / की / के, agreeing with the thing possessed, not the possessor."""
    if possessed_number == "pl" and possessed_gender == "m":
        return "के"
    if possessed_gender == "f":
        return "की"
    if possessed_number == "pl":
        return "के"
    return "का"


def adjective(adj: dict, gender: str, number: str) -> str:
    """अच्छा → अच्छा / अच्छी / अच्छे; invariant adjectives pass through."""
    word = adj["hi"]
    if not adj.get("declinable", word.endswith("ा")):
        return word
    if not word.endswith("ा"):
        return word
    stem = word[:-1]
    if gender == "f":
        return stem + "ी"
    if number == "pl":
        return stem + "े"
    return word


def ordinal(n: int) -> str:
    table = {
        1: "पहला", 2: "दूसरा", 3: "तीसरा", 4: "चौथा", 5: "पाँचवाँ", 6: "छठा",
        7: "सातवाँ", 8: "आठवाँ", 9: "नौवाँ", 10: "दसवाँ", 11: "ग्यारहवाँ",
        12: "बारहवाँ", 13: "तेरहवाँ", 14: "चौदहवाँ", 15: "पंद्रहवाँ", 16: "सोलहवाँ",
        17: "सत्रहवाँ", 18: "अठारहवाँ", 19: "उन्नीसवाँ", 20: "बीसवाँ",
    }
    return table.get(n, str(n) + "वाँ")


def number_words() -> dict[int, str]:
    return {
        0: "शून्य", 1: "एक", 2: "दो", 3: "तीन", 4: "चार", 5: "पाँच", 6: "छह",
        7: "सात", 8: "आठ", 9: "नौ", 10: "दस", 11: "ग्यारह", 12: "बारह", 13: "तेरह",
        14: "चौदह", 15: "पंद्रह", 16: "सोलह", 17: "सत्रह", 18: "अठारह", 19: "उन्नीस",
        20: "बीस", 21: "इक्कीस", 22: "बाईस", 23: "तेईस", 24: "चौबीस", 25: "पच्चीस",
        26: "छब्बीस", 27: "सत्ताईस", 28: "अट्ठाईस", 29: "उनतीस", 30: "तीस",
        40: "चालीस", 50: "पचास", 60: "साठ", 70: "सत्तर", 80: "अस्सी", 90: "नब्बे",
        100: "सौ", 1000: "हज़ार", 100000: "लाख", 10000000: "करोड़",
    }
