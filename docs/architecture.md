# English–Hindi reference-engine architecture

> This document explains the existing bounded English ⇄ Hindi rule engine only. The 29-language pack structure, universal concept layer, source provenance and readiness policy are documented in [architecture-v5.md](architecture-v5.md).

How a sentence gets from one language to the other, and why each step is where it is.

---

## 1. The shape of the system

```
                       ┌──────────────────────────────┐
                       │  packs/<code>/  (pure data)  │
                       │  script · lexicon · pronouns │
                       │  rules · phrases · names     │
                       └──────────────┬───────────────┘
                                      │ loaded once
                       ┌──────────────▼───────────────┐
   text ──► detect ──► │          Translator          │ ──► Translation
                       │  sentence loop · phrases     │      text
                       └──────┬───────────────┬───────┘      roman
                              │               │              notes
                    en → hi   │               │  hi → en     unknowns
                              ▼               ▼
                  EnglishToHindi        HindiToEnglish
                  parse · transfer      parse · transfer
                  · inflect · join      · inflect · join
                              │               │
                              └───────┬───────┘
                                      ▼
                              morphology.py
                        conjugation · number · case
```

Three rules hold the design together:

1. **Data is data.** Nothing about Hindi lives in Python except the *rules of transfer*. Words, genders, paradigms, postpositions, the shape of क — all of it is JSON.
2. **Every step is inspectable.** `Translation.notes` records the rules that fired; `unknowns` lists what the lexicon did not hold. Nothing is silently dropped.
3. **One direction at a time.** Two transfer modules, no shared mutable state, so a bug in one cannot corrupt the other.

---

## 2. English → Hindi

```
"She reads a book."
   │
   ├─ 1. split sentences            "She reads a book." (danda and ? ! handled)
   ├─ 2. expand contractions        don't → do not, I'm → I am
   ├─ 3. tokenise                   [she] [reads] [a] [book]
   ├─ 4. find the verb group        main verb "reads" (lemma: read), aux: none
   ├─ 5. read tense and aspect      third person -s → present_simple
   ├─ 6. segment                    subject: [she]   complement: [a] [book]
   ├─ 7. transfer to SOV            subject · object · verb
   ├─ 8. case and agreement         she → वह (3sg f); read → पढ़ती (f sg); copula है
   └─ 9. join with danda            वह एक किताब पढ़ती है।
```

Each step is a function you can call on its own:

| Step | Where |
|---|---|
| sentence splitting | `tokenizer.split_sentences` |
| contraction expansion, tokenising | `tokenizer.tokenize_en`, `expand_contractions` |
| lemma candidates | `tokenizer.lemma_candidates` |
| verb group, tense, complements | `grammar_en_hi.EnglishToHindi.parse` |
| SOV assembly, case, agreement | `grammar_en_hi.EnglishToHindi.render` |
| inflection | `morphology.conjugate` |

### The decisions worth knowing

**Finding the verb is not "the first word that could be a verb".** *I have eaten* has two verb-shaped words; *I have a book* has one that is the main verb. The parser collects every index that has a verb reading, skips an auxiliary when a later verb exists, and falls back to the auxiliary chain only when no main verb is present. That single rule is what separates the two sentences.

**Tense comes from the auxiliaries, aspect from the main verb's shape.** *is + reading* is continuous; *has + read* is perfect; bare *read* with a third-person subject is habitual. `_tense()` is one table, and it is the only place tense is decided.

**Ergativity is a property of the verb, not the sentence.** A transitive verb in a perfective tense puts ने on its subject and agrees with its object. The pack carries `transitivity` per verb precisely so this can be decided without guessing.

**Some clauses have a shape of their own.** *I like tea*, *I want water*, *I need a book*, *I have a pen* are not S-O-V sentences in Hindi; they are dative or possessive frames. `_render_special()` recognises the four verbs and builds the whole clause, before the general path runs. The alternative — translating *like* as a verb — produces मैं चाय पसंद करता हूँ, which is grammatical but is not what a Hindi speaker says.

---

## 3. Hindi → English

```
"उसने मुझे एक कलम दी।"
   │
   ├─ 1. tokenise (danda is punctuation, not a word)
   ├─ 2. question detection       leading क्या → yes/no; कहाँ कब क्यों … → wh
   ├─ 3. negation                 नहीं / मत removed and remembered
   ├─ 4. verb group from the end  दी → perfective of देना, past_simple
   ├─ 5. chunk the rest           [उसने] [मुझे] [एक कलम]  (pronouns and postpositions break chunks)
   ├─ 6. roles                    subject: उसने (ergative pronoun) · objects: मुझे, एक कलम
   ├─ 7. transfer to SVO          he · gave · me · a pen
   └─ 8. inflect and punctuate    He gave me a pen.
```

Two things make this direction harder than it looks:

**A form can belong to several verbs.** दी is the feminine perfective of देना and also a form of other verbs. The lexicon indexes every generated form and keeps every candidate; the parser takes the first, which is ordered by the pack.

**A bare root is ambiguous.** पढ़ is a root, a stem and a word. The engine therefore does *not* index bare-root imperatives: recognising पढ़ as "read" would make every noun-like word a verb. Only the polite imperative (पढ़िए) is indexed.

---

## 4. Morphology: where agreement is decided

`morphology.py` is a small, complete model of Hindi inflection:

```
root + ता/ती/ते            habitual        जाता · जाती · जाते
root + रहा/रही/रहे         progressive     जा रहा · जा रही
perfective table           perfective      गया · गई · गए     (per verb, in the pack)
root + ूँगा/ेगा/ेंगे        future          जाऊँगा · जाएगा · जाएँगे
root + ो / इए              imperative      करो · कीजिए
```

The copula होना is a table: हूँ, है, हैं, था, थी, थे, होगा, होंगे.

Agreement runs in one direction — from a `(person, gender, number, honorific)` tuple to a form — and ergative clauses simply pass the *object's* tuple instead of the subject's. That is the entire trick: no special-case code, just a different argument.

---

## 5. Script layer

`script.py` answers questions about Devanagari text without knowing any Hindi:

- `normalize()` — NFC, no joiners, nukta always explicit. Two strings that look alike compare equal after this.
- `aksharas()` — split into written syllables, tracking the cluster, the matra and any signs.
- `syllable_count()` — counts only aksharas that carry a vowel, so हिन्दी is two.
- `describe()` — a per-akshara table for the CLI and for tests.

`transliterate.py` holds the Latin side: Devanagari → IAST / ISO 15919 / ITRANS, IAST → Devanagari, and English spelling → Devanagari for loanwords. Its tables are checked against the pack inventory on every `validate`, so a pack cannot drift from the code silently.

Two details that are easy to get wrong and are handled here:

- **Final schwa.** किताब → kitāb, but क्षेत्र → kṣetra, because a word-final conjunct keeps its vowel.
- **ऋ vs ड़.** Both are "ṛ" in strict IAST. This project writes ऋ as **r̥** so that a round trip cannot turn सड़क into सऋक.

---

## 6. Testing

126 automated tests, no runtime translation service dependency:

| File | What it pins down |
|---|---|
| `test_script.py` | counts, vargas, akshara splitting, syllable counts, normalisation, digits |
| `test_transliterate.py` | IAST words, round trips, ITRANS, English → Devanagari, table↔inventory agreement |
| `test_morphology.py` | every tense, agreement, ergative object agreement, plural, oblique, adjectives |
| `test_translation.py` | 40 sentence pairs in both directions, patterns, questions, modals, gender |
| `test_pack.py` | manifest, lexicon shape, verb paradigms, pronoun cases, phrases, stats |

The translation tests are the specification: if a sentence pair changes, the change is visible in the diff.

---

## 7. Why rule-based, and what that costs

A neural translator would produce better prose. It would also produce a number, not a reason, and it could not run offline in a repository whose whole point is that every fact is a row you can check.

The trade this project makes:

| Gain | Cost |
|---|---|
| Every word traceable to a lexicon row | Vocabulary is bounded by what someone wrote down |
| Every rule explainable in `notes` | Syntax is bounded by what the transfer modules implement |
| Runs offline, no key, no model | No idiom handling outside `phrases.json` |
| A wrong output points at a file | Ambiguity is resolved by a fixed preference, not context |

That is why `pack.json` carries a `limits` list and why the CLI has a `--notes` flag. The system is built to say what it did.
