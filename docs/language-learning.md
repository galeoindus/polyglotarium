# Language Learning & Expansion

How to add a **language**, a **word**, a **rule** or an **exception** to Polyglotarium — safely, and with a record of who added it, what they added, and why.

---

## 1. The idea in one paragraph

A language pack is a promise: *every entry in it has been checked*. Polyglotarium keeps that promise by never letting anything edit a live pack directly. Every addition is a **proposal** that is written to `packs/<code>/staging/`, validated against the pack schema and the concept layer, and only then **promoted** into `lexicon.json` or `grammar/*.json`. If it fails validation it is not silently dropped — it is written to `staging/rejected/` with its reasons and recorded in `data/learning-log.json`.

```
                 ┌──────────────┐
  proposal ─────▶│  validate    │──fail──▶ staging/rejected/<id>.json
                 └──────┬───────┘          + log event "rejected" (with reasons)
                        │ pass
                        ▼
              packs/<code>/staging/<id>.json
                        │
                        │  learn promote   (re-validates, then writes)
                        ▼
              packs/<code>/lexicon.json
              packs/<code>/grammar/rules.json
              packs/<code>/grammar/exceptions.json
                        │
                        ▼
              staging/promoted/<id>.json  +  log event "promoted" (who/what/why)
```

Three invariants hold at all times, and the test suite asserts them:

1. **Nothing enters a live pack without a validation pass** — `promote()` re-validates every proposal immediately before writing, even if it passed at staging time. A proposal that went stale (because the pack moved on underneath it) is refused, not applied.
2. **A rejection is never lost** — reasons are stored on disk and in the log.
3. **Promotion is idempotent** — proposal ids are derived from content, so promoting the same thing twice is a no-op.

---

## 2. The pieces

| Piece | File | What it does |
|---|---|---|
| Staging pipeline | `polyglot/learning/intake.py` | `Intake.stage()`, `.stage_file()`, `.promote()`, `.pending()`, `.rejected()` |
| Rule registry | `polyglot/learning/rules.py` | `RuleRegistry`, `Rule` — ids, scopes, example pairs, test hooks |
| Test hooks | `polyglot/learning/hooks.py` | the callables a rule must name; `resolve_hook("module:attr")` |
| Proposal schema | `polyglot/learning/schema.py` | kinds, POS tags, registers, script detection, shape checks |
| Audit trail | `polyglot/learning/log.py`, `data/learning-log.json` | append-only `staged` / `rejected` / `promoted` events |
| Reporting | `polyglot/learning/report.py` | counts by module, staged vs promoted vs rejected, with reasons |
| CLI | `polyglot/learning/cli.py` | `python3 -m polyglot learn …` |

### The five proposal kinds

| `kind` | Goes to | Module in reports |
|---|---|---|
| `word` | `lexicon.json` (new entry + first sense) | `lexicon` |
| `sense` | `lexicon.json` (new sense on an existing entry) | `lexicon` |
| `example` | `lexicon.json` (new example on an existing sense) | `examples` |
| `rule` | `grammar/rules.json` | `grammar` |
| `exception` | `grammar/exceptions.json` | `grammar` |

Promotion always happens in the order `word → sense → example → rule → exception`, so a sense can be promoted in the same batch as the word it belongs to, and an exception can be promoted in the same batch as the rule it qualifies.

---

## 3. Adding a **word**

```bash
python3 -m polyglot learn add \
  --pack hi \
  --word नमक \
  --pos noun \
  --concept noun:food \
  --translit namak \
  --gloss "salt" \
  --why "core everyday noun missing from the baseline lexicon" \
  --by asha
```

```
staged   p-e37eb39d2e22  (word) → packs/hi/staging/p-e37eb39d2e22.json
```

Nothing in `lexicon.json` has changed yet. When a reviewer is satisfied:

```bash
python3 -m polyglot learn promote --by reviewer --why "checked against a printed Hindi-English dictionary"
```

```
promoted p-e37eb39d2e22
wrote: packs/hi/lexicon.json
```

The entry that lands looks like this:

```json
{
  "id": "hi.noun.food_2",
  "lemma": "नमक",
  "pos": "noun",
  "concept": "noun:food",
  "script": "Devanagari",
  "translit": "namak",
  "register": "neutral",
  "senses": [
    {"id": "hi.noun.food_2.s1", "gloss_en": "salt", "register": "neutral", "examples": []}
  ],
  "provenance": {
    "origin": "learning",
    "proposal_id": "p-e37eb39d2e22",
    "added_by": "asha",
    "added_at": "2026-12-20T07:31:02+00:00",
    "rationale": "core everyday noun missing from the baseline lexicon"
  }
}
```

### What validation checks for a word

| Code | Rejected when |
|---|---|
| `E_NO_CONCEPT` | the word is not linked to a concept — **the most important check**; an unlinked word cannot be translated |
| `E_UNKNOWN_CONCEPT` | the concept id is not in `data/concepts.json` |
| `E_CONCEPT_POS` | the word's `pos` disagrees with the concept's `pos` |
| `E_SCRIPT_MISMATCH` | the lemma is not written in the pack's declared script |
| `E_TRANSLIT_REQUIRED` | the pack is non-Latin and no transliteration was given |
| `E_TRANSLIT_SCRIPT` | the transliteration is not in Latin script |
| `E_NO_GLOSS` | no English gloss |
| `E_BAD_POS`, `E_REGISTER` | not one of the allowed values |
| `E_LEMMA_HAS_SPACE` | the lemma is a phrase, not a word |
| `E_DUPLICATE_LIVE` | the lemma + pos is already in the live lexicon (add a `sense` instead) |
| `E_DUPLICATE_STAGED` | the same lemma + pos is already waiting in staging |
| `E_NO_RATIONALE` | nobody said why it should enter the pack |
| `E_EXAMPLE_NOT_IN_PACK` | an example claims `source: "pack"` but is not actually in the pack |

### No fabricated vocabulary

Every example sentence carries a `source`:

* `"pack"` — an existing sentence from the live pack. **This is checked**: if the sentence is not really there, the proposal is rejected with `E_EXAMPLE_NOT_IN_PACK`.
* `"proposal"` — a new sentence you are proposing. Allowed, and labelled as such in the entry.

There is no third option, so a sentence can never enter a pack pretending to be something it isn't.

---

## 4. Adding a **rule**

A rule is a statement about grammar. It gets an id, a scope, an example pair and a **test hook** — so an added rule cannot be invisible to the test suite.

```json
{
  "pack": "hi",
  "kind": "rule",
  "rationale": "dative को is not covered by the baseline rules",
  "payload": {
    "id": "hi.case.dative_ko",
    "scope": {"language": "hi", "module": "case"},
    "statement": "The postposition को marks the dative: recipient, goal or experiencer.",
    "example": {"source": "मुझे पानी चाहिए।", "target": "I need water."},
    "test_hook": "polyglot.learning.hooks:nonempty_pair"
  }
}
```

```bash
python3 -m polyglot learn stage --file additions.json --by asha
python3 -m polyglot learn promote --by reviewer
python3 -m polyglot learn rules --pack hi --check
```

```
hi.case.dative_ko  (case, active)  [ok]
    The postposition को marks the dative: recipient, goal or experiencer.
    e.g. मुझे पानी चाहिए।  ⇄  I need water.
    hook: polyglot.learning.hooks:nonempty_pair
```

### Rule id convention

`<language>.<module>.<name>` — e.g. `hi.case.dative_ko`, `hi.agreement.number`. The registry refuses an id whose first segment disagrees with `scope.language`, so ids stay greppable and attributable.

### Built-in test hooks

| Hook | Passes when |
|---|---|
| `polyglot.learning.hooks:nonempty_pair` | the example pair has a non-empty source and target |
| `polyglot.learning.hooks:id_matches_scope` | the id is prefixed with its scope language |
| `polyglot.learning.hooks:scope_matches_module` | the id's second segment equals `scope.module` |
| `polyglot.learning.hooks:script_pair` | the two sides of the example are in different writing systems |
| `polyglot.learning.hooks:serialises_cleanly` | the rule survives a JSON round-trip |

A hook is just a callable `hook(rule, source, target) -> bool`. Write your own anywhere importable and reference it as `"your.module:your_function"`. At registration the reference must resolve — an unresolvable hook is a rejection (`E_HOOK_UNRESOLVED`), not a warning.

A rule is also **checked against its own example** at staging time: if the rule's hook rejects the very example the rule ships with, the proposal is rejected with `E_HOOK_FAILS_EXAMPLE`. That is what stops a rule from being added with an example it does not actually explain.

### Using the registry directly

```python
from polyglot.learning import Rule, RuleRegistry

registry = RuleRegistry(pack="hi")
rule = Rule.from_payload({
    "id": "hi.case.dative_ko",
    "scope": {"language": "hi", "module": "case"},
    "statement": "The postposition को marks the dative.",
    "example": {"source": "मुझे पानी चाहिए।", "target": "I need water."},
    "test_hook": "polyglot.learning.hooks:nonempty_pair",
})
registry.register(rule)          # validates, refuses duplicates (RuleExists)
registry.roundtrip()             # save → reload → compare, returns True
registry.check()                 # run every hook against its own example
```

---

## 5. Adding an **exception**

An exception qualifies an existing rule. It must name that rule, and the rule must already be in the registry (live, or staged in the same batch).

```json
{
  "pack": "hi",
  "kind": "exception",
  "rationale": "the dative rule needs a stated carve-out",
  "payload": {
    "id": "hi.exc.dative_drop",
    "rule": "hi.case.dative_ko",
    "statement": "With verbs of giving the goal may appear without को when the object is inanimate.",
    "example": {"source": "मैंने उसे किताब दी।", "target": "I gave him the book."}
  }
}
```

Exception ids must look like `<code>.exc.<name>`. A reference to a rule that does not exist is rejected with `E_UNKNOWN_RULE` — an exception can never point at nothing.

---

## 6. Adding a **language**

A new language is a new pack, and it starts empty on purpose: a scaffold that says *"we know what this language is, we have not learned any of its words yet."*

```bash
python3 scripts/create_language_pack.py \
  --code ta --name Tamil --native-name தமிழ் \
  --script Tamil --status scaffold

python3 scripts/rebuild_language_architecture.py   # refresh data/language-pack-architecture.json
python3 -m polyglot validate --pack ta
```

That creates:

```
packs/ta/
  language-profile.json          identity: code, name, script, direction, status, modules
  lexicon.json                   {schema_version, language, entries: []}
  grammar/rules.json             {schema_version, language, rules: []}
  grammar/exceptions.json        {schema_version, language, exceptions: []}
  knowledge/{phonology,morphology,syntax,orthography}.json    stubs
  staging/.gitkeep
```

Then the language is grown the same way every other pack is — one validated proposal at a time:

```bash
python3 -m polyglot learn add --pack ta --word புத்தகம் --pos noun \
  --concept noun:book --translit puttakam --gloss "book" \
  --why "first entry for the Tamil scaffold" --by asha

python3 -m polyglot learn promote --pack ta --by reviewer
python3 -m polyglot learn report --pack ta
```

Because `noun:book` already exists in the concept layer and is realised in `en` and `hi`, the new Tamil word becomes translatable immediately — that is the point of the concept layer.

### Adding a concept

If the word you want to add has no concept yet, add the concept first (`data/concepts.json`), then the word. A concept is language-independent: an id, a part of speech, an English gloss and a semantic field.

```json
{"id": "noun:spice", "pos": "noun", "gloss_en": "spice",
 "semantic_field": "substance.ingestible", "definition": "...", "notes": []}
```

---

## 7. Worked example, end to end

Adding the Hindi noun **नमक** (*namak*, salt), then a rule and an exception about the dative.

```bash
# 1. stage — nothing live is touched
$ python3 -m polyglot learn add --pack hi --word नमक --pos noun \
    --concept noun:food --translit namak --gloss "salt" \
    --why "core everyday noun missing from the baseline lexicon" --by asha
staged   p-e37eb39d2e22  (word) → packs/hi/staging/p-e37eb39d2e22.json

# 2. a reviewer promotes it
$ python3 -m polyglot learn promote --by reviewer \
    --why "checked against a printed Hindi-English dictionary"
promoted p-e37eb39d2e22
wrote: packs/hi/lexicon.json

# 3. a second proposal, this one bad — no concept, no rationale
$ python3 -m polyglot learn add --pack hi --word कागज़ --pos noun \
    --translit kāgaz --gloss paper --by asha
REJECTED p-3b948cdbb1a2  (word)
  - E_NO_RATIONALE: every proposal needs a rationale: why should this enter the pack? (rationale)
  - E_NO_CONCEPT: a word must be linked to a concept from data/concepts.json (e.g. --concept noun:book); an unlinked word cannot be translated (concept)
  reasons recorded in packs/hi/staging/rejected/p-3b948cdbb1a2.json

# 4. a rule and an exception, staged together from a file
$ python3 -m polyglot learn stage --file additions.json --by asha
staged   p-f18cbfa241b1  (rule) → packs/hi/staging/p-f18cbfa241b1.json
staged   p-fedbf82cbaa2  (exception) → packs/hi/staging/p-fedbf82cbaa2.json

2 proposal(s): 2 accepted, 0 rejected

# 5. promote both — the exception resolves against the rule in the same batch
$ python3 -m polyglot learn promote --by reviewer
promoted p-f18cbfa241b1
promoted p-fedbf82cbaa2
wrote: packs/hi/grammar/rules.json, packs/hi/grammar/exceptions.json

# 6. what was learned
$ python3 -m polyglot learn report --pack hi
Language Learning & Expansion — report
==============================================================

hi  Hindi  [complete]
  live      : 47 entries, 47 senses, 4 examples, 4 rules, 2 exceptions
  rules by module : agreement=1, case=2, word_order=1
  proposals : 4 total — 0 staged, 3 promoted, 1 rejected
    lexicon  :   2 total — 0 staged, 1 promoted, 1 rejected
    grammar  :   2 total — 0 staged, 2 promoted, 0 rejected
  ! rejected p-3b948cdbb1a2 (word): E_NO_RATIONALE, E_NO_CONCEPT
      E_NO_RATIONALE: every proposal needs a rationale: ...; E_NO_CONCEPT: a word must be linked to a concept ...

# 7. the whole corpus is still clean
$ python3 -m polyglot validate
validated 30 pack(s): 0 error(s), 0 warning(s)
```

---

## 8. Reading the report

`python3 -m polyglot learn report [--pack CODE] [--json]` reports, per language:

* **live** — entries, senses, examples, rules, exceptions currently in the pack;
* **rules by module** — how the grammar registry is distributed (`agreement`, `case`, `word_order`, …);
* **proposals** — total, split into *staged* (waiting), *promoted* (live) and *rejected* (refused), broken down by module (`lexicon`, `examples`, `grammar`);
* **rejections** — every refusal with its proposal id and its reason codes.

The counts are defined so that, for every pack and every module:

```
staged + promoted + rejected == total
```

`tests/test_learning.py` asserts exactly that.

---

## 9. The audit trail

`data/learning-log.json` is append-only. Three event types:

```json
{"event": "staged",   "proposal_id": "p-…", "pack": "hi", "kind": "word",
 "summary": "word 'नमक' (noun) → noun:food", "by": "asha", "why": "…", "at": "…"}

{"event": "rejected", "proposal_id": "p-…", "reason": "E_NO_CONCEPT: …",
 "reasons": [{"code": "E_NO_CONCEPT", "message": "…", "field": "concept"}], "at": "…"}

{"event": "promoted", "proposal_id": "p-…", "by": "reviewer", "why": "…",
 "target": "packs/hi/lexicon.json", "summary": "word 'नमक' (noun) → noun:food", "at": "…"}
```

Every promotion therefore answers **who** (`by`), **what** (`kind`, `summary`, `target`) and **why** (`why`, plus the proposer's original `rationale`).

---

## 10. CLI reference

```
python3 -m polyglot learn add      --pack CODE --word LEMMA [--pos] [--concept] [--gloss]
                                   [--translit] [--register] [--example "SRC | TRANSL"]
                                   [--why] [--by] [--promote]
python3 -m polyglot learn stage    --file additions.json [--promote] [--why] [--by]
python3 -m polyglot learn promote  [--pack CODE] [--id PROPOSAL] [--dry-run] [--why] [--by]
python3 -m polyglot learn report   [--pack CODE] [--json]
python3 -m polyglot learn rules    [--pack CODE] [--json] [--check]
python3 -m polyglot validate       [--pack CODE] [--json] [--no-staging]
python3 -m polyglot packs          [--json]
python3 -m polyglot translate WORD [--src en] [--dst hi] [--json]
```

`--root PATH` points the CLI at another checkout — which is how the tests run against a throw-away copy of the repository.

Exit codes: `0` success, `1` a proposal was rejected or a validation error was found, `2` the command line itself was wrong.

### `additions.json` format

```json
{
  "proposals": [
    {"pack": "hi", "kind": "word",      "rationale": "…", "payload": { … }},
    {"pack": "hi", "kind": "rule",      "rationale": "…", "payload": { … }},
    {"pack": "hi", "kind": "exception", "rationale": "…", "payload": { … }}
  ]
}
```

A bare list, or a single proposal object, is also accepted.

---

## 11. Checklist for a reviewer

Before running `learn promote`:

- [ ] `python3 -m polyglot learn report` — does the staging queue contain only what you expect?
- [ ] `python3 -m polyglot learn promote --dry-run` — does it validate cleanly?
- [ ] Every word has a concept that already exists, and a transliteration if the script is not Latin.
- [ ] Every example is either genuinely from the pack (`source: "pack"`) or honestly labelled (`source: "proposal"`).
- [ ] Every rule has an example pair that the rule actually explains, and a hook that runs.
- [ ] Every exception names a rule that exists.
- [ ] After promoting: `python3 -m polyglot validate` and `python3 -m unittest discover -s tests` are both clean.

---

## 12. Tests

```bash
python3 -m unittest discover -s tests -t . -v
```

`tests/test_learning.py` covers the pipeline directly:

| Requirement | Test |
|---|---|
| staging never touches the live lexicon | `StagingIsolationTests.test_staging_writes_a_file_but_never_touches_the_live_lexicon` |
| only promotion writes the pack | `StagingIsolationTests.test_promote_is_the_only_thing_that_writes_the_live_pack` |
| a word with no concept is rejected | `RejectionTests.test_word_with_no_concept_is_rejected` |
| a rejection is recorded with a reason | `RejectionTests.test_rejected_proposal_is_recorded_with_a_reason` |
| promotion is idempotent | `PromotionTests.test_promotion_is_idempotent` |
| the rules registry round-trips | `RuleRegistryTests.test_rules_registry_round_trips` |
| report counts add up | `ReportTests.test_report_counts_add_up` |
| no fabricated vocabulary | `RejectionTests.test_an_example_claiming_pack_provenance_must_exist_in_the_pack` |

Every test runs against a temporary copy of `packs/` and `data/`, so running the suite never modifies the repository.
