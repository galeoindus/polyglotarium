"""Score the engine against the gold narrative corpus.

    python3 tools/eval_corpus.py            # summary
    python3 tools/eval_corpus.py --show 12  # also print the first N failures

The corpus is tests/data/narrative-corpus.json: 45 English→Hindi and 45
Hindi→English pairs, tagged by the construction each one exercises.

Two numbers matter and they are not the same:

* exact match — the engine reproduces the reference sentence character for
  character. This is brutal for a rule engine and it is the honest number.
* token overlap — share of reference words present in the output. It shows
  whether the engine understood the clause even when the wording differs.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from polyglot import Translator  # noqa: E402

CORPUS = os.path.join(ROOT, "tests", "data", "narrative-corpus.json")


def tokens(text: str) -> list[str]:
    return [t for t in re.split(r"[\s,.!?।॥\"“”]+", text.lower()) if t]


def overlap(reference: str, output: str) -> float:
    ref, out = tokens(reference), set(tokens(output))
    if not ref:
        return 0.0
    return sum(1 for t in ref if t in out) / len(ref)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", type=int, default=0)
    parser.add_argument("--direction", choices=["en_hi", "hi_en"], default=None)
    args = parser.parse_args()

    data = json.load(open(CORPUS, encoding="utf-8"))
    translator = Translator()

    totals = {"pairs": 0, "exact": 0, "overlap": 0.0}
    per_feature: dict[str, dict] = {}
    failures = []

    for key, src, tgt in (("en_hi", "en", "hi"), ("hi_en", "hi", "en")):
        if args.direction and args.direction != key:
            continue
        for row in data[key]:
            source, reference = row[src], row[tgt]
            result = translator.translate(source, src=src, tgt=tgt)
            exact = result.text.strip() == reference.strip()
            score = overlap(reference, result.text)

            totals["pairs"] += 1
            totals["exact"] += int(exact)
            totals["overlap"] += score
            for feature in row.get("features", []):
                bucket = per_feature.setdefault(feature, {"n": 0, "exact": 0, "overlap": 0.0})
                bucket["n"] += 1
                bucket["exact"] += int(exact)
                bucket["overlap"] += score
            if not exact:
                failures.append((key, source, reference, result.text, score))

    print(f"pairs      {totals['pairs']}")
    print(f"exact      {totals['exact']}/{totals['pairs']} "
          f"({100 * totals['exact'] / max(totals['pairs'], 1):.1f}%)")
    print(f"overlap    {100 * totals['overlap'] / max(totals['pairs'], 1):.1f}%")
    print("\nby construction")
    for feature, bucket in sorted(per_feature.items(), key=lambda kv: -kv[1]["n"]):
        print(f"  {feature:<24} n={bucket['n']:<3} exact={bucket['exact']:<3} "
              f"overlap={100 * bucket['overlap'] / bucket['n']:.0f}%")

    if args.show:
        print(f"\nfirst {args.show} failures")
        for key, source, reference, actual, score in failures[: args.show]:
            print(f"\n[{key}] {source}")
            print(f"  ref  {reference}")
            print(f"  out  {actual}")
            print(f"  overlap {100 * score:.0f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
