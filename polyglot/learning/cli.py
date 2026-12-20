"""``python3 -m polyglot learn ...`` — the Learning & Expansion CLI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .. import paths
from ..packs import available_packs
from .intake import Intake
from .log import LearningLog
from .report import LearningReport
from .rules import RuleRegistry


def _intake(args: argparse.Namespace) -> Intake:
    root = Path(args.root) if getattr(args, "root", None) else paths.ROOT
    return Intake(root=root, actor=getattr(args, "by", None) or "cli")


def _print_staging(result) -> None:
    proposal = result.proposal
    if result.status == "staged":
        print(f"staged   {proposal['proposal_id']}  ({proposal['kind']}) → {result.path}")
    elif result.status == "already_staged":
        print(f"pending  {proposal['proposal_id']}  (already staged, nothing to do)")
    elif result.status == "already_promoted":
        print(f"promoted {proposal['proposal_id']}  (already live, nothing to do)")
    else:
        print(f"REJECTED {proposal['proposal_id']}  ({proposal['kind']})")
        for issue in result.issues:
            print(f"  - {issue}")
        if result.path:
            print(f"  reasons recorded in {result.path}")


def _parse_example(raw: str) -> dict[str, str]:
    """``"source | target"`` → an example object."""

    if "|" not in raw:
        raise argparse.ArgumentTypeError(
            f"example {raw!r} must look like 'source sentence | english translation'"
        )
    source, _, target = raw.partition("|")
    return {
        "text": source.strip(),
        "translation_en": target.strip(),
        "source": "proposal",
    }


def cmd_add(args: argparse.Namespace) -> int:
    intake = _intake(args)
    payload: dict[str, Any] = {
        "lemma": args.word,
        "pos": args.pos,
        "concept": args.concept,
        "translit": args.translit or "",
        "gloss_en": args.gloss or args.word,
        "register": args.register,
    }
    if args.example:
        payload["examples"] = [_parse_example(e) for e in args.example]

    result = intake.stage(
        pack=args.pack,
        kind="word",
        payload=payload,
        rationale=args.why,
        submitted_by=args.by,
    )
    _print_staging(result)
    if not result.ok:
        return 1
    if args.promote and result.status == "staged":
        promotion = intake.promote(
            pack=args.pack,
            proposal_ids=[result.proposal["proposal_id"]],
            by=args.by,
            why=args.why,
        )
        return _print_promotion(promotion)
    return 0


def cmd_stage(args: argparse.Namespace) -> int:
    intake = _intake(args)
    results = intake.stage_file(args.file)
    failures = 0
    for result in results:
        _print_staging(result)
        if not result.ok:
            failures += 1
    print(f"\n{len(results)} proposal(s): {len(results) - failures} accepted, {failures} rejected")
    if failures:
        return 1
    if args.promote:
        promotion = intake.promote(by=args.by, why=args.why)
        return _print_promotion(promotion)
    return 0


def cmd_promote(args: argparse.Namespace) -> int:
    intake = _intake(args)
    result = intake.promote(
        pack=args.pack,
        proposal_ids=args.id or None,
        dry_run=args.dry_run,
        by=args.by,
        why=args.why,
    )
    return _print_promotion(result)


def _print_promotion(result) -> int:
    verb = "would promote" if result.dry_run else "promoted"
    for pid in result.promoted:
        print(f"{verb} {pid}")
    for pid in result.skipped:
        print(f"skipped  {pid} (already promoted)")
    for failure in result.failed:
        print(f"FAILED   {failure['proposal_id']}")
        for issue in failure["issues"]:
            print(f"  - {issue['code']}: {issue['message']}")
    if result.files:
        print("wrote: " + ", ".join(result.files))
    if not (result.promoted or result.skipped or result.failed):
        print("nothing staged — the staging directory is empty")
    return 0 if result.ok else 1


def cmd_report(args: argparse.Namespace) -> int:
    report = LearningReport(root=Path(args.root) if args.root else paths.ROOT)
    print(report.render_json(args.pack) if args.json else report.render_text(args.pack))
    return 0


def cmd_rules(args: argparse.Namespace) -> int:
    root = Path(args.root) if args.root else paths.ROOT
    codes = [args.pack] if args.pack else available_packs(root / "packs")

    payload: list[dict[str, Any]] = []
    failures = 0
    for code in codes:
        registry = RuleRegistry(root=root, pack=code)
        rules = registry.rules()
        checks = registry.check() if args.check else []
        failed_ids = {c.rule_id for c in checks if not c.passed}
        failures += len(failed_ids)
        for rule in rules:
            payload.append(
                {
                    "pack": code,
                    "id": rule.id,
                    "module": rule.module,
                    "status": rule.status,
                    "statement": rule.statement,
                    "example": rule.example,
                    "test_hook": rule.test_hook,
                    "hook_passed": (None if not args.check else rule.id not in failed_ids),
                }
            )

    if args.json:
        print(json.dumps({"rules": payload, "count": len(payload)}, ensure_ascii=False, indent=2))
        return 0 if not failures else 1

    if not payload:
        print("no rules registered")
        return 0

    current_pack = None
    for entry in payload:
        if entry["pack"] != current_pack:
            current_pack = entry["pack"]
            print(f"\n{current_pack}:")
        mark = ""
        if args.check:
            mark = "  [ok]" if entry["hook_passed"] else "  [FAIL]"
        print(f"  {entry['id']}  ({entry['module']}, {entry['status']}){mark}")
        print(f"      {entry['statement']}")
        print(f"      e.g. {entry['example'].get('source')}  ⇄  {entry['example'].get('target')}")
        print(f"      hook: {entry['test_hook']}")
    print(f"\n{len(payload)} rule(s)")
    if args.check and failures:
        print(f"{failures} rule hook(s) FAILED")
        return 1
    return 0


def _common_flags(parser: argparse.ArgumentParser) -> None:
    """``--root`` / ``--by`` work both before and after the subcommand."""

    parser.add_argument("--root", default=None, help="repository root (defaults to the package root)")
    parser.add_argument("--by", default="cli", help="who is making this change (recorded in the log)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="polyglot learn",
        description="Stage, validate, promote and report new language knowledge.",
    )
    _common_flags(parser)
    sub = parser.add_subparsers(dest="command", required=True)

    # -- add -------------------------------------------------------------
    add = sub.add_parser("add", help="stage a single new word")
    add.add_argument("--pack", required=True, help="pack code, e.g. hi")
    add.add_argument("--word", required=True, help="the lemma, in the pack's script")
    add.add_argument("--pos", default="noun", help="part of speech (default: noun)")
    add.add_argument(
        "--concept",
        default="",
        help="concept id from data/concepts.json, e.g. noun:book (required — a word with no concept is rejected)",
    )
    add.add_argument("--gloss", default="", help="English gloss (defaults to the lemma)")
    add.add_argument("--translit", default="", help="Latin transliteration (required for non-Latin scripts)")
    add.add_argument("--register", default="neutral", help="neutral|formal|informal|literary|colloquial|technical")
    add.add_argument(
        "--example",
        action="append",
        default=[],
        metavar="'SOURCE | TRANSLATION'",
        help="an example sentence pair; repeatable",
    )
    add.add_argument("--why", default="", help="rationale: why should this enter the pack?")
    add.add_argument("--promote", action="store_true", help="promote immediately after a successful stage")
    _common_flags(add)
    add.set_defaults(func=cmd_add)

    # -- stage -----------------------------------------------------------
    stage = sub.add_parser("stage", help="stage every proposal in a JSON file")
    stage.add_argument("--file", required=True, help="path to additions.json")
    stage.add_argument("--promote", action="store_true", help="promote after staging")
    stage.add_argument("--why", default="", help="rationale applied to the promotion record")
    _common_flags(stage)
    stage.set_defaults(func=cmd_stage)

    # -- promote ---------------------------------------------------------
    promote = sub.add_parser("promote", help="validate and promote staged proposals")
    promote.add_argument("--pack", default=None, help="only this pack")
    promote.add_argument("--id", action="append", default=[], help="only this proposal id; repeatable")
    promote.add_argument("--dry-run", action="store_true", help="validate without writing")
    promote.add_argument("--why", default="", help="why these are being promoted now")
    _common_flags(promote)
    promote.set_defaults(func=cmd_promote)

    # -- report ----------------------------------------------------------
    report = sub.add_parser("report", help="what was learned, per language")
    report.add_argument("--pack", default=None, help="only this pack")
    report.add_argument("--json", action="store_true", help="machine readable output")
    _common_flags(report)
    report.set_defaults(func=cmd_report)

    # -- rules -----------------------------------------------------------
    rules = sub.add_parser("rules", help="list the grammar rule registry")
    rules.add_argument("--pack", default=None, help="only this pack")
    rules.add_argument("--json", action="store_true", help="machine readable output")
    rules.add_argument("--check", action="store_true", help="run each rule's test hook")
    _common_flags(rules)
    rules.set_defaults(func=cmd_rules)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
