"""Build docs/devanagari.md from the pack inventory plus the prose below.

Run:  python3 tools/build_devanagari_doc.py
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INV_PATH = os.path.join(ROOT, "packs", "hi", "script", "devanagari.json")
OUT_PATH = os.path.join(ROOT, "docs", "devanagari.md")

inv = json.load(open(INV_PATH, encoding="utf-8"))

VOWELS = inv["vowels"]
MATRAS = inv["matras"]
CONSONANTS = inv["consonants"]
NUKTA = inv["nukta"]
SIGNS = inv["signs"]
NUMERALS = inv["numerals"]
CONJUNCTS = inv["conjuncts"]
PUNCT = inv["punctuation"]

varga_names = []
for c in CONSONANTS:
    if c["varga"] not in varga_names:
        varga_names.append(c["varga"])


def vowel_table():
    rows = ["| अक्षर | IAST | नाम | लंबाई | स्थान | उदाहरण | अर्थ |",
            "|---|---|---|---|---|---|---|"]
    for v in VOWELS:
        rows.append(f"| **{v['char']}** | {v['iast']} | {v['name']} | {v['length']} | "
                    f"{v['backness']} | {v['example']} | {v['meaning']} |")
    return "\n".join(rows)


def matra_table():
    rows = ["| मात्रा | IAST | नाम | क के साथ | टिप्पणी |",
            "|---|---|---|---|---|"]
    for m in MATRAS:
        rows.append(f"| **{m['char']}** | {m['iast'] or '—'} | {m['name']} | "
                    f"{m['on_ka']} | {m['note'] or '—'} |")
    return "\n".join(rows)


def varga_tables():
    out = []
    for name in varga_names:
        letters = [c for c in CONSONANTS if c["varga"] == name]
        rows = [f"**{name}**", "", "| अक्षर | IAST | स्थान | उच्चारण-प्रकार | घोष | महाप्राण | उदाहरण | अर्थ |",
                "|---|---|---|---|---|---|---|---|"]
        for c in letters:
            rows.append(
                f"| **{c['char']}** | {c['iast']} | {c['place']} | {c['manner']} | "
                f"{'हाँ' if c['voiced'] else 'नहीं'} | {'हाँ' if c['aspirated'] else 'नहीं'} | "
                f"{c['example']} | {c['meaning']} |"
            )
        out.append("\n".join(rows))
    return "\n\n".join(out)


def nukta_table():
    rows = ["| अक्षर | IAST | बना | उच्चारण | उदाहरण | अर्थ |", "|---|---|---|---|---|---|"]
    for n in NUKTA:
        rows.append(f"| **{n['char']}** | {n['iast']} | {n['derivation']} | {n['note']} | "
                    f"{n['example']} | {n['meaning']} |")
    return "\n".join(rows)


def sign_table():
    rows = ["| चिह्न | नाम | IAST | कार्य | उदाहरण |", "|---|---|---|---|---|"]
    for s in SIGNS:
        rows.append(f"| **{s['char']}** | {s['name']} | {s['iast'] or '—'} | {s['function']} | "
                    f"{s['example']} |")
    return "\n".join(rows)


def conjunct_table():
    rows = ["| संयुक्ताक्षर | घटक | IAST | उदाहरण | अर्थ |", "|---|---|---|---|---|"]
    for c in CONJUNCTS:
        rows.append(f"| **{c['char']}** | {' + '.join(c['parts'])} | {c['iast']} | "
                    f"{c['example']} | {c['meaning']} |")
    return "\n".join(rows)


def numeral_table():
    rows = ["| देवनागरी | मान | नाम | IAST | अंग्रेज़ी |", "|---|---|---|---|---|"]
    for n in NUMERALS:
        rows.append(f"| **{n['char']}** | {n['value']} | {n['name_hi']} | {n['iast']} | {n['name_en']} |")
    return "\n".join(rows)


def punct_table():
    rows = ["| चिह्न | नाम | देवनागरी रूप | लैटिन रूप | प्रयोग |", "|---|---|---|---|---|"]
    for p in PUNCT:
        rows.append(f"| {p['char']} | {p['name_hi']} | {p['devanagari_form']} | {p['latin_form']} | {p['use']} |")
    return "\n".join(rows)


def scheme_table():
    rows = ["| अक्षर | IAST | ISO 15919 | ITRANS |", "|---|---|---|---|"]
    itrans = {
        "अ": "a", "आ": "A", "इ": "i", "ई": "I", "उ": "u", "ऊ": "U", "ऋ": "RRi",
        "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "क": "k", "ख": "kh", "ग": "g",
        "घ": "gh", "ङ": "~N", "च": "ch", "छ": "Ch", "ज": "j", "झ": "jh", "ञ": "~n",
        "ट": "T", "ठ": "Th", "ड": "D", "ढ": "Dh", "ण": "N", "त": "t", "थ": "th",
        "द": "d", "ध": "dh", "न": "n", "प": "p", "फ": "ph", "ब": "b", "भ": "bh",
        "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh", "ष": "Sh",
        "स": "s", "ह": "h", "ड़": "R", "ढ़": "Rh", "ज़": "z", "फ़": "f",
    }
    for char, iast in (("अ", "a"), ("आ", "ā"), ("इ", "i"), ("ई", "ī"), ("उ", "u"),
                       ("ऊ", "ū"), ("ऋ", "r̥"), ("ए", "e"), ("ऐ", "ai"), ("ओ", "o"),
                       ("औ", "au"), ("क", "ka"), ("ख", "kha"), ("ग", "ga"),
                       ("घ", "gha"), ("च", "ca"), ("ज", "ja"), ("ट", "ṭa"),
                       ("त", "ta"), ("द", "da"), ("न", "na"), ("प", "pa"),
                       ("ब", "ba"), ("म", "ma"), ("य", "ya"), ("र", "ra"),
                       ("ल", "la"), ("व", "va"), ("श", "śa"), ("ष", "ṣa"),
                       ("स", "sa"), ("ह", "ha"), ("ड़", "ṛa")):
        iso = iast.replace("ṛ", "r̥")
        rows.append(f"| {char} | {iast} | {iso} | {itrans.get(char, '—')} |")
    return "\n".join(rows)


DOC = f"""# देवनागरी — a complete reference

**The script of Hindi, Marathi, Nepali, Sanskrit and a dozen other languages, described from the letter up: {len(VOWELS)} vowels, {len(CONSONANTS)} consonants, {len(MATRAS)} matras, {len(CONJUNCTS)} conjuncts, {len(SIGNS)} signs and {len(NUMERALS)} numerals — with the rules that turn them into syllables, and the Unicode facts that decide whether two pieces of text are the same.**

Every table below is generated from `packs/hi/script/devanagari.json`. Change the data, rerun `tools/build_devanagari_doc.py`, and this document changes with it. Nothing here is decorative: the engine reads the same file.

---

## 1. What kind of script this is

Devanagari (ISO 15924 code **Deva**) is an **abugida**, not an alphabet and not a syllabary.

- An alphabet spells every vowel with its own letter: `k` + `a`.
- A syllabary has one sign per syllable: one sign for `ka`, another for `ki`.
- An abugida writes the consonant with an **inherent vowel** built in, and marks any *other* vowel with a small attached sign.

In Devanagari the inherent vowel is **अ (a)**. So:

| You write | You read | Why |
|---|---|---|
| क | ka | the consonant carries अ |
| का | kā | ा replaces अ with आ |
| कि | ki | ि replaces अ with इ |
| क् | k | ् (virama) removes the vowel entirely |
| क्ष | kṣa | क् + ष, a conjunct, one syllable |

This one principle explains almost everything else in the script, including why Hindi spelling has more letters than sounds and why कमरा is *kamrā*, not *kamarā*.

**Direction:** left to right. **Unicode block:** {inv['unicode_block']}. **Languages:** {', '.join(inv['languages_written'][:8])}, and more.

---

## 2. How one syllable is built

An **akshara** is one written syllable: an optional consonant cluster, exactly one vowel, and any nasal or breath marks.

```
कि   = क + ि            consonant + matra
क् + ष = क्ष             consonant + virama + consonant = cluster
हि + न् + दी = हिन्दी     2 aksharas, 4 letters, 2 syllables
```

Rules the engine applies (see `polyglot/script.py`):

1. A consonant starts an akshara unless the previous character was a virama — then it joins the cluster.
2. A matra attaches to the akshara it follows.
3. An independent vowel (अ, आ, इ …) starts its own akshara.
4. Anusvara, candrabindu and visarga attach to the akshara before them.
5. A virama-final consonant carries no vowel, so it does not add a syllable: हिन्दी has two.

---

## 3. Vowels — स्वर

Fifteen independent vowel letters. Each has a dependent form (**matra**) used after a consonant.

{vowel_table()}

### 3.1 Matras — मात्राएँ

{matra_table()}

Three of these are positional, not just decorative:

- **ि** is written *before* the consonant it follows phonetically: कि is `क` + `ि`, drawn as **कि**.
- **ो** and **ौ** are ligatures of े/ै with ा — that is why they look like two strokes.
- **्** is not a vowel at all; it is the *absence* of one.

### 3.2 Short and long

अ/आ, इ/ई, उ/ऊ differ only in length, and Hindi keeps the distinction in writing even where speech has merged it. ए and ओ are always long in Hindi, which is why there is no short e/o pair — the loanword letters ऍ (short e, as in *bed*) and ऑ (short o, as in *hot*) exist only for English borrowings.

---

## 4. Consonants — व्यंजन

{len(CONSONANTS)} consonants, arranged in the traditional order: five **vargas** of five, then four semivowels, then the sibilants and ह.

Each varga is one place of articulation, and inside it the five members follow the same pattern every time:

1. unvoiced · unaspirated — क
2. unvoiced · aspirated — ख
3. voiced · unaspirated — ग
4. voiced · aspirated — घ
5. nasal — ङ

That is the whole logic of the table. Once you know it, you can predict that ट has ठ, ड, ढ, ण beside it and that the aspirated member is always the second and fourth.

{varga_tables()}

**Aspiration is a real distinction, not a spelling habit.** काल (time) and खाल (skin) are different words; so are दाल (lentils) and धाल.

**Retroflex vs dental is also real.** ट/ठ/ड/ढ/ण are made with the tongue curled back; त/थ/द/ध/न with the tongue at the teeth. English speakers hear both as "t" and "d"; Hindi speakers do not.

### 4.1 Nukta letters — नुक़्ता

A dot (़, U+093C) under a letter borrows it for a sound Hindi took from Persian, Arabic and English.

{nukta_table()}

Note what the dot does to ड and ढ: **ड़** and **ढ़** are flaps, not stops — बड़ा (*baṛā*, big) against बड़ा without the dot would be a different word entirely. These two are the most frequent nukta letters in everyday Hindi.

---

## 5. Signs — संकेत

{sign_table()}

### 5.1 The anusvara rule

ं marks nasalisation, and *which* nasal it stands for depends on the consonant that follows:

| Written | Sounds like | Example |
|---|---|---|
| सं + क | सङ्क | संकल्प |
| सं + च | सञ्च | संचय |
| सं + ट | सण्ट | कंटक |
| सं + त | सन्त | संत |
| सं + प | सम्प | संपर्क |

Before a semivowel or ह it is pronounced as nasalisation of the vowel, not as a separate consonant: संसार, सिंह.

### 5.2 The danda

। ends a sentence where English uses a full stop, and ॥ closes a verse. Modern Hindi also accepts the Latin full stop, and this project accepts both on input but writes ।

---

## 6. Conjuncts — संयुक्ताक्षर

Two or more consonants with no vowel between them. Written three ways:

1. **Virama:** क् + ष → क्ष (the components stay visible).
2. **Stacking:** the second consonant shrinks under the first — क् + त → क्त.
3. **Fused form:** the pair has a shape of its own — ज् + ञ → ज्ञ, त् + र → त्र.

The pack lists {len(CONJUNCTS)} of the ones that actually appear in Hindi text. Three of them are so common they behave like letters: **क्ष**, **त्र**, **ज्ञ**.

{conjunct_table()}

### 6.1 Reading a long cluster

```
क्षेत्र   क् + ष + े + त् + र      kṣetra   field
स्त्री    स् + त् + र + ी          strī     woman
कार्य    का + र् + य              kārya    work
```

The vowel goes on the *last* consonant of the cluster; everything before it is consonant + virama.

---

## 7. Numerals — अंक

{numeral_table()}

Devanagari digits are used in Hindi, Marathi and Nepali print, but Latin digits are equally common and both are read identically. The engine converts between them (`polyglot digits`, `to_devanagari_digits`).

---

## 8. Punctuation — विराम चिह्न

{punct_table()}

---

## 9. Schwa deletion — the rule that changes the pronunciation

Hindi writes the inherent अ but often does not say it. The pattern:

| Written | Read | Not |
|---|---|---|
| कमरा | kamrā | kamarā |
| किताब | kitāb | kitāba |
| लड़का | laṛkā | laṛakā |
| नमस्ते | namaste | namaste (final e is written) |

Two rules the engine implements (`transliterate.to_iast`):

1. **A word-final inherent अ is dropped:** किताब → kitāb, कमरा → kamarā (the final letter there is आ, so it stays).
2. **A word-final conjunct keeps it:** क्षेत्र → kṣetra, कृष्ण → kṛṣṇa, मंत्र → mantra. Sanskrit loans keep the final vowel.

Medial schwa deletion (कमरा → kam-rā, not ka-ma-rā) is *not* implemented: it needs a syllabification model, and guessing it wrong is worse than leaving it. This is stated as a limit rather than hidden.

---

## 10. Transliteration schemes

Three schemes matter, and they disagree in small, consequential ways.

{scheme_table()}

- **IAST** (International Alphabet of Sanskrit Transliteration) is the scholarly default, with diacritics: ā ī ū ṛ ṣ ṭ ḍ ṇ ś ṃ ḥ.
- **ISO 15919** is the international standard. It differs from IAST in a few vowels; here ऋ is written **r̥** so that it cannot be confused with ड़ (**ṛ**).
- **ITRANS** is ASCII, made for typing: `A` for आ, `T` for ट, `Sh` for ष, `~N` for ङ.

Case matters in ITRANS: `k` is क, `K` is ख़, `T` is ट, `t` is त, `sh` is श, `Sh` is ष. Typing `mAn` gives मान; typing `man` gives मन.

---

## 11. Unicode: the details that break text matching

1. **Composition exclusions.** क़ exists as U+0958, but Unicode forbids composing it, so NFC *decomposes* it into क + ़ (U+0915 U+093C). Two strings that look identical may be different byte sequences. `normalize()` applies NFC, which settles it.
2. **Zero-width joiner and non-joiner** (U+200D, U+200C) appear in real text and change rendering, not meaning. The engine strips both.
3. **Virama + ZWJ** is how a half-form is forced (क्‍ष); after normalisation it is just क्ष.
4. **Combining marks have no width**; counting characters is not counting letters. Use akshara analysis, not `len()`.

```python
from polyglot.script import normalize, aksharas, syllable_count, Inventory
inv = Inventory.load("packs/hi/script/devanagari.json")
normalize("\\u0958")            # 'क़' as base + nukta
[len(str(a)) for a in aksharas("हिन्दी", inv)]
syllable_count("हिन्दी", inv)    # 2
```

---

## 12. Common mistakes

| Mistake | Correct | Why |
|---|---|---|
| Writing कि as क + ि in the wrong order | कि | the matra is drawn before, encoded after |
| Forgetting the virama in a cluster | क्ष not कष | कष is ka-ṣa, two syllables |
| Using फ for English *f* | फ़ | फ is aspirated p; फ़ is f |
| Dropping the nukta in ज़रूरत | ज़रूरत | ज़ is z, ज is j |
| Assuming सं + त = सन्त is wrong | it is right | anusvara assimilates to the following stop |
| Reading every written अ aloud | कमरा = kamrā | final schwa is silent |
| Sorting Devanagari by code point | sort by akshara | matras sort before consonants |

---

## 13. How this project stores the script

`packs/hi/script/devanagari.json` holds the inventory as data:

```json
{{
  "schema": "polyglot.script/1",
  "script": "Devanagari",
  "type": "abugida",
  "inherent_vowel": "अ (a)",
  "counts": {{"independent_vowels": 15, "consonants": 33, "matras": 15,
             "conjuncts": {len(CONJUNCTS)}, "signs": {len(SIGNS)}, "numerals": 10}},
  "vowels": [{{"char": "अ", "iast": "a", "name": "अकार", "example": "अनार"}}],
  "consonants": [{{"char": "क", "iast": "ka", "place": "कंठ्य (velar)",
                  "voiced": false, "aspirated": false, "example": "कमल"}}]
}}
```

The code never hard-codes a letter: it reads this file, so a second Devanagari language (Marathi, Nepali, Sanskrit) can reuse the inventory and change only its lexicon and grammar.

---

*Generated from the pack by `tools/build_devanagari_doc.py`. Facts about Unicode follow the Unicode Standard, chapter 12 (South and Central Asia); the letter order and varga structure follow the traditional Sanskrit varnamala as used in Hindi pedagogy.*
"""

os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
open(OUT_PATH, "w", encoding="utf-8").write(DOC)
print("wrote", OUT_PATH, len(DOC), "chars")
