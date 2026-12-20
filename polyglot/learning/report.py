"""Reporting: what was learned, per language.

``python3 -m polyglot learn report`` answers four questions:

1. How big is each pack *now* (entries, senses, examples, rules, exceptions)?
2. What has been proposed for it, broken down by module?
3. Of those proposals, how many are staged, promoted or rejected?
4. For every rejection, **why** was it rejected?

The counts are defined so that ``staged + promoted + rejected == total`` for
every pack and for every module — the test suite asserts exactly that.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .. import paths
from ..packs import available_packs, load_pack
from .intake import Intake
from .log import LearningLog
from .schema import MODULE_FOR_KIND

MODULES = ("lexicon", "examples", "grammar")


def _n(count: int, singular: str, plural: str | None = None) -> str:
    word = singular if count == 1 else (plural or singular + "s")
    return f"{count} {word}"


@dataclass
class PackReport:
    code: str
    name: str
    status: str
    live: dict[str, int] = field(default_factory=dict)
    proposals: dict[str, dict[str, int]] = field(default_factory=dict)
    rejections: list[dict[str, Any]] = field(default_factory=list)
    rules_by_module: dict[str, int] = field(default_factory=dict)

    @property
    def totals(self) -> dict[str, int]:
        totals = {"staged": 0, "promoted": 0, "rejected": 0, "total": 0}
        for counts in self.proposals.values():
            for key in totals:
                totals[key] += counts.get(key, 0)
        return totals

    def to_dict(self) -> dict[str, Any]:
        return {
            "pack": self.code,
            "name": self.name,
            "status": self.status,
            "live": dict(self.live),
            "by_module": {m: dict(c) for m, c in self.proposals.items()},
            "totals": self.totals,
            "rejections": list(self.rejections),
            "rules_by_module": dict(self.rules_by_module),
        }


class LearningReport:
    """Build a per-language view of the learning pipeline."""

    def __init__(
        self,
        root: str | os.PathLike[str] | None = None,
        log: LearningLog | None = None,
    ) -> None:
        self.root = Path(root) if root is not None else paths.ROOT
        self.log = log if log is not None else LearningLog(self.root / "data" / "learning-log.json")
        self.intake = Intake(root=self.root, log=self.log)

    # -- per pack --------------------------------------------------------
    def _pack_report(self, code: str) -> PackReport:
        pack = load_pack(code, root=self.root / "packs")
        report = PackReport(code=code, name=pack.name, status=pack.status)

        report.live = {
            "entries": len(pack.entries),
            "senses": pack.count_senses(),
            "examples": pack.count_examples(),
            "rules": len(pack.rule_list),
            "exceptions": len(pack.exception_list),
        }

        modules: dict[str, dict[str, int]] = {
            m: {"staged": 0, "promoted": 0, "rejected": 0, "total": 0} for m in MODULES
        }

        # Which proposals are currently waiting on disk?
        staged_now = {
            record["proposal"]["proposal_id"] for record in self.intake.pending(code)
        }

        events = self.log.filter(pack=code)
        promoted_ids = {e["proposal_id"] for e in events if e.get("event") == "promoted"}
        rejected_events = [e for e in events if e.get("event") == "rejected"]
        rejected_ids = {e["proposal_id"] for e in rejected_events}

        # Every distinct proposal ever recorded for this pack.
        kinds: dict[str, str] = {}
        for event in events:
            pid = event.get("proposal_id")
            if not pid:
                continue
            kinds.setdefault(pid, event.get("kind", "word"))
        for record in self.intake.pending(code):
            proposal = record["proposal"]
            kinds.setdefault(proposal["proposal_id"], proposal.get("kind", "word"))

        for pid, kind in kinds.items():
            module = MODULE_FOR_KIND.get(kind, "lexicon")
            bucket = modules.setdefault(
                module, {"staged": 0, "promoted": 0, "rejected": 0, "total": 0}
            )
            if pid in staged_now:
                bucket["staged"] += 1
            elif pid in promoted_ids:
                bucket["promoted"] += 1
            elif pid in rejected_ids:
                bucket["rejected"] += 1
            else:
                bucket["staged"] += 1  # recorded but no longer on disk: treat as staged
            bucket["total"] += 1

        report.proposals = modules

        for event in rejected_events:
            reasons = event.get("reasons") or []
            report.rejections.append(
                {
                    "proposal_id": event.get("proposal_id"),
                    "kind": event.get("kind"),
                    "summary": event.get("summary"),
                    "at": event.get("at"),
                    "by": event.get("by"),
                    "reason": event.get("reason", ""),
                    "codes": [r.get("code") for r in reasons if isinstance(r, dict)],
                }
            )

        by_rule_module: dict[str, int] = {}
        for rule in pack.rule_list:
            module = str((rule.get("scope") or {}).get("module", "general"))
            by_rule_module[module] = by_rule_module.get(module, 0) + 1
        report.rules_by_module = dict(sorted(by_rule_module.items()))

        return report

    # -- whole corpus ----------------------------------------------------
    def build(self, pack: str | None = None) -> dict[str, Any]:
        codes = [pack] if pack else available_packs(self.root / "packs")
        reports = [self._pack_report(code) for code in codes]

        grand = {"staged": 0, "promoted": 0, "rejected": 0, "total": 0}
        for report in reports:
            for key, value in report.totals.items():
                grand[key] += value

        return {
            "packs": [r.to_dict() for r in reports],
            "totals": grand,
            "pack_count": len(reports),
            "log_events": len(self.log.events()),
        }

    # -- rendering -------------------------------------------------------
    def render_text(self, pack: str | None = None) -> str:
        data = self.build(pack)
        lines: list[str] = []
        lines.append("Language Learning & Expansion — report")
        lines.append("=" * 62)

        for entry in data["packs"]:
            totals = entry["totals"]
            if totals["total"] == 0 and entry["live"]["entries"] == 0:
                continue
            lines.append("")
            lines.append(
                f"{entry['pack']}  {entry['name']}  [{entry['status']}]"
            )
            live = entry["live"]
            lines.append(
                f"  live      : {_n(live['entries'], 'entry', 'entries')}, "
                f"{_n(live['senses'], 'sense')}, {_n(live['examples'], 'example')}, "
                f"{_n(live['rules'], 'rule')}, {_n(live['exceptions'], 'exception')}"
            )
            if entry["rules_by_module"]:
                mods = ", ".join(f"{m}={n}" for m, n in entry["rules_by_module"].items())
                lines.append(f"  rules by module : {mods}")
            if totals["total"]:
                lines.append(
                    f"  proposals : {totals['total']} total — "
                    f"{totals['staged']} staged, {totals['promoted']} promoted, "
                    f"{totals['rejected']} rejected"
                )
                for module, counts in entry["by_module"].items():
                    if counts["total"] == 0:
                        continue
                    lines.append(
                        f"    {module:<9}: {counts['total']:>3} total — "
                        f"{counts['staged']} staged, {counts['promoted']} promoted, "
                        f"{counts['rejected']} rejected"
                    )
            for rejection in entry["rejections"]:
                codes = ", ".join(rejection["codes"]) or "no codes"
                lines.append(
                    f"  ! rejected {rejection['proposal_id']} ({rejection['kind']}): {codes}"
                )
                if rejection["reason"]:
                    lines.append(f"      {rejection['reason']}")

        totals = data["totals"]
        lines.append("")
        lines.append("-" * 62)
        lines.append(
            f"corpus: {_n(data['pack_count'], 'pack')}, {_n(totals['total'], 'proposal')} — "
            f"{totals['staged']} staged, {totals['promoted']} promoted, {totals['rejected']} rejected"
        )
        return "\n".join(lines)

    def render_json(self, pack: str | None = None) -> str:
        return json.dumps(self.build(pack), ensure_ascii=False, indent=2)
