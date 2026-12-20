# Translation quality testing

The engine translates in two directions for every language pack. One number for
"the engine" hides which direction, which language and which construction is
actually broken. This harness scores **each `(language, direction)` pair
separately** on a six-dimension rubric, keeps the evidence behind every score,
stores the result, and can diff a run against a baseline so a change can be
shown to help or hurt.

It is a **regression detector with a rubric**, not a verdict on translation
quality. What it cannot judge is listed at the end, and that list is long.

---

## 1. Where the files live

```
polyglot/evaluation/__init__.py   public API
polyglot/evaluation/suite.py      case loading per (language, direction)
polyglot/evaluation/rubric.py     the six dimensions, their criteria, the scorers
polyglot/evaluation/run.py        runner, storage under data/evaluation/, baseline diff
polyglot/evaluation/adapter.py    finds the engine's translator and calls it
polyglot/evaluation/cli.py        argparse wiring for `polyglot quality`
polyglot/evaluation/__main__.py   `python3 -m polyglot.evaluation`
packs/mr/evaluation/cases.json    10 authored Marathi cases, expected to fail
tests/test_quality.py             26 tests for the harness
docs/quality-testing.md           this file
```

### Wiring the `quality` subcommand

`polyglot/__main__.py` needs two lines and one branch:

```python
from .evaluation.cli import add_quality_parser   # 1

def build_parser():
    ...
    add_quality_parser(sub)                       # 2

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "quality":             # 3
        from .evaluation.run import main as quality_main
        return quality_main(argv[1:])
    ...
```

Until that is wired, the harness is still reachable as its own module:

```bash
python3 -m polyglot.evaluation --pack hi --direction en-hi
```

---

## 2. Running it

```bash
python3 -m polyglot quality --pack hi --direction en-hi     # one direction
python3 -m polyglot quality --pack hi                        # every direction the pack declares
python3 -m polyglot quality --all                            # every pack, every direction
python3 -m polyglot quality --pack hi --direction en-hi -v   # every case, with its evidence
python3 -m polyglot quality --rubric                         # print the rubric and exit
python3 -m polyglot quality --all --baseline data/evaluation/baseline
python3 -m polyglot quality --all --fail-under 80            # exit 1 if any direction is below 80%
```

`--json` prints the result document instead of the table. `--no-save` runs
without writing `data/evaluation/`.

Exit status: `0` normally, `1` when `--fail-under` is missed or a named pack does
not exist, `2` on a usage error.

---

## 3. The rubric

Six dimensions, each scored **0–3** against a written criterion. A case totals
0–18. No score is emitted without the evidence that produced it — the scorers
assert this, and a test enforces it.

### 1. Meaning preserved

| Score | Criterion |
|---|---|
| 3 | Every reference content word is present and nothing extraneous is introduced. |
| 2 | The gist survives; one or two content words are wrong, missing or added. |
| 1 | Roughly half the reference content is recognisable; a reader would lose the gist. |
| 0 | Nothing of the reference content survives, or there is no translation at all. |

Measured by F1 over content-word coverage between the reference and the
hypothesis (closed-class words such as *the*, *a*, *है*, *को* are ignored).
Evidence names the missing and the introduced words.

### 2. Word order / syntax

| Score | Criterion |
|---|---|
| 3 | Shared constituents appear in the same relative order as the reference. |
| 2 | The order is largely right; at most a few constituents are transposed. |
| 1 | Over half the shared constituents appear in a different relative order. |
| 0 | Constituent order is scrambled, or too little overlap exists to judge it. |

Measured as pairwise inversion agreement over aligned constituents. Evidence
reports the inversion count and the first transposed pair, named.

### 3. Morphology & agreement

| Score | Criterion |
|---|---|
| 3 | Every aligned word carries the reference's inflection and agreement. |
| 2 | Inflection matches for most aligned words; a few endings disagree. |
| 1 | A third or more of the aligned words disagree in inflection. |
| 0 | Aligned words carry different inflections almost everywhere, or none align. |

Measured by comparing the ending of each aligned pair that shares a stem, so
`लड़का`/`लड़की` and `walk`/`walked` are reported as an ending difference rather
than as two unrelated words. Evidence quotes both forms and both endings.

### 4. Lexicon coverage

| Score | Criterion |
|---|---|
| 3 | Every output token is covered by the pack's lexicon or its closed classes. |
| 2 | Most output tokens are covered; a few out-of-vocabulary forms remain. |
| 1 | Between 60% and 85% of output tokens are covered by the pack. |
| 0 | Half or more of the output tokens are absent from the language pack. |

This is the dimension that tells you a pack is empty or a word is missing.
Evidence lists the out-of-vocabulary tokens — usually English text that fell
through untranslated.

### 5. Script & orthography

| Score | Criterion |
|---|---|
| 3 | Target script, spacing and sentence punctuation are all correct. |
| 2 | One orthographic convention is broken. |
| 1 | Several orthographic conventions are broken (script, spacing, terminator). |
| 0 | The output is empty or written in the wrong script throughout. |

Checks the letters of the **target** language (Devanagari for `*-hi`/`*-mr`,
Latin for `*-en` — note the target, not the pack), stray combining marks at a
token start, doubled or padded spaces, the sentence terminator (`।` or `.`), and
unbalanced parentheses. One point per broken convention.

### 6. Idiomaticity

| Score | Criterion |
|---|---|
| 3 | The output uses the target's own constructions and fixed expressions. |
| 2 | Reads as a sentence with one idiomatic lapse. |
| 1 | The output reads as assembled words: missing idioms, wrong clause shape. |
| 0 | The output is a word-for-word calque or an untranslated copy of the source. |

Checks for source words left untranslated, fixed expressions the pack declares
(`idioms` in `pack.json`) that the reference uses and the hypothesis drops, and
tokens repeated far more often than the reference justifies. One point per
class of lapse.

---

## 4. What gets stored

`data/evaluation/<code>-<direction>.json` — one file per language and
direction, e.g. `data/evaluation/hi-en-hi.json` (`hi` + `en-hi`),
`data/evaluation/mr-mr-en.json`.

```jsonc
{
  "schema": 1,
  "language": "hi", "direction": "en-hi", "pack": "hi", "script": "devanagari",
  "cases_run": 12, "max_per_case": 18, "max_total": 216,
  "score": {"total": 188, "max": 216, "percent": 87.04, "mean_per_case": 15.667},
  "cases_with_failures": 2,
  "cases_with_engine_errors": 0,
  "dimensions": {
    "meaning": {"title": "meaning preserved", "mean": 2.5, "max": 3, "percent": 83.33, "zero_scores": 2},
    "...": {}
  },
  "constructions": {"verb-final": {"cases": 9, "failed_cases": 1, "mean_per_case": 16.44, "percent": 91.36}},
  "failing_constructions": [
    {"construction": "light-verb", "cases": 1, "failed_cases": 1,
     "mean_per_case": 4.0, "worst_dimensions": ["lexicon", "meaning"]}
  ],
  "fail_threshold": 2,
  "cases": [
    {"id": "en-hi-11", "construction": "light-verb", "constructions": ["light-verb", "postposition"],
     "provenance": "tests/data/narrative-corpus.json#10",
     "source": "The doctor examines the patient.",
     "expected": "डॉक्टर रोगी की जाँच करता है।",
     "hypothesis": "The doctor examines the patient।",
     "error": null, "total": 4, "percent": 22.22,
     "failed_dimensions": ["meaning", "order", "morphology", "lexicon"],
     "scores": {"meaning": {"score": 0, "max": 3, "criterion": "...", "evidence": ["..."]}}}
  ]
}
```

A dimension below `fail_threshold` (default 2) marks the case as failing on that
dimension; `failing_constructions` rolls those up by construction tag, worst
first, with the two weakest dimensions named. That is the section to read when a
run gets worse.

Results are **deterministic**: cases are sorted by id, keys are sorted on write,
and nothing wall-clock-dependent is stored, so a result file can be committed and
reviewed as a diff.

---

## 5. Reading a score

From a real run of the shipped pack and corpus (`--pack hi --direction en-hi`).
The totals below come from the stand-in build used to develop the harness; your
corpus will produce different case counts and different totals — read the shape,
not the number:

```
hi en-hi  score 188/216 (87.04%), mean 15.667/18 per case, 12 cases
  meaning preserved          2.50/3 (83.3%)  zeros: 2
  word order / syntax        2.50/3 (83.3%)  zeros: 2
  morphology & agreement     2.50/3 (83.3%)  zeros: 2
  lexicon coverage           2.50/3 (83.3%)  zeros: 2
  script & orthography       2.83/3 (94.4%)  zeros: 0
  idiomaticity               2.83/3 (94.4%)  zeros: 0
  failing constructions:
    light-verb           1/1 cases fail, mean 4.0/18 (weakest: lexicon, meaning)
    postposition         1/1 cases fail, mean 4.0/18 (weakest: lexicon, meaning)
    gender-agreement     1/3 cases fail, mean 13.333/18 (weakest: lexicon, meaning)
    verb-final           1/9 cases fail, mean 16.444/18 (weakest: lexicon, meaning)
```

How to read that:

* **The headline percentage is a summary, not the finding.** 87% with two cases
  at 4/18 is a different situation from 87% spread evenly.
* **Read `failing constructions` first.** Here two constructions fail outright
  and the same two dimensions — lexicon, meaning — are the weakest in both. That
  is one cause (missing vocabulary), not four.
* **A `0` on meaning with `0` on lexicon is almost always the same event:** the
  word was not in the pack, so it passed through untranslated. `-v` prints the
  evidence line that says so:

  ```
  lexicon: 2/5 output tokens are covered by the pack lexicon (0.40)
  lexicon: out of vocabulary: doctor, examines, patient
  ```

* **Script and idiomaticity scoring 3 while meaning scores 0 is normal** for
  pass-through output: the sentence is well formed, it is simply in the wrong
  language. Do not read a high orthography score as a good translation.
* **`zeros: n` per dimension** counts cases that scored 0 there. Two zeros on
  every semantic dimension and none on orthography is the signature of missing
  lexicon entries.

---

## 6. Baselines

```bash
# 1. record the state you are happy with
python3 -m polyglot quality --all
mkdir -p data/evaluation/baseline && cp data/evaluation/*.json data/evaluation/baseline/

# 2. change the engine, then compare
python3 -m polyglot quality --all --baseline data/evaluation/baseline

# 3. or refresh the baseline in place
python3 -m polyglot quality --all --baseline data/evaluation/baseline --update-baseline
```

`--baseline` takes a result file or a directory of result files; on its own,
without `--pack` or `--all`, it means "run everything, then compare". The comparison
reports a verdict per direction:

```
hi en-hi: REGRESSED (87.04% -> 86.57%, -0.47 points, -0.083 per case over 12 cases)
  word order / syntax        2.50 -> 2.42 (-0.08)
  regressed: en-hi-04 (18->17)

hi hi-en: UNCHANGED (87.04% -> 87.04%, +0.0 points, +0.0 per case over 12 cases)
```

Verdict rules:

* `improved` / `regressed` when the mean move per case exceeds half the
  `--threshold` in that direction;
* otherwise the verdict follows the individual cases: only regressions → 
  `regressed`, only improvements → `improved`, both or neither → `unchanged`.
  A single case losing more than `--threshold` points is never averaged away;
* cases are matched by id, falling back to `(source, expected)` so a regenerated
  corpus still compares; unmatched cases are listed as `added` / `removed`;
* a direction is compared only against a result of the same direction — the
  comparison refuses to mix `en-hi` with `hi-en`.

`--threshold` (default 0.5 points per case) is the size of change that counts.

---

## 7. Adding cases

Cases come from two places. Both are loaded for every direction the pack
declares.

**1. The gold corpus — `tests/data/narrative-corpus.json`.** Items are projected
onto the direction under test (`en-hi` reads `en` → `hi`; `hi-en` reads the same
pair the other way). Nothing is invented: if the pair is not in the corpus it
does not exist for the harness. Deduplication is on `(source, expected)`.

**2. Per-pack cases — `packs/<code>/evaluation/cases.json`.** Use this for
language-specific material the shared corpus cannot carry:

```json
{
  "cases": [
    {
      "id": "en-mr-e01",
      "direction": "en-mr",
      "en": "The boy reads a book.",
      "mr": "मुलगा एक पुस्तक वाचतो.",
      "construction": "verb-final",
      "constructions": ["verb-final", "gender-agreement"],
      "provenance": "authored",
      "expect": "fail",
      "note": "no mr lexicon: nothing can be translated"
    }
  ]
}
```

Rules for adding cases:

* **Do not invent gold data.** If you add a pair, it is authored, not corpus
  data — say so in `provenance` and keep it defensible: canonical, checked by a
  speaker, no dialect or register claims.
* **Tag the construction.** The harness reuses the tag already present in the
  data (`construction`, `tags`, `features`, `constructions`) and only infers one
  when the case arrives untagged. The vocabulary is the engine's own:
  `negation`, `imperative`, `honorific`, `dative`, `locative`, `compound-verb`,
  `light-verb`, `copula`, `gender-agreement`, `verb-final`, `postposition`.
* **Say what you expect.** `"expect": "fail"` marks a case the engine is known
  not to handle. The harness still scores it and still reports the failure — the
  marker documents intent, it does not suppress the result.

The Marathi pack (`packs/mr/evaluation/cases.json`) is the worked example: ten
authored cases, all expected to fail, because Marathi ships a pack with no
lexicon. The harness reports 10/10 failures at 16.67% and 22.22% instead of
crashing, which is the behaviour a missing lexicon should produce.

---

## 8. What the harness cannot judge

This is the honest list. Treat a score as evidence about a handful of surface
properties, not as a judgement of the translation.

* **Style.** Register, tone, sentence rhythm and literary quality are invisible
  to it. Two hypotheses can score identically while one reads naturally and the
  other does not.
* **Register and formality.** Whether `आप` or `तुम` is appropriate, whether an
  honorific is required, whether the English was formal — none of this is
  modelled beyond the presence of a fixed form the pack happens to declare.
* **Cultural nuance.** Idioms whose meaning is not their words, culturally
  loaded terms, kinship terms with no English equivalent, politeness strategies:
  the rubric can notice a fixed expression is missing, but it cannot tell you
  whether the replacement means the same thing in context.
* **Meaning beyond lexical overlap.** Synonymy is not handled. A correct
  paraphrase that shares no content words with the reference scores 0 on
  meaning; a wrong sentence that reuses the same words scores 3. Negation scope,
  quantifier scope and ambiguity are not analysed.
* **Morphology beyond endings.** The comparison is suffix-based after a
  four-character stem. Stem-changing morphology, agreement that shows up as a
  different word rather than a different ending, and syncretism are missed.
* **Fluency, naturalness, acceptability.** Nothing here asks a human or a model
  whether the output is a sentence a speaker would say. Idiomaticity is a set of
  heuristics about leakage and repetition, not a fluency measure.
* **Long text and discourse.** Cases are single sentences. Cohesion, pronoun
  resolution across sentences, and consistency of terminology are out of scope.
* **Coverage of the language.** The corpus is finite and small. A perfect score
  means the engine handles those cases, nothing more.
* **Anything the reference gets wrong.** The gold corpus is treated as correct.
  A defensible-but-different translation is scored as an error.

Use it to answer "did this change make those 12 sentences better or worse, and
on which dimension", and route the "is this good Hindi" question to a speaker.
