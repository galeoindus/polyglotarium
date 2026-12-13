#!/usr/bin/env python3
"""Look things up in the Polyglotarium reference.

  python3 lookup.py python yield          # a word, in one language
  python3 lookup.py yield                 # a word, across every language
  python3 lookup.py --lang go --part 7    # one section of one file
  python3 lookup.py --lang rust --toc     # what a file contains
  python3 lookup.py --list                # every language available
  python3 lookup.py --lang python --part 8 --grep json

Exit code 0 on a hit, 1 on nothing found.
"""

import argparse
import os
import re
import sys

def find_kb():
    """Locate the reference: kb/ in the skill, or the repository root above it."""
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for base in (here, os.path.dirname(here), os.path.dirname(os.path.dirname(here))):
        for cand in (os.path.join(base, "kb"), base):
            if os.path.isdir(os.path.join(cand, "az")):
                return cand
    return os.path.join(here, "kb")


ROOT = find_kb()
AZ = os.path.join(ROOT, "az")
LANG = os.path.join(ROOT, "languages")

PARTS = {
    1: "Keywords", 2: "Operators", 3: "Numbers", 4: "Data types",
    5: "Built-ins", 6: "Source", 7: "Machine", 8: "Standard library",
}


def langs():
    return sorted(f[:-6] for f in os.listdir(AZ) if f.endswith("-az.md"))


def read(slug, kind="az"):
    base = AZ if kind == "az" else LANG
    suffix = "-az.md" if kind == "az" else ".md"
    path = os.path.join(base, slug + suffix)
    if not os.path.exists(path):
        return None
    return open(path, encoding="utf-8").read()


def section(text, num):
    chunks = re.split(r"\n## Part (\d) — ", text)
    for i in range(1, len(chunks) - 1, 2):
        if int(chunks[i]) == num:
            return chunks[i + 1].split("\n## ")[0]
    return ""


def word_rows(text, word):
    hits = []
    for line in text.splitlines():
        if not line.startswith("| `"):
            continue
        first = line.split("|")[1].strip().strip("`")
        if first.lower() == word.lower():
            hits.append(line)
    return hits


def show(rows, header):
    print(header)
    print("-" * len(header))
    for r in rows:
        cells = [c.strip() for c in r.strip().strip("|").split("|")]
        print("  " + " · ".join(c.strip("`") for c in cells[:4]))
    print()


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("words", nargs="*", help="language, then optionally a word")
    ap.add_argument("--lang")
    ap.add_argument("--part", type=int)
    ap.add_argument("--grep")
    ap.add_argument("--toc", action="store_true")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    if a.list:
        ls = langs()
        print("{} languages:".format(len(ls)))
        print(" ".join(ls))
        return 0

    slug = a.lang
    word = None
    if a.words:
        if not slug and a.words[0].lower() in langs():
            slug = a.words[0].lower()
            word = a.words[1] if len(a.words) > 1 else None
        else:
            word = a.words[0]

    if slug and slug not in langs():
        close = [l for l in langs() if l.startswith(slug[:3])][:6]
        print("no such language: {}".format(slug))
        if close:
            print("did you mean: {}".format(", ".join(close)))
        return 1

    text = read(slug) if slug else None

    if a.toc:
        print("{} — contents".format(slug))
        for line in text.splitlines():
            if line.startswith("## "):
                print("  " + line[3:])
        return 0

    if a.part is not None:
        if not slug:
            print("--part needs --lang")
            return 1
        body = section(text, a.part)
        if not body:
            print("{} has no Part {}".format(slug, a.part))
            return 1
        title = "{} — Part {}: {}".format(slug, a.part, PARTS.get(a.part, ""))
        print(title)
        print("=" * len(title))
        if a.grep:
            for line in body.splitlines():
                if a.grep.lower() in line.lower():
                    print(line)
        else:
            print(body.strip())
        return 0

    if word and slug:
        hits = word_rows(text, word)
        if not hits:
            print("`{}` not found in {}. Try: python3 lookup.py --lang {} --grep {}".format(
                word, slug, slug, word))
            return 1
        show(hits, "{} — `{}`".format(slug, word))
        return 0

    if word and not slug:
        found = 0
        for s in langs():
            hits = word_rows(read(s), word)
            if hits:
                found += 1
                show(hits, "{} — `{}`".format(s, word))
        if not found:
            print("`{}` not found in any language".format(word))
            return 1
        print("found in {} languages".format(found))
        return 0

    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
