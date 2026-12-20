"""Run a quality suite, store the result, and diff it against a baseline.

Result documents are deterministic: same inputs, byte-identical output.  Nothing
wall-clock-dependent is written into them, cases are sorted by id and JSON keys
are sorted on dump, so a stored result can be committed and diffed in review.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

from . import rubric
from .adapter import EngineAdapter, TranslatorFailed, TranslatorUnavailable, make_translator
from .suite import PackError, Suite, all_directions, list_packs, load_suite, target_script

SCHEMA = 1
RESULTS_DIR = Path("data") / "evaluation"
DEFAULT_FAIL_THRESHOLD = 2  # a dimension below this marks the construction as failing


# ---------------------------------------------------------------------------
# running
# ---------------------------------------------------------------------------


def _translate(
    translator: Callable[[str, str, str], str] | None,
    text: str,
    pack: str,
    direction: str,
) -> tuple[str | None, str | None]:
    if translator is None:
        return None, "no translator supplied"
    try:
        return translator(text, pack, direction), None
    except TranslatorFailed as exc:
        return None, f"translator failed: {exc}"
    except Exception as exc:  # pragma: no cover - defensive
        return None, f"{type(exc).__name__}: {exc}"


def run_suite(
    root: Path | str,
    language: str,
    direction: str,
    *,
    translator: Callable[[str, str, str], str] | None = None,
    save: bool = True,
    fail_threshold: int = DEFAULT_FAIL_THRESHOLD,
) -> dict:
    """Score every case of one (language, direction) and return the result document."""
    root = Path(root)
    suite: Suite = load_suite(root, language, direction)
    known = suite.pack.known_tokens(direction)
    script = target_script(suite.pack, direction)
    records: list[dict] = []

    for case in suite.cases:
        hypothesis, error = _translate(translator, case.source, language, direction)
        scored = rubric.score_case(
            source=case.source,
            expected=case.expected,
            hypothesis=hypothesis,
            known_tokens=known,
            idioms=suite.pack.idioms,
            script=script,
            fail_threshold=fail_threshold,
        )
        record = {
            "id": case.id,
            "construction": case.construction,
            "constructions": list(case.constructions),
            "provenance": case.provenance,
            "source": case.source,
            "expected": case.expected,
            "hypothesis": hypothesis if hypothesis is not None else "",
            "error": error,
            "total": scored.total,
            "percent": scored.percent,
            "failed_dimensions": list(scored.failed),
            "scores": {d: scored.dimensions[d].as_dict() for d in rubric.DIMENSIONS},
        }
        records.append(record)

    doc = aggregate(language, direction, suite, records, fail_threshold=fail_threshold, script=script)
    if save:
        save_result(root, doc)
    return doc


def aggregate(
    language: str,
    direction: str,
    suite: Suite,
    records: Sequence[dict],
    *,
    fail_threshold: int = DEFAULT_FAIL_THRESHOLD,
    script: str | None = None,
) -> dict:
    n = len(records)
    totals = [r["total"] for r in records]
    dims: dict[str, dict] = {}
    for dim in rubric.DIMENSIONS:
        values = [r["scores"][dim]["score"] for r in records]
        mean = round(sum(values) / n, 3) if n else 0.0
        dims[dim] = {
            "title": rubric.DIMENSION_TITLES[dim],
            "mean": mean,
            "max": rubric.MAX_SCORE,
            "percent": round(100.0 * mean / rubric.MAX_SCORE, 2) if n else 0.0,
            "zero_scores": sum(1 for v in values if v == 0),
        }

    constructions: dict[str, dict] = {}
    for record in records:
        for tag in record["constructions"]:
            bucket = constructions.setdefault(
                tag, {"cases": 0, "total": 0, "failed_cases": 0}
            )
            bucket["cases"] += 1
            bucket["total"] += record["total"]
            if record["failed_dimensions"]:
                bucket["failed_cases"] += 1
    for tag, bucket in constructions.items():
        bucket["mean_per_case"] = round(bucket["total"] / bucket["cases"], 3)
        bucket["percent"] = round(100.0 * bucket["mean_per_case"] / rubric.MAX_TOTAL, 2)
        del bucket["total"]

    failing = sorted(
        (
            {
                "construction": tag,
                "cases": b["cases"],
                "failed_cases": b["failed_cases"],
                "mean_per_case": b["mean_per_case"],
                "worst_dimensions": _worst_dimensions(records, tag),
            }
            for tag, b in constructions.items()
            if b["failed_cases"]
        ),
        key=lambda x: (x["mean_per_case"], x["construction"]),
    )

    mean_per_case = round(sum(totals) / n, 3) if n else 0.0
    return {
        "schema": SCHEMA,
        "language": language,
        "direction": direction,
        "pack": suite.pack.code,
        "script": script or suite.pack.script,
        "cases_run": n,
        "max_per_case": rubric.MAX_TOTAL,
        "max_total": rubric.MAX_TOTAL * n,
        "score": {
            "total": sum(totals),
            "max": rubric.MAX_TOTAL * n,
            "percent": round(100.0 * sum(totals) / (rubric.MAX_TOTAL * n), 2) if n else 0.0,
            "mean_per_case": mean_per_case,
        },
        "cases_with_failures": sum(1 for r in records if r["failed_dimensions"]),
        "cases_with_engine_errors": sum(1 for r in records if r["error"]),
        "dimensions": dims,
        "constructions": dict(sorted(constructions.items())),
        "failing_constructions": failing,
        "fail_threshold": fail_threshold,
        "cases": list(records),
    }


def _worst_dimensions(records: Sequence[dict], tag: str) -> list[str]:
    scored: list[tuple[float, str]] = []
    for dim in rubric.DIMENSIONS:
        values = [
            r["scores"][dim]["score"] for r in records if tag in r["constructions"]
        ]
        if values:
            scored.append((sum(values) / len(values), dim))
    scored.sort()
    return [d for _, d in scored[:2]]


# ---------------------------------------------------------------------------
# storage
# ---------------------------------------------------------------------------


def result_path(root: Path | str, language: str, direction: str) -> Path:
    return Path(root) / RESULTS_DIR / f"{language}-{direction}.json"


def save_result(root: Path | str, doc: dict) -> Path:
    path = result_path(root, doc["language"], doc["direction"])
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")
    os.replace(tmp, path)
    return path


def load_result(path: Path | str) -> dict:
    with Path(path).open(encoding="utf-8") as fh:
        return json.load(fh)


def resolve_baseline(baseline: Path | str, language: str, direction: str) -> Path:
    path = Path(baseline)
    if path.is_dir():
        path = path / f"{language}-{direction}.json"
    if not path.exists():
        raise FileNotFoundError(f"baseline not found: {path}")
    return path


# ---------------------------------------------------------------------------
# baseline comparison
# ---------------------------------------------------------------------------


def compare(current: dict, baseline: dict, *, threshold: float = 0.5) -> dict:
    """Diff two result documents for the same (language, direction).

    ``threshold`` is in points-per-case (0-18).  A case whose total moved by more
    than ``threshold`` is counted as improved or regressed.
    """
    if current.get("direction") != baseline.get("direction"):
        raise ValueError(
            f"cannot compare {baseline.get('direction')!r} with {current.get('direction')!r}"
        )
    base_cases = {c["id"]: c for c in baseline.get("cases", [])}
    cur_cases = {c["id"]: c for c in current.get("cases", [])}

    # cases whose ids were regenerated still match on their text
    by_text = {(c["source"], c["expected"]): c for c in baseline.get("cases", [])}
    pairs: list[tuple[dict, dict]] = []
    for cid, cur in sorted(cur_cases.items()):
        base = base_cases.get(cid)
        if base is None:
            base = by_text.get((cur["source"], cur["expected"]))
        if base is not None:
            pairs.append((cur, base))
    matched_ids = {b["id"] for _, b in pairs}
    removed = sorted(bid for bid in base_cases if bid not in matched_ids)
    added = sorted(cid for cid, cur in cur_cases.items() if not any(cur is p[0] for p in pairs))

    improved, regressed, unchanged = [], [], 0
    dim_deltas: dict[str, list[float]] = {d: [] for d in rubric.DIMENSIONS}
    total_delta = 0.0
    for cur, base in pairs:
        delta = cur["total"] - base["total"]
        total_delta += delta
        if delta > threshold:
            improved.append({"id": cur["id"], "delta": delta,
                             "before": base["total"], "after": cur["total"],
                             "construction": cur["construction"]})
        elif delta < -threshold:
            regressed.append({"id": cur["id"], "delta": delta,
                              "before": base["total"], "after": cur["total"],
                              "construction": cur["construction"]})
        else:
            unchanged += 1
        for dim in rubric.DIMENSIONS:
            dim_deltas[dim].append(cur["scores"][dim]["score"] - base["scores"][dim]["score"])

    n = len(pairs)
    mean_delta = round(total_delta / n, 3) if n else 0.0
    dims = {}
    for dim in rubric.DIMENSIONS:
        values = dim_deltas[dim]
        before = round(
            sum(c["scores"][dim]["score"] for c in (b for _, b in pairs)) / n, 3
        ) if n else 0.0
        after = round(
            sum(c["scores"][dim]["score"] for c in (c for c, _ in pairs)) / n, 3
        ) if n else 0.0
        dims[dim] = {
            "before": before,
            "after": after,
            "delta": round(after - before, 3),
        }

    # A net move past the band is decisive.  Inside the band the verdict follows
    # which way the *cases* moved, so a single case losing points is still
    # reported as a regression rather than averaged away.
    if mean_delta > threshold / 2:
        verdict = "improved"
    elif mean_delta < -threshold / 2:
        verdict = "regressed"
    elif regressed and not improved:
        verdict = "regressed"
    elif improved and not regressed:
        verdict = "improved"
    else:
        verdict = "unchanged"

    return {
        "schema": SCHEMA,
        "language": current.get("language"),
        "direction": current.get("direction"),
        "threshold": threshold,
        "verdict": verdict,
        "compared_cases": n,
        "mean_per_case_delta": mean_delta,
        "score": {
            "before_percent": baseline.get("score", {}).get("percent", 0.0),
            "after_percent": current.get("score", {}).get("percent", 0.0),
            "delta_percent": round(
                current.get("score", {}).get("percent", 0.0)
                - baseline.get("score", {}).get("percent", 0.0), 2
            ),
        },
        "dimensions": dims,
        "cases": {
            "improved": sorted(improved, key=lambda x: x["id"]),
            "regressed": sorted(regressed, key=lambda x: x["id"]),
            "unchanged": unchanged,
            "added": added,
            "removed": removed,
        },
    }


def format_comparison(cmp: dict) -> str:
    lines = [
        f"{cmp['language']} {cmp['direction']}: {cmp['verdict'].upper()} "
        f"({cmp['score']['before_percent']}% -> {cmp['score']['after_percent']}%, "
        f"{cmp['score']['delta_percent']:+} points, "
        f"{cmp['mean_per_case_delta']:+} per case over {cmp['compared_cases']} cases)"
    ]
    for dim in rubric.DIMENSIONS:
        d = cmp["dimensions"][dim]
        if abs(d["delta"]) > 1e-9:
            lines.append(
                f"  {rubric.DIMENSION_TITLES[dim]:<26} {d['before']:.2f} -> {d['after']:.2f} "
                f"({d['delta']:+.2f})"
            )
    c = cmp["cases"]
    if c["improved"]:
        lines.append("  improved: " + ", ".join(
            f"{x['id']} ({x['before']}->{x['after']})" for x in c["improved"]))
    if c["regressed"]:
        lines.append("  regressed: " + ", ".join(
            f"{x['id']} ({x['before']}->{x['after']})" for x in c["regressed"]))
    if c["added"] or c["removed"]:
        lines.append(f"  added: {len(c['added'])}, removed: {len(c['removed'])}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# reporting
# ---------------------------------------------------------------------------


def format_report(doc: dict, *, verbose: bool = False) -> str:
    s = doc["score"]
    lines = [
        f"{doc['language']} {doc['direction']}  "
        f"score {s['total']}/{s['max']} ({s['percent']}%), "
        f"mean {s['mean_per_case']}/{doc['max_per_case']} per case, "
        f"{doc['cases_run']} cases",
    ]
    if doc["cases_with_engine_errors"]:
        lines.append(f"  !! {doc['cases_with_engine_errors']} case(s) produced no translation")
    for dim in rubric.DIMENSIONS:
        d = doc["dimensions"][dim]
        lines.append(
            f"  {rubric.DIMENSION_TITLES[dim]:<26} {d['mean']:.2f}/3 "
            f"({d['percent']:.1f}%)  zeros: {d['zero_scores']}"
        )
    if doc["failing_constructions"]:
        lines.append("  failing constructions:")
        for f in doc["failing_constructions"]:
            lines.append(
                f"    {f['construction']:<20} {f['failed_cases']}/{f['cases']} cases fail, "
                f"mean {f['mean_per_case']}/18 (weakest: {', '.join(f['worst_dimensions'])})"
            )
    else:
        lines.append("  failing constructions: none")
    if verbose:
        for case in doc["cases"]:
            mark = "FAIL" if case["failed_dimensions"] else "ok  "
            lines.append(
                f"  [{mark}] {case['id']} {case['total']}/18 "
                f"({case['construction']}) expected={case['expected']!r} "
                f"got={case['hypothesis']!r}"
            )
            for dim in case["failed_dimensions"]:
                for ev in case["scores"][dim]["evidence"]:
                    lines.append(f"         {dim}: {ev}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# command line
# ---------------------------------------------------------------------------


def build_parser(*, add_help: bool = True) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="polyglot quality",
        add_help=add_help,
        description="Score translation quality per language and direction on a six-dimension rubric.",
    )
    p.add_argument("--pack", help="language pack code, e.g. hi")
    p.add_argument("--direction", help="e.g. en-hi; defaults to every direction the pack declares")
    p.add_argument("--all", action="store_true", help="run every pack and direction")
    p.add_argument("--baseline", help="result file, or directory of results, to compare against")
    p.add_argument("--update-baseline", action="store_true",
                   help="write the current results over the --baseline path(s)")
    p.add_argument("--threshold", type=float, default=0.5,
                   help="points per case that count as a real change (default 0.5)")
    p.add_argument("--fail-under", type=float, default=None,
                   help="exit non-zero when a direction scores below this percentage")
    p.add_argument("--json", action="store_true", help="print the result document(s) as JSON")
    p.add_argument("--verbose", "-v", action="store_true", help="print every case with its evidence")
    p.add_argument("--no-save", action="store_true", help="do not write data/evaluation/*.json")
    p.add_argument("--rubric", action="store_true", help="print the rubric and exit")
    p.add_argument("--root", default=None, help="repository root (defaults to the cwd)")
    return p


def main(argv: Sequence[str] | None = None, *, root: Path | str | None = None) -> int:
    args = build_parser().parse_args(list(argv) if argv is not None else None)
    repo = Path(args.root) if args.root else (Path(root) if root else Path.cwd())

    if args.rubric:
        print(rubric.describe())
        return 0

    if args.all or (args.baseline and not args.pack):
        # `quality --baseline <file>` on its own means "run everything, then compare"
        targets = all_directions(repo)
    elif args.pack:
        pack = args.pack
        if args.direction:
            targets = [(pack, args.direction)]
        else:
            targets = [(pack, d) for d in _directions(repo, pack)]
    else:
        print("polyglot quality: pass --pack <code>, --all or --baseline", file=sys.stderr)
        return 2

    if not targets:
        print("polyglot quality: no language packs found", file=sys.stderr)
        return 1 if args.pack else 2

    adapter = make_translator(repo)
    translator: Callable[[str, str, str], str] | None = adapter
    translator_error: str | None = None
    try:
        adapter.resolve()
    except TranslatorUnavailable as exc:
        translator_error = str(exc)
        translator = None

    docs: list[dict] = []
    comparisons: list[dict] = []
    failures = 0
    for language, direction in targets:
        try:
            doc = run_suite(
                repo, language, direction,
                translator=translator, save=not args.no_save,
            )
        except PackError as exc:
            print(f"polyglot quality: {exc}", file=sys.stderr)
            failures += 1
            continue
        docs.append(doc)
        if args.baseline:
            try:
                path = resolve_baseline(args.baseline, language, direction)
                cmp = compare(doc, load_result(path), threshold=args.threshold)
                cmp["baseline"] = str(path)
                comparisons.append(cmp)
            except (FileNotFoundError, ValueError) as exc:
                print(f"polyglot quality: baseline: {exc}", file=sys.stderr)
        if args.update_baseline and args.baseline:
            target = Path(args.baseline)
            if target.is_dir() or not target.suffix:
                target.mkdir(parents=True, exist_ok=True)
                target = target / f"{language}-{direction}.json"
            target.write_text(
                json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
        if args.fail_under is not None and doc["score"]["percent"] < args.fail_under:
            failures += 1

    if translator_error:
        print(
            "polyglot quality: no translator entry point found, every case is recorded "
            f"as an engine failure ({translator_error.splitlines()[0][:160]})",
            file=sys.stderr,
        )

    if args.json:
        payload: Any = docs if len(docs) != 1 else docs[0]
        if comparisons:
            payload = {"results": docs, "comparisons": comparisons}
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
        return 1 if failures else 0

    for doc in docs:
        print(format_report(doc, verbose=args.verbose))
    for cmp in comparisons:
        print()
        print(format_comparison(cmp))
    return 1 if failures else 0


def _directions(repo: Path, pack: str) -> list[str]:
    from .suite import load_pack

    try:
        return list(load_pack(repo, pack).directions)
    except PackError as exc:
        print(f"polyglot quality: {exc}", file=sys.stderr)
        return []


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
