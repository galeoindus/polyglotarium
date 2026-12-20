# The complete bilingual set

**What "the set" means here: every layer of Hindi knowledge in the pack, each one present in both scripts, each one queryable — the letters, the words in both directions, the names, the phrases, the idioms with their literal meaning and their अनर्थ, the traps, and the grammar tables.**

The set is not a document. It is `packs/hi/`, and every part of it is JSON that the engine reads. [`full-set.md`](full-set.md) is that same set printed as one readable file (3,370 lines), generated from the JSON by `tools/build_full_set_doc.py`.

```bash
polyglot set                    # every layer and its size
polyglot set --json             # the same, machine-readable
polyglot idiom नाक               # idioms matching a word
polyglot meaning कल              # polysemy, kinship, traps
polyglot names festival         # the bilingual name table
```

---

## 1. The nine layers

| # | Layer | Rows | File | Answers |
|---|---|---|---|---|
| 1 | Script inventory | 171 | `script/devanagari.json` | what each letter is, where it is made in the mouth, which matra belongs to which vowel |
| 2 | Words, English → Hindi | 572 | `lexicon/en-hi.json` | what *book* is, its gender, its plural, its verb paradigm |
| 3 | Words, Hindi → English | 652 | `lexicon/hi-en.json` | what किताब is, with romanisation and — for the 80 Hindi-first words — what English needs a phrase for |
| 4 | Names | 161 | `lexicon/proper-nouns.json` | places, people, languages, festivals, months, days, directions, institutions, texts |
| 5 | Phrases | 35 | `lexicon/phrases.json` | whole sentences that should never be assembled word by word |
| 6 | Idioms | 80 | `lexicon/idioms.json` | शब्दार्थ, अर्थ, the English idiom, an example, and अनर्थ |
| 7 | Meanings | 75 | `lexicon/meanings.json` | polysemy (40), kinship (17), traps (18) |
| 8 | Pronouns | 12 | `grammar/pronouns.json` | every pronoun in every case, including the four genitives |
| 9 | Prepositions | 33 | `grammar/rules.json` | English preposition → Hindi postposition, plus the named clause patterns |

**Total: 1,293 rows, each one carrying both scripts.**

---

## 2. Both scripts, at every layer

The point of the set is that nothing exists in only one script.

| Layer | Devanagari | English |
|---|---|---|
| A letter | क | `ka` — unvoiced unaspirated stop at the velar place |
| A vowel | ऋ | `r̥` — short central vowel, vocalic r |
| A numeral | ५ | `5`, *pāñc* |
| A sign | ं | `anusvara` — nasalises the preceding vowel |
| A word | किताब | `book` (feminine, plural किताबें) |
| A name | दिवाली | `Diwali` |
| A phrase | धन्यवाद | `thank you` |
| An idiom | आँख का तारा | `the apple of one's eye` |
| A pronoun | मुझे | `me` (dative) |

That is what makes both directions work from one pack: the English side of every row is what the English → Hindi direction looks up, and the Hindi side is what the Hindi → English direction looks up. Neither direction derives its knowledge from the other at run time.

---

## 3. अर्थ and अनर्थ — the layer most translation systems skip

**अर्थ** is the meaning a phrase carries. **अनर्थ** — the same word with अन् — is the meaning a literal reading produces: not a meaning at all, or the wrong one. Hindi uses अनर्थ for both "meaninglessness" and "harm", and both senses apply here: a literal translation is meaningless, and it does harm.

The pack records अनर्थ explicitly, for three kinds of failure:

### 3.1 Idioms — the literal reading is nonsense

| | |
|---|---|
| **मुहावरा** | हाथ साफ़ होना |
| **शब्दार्थ** | to have clean hands |
| **अर्थ** | to be light-fingered, a thief |
| **English** | to be light-fingered |
| **अनर्थ** | English *clean hands* means innocent. The Hindi phrase means the opposite. Word for word, the translation reverses the meaning. |

Eighty entries carry this structure — मुहावरे and लोकोक्तियाँ — and the engine translates them as whole units, never word by word:

```bash
polyglot translate "to pull the wool over someone's eyes"
# आँखों में धूल झोंकना।
# note: idiom: 'to pull the wool...' → to deceive cleverly (शब्दार्थ: to throw dust into the eyes)
```

### 3.2 Polysemy — one Hindi word, several English words

कल is *yesterday* or *tomorrow*, and only the verb decides. तेज़ is *fast*, *sharp*, *spicy* or *loud*. बस is a *bus*, *enough*, or *only*. Forty entries, each with its senses, an example in both languages, and the failure a fixed translation produces.

### 3.3 Kinship — one English word, several Hindi relations

English has *uncle*. Hindi has चाचा, ताऊ, मामा, फूफा, मौसा — father's younger brother, father's elder brother, mother's brother, father's sister's husband, mother's sister's husband. Seventeen entries. Translating them all as *uncle* is not a style choice; it deletes information the language considered worth a word.

### 3.4 Traps — words whose literal translation is wrong

ही is not only *only*; भी is *also* or *even*; आप, तुम and तू are three levels of *you*, and the verb agrees with the level; कोई in a negative sentence is *nobody*, not *somebody*. Eighteen entries with the wrong reading, the right one, and why.

---

## 4. What the set does at run time

| Query | Layer used |
|---|---|
| `polyglot translate "She reads a book."` | 2 (words) + 8 (pronouns) + 9 (rules) |
| `polyglot translate "हाथ साफ़ होना"` | 6 (idiom, whole-sentence match) |
| `polyglot translate "Delhi"` / `"दिल्ली"` | 4 (names, both directions) |
| `polyglot translate "Kubernetes"` | 1 (script) — transliterated, then reported in `unknowns` |
| `polyglot script --table varnamala` | 1 (script, bilingual columns) |
| `polyglot idiom`, `meaning`, `names` | 6, 7, 4 directly |

An idiom is matched before the grammar runs, longest first, up to nine words, and only when it covers the whole sentence — a partial match would produce a hybrid that is neither the idiom nor a correct sentence.

---

## 5. How it is kept honest

`polyglot validate` fails the build when:

- the declared counts disagree with the rows;
- a lexicon row is missing a required field for its part of speech;
- a noun has no gender, or a verb no root or perfective table;
- a pronoun is missing a case form;
- an idiom is missing its literal, meaning, English or **अनर्थ**;
- a meanings entry is missing its **अनर्थ** or its reason;
- **a headword in the forward lexicon has no row in the reverse lexicon.**

That last check is what keeps the set bidirectional rather than bidirectional-in-principle.

---

## 6. Extending the set

Everything is a row. To add an idiom, add one object to `lexicon/idioms.json` with all seven fields — the validator will refuse it otherwise. To add a word, add it to `lexicon/en-hi.json` and regenerate the reverse with `tools/gen_reverse_lexicon.py`-style inversion, or add it by hand to `lexicon/hi-en.json` if English needs a phrase.

Then:

```bash
polyglot validate
python3 -m unittest discover -s tests
python3 tools/build_full_set_doc.py
```

The set, the engine and the two documents move together.
