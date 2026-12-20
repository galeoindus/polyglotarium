# Pack specification

A pack is a directory under `packs/` with a `pack.json` manifest and the data files it points at. The engine reads nothing else, so a pack can be reviewed, corrected and versioned without touching Python.

```
packs/hi/
├── pack.json                     manifest
├── script/devanagari.json        the script inventory
├── lexicon/en-hi.json            the dictionary, one row per English lemma
├── lexicon/phrases.json          fixed expressions
├── lexicon/proper-nouns.json     names that letter-by-letter transliteration gets wrong
└── grammar/
    ├── pronouns.json             every pronoun in every case
    └── rules.json                prepositions and named clause patterns
```

Run `polyglot validate` after any edit. It checks the manifest, the declared counts, the lexicon rows, the pronoun tables and the agreement between the transliteration tables and the script inventory.

---

## 1. `pack.json`

```json
{
  "schema": "polyglot.pack/1",
  "code": "hi",
  "name": "Hindi",
  "native_name": "हिन्दी",
  "script": "Devanagari",
  "script_file": "script/devanagari.json",
  "direction": "ltr",
  "lexicon": {"en-hi": "lexicon/en-hi.json"},
  "phrases": "lexicon/phrases.json",
  "proper_nouns": "lexicon/proper-nouns.json",
  "grammar": {"pronouns": "grammar/pronouns.json", "rules": "grammar/rules.json"},
  "capabilities": {"translate": ["en-hi", "hi-en"], "tenses": ["present_simple"]},
  "limits": ["one sentence per entry"],
  "sources": ["where the facts come from"]
}
```

| Field | Required | Meaning |
|---|---|---|
| `schema` | yes | always `polyglot.pack/1` |
| `code` | yes | ISO 639-1 code, and the directory name |
| `name`, `native_name` | yes | English and native names |
| `script` | yes | human-readable script name |
| `script_file` | yes | path to the inventory |
| `direction` | yes | `ltr` or `rtl` |
| `lexicon` | yes | direction pair → file. `en-hi` is English to Hindi |
| `phrases` | no | fixed expressions |
| `proper_nouns` | no | names and places |
| `grammar` | no | pronouns and rules |
| `capabilities` | yes | what the pack claims to do — printed by `polyglot packs` |
| `limits` | yes | what it does not do. Being explicit here is part of the format |

---

## 2. `script/*.json`

```json
{
  "schema": "polyglot.script/1",
  "script": "Devanagari",
  "type": "abugida",
  "inherent_vowel": "अ (a)",
  "counts": {"independent_vowels": 15, "consonants": 33, "matras": 15,
             "signs": 10, "numerals": 10, "conjuncts": 70, "nukta_letters": 8},
  "vowels": [{"char": "अ", "iast": "a", "name": "अकार", "length": "short",
              "backness": "central", "height": "open", "rounded": false,
              "example": "अनार", "meaning": "pomegranate"}],
  "matras": [{"char": "ा", "iast": "ā", "name": "आ की मात्रा", "on_ka": "क का"}],
  "consonants": [{"char": "क", "iast": "ka", "place": "कंठ्य (velar)",
                  "manner": "स्पर्श (stop)", "voiced": false, "aspirated": false,
                  "nasal": false, "varga": "क वर्ग", "example": "कमल", "meaning": "lotus"}],
  "nukta": [{"char": "ज़", "iast": "za", "derivation": "ज + ़", "example": "ज़मीन"}],
  "signs": [{"char": "ं", "name": "अनुस्वार", "iast": "ṃ", "function": "nasalises the vowel"}],
  "numerals": [{"char": "०", "value": 0, "name_hi": "शून्य", "iast": "śūnya"}],
  "conjuncts": [{"char": "क्ष", "parts": ["क", "ष"], "iast": "kṣa", "example": "क्षेत्र"}],
  "punctuation": [{"char": "।", "name_hi": "पूर्ण विराम", "latin_form": "."}]
}
```

`counts` must equal the number of rows in each list — `validate` recomputes it and fails if they disagree. The IAST in the inventory must match the transliteration tables in `polyglot/transliterate.py`; that check is also automatic.

A consonant's `iast` includes the inherent vowel (`ka`, not `k`). A matra's `on_ka` must end with the vowel letter it represents — that is how the vowel↔matra pairing is verified.

---

## 3. `lexicon/*.json`

```json
{
  "schema": "polyglot.lexicon/1",
  "source": "en",
  "target": "hi",
  "entries": [
    {"en": "book", "pos": "noun", "hi": "किताब", "gender": "f", "plural": "किताबें"},
    {"en": "go", "pos": "verb", "hi": "जाना", "root": "जा",
     "perfective": {"m_sg": "गया", "f_sg": "गई", "m_pl": "गए", "f_pl": "गई"},
     "transitivity": "intransitive"},
    {"en": "good", "pos": "adj", "hi": "अच्छा", "declinable": true},
    {"en": "quickly", "pos": "adv", "hi": "जल्दी"},
    {"en": "and", "pos": "conj", "hi": "और"},
    {"en": "3", "pos": "num", "hi": "तीन"}
  ]
}
```

### Fields by part of speech

| pos | Required | Optional | Notes |
|---|---|---|---|
| `noun` | `en`, `hi`, `gender` | `plural`, `tags` | `gender` is `m` or `f`. `tags` may hold `human` (object takes को) and `place` (a destination takes no postposition) |
| `verb` | `en`, `hi`, `root`, `perfective` | `transitivity` | `hi` is the infinitive, `root` is what endings attach to. `perfective` needs at least `m_sg`; all four forms are better |
| `adj` | `en`, `hi` | `declinable` | `declinable` means it agrees: अच्छा / अच्छी / अच्छे |
| `adv`, `conj`, `postp` | `en`, `hi` | — | invariant |
| `num` | `en`, `hi` | — | `en` is the numeral itself: `"3"`, `"three"` |
| `phrase` | `en`, `hi` | — | prefer `phrases.json` |

`transitivity` is `transitive`, `intransitive` or `ditransitive`. It decides the ergative: a transitive verb in the perfective puts ने on its subject and agrees with its object.

Every verb in the pack is expanded at load time into roughly 90 forms (nine tenses × gender × number × person), so the reverse direction can recognise a form it has never been given explicitly. That is why 100 verbs produce 4,400+ recognisable forms.

### Phrase file

```json
{"phrases": [{"en": "thank you", "hi": "धन्यवाद", "register": "polite", "gloss": "thanks"}]}
```

Phrases are matched before word-by-word transfer, longest first, up to five words.

### Proper nouns

```json
{"places": {"delhi": "दिल्ली"}, "people": {"bhola": "भोला"}, "flat": {"delhi": "दिल्ली"}}
```

`flat` is generated from the groups and is what the engine reads; it also inverts itself for the Hindi → English direction.

---

## 4. `grammar/pronouns.json`

```json
{"pronouns": [
  {"en": ["i", "me", "my", "mine", "myself"], "hi": "मैं",
   "person": "1", "number": "sg", "gender": "m", "honorific": "neutral",
   "forms": {"dir": "मैं", "obl": "मुझ", "dat": "मुझे", "erg": "मैंने",
             "gen_m_sg": "मेरा", "gen_f_sg": "मेरी",
             "gen_m_pl": "मेरे", "gen_f_pl": "मेरी",
             "abl": "मुझसे", "loc": "मुझमें"}}
]}
```

Required forms: `dir`, `obl`, `dat`, `erg`, `gen_m_sg`, `gen_f_sg`. The genitive agrees with the *possessed* noun, which is why there are four.

`en` lists every English surface form that maps to this row, including possessives — the parser uses that list to recognise `my`, `me` and `mine`.

---

## 5. `grammar/rules.json`

```json
{
  "prepositions": {"in": "में", "on": "पर", "to": "को", "with": "के साथ"},
  "patterns": [{"name": "dative experiencer", "english": ["like"], "hindi": "मुझे चाय पसंद है",
                "rule": "subject takes the dative"}],
  "agreement": {"past_simple": "ergative clauses agree with the object"}
}
```

`prepositions` is the only part the engine executes. `patterns` and `agreement` document behaviour that lives in code, so a reader can check the two against each other.

---

## 6. Checklist for a new pack

1. Copy `packs/hi/` to `packs/<code>/` and change `code`, `name`, `native_name`.
2. If the language uses Devanagari, reuse `script/devanagari.json` unchanged. If it uses another script, write the inventory: vowels, matras, consonants with place and manner, signs, numerals, conjuncts.
3. Replace the lexicon. Every noun needs a gender; every verb needs a root and a perfective table.
4. Replace the pronouns with the language's own case system, keeping the same keys.
5. Adjust `rules.json`: which prepositions map to which postpositions, which clause patterns the language forces.
6. Write `limits` in the manifest. If a feature is not implemented, say so there.
7. Run `polyglot validate` and `python3 -m unittest discover -s tests`.

The engine's Hindi-specific knowledge lives in `grammar_en_hi.py` and `grammar_hi_en.py`; a language with a different alignment (ergative throughout, no postpositions, VSO order) needs its own transfer module. That is the honest boundary of this design: data covers vocabulary and inflection, code covers syntax.
