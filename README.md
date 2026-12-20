# Polyglotarium

**A hybrid multilingual translation workspace: an auditable offline English–Hindi engine plus an optional Cloudflare Workers AI translation API.**

![version](https://img.shields.io/badge/version-3.0.0-blue)
![packs](https://img.shields.io/badge/local%20packs-Hindi-blue)
![cloud](https://img.shields.io/badge/cloudflare-Workers%20AI-orange)
![set](https://img.shields.io/badge/set-1%2C293%20rows%20in%20both%20scripts-brightgreen)
![entries](https://img.shields.io/badge/lexicon-608%20%2B%20688%20reverse-green)
![idioms](https://img.shields.io/badge/idioms-80%20with%20anarth-orange)
![tests](https://img.shields.io/badge/tests-111%20passing-success)
![site](https://img.shields.io/badge/site-index.html%20%C2%B7%20no%20build-blue)
![deps](https://img.shields.io/badge/dependencies-none-lightgrey)

The local Python engine still runs offline with no key. The optional Cloudflare API adds broad neural translation when deployed and configured.

**Version 3.0.0** · [changelog](CHANGELOG.md) · [releases](https://github.com/galeoindus/polyglotarium/releases)

```bash
python3 -m polyglot translate "She reads a book."
# वह एक किताब पढ़ती है।

python3 -m polyglot translate "वह एक किताब पढ़ती है।"
# She reads the book.
```

---

## What this repository is

A translation workspace in three layers, each one usable on its own.

| Layer | What it does | Where |
|---|---|---|
| **Offline engine** | Translates English ⇄ Hindi with no network, no key and no model. Every word comes from a JSON lexicon; every rule is in Python and reports itself in `notes`. | `polyglot/`, `packs/hi/` |
| **Browser build** | The same engine ported to JavaScript with the whole pack inlined, so the page translates on a phone with the radio off. | `site/`, `index.html` |
| **Cloud layer (optional)** | A Cloudflare Worker that exposes the engine as an API and adds Workers AI (`@cf/meta/m2m100-1.2b`) for language pairs the local packs do not cover. | `worker/`, `wrangler.toml` |

### What it can do

- Translate English ⇄ Hindi offline: SOV order, postpositions, ergative perfectives, dative experiencers, tense and aspect, negation, questions, modals, honorifics.
- Translate narrative prose clause by clause: connectives, `-kar` converbs, `ki` complements, reported speech with tense backshift, relative-correlative pairs, 36 compound verbs with their light-verb nuance, emphasis particles.
- Explain itself: `--notes` names the rule that fired, `unknowns` lists every word the lexicon did not hold, and an unknown word is transliterated rather than guessed.
- Read and teach the script: 171 Devanagari rows in both scripts — vowels, matras, consonants with place and manner, nukta letters, signs, 70 conjuncts, numerals, punctuation — plus akshara analysis, IAST/ISO 15919/ITRANS transliteration and Devanagari digits.
- Hold a bilingual set: 614 words English→Hindi, 694 Hindi→English, 161 names, 35 phrases, 80 idioms each with its **anarth**, 75 meaning entries (polysemy, kinship, traps).
- Ship a site with no build step: `index.html` is generated from the pack and needs no bundler, no server and no network.
- Score itself: 114 Python tests, 6 Worker tests, a browser-vs-Python comparison, and a 90-pair gold narrative corpus.
- Start another language: `polyglot new-pack` scaffolds a pack on the Hindi pattern, copying the Devanagari inventory.

### What it cannot do

- It is not a neural translator. Outside the lexicon it transliterates and says so; it will not paraphrase a novel.
- Exact-match score on the 90-pair narrative corpus is currently **0/90** with **27.4%** token overlap. That number is published, not hidden — see `python3 tools/eval_corpus.py`.
- Passive voice is rendered active and flagged; deeply nested subordination is not handled; idioms outside `idioms.json` read literally.
- The cloud layer needs a deployed Worker and an `AI` binding; without it, only the offline Hindi path works.

### Which version am I looking at

Four places say the same thing, so a stale download is visible at a glance:

```bash
cat VERSION                        # 3.0.0
python3 -m polyglot --version      # polyglot 3.0.0
git describe --tags                # v3.0.0
```

The zip is named with its version — `polyglotarium-v3.0.0.zip` — and the badge at the top of this page carries the same number.

---

## The site

`index.html` at the repository root is the whole thing in one file: the pack is inlined as JSON, the transfer layer is ported to JavaScript, and the interface has six tabs — Translate, Script, Dictionary, Idioms, Meanings, Names. It makes no network calls.

```bash
open index.html                        # or: python3 -m http.server
python3 tools/build_site.py            # rebuild it after changing the pack
```

Deploying to Cloudflare Pages, GitHub Pages or Netlify needs **no build command and no output directory**: the file is already at the root, so a plain "connect the repository" deployment serves it. That is what makes the deployed site work.

The browser engine is checked against the Python engine on 47 sentences (`node site/compare.js`), so the two do not drift.

---

## Multilingual Cloudflare mode (new)

The repository now includes a Cloudflare Worker API and a second translation panel in the website. The local engine remains the explainable English↔Hindi reference path; cloud translation uses Cloudflare Workers AI `@cf/meta/m2m100-1.2b` for configured language pairs. The language selector is populated from Wikimedia SiteMatrix, and explicitly marks which of those language codes are configured in the model. A Wikipedia language existing does **not** mean the AI model can translate it.

```bash
npm install
npm run dev       # local Worker preview
npm run deploy    # deploy to your Cloudflare account
```

See [`docs/cloudflare-deployment.md`](docs/cloudflare-deployment.md) for bindings, API routes, data sourcing, licensing notes, and production hardening.

## What this is

Polyglotarium is a translation system built the way a reference book is built: **every fact is a row you can read, check and correct.**

A **pack** is a directory of JSON. It holds the script inventory (every vowel, consonant, matra, conjunct, sign and numeral), the lexicon (each word with its gender, plural and verb paradigm), the pronoun table in every case, the prepositions, and the fixed phrases. The engine holds the grammar: how English word order becomes Hindi word order, where the postpositions go, when the subject takes ने, which word the verb agrees with.

So a wrong translation has a location. You can open the file and point at the row.

| Part | Where | Rows | What it answers |
|---|---|---|---|
| Script inventory | `packs/hi/script/devanagari.json` | 171 | what क is, where it is made in the mouth, which matra pairs with which vowel — with an English name and description for every row |
| Lexicon, English → Hindi | `packs/hi/lexicon/en-hi.json` | 608 | what *book* is in Hindi, its gender, its plural, its verb paradigm |
| Lexicon, Hindi → English | `packs/hi/lexicon/hi-en.json` | 688 | what किताब is, romanised — explicit, not derived, including 80 Hindi-first words English needs a phrase for |
| Names | `packs/hi/lexicon/proper-nouns.json` | 161 | places, people, languages, festivals, months, days, directions, institutions, texts |
| Phrases | `packs/hi/lexicon/phrases.json` | 35 | *thank you* is धन्यवाद, not an assembled sentence |
| Idioms | `packs/hi/lexicon/idioms.json` | 80 | शब्दार्थ, अर्थ, the English idiom, an example, and **अनर्थ** |
| Meanings | `packs/hi/lexicon/meanings.json` | 75 | polysemy, kinship, traps — where word-for-word translation is wrong |
| Pronouns | `packs/hi/grammar/pronouns.json` | 12 | मैं in the ergative is मैंने, and its genitive agrees with the thing possessed |
| Rules | `packs/hi/grammar/rules.json` | 33 | *in* is में, and पसंद होना takes a dative subject |
| Engine | `polyglot/` | — | tokenise → tag → transfer → inflect → join |

**1,863 rows, every one of them in both scripts.** [`docs/full-set.md`](docs/full-set.md) prints the whole set as one document (3,370 lines); [`docs/bilingual-set.md`](docs/bilingual-set.md) explains how the layers fit together.

---

## Install and run

```bash
git clone https://github.com/galeoindus/polyglotarium.git
cd polyglotarium
python3 -m polyglot stats          # what the pack contains
python3 -m polyglot demo           # ten sentences, both directions
python3 -m unittest discover -s tests
```

No dependencies beyond Python 3.10+. `pyproject.toml` installs a `polyglot` command:

```bash
pip install -e .
polyglot translate "They went to Delhi."
```

### As a library

```python
from polyglot import Translator

t = Translator()                                  # loads packs/hi
result = t.translate("I am reading a book.", gender="f", roman=True)

print(result.text)      # मैं एक किताब पढ़ रही हूँ।
print(result.roman)     # maiṃ ek kitāb paṛh rahī hūm̐
print(result.notes)     # which rules fired
print(result.unknowns)  # every word the lexicon did not hold
```

`translate()` takes `src`, `tgt`, `gender` (the speaker's gender, for "I"), `honorific`, `roman` and `devanagari_digits`, and returns a `Translation` with `text`, `roman`, `notes`, `unknowns` and per-sentence `segments`.

---

## The command line

```bash
polyglot translate "I like tea."                  # मुझे चाय पसंद है।
polyglot translate "I like tea." --notes          # say why
polyglot translate "I like tea." --roman --json   # machine-readable, with IAST
polyglot translate --file page.txt --to hi        # a whole file, sentence by sentence
polyglot detect "यह किताब है।"                     # hi
polyglot script --table varnamala                 # the full letter table
polyglot script --table conjuncts                 # 70 clusters with examples
polyglot translit "किताब" --to iast               # kitāb
polyglot translit "kitAb" --to deva               # किताब
polyglot analyze "हिन्दी"                          # akshara by akshara
polyglot digits "2026"                            # २०२६
polyglot set                                      # the complete bilingual set, layer by layer
polyglot new-pack mr --name Marathi --native मराठी  # scaffold a pack on the Hindi pattern
polyglot idiom नाक                                 # मुहावरे with शब्दार्थ, अर्थ, अनर्थ
polyglot meaning कल                                # polysemy, kinship, traps
polyglot names festival                           # the bilingual name table
polyglot validate                                 # is every pack internally consistent?
```

---

## What it actually does

The Hindi pack handles the grammar that makes Hindi *not* English-with-different-words:

| Feature | Example |
|---|---|
| **SOV order** | *She reads a book* → वह एक किताब पढ़ती है (verb last) |
| **Postpositions** | *in the garden* → बगीचे में (position after the noun) |
| **Ergative perfective** | *He gave me a pen* → उसने मुझे एक कलम दी (ने on the subject, verb agrees with the object) |
| **Gender and number agreement** | *I am reading* → पढ़ रहा हूँ (m) / पढ़ रही हूँ (f) |
| **Honorifics** | *you* → आप, with हैं rather than है |
| **Dative experiencer** | *I like tea* → मुझे चाय पसंद है (not मैं चाय पसंद करता हूँ) |
| **चाहिए / ज़रूरत / के पास** | *I want water*, *I need a book*, *I have a pen* each need their own shape |
| **No articles** | *the book* → किताब, *a book* → एक किताब |
| **Negation before the verb** | *I do not like tea* → मुझे चाय पसंद नहीं है |
| **Question formation** | *Where are you?* → कहाँ आप हैं? |
| **Tense and aspect** | habitual, continuous, perfect, simple past, future, imperative |
| **Modals** | *I can read Hindi* → मैं हिन्दी पढ़ सकता हूँ |
| **Idioms as units** | *to pull the wool over someone's eyes* → आँखों में धूल झोंकना, with the literal reading in the notes |
| **Names in both scripts** | *Diwali* → दिवाली, *दिल्ली* → Delhi, 161 rows |
| **Unknown words** | transliterated into Devanagari and reported, never silently dropped |

Reverse direction does the same work backwards: it finds the verb at the end, reads the tense off the auxiliary, turns postpositions back into prepositions, restores articles, and inflects the English verb for its subject.

---

## The Devanagari pack, in numbers

| | |
|---|---|
| Independent vowels | **15** |
| Matras | **15** |
| Consonants (five vargas + semivowels + sibilants) | **33** |
| Nukta letters | **8** |
| Signs (anusvara, candrabindu, visarga, virama, avagraha, ॐ, danda …) | **10** |
| Conjuncts with examples | **70** |
| Numerals | **10** |
| Lexicon entries, English → Hindi | **608** |
| Lexicon entries, Hindi → English | **688** |
| Verb forms indexed | **4,400+** |
| Phrases | **35** |
| Idioms and proverbs, each with अनर्थ | **80** |
| Meaning entries (polysemy 40 · kinship 17 · traps 18) | **75** |
| Names (places 50 · people 25 · languages 15 · festivals 24 · months 12 · days 7 · directions 8 · institutions 12 · texts 8) | **161** |

Each letter carries its place of articulation, manner, voicing, aspiration, an example word and that word's meaning. [`docs/devanagari.md`](docs/devanagari.md) is the readable version — 500 lines, generated from the same JSON.

---

## Honest limits

A rule-based engine over a bounded lexicon is precise where it has data and blank where it does not. That trade is deliberate, and it is written down in the pack (`pack.json → limits`):

- **Unknown words are transliterated, not guessed.** *I use Kubernetes* gives a Devanagari approximation and lists `kubernetes` under `unknowns`.
- **Passive voice is rendered active** and flagged in the notes.
- **Complex sentences are translated clause by clause**; conjunctions cross over, but the clause structure is not restructured.
- **Idioms outside `phrases.json` read literally.** That is what the phrase file is for.
- **"I" needs a gender.** Hindi agrees the verb with the speaker, so `--gender f` exists; the default is masculine.
- **Medial schwa deletion is not modelled** (कमरा → *kamrā*), only the word-final rule.
- **This is not a neural translator.** It will not handle a novel. It will handle a sentence you can point at in the lexicon, and tell you when it cannot.

Coverage is stated, not implied. `polyglot validate` fails the build if the numbers in the manifest disagree with the files.

---

## Adding a language

The engine knows nothing about Hindi that is not in `packs/hi/`. A second Devanagari language reuses the script inventory and ships its own lexicon, pronouns and rules:

```bash
polyglot new-pack mr --name Marathi --native मराठी   # creates the structure, copies the script inventory
```

```
packs/mr/
├── pack.json                    manifest: code, script, files, capabilities, limits
├── lexicon/en-mr.json           same schema, Marathi words
├── grammar/pronouns.json        मी, तू, तो … with every case form
└── grammar/rules.json           prepositions and clause patterns
```

[`docs/pack-spec.md`](docs/pack-spec.md) is the field-by-field spec, with a checklist. [`docs/architecture.md`](docs/architecture.md) explains the pipeline and why it is rule-based.

---

## Repository layout

```
polyglot/            the engine
  script.py          inventory loading, normalisation, akshara analysis
  transliterate.py   Devanagari ↔ IAST / ISO 15919 / ITRANS, English → Devanagari
  tokenizer.py       sentence splitting, contraction expansion, lemmatisation
  lexicon.py         lookup, inflection index, phrase matching
  morphology.py      conjugation, plural, oblique, agreement
  grammar_en_hi.py   English clause → Hindi clause
  grammar_hi_en.py   Hindi clause → English clause
  engine.py          direction detection, sentence loop, Translation object
  pack.py            manifest loading and validation
  cli.py             the command line
packs/hi/            the Hindi pack (data only)
docs/                devanagari.md · bilingual-set.md · full-set.md · architecture.md · pack-spec.md
tests/               81 tests: script, transliteration, morphology, translation, pack
site/                engine.js (browser port) · app.js · template.html · compare.js
index.html           the built site — one file, no build step to deploy
tools/               build_site.py · build_devanagari_doc.py · build_full_set_doc.py · gen_reverse_lexicon.py
```

---

## Licence

MIT. The vocabulary and grammar notes are written for this project; the Unicode facts follow the Unicode Standard.

## Data and quality boundaries

Wikipedia is useful for concepts, terminology, multilingual article links and language metadata, but it is not a complete bilingual dictionary and article text is not automatically aligned translation training data. The included importer collects public Wikimedia language/project metadata only. Google Translate's published language list can be used as a coverage benchmark, but its proprietary translation engine and private training data are not copied. The Worker currently advertises only the language codes explicitly mapped to the configured M2M100 model. Translation quality varies by pair and domain; human review remains important.
