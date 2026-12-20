"""Build docs/full-set.md — the entire bilingual set in one document.

Run:  python3 tools/build_full_set_doc.py
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "packs", "hi")


def load(rel):
    with open(os.path.join(PACK, rel), encoding="utf-8") as fh:
        return json.load(fh)


inv = load("script/devanagari.json")
fwd = load("lexicon/en-hi.json")["entries"]
rev = load("lexicon/hi-en.json")["entries"]
names = load("lexicon/proper-nouns.json")
phrases = load("lexicon/phrases.json")["phrases"]
idioms = load("lexicon/idioms.json")["idioms"]
meanings = load("lexicon/meanings.json")
pronouns = load("grammar/pronouns.json")["pronouns"]
rules = load("grammar/rules.json")

out = []
w = out.append

w("# The complete bilingual set")
w("")
w("**Every layer of the Hindi pack in one document: the script letter by letter, the words in both directions, "
  "the names, the idioms with their literal meaning and their अनर्थ, the traps, and the grammar tables.**")
w("")
w("Generated from the pack by `tools/build_full_set_doc.py`. If a row here is wrong, the fix belongs in the JSON, "
  "not in this file.")
w("")

# --- contents -------------------------------------------------------------
w("## Contents")
w("")
w("| Part | Layer | Rows |")
w("|---|---|---|")
w(f"| 1 | Script — vowels, matras, consonants, nukta, signs, conjuncts, numerals, punctuation | "
  f"{len(inv['vowels']) + len(inv['matras']) + len(inv['consonants']) + len(inv['nukta']) + len(inv['signs']) + len(inv['conjuncts']) + len(inv['numerals']) + len(inv['punctuation'])} |")
w(f"| 2 | Words, English → Hindi | {len(fwd)} |")
w(f"| 3 | Words, Hindi → English | {len(rev)} |")
w(f"| 4 | Names | {len(names['flat'])} |")
w(f"| 5 | Phrases | {len(phrases)} |")
w(f"| 6 | Idioms — शब्दार्थ, अर्थ, English, अनर्थ | {len(idioms)} |")
w(f"| 7 | Meanings — polysemy {len(meanings['polysemy'])}, kinship {len(meanings['kinship'])}, traps {len(meanings['traps'])} | "
  f"{len(meanings['polysemy']) + len(meanings['kinship']) + len(meanings['traps'])} |")
w(f"| 8 | Grammar — pronouns {len(pronouns)}, prepositions {len(rules['prepositions'])} | "
  f"{len(pronouns) + len(rules['prepositions'])} |")
w("")

# --- 1. script ------------------------------------------------------------
w("---")
w("")
w("## Part 1 · Script")
w("")
w("### 1.1 Vowels — स्वर")
w("")
w("| अक्षर | IAST | नाम | English name | Place | Example | Meaning |")
w("|---|---|---|---|---|---|---|")
for v in inv["vowels"]:
    w(f"| **{v['char']}** | {v['iast']} | {v['name']} | {v['name_en']} | {v['backness']}, {v['length']} | "
      f"{v['example']} | {v['meaning']} |")
w("")
w("### 1.2 Matras — मात्राएँ")
w("")
w("| मात्रा | IAST | नाम | English name | क के साथ |")
w("|---|---|---|---|---|")
for m in inv["matras"]:
    w(f"| **{m['char']}** | {m['iast'] or '—'} | {m['name']} | {m['name_en']} | {m['on_ka']} |")
w("")
w("### 1.3 Consonants — व्यंजन")
w("")
w("| अक्षर | IAST | स्थान (place) | प्रकार (manner) | घोष | महाप्राण | Example | Meaning |")
w("|---|---|---|---|---|---|---|---|")
for c in inv["consonants"]:
    w(f"| **{c['char']}** | {c['iast']} | {c['place']} | {c['manner']} | "
      f"{'voiced' if c['voiced'] else 'unvoiced'} | {'aspirated' if c['aspirated'] else 'plain'} | "
      f"{c['example']} | {c['meaning']} |")
w("")
w("### 1.4 Nukta letters")
w("")
w("| अक्षर | IAST | बना | Example | Meaning |")
w("|---|---|---|---|---|")
for n in inv["nukta"]:
    w(f"| **{n['char']}** | {n['iast']} | {n['derivation']} | {n['example']} | {n['meaning']} |")
w("")
w("### 1.5 Signs — संकेत")
w("")
w("| चिह्न | नाम | English | IAST | कार्य |")
w("|---|---|---|---|---|")
for s in inv["signs"]:
    w(f"| **{s['char']}** | {s['name']} | {s['name_en']} | {s['iast'] or '—'} | {s['function']} |")
w("")
w("### 1.6 Conjuncts — संयुक्ताक्षर")
w("")
w("| संयुक्ताक्षर | घटक | IAST | Example | Meaning |")
w("|---|---|---|---|---|")
for c in inv["conjuncts"]:
    w(f"| **{c['char']}** | {' + '.join(c['parts'])} | {c['iast']} | {c['example']} | {c['meaning']} |")
w("")
w("### 1.7 Numerals — अंक")
w("")
w("| देवनागरी | Value | नाम | IAST | English |")
w("|---|---|---|---|---|")
for n in inv["numerals"]:
    w(f"| **{n['char']}** | {n['value']} | {n['name_hi']} | {n['iast']} | {n['name_en']} |")
w("")
w("### 1.8 Punctuation — विराम चिह्न")
w("")
w("| चिह्न | नाम | English | Use |")
w("|---|---|---|---|")
for p in inv["punctuation"]:
    w(f"| {p['char']} | {p['name_hi']} | {p.get('name_en', '')} | {p['use']} |")
w("")

# --- 2. words en -> hi ----------------------------------------------------
w("---")
w("")
w("## Part 2 · Words, English → Hindi")
w("")
w("| English | Hindi | Roman | Part of speech | Gender | Plural |")
w("|---|---|---|---|---|---|")
for e in sorted(fwd, key=lambda r: (r["pos"], r["en"])):
    w(f"| {e['en']} | **{e['hi']}** | {e.get('roman', '') or ''} | {e['pos']} | "
      f"{e.get('gender', '')} | {e.get('plural', '')} |")
w("")

# --- 3. words hi -> en ----------------------------------------------------
w("---")
w("")
w("## Part 3 · Words, Hindi → English")
w("")
w("The reverse dictionary is explicit, not derived: every Hindi headword with its English sense. "
  "Rows marked *hindi-first* are words English needs a phrase for.")
w("")
w("| Hindi | Roman | English | Part of speech | Gender | Plural | Source |")
w("|---|---|---|---|---|---|---|")
for e in sorted(rev, key=lambda r: r["hi"]):
    w(f"| **{e['hi']}** | {e.get('roman', '')} | {e['en']} | {e['pos']} | "
      f"{e.get('gender', '')} | {e.get('plural', '')} | {e.get('source', '')} |")
w("")

# --- 4. names -------------------------------------------------------------
w("---")
w("")
w("## Part 4 · Names")
w("")
for group in ("places", "people", "languages", "festivals", "months", "days",
              "directions", "institutions", "texts"):
    rows = names.get(group, {})
    if not rows:
        continue
    w(f"### {group.title()}")
    w("")
    w("| English | हिन्दी |")
    w("|---|---|")
    for english, hindi in sorted(rows.items()):
        w(f"| {english} | **{hindi}** |")
    w("")

# --- 5. phrases -----------------------------------------------------------
w("---")
w("")
w("## Part 5 · Phrases")
w("")
w("| English | हिन्दी | Register | Gloss |")
w("|---|---|---|---|")
for p in phrases:
    w(f"| {p['en']} | **{p['hi']}** | {p.get('register', '')} | {p.get('gloss', '')} |")
w("")

# --- 6. idioms ------------------------------------------------------------
w("---")
w("")
w("## Part 6 · Idioms — मुहावरे और लोकोक्तियाँ")
w("")
w("Each entry has four levels: **शब्दार्थ** (word for word), **अर्थ** (what it means), the English idiom that "
  "does the same work, and **अनर्थ** — the wrong meaning a literal translation produces.")
w("")
for row in idioms:
    w(f"### {row['hi']}")
    w("")
    w(f"*{row['roman']}* · {row['kind']}")
    w("")
    w("| | |")
    w("|---|---|")
    w(f"| शब्दार्थ (literal) | {row['literal']} |")
    w(f"| अर्थ (meaning) | {row['meaning']} |")
    w(f"| English | {row['english']} |")
    w(f"| उदाहरण | {row['example_hi']} |")
    w(f"| In English | {row['example_en']} |")
    w(f"| **अनर्थ** | {row['anarth']} |")
    w("")

# --- 7. meanings ----------------------------------------------------------
w("---")
w("")
w("## Part 7 · Meanings — अर्थ और अनर्थ")
w("")
w("### 7.1 One Hindi word, several English words (polysemy)")
w("")
for row in meanings["polysemy"]:
    w(f"#### {row['word']} — *{row['roman']}*")
    w("")
    w("| English | When |")
    w("|---|---|")
    for sense in row["senses"]:
        w(f"| {sense['en']} | {sense['when']} |")
    w("")
    w(f"- उदाहरण: {row['example_hi']}")
    w(f"- In English: {row['example_en']}")
    w(f"- **अनर्थ**: {row['anarth']}")
    w("")
w("### 7.2 One English word, several Hindi relations (kinship)")
w("")
w("| हिन्दी | Roman | English says | What it precisely means | अनर्थ |")
w("|---|---|---|---|---|")
for row in meanings["kinship"]:
    w(f"| **{row['hi']}** | {row['roman']} | {row['english_collapse']} | {row['precise']} | {row['anarth']} |")
w("")
w("### 7.3 Traps — where word-for-word translation is wrong")
w("")
w("| हिन्दी | Roman | Wrong | Right | Why |")
w("|---|---|---|---|---|")
for row in meanings["traps"]:
    w(f"| **{row['hi']}** | {row['roman']} | {row['wrong']} | {row['right']} | {row['why']} |")
w("")

# --- 8. grammar -----------------------------------------------------------
w("---")
w("")
w("## Part 8 · Grammar tables")
w("")
w("### 8.1 Pronouns — सर्वनाम, every case")
w("")
w("| हिन्दी | English | Person | Number | Gender | ने (erg) | को (dat) | का/की/के (gen) |")
w("|---|---|---|---|---|---|---|---|")
for row in pronouns:
    forms = row["forms"]
    w(f"| **{row['hi']}** | {', '.join(row['en'][:3])} | {row['person']} | {row['number']} | "
      f"{row['gender']} | {forms['erg']} | {forms['dat']} | {forms['gen_m_sg']} / {forms['gen_f_sg']} |")
w("")
w("### 8.2 Prepositions → postpositions")
w("")
w("| English | हिन्दी (postposition) |")
w("|---|---|")
for english, hindi in sorted(rules["prepositions"].items()):
    w(f"| {english} | **{hindi}** |")
w("")
w("### 8.3 Named clause patterns")
w("")
for pattern in rules.get("patterns", []):
    w(f"- **{pattern['name']}** — {pattern['rule']}  ")
    w(f"  English: {', '.join(pattern['english'])} · हिन्दी: {pattern['hindi']}")
w("")

w("---")
w("")
w("*Generated by `tools/build_full_set_doc.py` from `packs/hi/`. "
  "Regenerate after any change to the pack.*")

doc = "\n".join(out) + "\n"
path = os.path.join(ROOT, "docs", "full-set.md")
open(path, "w", encoding="utf-8").write(doc)
print("wrote", path, len(doc), "chars,", doc.count("\n"), "lines")
