"""Build packs/hi/lexicon/hi-en.json — the explicit Hindi → English dictionary.

The forward lexicon is authored; the reverse one is generated from it and then
extended by hand with Hindi-first words that have no single English lemma.
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from polyglot.transliterate import to_iast
SRC = os.path.join(ROOT, "packs", "hi", "lexicon", "en-hi.json")
OUT = os.path.join(ROOT, "packs", "hi", "lexicon", "hi-en.json")

# Hindi-first words: everyday Hindi that English needs a phrase or a loan for.
# (hindi, english, pos, gender, plural, note)
EXTRA = [
    ("जुगाड़", "a workaround, a jugaad", "noun", "m", "जुगाड़", "improvised fix; no single English word"),
    ("अदा", "grace, manner", "noun", "f", "अदाएँ", "charm of bearing"),
    ("नज़ाकत", "delicacy, finesse", "noun", "f", "नज़ाकत", ""),
    ("तकलीफ़", "trouble, hardship", "noun", "f", "तकलीफ़ें", ""),
    ("बेचैनी", "restlessness", "noun", "f", "बेचैनियाँ", ""),
    ("घमंड", "arrogance", "noun", "m", "घमंड", ""),
    ("स्नेह", "affection", "noun", "m", "स्नेह", ""),
    ("अपनापन", "a sense of belonging", "noun", "m", "अपनापन", ""),
    ("बेबसी", "helplessness", "noun", "f", "बेबसी", ""),
    ("हिम्मत", "courage", "noun", "f", "हिम्मत", ""),
    ("शुक्रिया", "thanks", "interj", "m", "", ""),
    ("धन्यवाद", "thank you", "interj", "m", "", ""),
    ("नमस्ते", "hello, greetings", "interj", "m", "", "both hello and goodbye"),
    ("अलविदा", "goodbye", "interj", "m", "", ""),
    ("क्षमा", "forgiveness", "noun", "f", "क्षमा", ""),
    ("आशीर्वाद", "blessing", "noun", "m", "आशीर्वाद", ""),
    ("कृपा", "grace, kindness", "noun", "f", "कृपा", ""),
    ("भरोसा", "trust", "noun", "m", "भरोसा", ""),
    ("इंतज़ार", "wait", "noun", "m", "इंतज़ार", ""),
    ("शिकायत", "complaint", "noun", "f", "शिकायतें", ""),
    ("हलचल", "commotion", "noun", "f", "हलचल", ""),
    ("ठहराव", "poise, stillness", "noun", "m", "ठहराव", ""),
    ("बहाना", "excuse, pretext", "noun", "m", "बहाने", ""),
    ("हौसला", "spirit, morale", "noun", "m", "हौसले", ""),
    ("कसम", "oath", "noun", "f", "कसमें", ""),
    ("दुआ", "prayer, good wish", "noun", "f", "दुआएँ", ""),
    ("शगुन", "omen, auspicious sign", "noun", "m", "शगुन", ""),
    ("रिवाज", "custom", "noun", "m", "रिवाज", ""),
    ("परंपरा", "tradition", "noun", "f", "परंपराएँ", ""),
    ("संस्कार", "values, upbringing", "noun", "m", "संस्कार", ""),
    ("मर्यादा", "dignity, limit of propriety", "noun", "f", "मर्यादाएँ", ""),
    ("लिहाज़", "consideration, regard", "noun", "m", "लिहाज़", ""),
    ("बंदोबस्त", "arrangement", "noun", "m", "बंदोबस्त", ""),
    ("इंतज़ाम", "arrangement, management", "noun", "m", "इंतज़ाम", ""),
    ("रवैया", "attitude", "noun", "m", "रवैए", ""),
    ("सोच", "thinking, outlook", "noun", "f", "सोच", ""),
    ("जिज्ञासा", "curiosity", "noun", "f", "जिज्ञासाएँ", ""),
    ("उत्सुकता", "eagerness", "noun", "f", "उत्सुकताएँ", ""),
    ("संकोच", "hesitation", "noun", "m", "संकोच", ""),
    ("झिझक", "hesitation", "noun", "f", "झिझक", ""),
    ("चिंता", "worry", "noun", "f", "चिंताएँ", ""),
    ("बेक़सूर", "innocent", "adj", "m", "", ""),
    ("मशहूर", "famous", "adj", "m", "", ""),
    ("ख़ास", "special", "adj", "m", "", ""),
    ("आम", "common, ordinary", "adj", "m", "", "also means mango as a noun"),
    ("अनोखा", "unusual, one of a kind", "adj", "m", "", ""),
    ("बेमिसाल", "unmatched", "adj", "m", "", ""),
    ("सराहनीय", "praiseworthy", "adj", "m", "", ""),
    ("चौकस", "alert", "adj", "m", "", ""),
    ("बेतुका", "absurd, pointless", "adj", "m", "", ""),
    ("हास्यास्पद", "ridiculous", "adj", "m", "", ""),
    ("अनर्थ", "meaninglessness, mischief, ruin", "noun", "m", "अनर्थ", "an+artha: the opposite of meaning; also used for harm"),
    ("अर्थ", "meaning, sense, wealth", "noun", "m", "अर्थ", "three senses: meaning, purpose, money"),
    ("व्यर्थ", "useless, in vain", "adj", "m", "", ""),
    ("सार्थक", "meaningful", "adj", "m", "", ""),
    ("निरर्थक", "meaningless", "adj", "m", "", ""),
    ("संदर्भ", "context, reference", "noun", "m", "संदर्भ", ""),
    ("लक्षण", "symptom, characteristic", "noun", "m", "लक्षण", ""),
    ("व्यंजना", "suggestion, implied meaning", "noun", "f", "व्यंजनाएँ", "the third power of a word, after अभिधा and लक्षणा"),
    ("लक्षणा", "figurative meaning", "noun", "f", "लक्षणाएँ", ""),
    ("अभिधा", "literal meaning", "noun", "f", "अभिधाएँ", ""),
    ("व्युत्पत्ति", "etymology", "noun", "f", "व्युत्पत्तियाँ", ""),
    ("पर्यायवाची", "synonym", "noun", "m", "पर्यायवाची", ""),
    ("विलोम", "antonym", "noun", "m", "विलोम", ""),
    ("अनेकार्थी", "polysemous word", "noun", "m", "अनेकार्थी", ""),
    ("समानार्थी", "synonym", "noun", "m", "समानार्थी", ""),
    ("उपमा", "simile", "noun", "f", "उपमाएँ", ""),
    ("रूपक", "metaphor", "noun", "m", "रूपक", ""),
    ("कहावत", "proverb, saying", "noun", "f", "कहावतें", ""),
    ("लोकोक्ति", "folk proverb", "noun", "f", "लोकोक्तियाँ", ""),
    ("मुहावरा", "idiom", "noun", "m", "मुहावरे", ""),
    ("शब्दकोश", "dictionary", "noun", "m", "शब्दकोश", ""),
    ("वाक्य", "sentence", "noun", "m", "वाक्य", ""),
    ("उच्चारण", "pronunciation", "noun", "m", "उच्चारण", ""),
    ("वर्तनी", "spelling", "noun", "f", "वर्तनियाँ", ""),
    ("लिपि", "script", "noun", "f", "लिपियाँ", ""),
    ("व्याकरण", "grammar", "noun", "m", "व्याकरण", ""),
    ("अनुवाद", "translation", "noun", "m", "अनुवाद", ""),
    ("भाषांतर", "translation (between languages)", "noun", "m", "भाषांतर", ""),
    ("अर्थांतर", "shift of meaning", "noun", "m", "अर्थांतर", ""),
]

forward = json.load(open(SRC, encoding="utf-8"))["entries"]

rows = []
seen = set()
for e in forward:
    key = (e["hi"], e["en"])
    if key in seen:
        continue
    seen.add(key)
    row = {
        "hi": e["hi"],
        "en": e["en"],
        "pos": e["pos"],
        "roman": to_iast(e["hi"]),
        "source": "forward",
    }
    if e.get("gender"):
        row["gender"] = e["gender"]
    if e.get("plural"):
        row["plural"] = e["plural"]
        row["plural_roman"] = to_iast(e["plural"])
    if e.get("root"):
        row["root"] = e["root"]
    if e.get("perfective"):
        row["perfective"] = e["perfective"]
    if e.get("transitivity"):
        row["transitivity"] = e["transitivity"]
    if e.get("tags"):
        row["tags"] = e["tags"]
    rows.append(row)

for hi, en, pos, gender, plural, note in EXTRA:
    row = {
        "hi": hi,
        "en": en,
        "pos": pos,
        "roman": to_iast(hi),
        "source": "hindi-first",
    }
    if gender:
        row["gender"] = gender
    if plural:
        row["plural"] = plural
        row["plural_roman"] = to_iast(plural)
    if note:
        row["note"] = note
    rows.append(row)

data = {
    "schema": "polyglot.lexicon/1",
    "source": "hi",
    "target": "en",
    "note": "The reverse dictionary, explicit rather than derived: every Hindi headword with its English sense, its romanisation, and — for nouns — gender and plural. Rows marked hindi-first are words English needs a phrase for.",
    "entries": rows,
}
json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("rows:", len(rows), "| hindi-first:", len(EXTRA), "| bytes:", __import__("os").path.getsize(OUT))
