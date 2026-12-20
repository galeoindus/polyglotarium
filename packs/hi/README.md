# हिन्दी pack (`hi`)

The first pack, and the reference implementation of the format. Everything the engine knows about Hindi is in this directory.

| File | Rows | What it holds |
|---|---|---|
| `pack.json` | — | manifest: capabilities, limits, sources |
| `script/devanagari.json` | 15 + 15 + 33 + 8 + 10 + 10 + 70 | the full Devanagari inventory |
| `lexicon/en-hi.json` | 572 | English lemma → Hindi word, with gender, plural and verb paradigms |
| `lexicon/phrases.json` | 35 | fixed expressions |
| `lexicon/proper-nouns.json` | 90 | places, people and languages |
| `grammar/pronouns.json` | 12 | every pronoun in every case |
| `grammar/rules.json` | 31 + 6 | prepositions, named clause patterns, agreement notes |

```bash
python3 -m polyglot stats --pack hi
python3 -m polyglot validate --pack hi
python3 -m polyglot script --table varnamala --pack hi
```

---

## The script, in brief

Devanagari is an **abugida**: a consonant carries the inherent vowel **अ**, a matra replaces it, and a virama (्) removes it.

| | Count | Examples |
|---|---|---|
| Independent vowels | 15 | अ आ इ ई उ ऊ ऋ ॠ ऌ ए ऐ ओ औ ऍ ऑ |
| Matras | 15 | ा ि ी ु ू ृ ॄ ॢ े ै ो ौ ॅ ॉ ् |
| Consonants | 33 | क ख ग घ ङ · च छ ज झ ञ · ट ठ ड ढ ण · त थ द ध न · प फ ब भ म · य र ल व · श ष स ह |
| Nukta letters | 8 | क़ ख़ ग़ ज़ ड़ ढ़ फ़ य़ |
| Signs | 10 | ं ँ ः ् ऽ ॐ ॰ । ॥ ॱ |
| Conjuncts | 70 | क्ष त्र ज्ञ श्र द्व द्ध न्द्र स्त्र … |
| Numerals | 10 | ० १ २ ३ ४ ५ ६ ७ ८ ९ |

Each consonant records its **place** (कंठ्य velar, तालव्य palatal, मूर्धन्य retroflex, दंत्य dental, ओष्ठ्य labial), its **manner** (stop, nasal, semivowel, fricative), **voicing**, **aspiration**, and an example word with its meaning.

The five vargas follow one pattern: unvoiced, unvoiced-aspirated, voiced, voiced-aspirated, nasal. क ख ग घ ङ — then the same shape at each of the other four places.

Read [`docs/devanagari.md`](../../docs/devanagari.md) for the full reference: matra tables, the anusvara assimilation rule, conjunct formation, schwa deletion, transliteration schemes, Unicode pitfalls.

---

## The grammar the pack encodes

Hindi is SOV, postpositional, and agrees in gender and number. Six facts drive most of the translation:

**1. The verb goes last.** *She reads a book* → वह एक किताब पढ़ती है.

**2. Postpositions follow their noun.** *in the garden* → बगीचे में. The noun takes its oblique form first: बगीचा → बगीचे.

**3. Transitive perfectives are ergative.** The subject takes ने and the verb agrees with the object:
- मैंने किताब पढ़ी (I read the book — पढ़ी agrees with किताब, feminine)
- उसने मुझे एक कलम दी (he gave me a pen — दी agrees with कलम)

**4. Some verbs take a dative subject.** *I like tea* is मुझे चाय पसंद है — literally "to-me tea liking is". The pack lists these patterns in `rules.json` and the engine builds the frame whole.

**5. Possession uses के पास.** *I have a pen* → मेरे पास एक कलम है. The possessor is genitive, and the copula agrees with the possessed thing.

**6. There are no articles.** *the book* and *a book* are किताब and एक किताब. The English side of the engine restores *the* when it translates back.

---

## Lexicon shape

```json
{"en": "book",  "pos": "noun", "hi": "किताब", "gender": "f", "plural": "किताबें"}
{"en": "go",    "pos": "verb", "hi": "जाना", "root": "जा",
 "perfective": {"m_sg": "गया", "f_sg": "गई", "m_pl": "गए", "f_pl": "गई"},
 "transitivity": "intransitive"}
{"en": "good",  "pos": "adj", "hi": "अच्छा", "declinable": true}
```

| Part of speech | Count |
|---|---|
| noun | 287 |
| verb | 101 |
| adjective | 90 |
| numeral | 47 |
| adverb | 39 |
| conjunction | 8 |

Every verb is expanded at load time into about 90 forms — nine tenses across gender, number and person — which is how 101 verbs become **4,400+ recognisable forms** for the reverse direction.

Gender is explicit for every noun because Hindi agreement cannot be derived from the word: घर is masculine, किताब is feminine, and nothing in the spelling tells you.

---

## Coverage, stated plainly

**What works:** simple and compound tenses, negation, yes/no and wh questions, imperatives, modals (can, should, must), the four special clause patterns, numerals, proper nouns, unknown-word transliteration.

**What does not:** passive voice (rendered active and flagged), relative clauses (कि … जो …), compound sentences beyond clause-by-clause transfer, idioms outside `phrases.json`, and medial schwa deletion in romanisation.

**Why:** a rule engine with a 572-entry lexicon covers what it covers. The manifest says so, `--notes` says so per sentence, and `unknowns` names every gap.

---

## Extending it

Add a row, run `polyglot validate`, run the tests. That is the whole workflow.

```bash
# add a noun
python3 - <<'PY'
import json
p = "packs/hi/lexicon/en-hi.json"
data = json.load(open(p, encoding="utf-8"))
data["entries"].append({"en": "umbrella", "pos": "noun", "hi": "छाता",
                        "gender": "m", "plural": "छाते"})
json.dump(data, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
PY
python3 -m polyglot validate --pack hi
python3 -m unittest discover -s tests
```

The rules live in `docs/pack-spec.md`. A second Devanagari language — Marathi, Nepali, Sanskrit, Bhojpuri — reuses `script/devanagari.json` unchanged and ships only its lexicon, pronouns and rules.
