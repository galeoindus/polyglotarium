# About Polyglotarium

**A translation system whose language packs are files you can read, check and correct — and whose first pack describes Hindi from the Devanagari letter up.**

Polyglotarium translates between English and Hindi offline. It has no model, no API key and no dependencies: the engine is Python, the knowledge is JSON, and a wrong translation points at a line you can open.

**Version 2.0 · December 2026**

---

## What it is

**A pack, not a black box.** `packs/hi/` holds the script inventory (15 vowels, 33 consonants, 15 matras, 70 conjuncts, 10 signs, 10 numerals), the lexicon (572 entries, each with gender, plural and verb paradigm), the pronoun table in every case, the prepositions and the fixed phrases. The engine reads those files and nothing else.

**A grammar, not a word swap.** Hindi is not English with different words. The verb goes last, postpositions follow their nouns, transitive perfectives put ने on the subject and agree with the object, "I like tea" is a dative clause, "I have a pen" uses के पास. Each of those is implemented and each shows up in `--notes`.

**Bidirectional.** English → Hindi and Hindi → English, with the same lexicon read from both ends.

**In the browser too.** `index.html` carries the pack, the rules and the interface in one file, with no network calls and no build step to deploy — so the same engine answers in a terminal and on a phone.

**Honest.** `pack.json` carries a `limits` list. Unknown words are transliterated and reported, never silently dropped. Passive voice is flagged. `polyglot validate` fails if the numbers in the manifest disagree with the files.

---

## What it is not

- **Not a neural translator.** It will not translate a novel. It translates a sentence you can point at in the lexicon, and tells you when it cannot.
- **Not a dictionary app.** The lexicon is 572 entries — enough for everyday sentences, not a dictionary.
- **Not exhaustive about grammar.** Relative clauses, complex subordination and idiom outside `phrases.json` are out of scope, and said so.
- **Not a claim of fluency.** A correct rule-based sentence can still read stiffly; a fluent one needs idiom, and idiom needs data this project does not carry.

---

## What it used to be

Version 1 was a coding reference: 145 programming languages, an A-to-Z dictionary of every keyword, operator and built-in, plus a skill for auditing code. That content is in the git history (`git log`, before this version) and the repository was converted at the owner's request into the translation system you are reading now.

---

## Licence

MIT. The vocabulary, grammar notes and script inventory are written for this project; Unicode facts follow the Unicode Standard.
