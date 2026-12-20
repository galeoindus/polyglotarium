"""The staging pipeline.

Life cycle of a proposal::

    proposed ──validate──▶ staging/<id>.json ──promote──▶ live lexicon / grammar
                 │
                 └──fail──▶ staging/rejected/<id>.json   (reasons kept)

Guarantees this module enforces:

1. **Nothing enters a live pack without a validation pass.** :meth:`Intake.promote`
   re-validates every proposal immediately before writing, even if it was
   validated at staging time.
2. **A rejected proposal is never lost.** It is written to
   ``staging/rejected/`` with its reasons and recorded in the learning log.
3. **Promotion is idempotent.** Proposal ids are content-derived, so promoting
   the same thing twice is a no-op rather than a duplicate entry.
4. **Every promotion is attributable.** The log records who promoted it, what
   changed (with the target file), and why (the proposer's rationale or the
   promoter's justification).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .. import paths
from ..packio import digest, read_json, write_json
from ..packs import Pack, concept_index, load_concepts, load_pack
from .log import LearningLog, record_summary, utcnow
from .schema import (
    KINDS,
    MODULE_FOR_KIND,
    POS_TAGS,
    REGISTERS,
    ProposalIssue,
    check_example_shape,
    check_lemma_shape,
    check_rule_shape,
    detect_script,
    is_script_consistent,
)

#: Promotion order. A sense cannot be promoted before its word exists, and an
#: exception cannot be promoted before the rule it qualifies.
PROMOTION_ORDER = ("word", "sense", "example", "rule", "exception")


# --------------------------------------------------------------------------
# Result objects
# --------------------------------------------------------------------------
@dataclass
class StagingResult:
    status: str  # staged | rejected | already_staged | already_promoted
    proposal: dict[str, Any]
    issues: list[ProposalIssue] = field(default_factory=list)
    path: str | None = None

    @property
    def ok(self) -> bool:
        return self.status in ("staged", "already_staged", "already_promoted")

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "proposal_id": self.proposal.get("proposal_id"),
            "kind": self.proposal.get("kind"),
            "pack": self.proposal.get("pack"),
            "path": self.path,
            "issues": [i.to_dict() for i in self.issues],
        }


@dataclass
class PromotionResult:
    dry_run: bool = False
    promoted: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    failed: list[dict[str, Any]] = field(default_factory=list)
    files: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.failed

    def to_dict(self) -> dict[str, Any]:
        return {
            "dry_run": self.dry_run,
            "promoted": list(self.promoted),
            "skipped": list(self.skipped),
            "failed": list(self.failed),
            "files": list(self.files),
        }


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# --------------------------------------------------------------------------
# Intake
# --------------------------------------------------------------------------
class Intake:
    """Stage, validate and promote additions to language packs."""

    def __init__(
        self,
        root: str | os.PathLike[str] | None = None,
        log: LearningLog | None = None,
        actor: str = "cli",
    ) -> None:
        self.root = Path(root) if root is not None else paths.ROOT
        self.log = log if log is not None else LearningLog(self.root / "data" / "learning-log.json")
        self.actor = actor
        self._concepts: dict[str, dict[str, Any]] | None = None
        self._pack_cache: dict[str, Pack] = {}

    # -- helpers ---------------------------------------------------------
    def _pack(self, code: str) -> Pack:
        if code not in self._pack_cache:
            self._pack_cache[code] = load_pack(code, root=self.root / "packs")
        return self._pack_cache[code]

    def _invalidate(self, code: str) -> None:
        self._pack_cache.pop(code, None)

    def _concept_map(self) -> dict[str, dict[str, Any]]:
        if self._concepts is None:
            self._concepts = concept_index(load_concepts(self.root / "data"))
        return self._concepts

    def _staging(self, code: str) -> Path:
        path = self.root / "packs" / code / "staging"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def _rejected(self, code: str) -> Path:
        path = self._staging(code) / "rejected"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def _promoted_dir(self, code: str) -> Path:
        return self._staging(code) / "promoted"

    # -- proposal construction ------------------------------------------
    def build_proposal(
        self,
        pack: str,
        kind: str,
        payload: dict[str, Any],
        rationale: str = "",
        submitted_by: str | None = None,
        proposal_id: str | None = None,
    ) -> dict[str, Any]:
        if kind not in KINDS:
            raise ValueError(f"unknown proposal kind {kind!r}; expected one of {KINDS}")
        if not isinstance(payload, dict):
            raise ValueError("payload must be an object")

        body = {
            "kind": kind,
            "pack": pack,
            "payload": payload,
        }
        pid = proposal_id or f"p-{digest(body)[:12]}"
        return {
            "proposal_id": pid,
            "kind": kind,
            "pack": pack,
            "module": MODULE_FOR_KIND[kind],
            "submitted_by": submitted_by or self.actor,
            "submitted_at": _now(),
            "rationale": rationale.strip(),
            "payload": payload,
        }

    # -- validation ------------------------------------------------------
    def validate_proposal(self, proposal: dict[str, Any]) -> list[ProposalIssue]:
        """Full validation of one proposal against the live pack + concept layer."""

        issues: list[ProposalIssue] = []

        kind = proposal.get("kind")
        code = proposal.get("pack")
        payload = proposal.get("payload")

        if kind not in KINDS:
            return [ProposalIssue("E_KIND", f"unknown kind {kind!r}; expected one of {KINDS}", "kind")]
        if not isinstance(payload, dict):
            return [ProposalIssue("E_PAYLOAD", "payload must be an object", "payload")]
        if not code:
            return [ProposalIssue("E_PACK", "proposal must name a pack", "pack")]

        try:
            pack = self._pack(code)
        except FileNotFoundError:
            return [ProposalIssue("E_NO_PACK", f"no such pack: {code!r}", "pack")]

        if not proposal.get("rationale", "").strip():
            issues.append(
                ProposalIssue(
                    "E_NO_RATIONALE",
                    "every proposal needs a rationale: why should this enter the pack?",
                    "rationale",
                )
            )

        validator = {
            "word": self._validate_word,
            "sense": self._validate_sense,
            "example": self._validate_example,
            "rule": self._validate_rule,
            "exception": self._validate_exception,
        }[kind]

        issues.extend(validator(pack, payload, proposal))
        return issues

    # ---- per-kind validators -------------------------------------------
    def _validate_word(
        self, pack: Pack, payload: dict[str, Any], proposal: dict[str, Any]
    ) -> list[ProposalIssue]:
        issues: list[ProposalIssue] = []
        check_lemma_shape(payload.get("lemma"), payload.get("pos"), issues)

        lemma = str(payload.get("lemma", "")).strip()
        pos = payload.get("pos")

        # -- concept binding (the heart of the concept layer) ------------
        concept_id = payload.get("concept")
        if not concept_id:
            issues.append(
                ProposalIssue(
                    "E_NO_CONCEPT",
                    "a word must be linked to a concept from data/concepts.json "
                    "(e.g. --concept noun:book); an unlinked word cannot be translated",
                    "concept",
                )
            )
        else:
            concept = self._concept_map().get(concept_id)
            if concept is None:
                issues.append(
                    ProposalIssue(
                        "E_UNKNOWN_CONCEPT",
                        f"concept {concept_id!r} does not exist in data/concepts.json; "
                        "add the concept first or pick an existing one",
                        "concept",
                    )
                )
            elif concept.get("pos") != pos:
                issues.append(
                    ProposalIssue(
                        "E_CONCEPT_POS",
                        f"concept {concept_id!r} is a {concept.get('pos')}, "
                        f"but the proposal says {pos!r}",
                        "pos",
                    )
                )

        # -- script / orthography ----------------------------------------
        if lemma and not is_script_consistent(pack.script, lemma):
            found = ", ".join(sorted(detect_script(lemma))) or "none"
            issues.append(
                ProposalIssue(
                    "E_SCRIPT_MISMATCH",
                    f"pack {pack.code!r} is written in {pack.script}, "
                    f"but the lemma is in {found}",
                    "lemma",
                )
            )

        translit = str(payload.get("translit", "")).strip()
        if pack.script != "Latin" and not translit:
            issues.append(
                ProposalIssue(
                    "E_TRANSLIT_REQUIRED",
                    f"a {pack.script} lemma needs a Latin transliteration",
                    "translit",
                )
            )
        if translit and not is_script_consistent("Latin", translit):
            issues.append(
                ProposalIssue("E_TRANSLIT_SCRIPT", "transliteration must be written in Latin", "translit")
            )

        # -- gloss / register --------------------------------------------
        if not str(payload.get("gloss_en", "")).strip():
            issues.append(ProposalIssue("E_NO_GLOSS", "a word needs an English gloss", "gloss_en"))
        register = payload.get("register", "neutral")
        if register not in REGISTERS:
            issues.append(
                ProposalIssue("E_REGISTER", f"register must be one of {', '.join(REGISTERS)}", "register")
            )

        # -- duplicates against the live pack ----------------------------
        existing = pack.find_entry(lemma, pos) if lemma else None
        if existing is not None:
            issues.append(
                ProposalIssue(
                    "E_DUPLICATE_LIVE",
                    f"{lemma!r} ({pos}) is already in packs/{pack.code}/lexicon.json "
                    f"as {existing.get('id')}; add a sense instead",
                    "lemma",
                )
            )

        # -- duplicates against other pending proposals ------------------
        for record in self.pending(pack.code):
            other = record["proposal"]
            if other.get("kind") != "word" or other["proposal_id"] == proposal.get("proposal_id"):
                continue
            other_payload = other.get("payload", {})
            if (
                str(other_payload.get("lemma", "")).strip().lower() == lemma.lower()
                and other_payload.get("pos") == pos
            ):
                issues.append(
                    ProposalIssue(
                        "E_DUPLICATE_STAGED",
                        f"{lemma!r} ({pos}) is already staged as {other['proposal_id']}",
                        "lemma",
                    )
                )

        # -- optional inline examples ------------------------------------
        for index, example in enumerate(payload.get("examples", []) or []):
            check_example_shape(example, issues, prefix=f"examples[{index}]")
            issues.extend(self._check_example_provenance(pack, example, f"examples[{index}]"))

        return issues

    def _validate_sense(
        self, pack: Pack, payload: dict[str, Any], proposal: dict[str, Any]
    ) -> list[ProposalIssue]:
        issues: list[ProposalIssue] = []
        lemma = str(payload.get("lemma", "")).strip()
        pos = payload.get("pos")

        entry = pack.find_entry(lemma, pos) if lemma else None
        if entry is None:
            issues.append(
                ProposalIssue(
                    "E_NO_SUCH_WORD",
                    f"{lemma!r} ({pos}) is not in the live lexicon; "
                    "stage and promote the word before adding senses to it",
                    "lemma",
                )
            )
            return issues

        if not str(payload.get("gloss_en", "")).strip():
            issues.append(ProposalIssue("E_NO_GLOSS", "a sense needs an English gloss", "gloss_en"))
        else:
            for sense in entry.get("senses", []):
                if sense.get("gloss_en", "").strip().lower() == str(payload["gloss_en"]).strip().lower():
                    issues.append(
                        ProposalIssue(
                            "E_DUPLICATE_SENSE",
                            f"{entry.get('id')} already has the sense {payload['gloss_en']!r}",
                            "gloss_en",
                        )
                    )

        register = payload.get("register", "neutral")
        if register not in REGISTERS:
            issues.append(
                ProposalIssue("E_REGISTER", f"register must be one of {', '.join(REGISTERS)}", "register")
            )

        for index, example in enumerate(payload.get("examples", []) or []):
            check_example_shape(example, issues, prefix=f"examples[{index}]")
            issues.extend(self._check_example_provenance(pack, example, f"examples[{index}]"))

        return issues

    def _validate_example(
        self, pack: Pack, payload: dict[str, Any], proposal: dict[str, Any]
    ) -> list[ProposalIssue]:
        issues: list[ProposalIssue] = []
        lemma = str(payload.get("lemma", "")).strip()
        pos = payload.get("pos")
        entry = pack.find_entry(lemma, pos) if lemma else None
        if entry is None:
            issues.append(
                ProposalIssue(
                    "E_NO_SUCH_WORD",
                    f"{lemma!r} ({pos}) is not in the live lexicon",
                    "lemma",
                )
            )
            return issues

        sense_id = payload.get("sense_id")
        senses = entry.get("senses", [])
        if sense_id and not any(s.get("id") == sense_id for s in senses):
            issues.append(
                ProposalIssue(
                    "E_NO_SUCH_SENSE",
                    f"{entry.get('id')} has no sense {sense_id!r}",
                    "sense_id",
                )
            )

        check_example_shape(payload, issues, prefix="example")
        issues.extend(self._check_example_provenance(pack, payload, "example"))

        text = str(payload.get("text", "")).strip()
        if text and not is_script_consistent(pack.script, text):
            found = ", ".join(sorted(detect_script(text))) or "none"
            issues.append(
                ProposalIssue(
                    "E_EXAMPLE_SCRIPT",
                    f"pack {pack.code!r} is written in {pack.script}, but the example is in {found}",
                    "text",
                )
            )
        for _, sense in pack.senses():
            for example in sense.get("examples", []):
                if example.get("text", "").strip() == text and text:
                    issues.append(
                        ProposalIssue(
                            "E_DUPLICATE_EXAMPLE",
                            "this example sentence is already in the pack",
                            "text",
                        )
                    )
        return issues

    def _validate_rule(
        self, pack: Pack, payload: dict[str, Any], proposal: dict[str, Any]
    ) -> list[ProposalIssue]:
        issues: list[ProposalIssue] = []
        check_rule_shape(payload, issues)

        scope = payload.get("scope") or {}
        if scope.get("language") and scope["language"] != pack.code:
            issues.append(
                ProposalIssue(
                    "E_RULE_SCOPE_LANGUAGE",
                    f"scope.language {scope['language']!r} does not match pack {pack.code!r}",
                    "scope.language",
                )
            )

        from .hooks import HookError, resolve_hook

        hook = payload.get("test_hook")
        if isinstance(hook, str) and ":" in hook:
            try:
                resolve_hook(hook)
            except HookError as exc:
                issues.append(ProposalIssue("E_HOOK_UNRESOLVED", str(exc), "test_hook"))

        rule_id = payload.get("id")
        if rule_id and pack.find_rule(rule_id) is not None:
            issues.append(
                ProposalIssue(
                    "E_RULE_EXISTS",
                    f"rule {rule_id!r} is already registered in packs/{pack.code}/grammar/rules.json",
                    "id",
                )
            )
        for record in self.pending(pack.code):
            other = record["proposal"]
            if other.get("kind") != "rule" or other["proposal_id"] == proposal.get("proposal_id"):
                continue
            if other.get("payload", {}).get("id") == rule_id:
                issues.append(
                    ProposalIssue(
                        "E_RULE_STAGED",
                        f"rule {rule_id!r} is already staged as {other['proposal_id']}",
                        "id",
                    )
                )

        # A rule must be exercised: run its own hook against its own example.
        if isinstance(hook, str) and ":" in hook and not issues:
            try:
                hook_fn = resolve_hook(hook)
                example = payload.get("example") or {}
                if not hook_fn(payload, example.get("source"), example.get("target")):
                    issues.append(
                        ProposalIssue(
                            "E_HOOK_FAILS_EXAMPLE",
                            f"the rule's own test hook {hook!r} rejects its own example pair",
                            "example",
                        )
                    )
            except Exception:  # pragma: no cover - resolve failure reported above
                pass

        return issues

    def _validate_exception(
        self, pack: Pack, payload: dict[str, Any], proposal: dict[str, Any]
    ) -> list[ProposalIssue]:
        issues: list[ProposalIssue] = []
        exception_id = str(payload.get("id", "")).strip()
        if not exception_id:
            issues.append(ProposalIssue("E_NO_ID", "an exception needs an id", "id"))
        elif not exception_id.startswith(f"{pack.code}.exc."):
            issues.append(
                ProposalIssue(
                    "E_EXCEPTION_ID",
                    f"exception ids must look like '{pack.code}.exc.<name>'",
                    "id",
                )
            )

        rule_id = payload.get("rule")
        known_rules = {r.get("id") for r in pack.rule_list}
        for record in self.pending(pack.code):
            other = record["proposal"]
            if other.get("kind") == "rule":
                known_rules.add(other.get("payload", {}).get("id"))
        if not rule_id:
            issues.append(ProposalIssue("E_NO_RULE", "an exception must name the rule it qualifies", "rule"))
        elif rule_id not in known_rules:
            issues.append(
                ProposalIssue(
                    "E_UNKNOWN_RULE",
                    f"rule {rule_id!r} is not in the registry (live or staged); "
                    "register the rule first",
                    "rule",
                )
            )

        if not str(payload.get("statement", "")).strip():
            issues.append(
                ProposalIssue("E_NO_STATEMENT", "an exception needs a statement of what it changes", "statement")
            )

        existing_ids = {e.get("id") for e in pack.exception_list}
        if exception_id and exception_id in existing_ids:
            issues.append(
                ProposalIssue("E_EXCEPTION_EXISTS", f"exception {exception_id!r} already exists", "id")
            )

        if "example" in payload:
            example = payload["example"]
            if not isinstance(example, dict) or not str(example.get("source", "")).strip():
                issues.append(
                    ProposalIssue("E_EXAMPLE_SHAPE", "exception example needs a non-empty source", "example")
                )

        return issues

    def _check_example_provenance(
        self, pack: Pack, example: dict[str, Any], prefix: str
    ) -> list[ProposalIssue]:
        """An example claimed to come from the pack must actually be in it.

        This is how "no fabricated vocabulary" is enforced: a proposal may add a
        *new* sentence only when it marks it ``source: "proposal"``. Anything
        marked ``source: "pack"`` is checked against the live lexicon.
        """

        if not isinstance(example, dict):
            return []
        if example.get("source") != "pack":
            return []
        text = str(example.get("text", "")).strip()
        if not text:
            return []
        for _, sense in pack.senses():
            for known in sense.get("examples", []):
                if known.get("text", "").strip() == text:
                    return []
        return [
            ProposalIssue(
                "E_EXAMPLE_NOT_IN_PACK",
                f"{prefix}: claims source 'pack' but this sentence is not in the live pack; "
                "mark it source 'proposal' if you are proposing new material",
                f"{prefix}.source",
            )
        ]

    # -- staging ---------------------------------------------------------
    def stage(
        self,
        pack: str,
        kind: str,
        payload: dict[str, Any],
        rationale: str = "",
        submitted_by: str | None = None,
    ) -> StagingResult:
        """Validate and stage one proposal. Never writes to a live pack."""

        proposal = self.build_proposal(pack, kind, payload, rationale, submitted_by)
        pid = proposal["proposal_id"]

        # Already promoted? Then staging again is a no-op.
        if self.log.has(pid, "promoted"):
            return StagingResult("already_promoted", proposal, [], None)

        target = self._staging(pack) / f"{pid}.json"
        if target.exists():
            return StagingResult("already_staged", proposal, [], str(target))

        issues = self.validate_proposal(proposal)
        if issues:
            return self._reject(proposal, issues)

        write_json(target, proposal)
        self.log.append(
            {
                "event": "staged",
                "proposal_id": pid,
                "pack": pack,
                "kind": kind,
                "module": proposal["module"],
                "summary": record_summary(kind, payload),
                "by": proposal["submitted_by"],
                "why": proposal["rationale"],
                "target": str(target.relative_to(self.root)),
            }
        )
        return StagingResult("staged", proposal, [], str(target))

    def _reject(self, proposal: dict[str, Any], issues: list[ProposalIssue]) -> StagingResult:
        code = proposal["pack"]
        pid = proposal["proposal_id"]
        rejected_dir = self._rejected(code)
        record = dict(proposal)
        record["rejection"] = {
            "at": utcnow(),
            "by": proposal.get("submitted_by", self.actor),
            "reasons": [i.to_dict() for i in issues],
        }
        path = write_json(rejected_dir / f"{pid}.json", record)
        self.log.append(
            {
                "event": "rejected",
                "proposal_id": pid,
                "pack": code,
                "kind": proposal["kind"],
                "module": proposal["module"],
                "summary": record_summary(proposal["kind"], proposal["payload"]),
                "by": proposal.get("submitted_by", self.actor),
                "why": proposal.get("rationale", ""),
                "reason": "; ".join(f"{i.code}: {i.message}" for i in issues),
                "reasons": [i.to_dict() for i in issues],
                "target": str(path.relative_to(self.root)),
            }
        )
        return StagingResult("rejected", proposal, issues, str(path))

    def stage_file(self, path: str | os.PathLike[str]) -> list[StagingResult]:
        """Stage every proposal in a JSON file.

        The file may be a list of proposals, ``{"proposals": [...]}``, or a
        single proposal object. Each entry is ``{pack, kind, payload,
        rationale?, submitted_by?}``.
        """

        payload = read_json(path, default=None)
        if payload is None:
            raise FileNotFoundError(f"no such file: {path}")
        if isinstance(payload, dict) and "proposals" in payload:
            entries = payload["proposals"]
        elif isinstance(payload, dict):
            entries = [payload]
        elif isinstance(payload, list):
            entries = payload
        else:
            raise ValueError(f"{path}: expected a list, an object, or {{'proposals': [...]}}")

        results: list[StagingResult] = []
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError(f"{path}: every proposal must be an object")
            if "payload" in entry:
                results.append(
                    self.stage(
                        pack=entry.get("pack", ""),
                        kind=entry.get("kind", ""),
                        payload=entry["payload"],
                        rationale=entry.get("rationale", ""),
                        submitted_by=entry.get("submitted_by"),
                    )
                )
            else:
                # Accept a bare payload with kind/pack at the top level too.
                body = {k: v for k, v in entry.items() if k not in ("pack", "kind", "rationale", "submitted_by")}
                results.append(
                    self.stage(
                        pack=entry.get("pack", ""),
                        kind=entry.get("kind", ""),
                        payload=body,
                        rationale=entry.get("rationale", ""),
                        submitted_by=entry.get("submitted_by"),
                    )
                )
        return results

    # -- inspection ------------------------------------------------------
    def pending(self, pack: str | None = None) -> list[dict[str, Any]]:
        """Proposals waiting in ``staging/*.json`` (not rejected, not promoted)."""

        codes = [pack] if pack else sorted(
            p.name for p in (self.root / "packs").iterdir() if p.is_dir()
        )
        out: list[dict[str, Any]] = []
        for code in codes:
            staging = self._staging(code)
            if not staging.is_dir():
                continue
            for path in sorted(staging.glob("*.json")):
                proposal = read_json(path, default=None)
                if not isinstance(proposal, dict) or "proposal_id" not in proposal:
                    continue
                out.append({"proposal": proposal, "path": str(path)})
        out.sort(key=lambda r: (r["proposal"]["pack"], r["proposal"]["proposal_id"]))
        return out

    def rejected(self, pack: str | None = None) -> list[dict[str, Any]]:
        codes = [pack] if pack else sorted(
            p.name for p in (self.root / "packs").iterdir() if p.is_dir()
        )
        out: list[dict[str, Any]] = []
        for code in codes:
            directory = self._rejected(code)
            if not directory.is_dir():
                continue
            for path in sorted(directory.glob("*.json")):
                proposal = read_json(path, default=None)
                if isinstance(proposal, dict):
                    out.append({"proposal": proposal, "path": str(path)})
        return out

    # -- promotion -------------------------------------------------------
    def promote(
        self,
        pack: str | None = None,
        proposal_ids: Iterable[str] | None = None,
        dry_run: bool = False,
        by: str | None = None,
        why: str = "",
    ) -> PromotionResult:
        """Validate (again) and write staged proposals into the live pack.

        Promotion is atomic per pack: the lexicon and grammar files are built in
        memory and only written once everything validated, so a single bad
        proposal cannot leave a half-applied pack behind.
        """

        actor = by or self.actor
        wanted = set(proposal_ids) if proposal_ids else None
        result = PromotionResult(dry_run=dry_run)

        pending = self.pending(pack)
        if wanted is not None:
            pending = [r for r in pending if r["proposal"]["proposal_id"] in wanted]
        if not pending:
            return result

        # Group by pack so each pack is written exactly once.
        by_pack: dict[str, list[dict[str, Any]]] = {}
        for record in pending:
            by_pack.setdefault(record["proposal"]["pack"], []).append(record)

        for code, records in sorted(by_pack.items()):
            records.sort(key=lambda r: PROMOTION_ORDER.index(r["proposal"]["kind"]))
            live = load_pack(code, root=self.root / "packs")
            applied: list[dict[str, Any]] = []
            touched: set[str] = set()

            for record in records:
                proposal = record["proposal"]
                pid = proposal["proposal_id"]

                if self.log.has(pid, "promoted"):
                    result.skipped.append(pid)
                    continue

                issues = self.validate_proposal(proposal)
                if issues:
                    result.failed.append({"proposal_id": pid, "issues": [i.to_dict() for i in issues]})
                    continue

                try:
                    target_file = self._apply(live, proposal)
                except _PromotionError as exc:
                    result.failed.append(
                        {"proposal_id": pid, "issues": [{"code": exc.code, "message": str(exc), "field": ""}]}
                    )
                    continue

                applied.append(proposal)
                touched.add(target_file)
                result.promoted.append(pid)

            if dry_run or not applied:
                continue

            # -- write live files exactly once ---------------------------
            written: list[str] = []
            if any(k in ("word", "sense", "example") for k in (p["kind"] for p in applied)):
                written.append(str(live.save_lexicon().relative_to(self.root)))
            if any(p["kind"] == "rule" for p in applied):
                written.append(str(live.save_rules().relative_to(self.root)))
            if any(p["kind"] == "exception" for p in applied):
                written.append(str(live.save_exceptions().relative_to(self.root)))
            result.files.extend(written)

            self._invalidate(code)

            # -- audit + archive ----------------------------------------
            for proposal in applied:
                pid = proposal["proposal_id"]
                staging_file = self._staging(code) / f"{pid}.json"
                archive = self._promoted_dir(code) / f"{pid}.json"
                if staging_file.exists():
                    write_json(archive, proposal)
                    staging_file.unlink()
                self.log.append(
                    {
                        "event": "promoted",
                        "proposal_id": pid,
                        "pack": code,
                        "kind": proposal["kind"],
                        "module": proposal["module"],
                        "summary": record_summary(proposal["kind"], proposal["payload"]),
                        "by": actor,
                        "submitted_by": proposal.get("submitted_by"),
                        "why": why.strip() or proposal.get("rationale", ""),
                        "rationale": proposal.get("rationale", ""),
                        "target": _target_file(proposal["kind"], code),
                    }
                )

        return result

    def _apply(self, pack: Pack, proposal: dict[str, Any]) -> str:
        kind = proposal["kind"]
        payload = proposal["payload"]
        provenance = {
            "origin": "learning",
            "proposal_id": proposal["proposal_id"],
            "added_by": proposal.get("submitted_by", self.actor),
            "added_at": utcnow(),
            "rationale": proposal.get("rationale", ""),
        }

        if kind == "word":
            return self._apply_word(pack, payload, provenance)
        if kind == "sense":
            return self._apply_sense(pack, payload, provenance)
        if kind == "example":
            return self._apply_example(pack, payload)
        if kind == "rule":
            return self._apply_rule(pack, payload, provenance)
        if kind == "exception":
            return self._apply_exception(pack, payload, provenance)
        raise _PromotionError("E_KIND", f"cannot promote kind {kind!r}")

    def _apply_word(self, pack: Pack, payload: dict[str, Any], provenance: dict[str, Any]) -> str:
        lemma = str(payload["lemma"]).strip()
        pos = payload["pos"]
        if pack.find_entry(lemma, pos) is not None:  # belt and braces
            raise _PromotionError("E_DUPLICATE_LIVE", f"{lemma!r} ({pos}) already exists")

        concept_tail = str(payload["concept"]).split(":", 1)[-1]
        base_id = f"{pack.code}.{pos}.{_slug(concept_tail)}"
        entry_id = base_id
        suffix = 2
        existing_ids = {e.get("id") for e in pack.entries}
        while entry_id in existing_ids:
            entry_id = f"{base_id}_{suffix}"
            suffix += 1

        sense_id = f"{entry_id}.s1"
        examples = []
        for example in payload.get("examples", []) or []:
            examples.append(
                {
                    "text": example["text"].strip(),
                    "translation_en": example["translation_en"].strip(),
                    "source": example.get("source", "proposal"),
                }
            )

        entry = {
            "id": entry_id,
            "lemma": lemma,
            "pos": pos,
            "concept": payload["concept"],
            "script": pack.script,
            "translit": str(payload.get("translit", "")).strip(),
            "register": payload.get("register", "neutral"),
            "senses": [
                {
                    "id": sense_id,
                    "gloss_en": str(payload.get("gloss_en", "")).strip(),
                    "register": payload.get("register", "neutral"),
                    "examples": examples,
                }
            ],
            "provenance": provenance,
        }
        pack.entries.append(entry)
        return _target_file("word", pack.code)

    def _apply_sense(self, pack: Pack, payload: dict[str, Any], provenance: dict[str, Any]) -> str:
        entry = pack.find_entry(str(payload["lemma"]).strip(), payload["pos"])
        if entry is None:
            raise _PromotionError("E_NO_SUCH_WORD", f"{payload['lemma']!r} is not in the lexicon")
        number = len(entry.get("senses", [])) + 1
        sense = {
            "id": f"{entry['id']}.s{number}",
            "gloss_en": str(payload["gloss_en"]).strip(),
            "register": payload.get("register", "neutral"),
            "examples": [
                {
                    "text": example["text"].strip(),
                    "translation_en": example["translation_en"].strip(),
                    "source": example.get("source", "proposal"),
                }
                for example in payload.get("examples", []) or []
            ],
            "provenance": provenance,
        }
        entry.setdefault("senses", []).append(sense)
        return _target_file("sense", pack.code)

    def _apply_example(self, pack: Pack, payload: dict[str, Any]) -> str:
        entry = pack.find_entry(str(payload["lemma"]).strip(), payload["pos"])
        if entry is None:
            raise _PromotionError("E_NO_SUCH_WORD", f"{payload['lemma']!r} is not in the lexicon")
        sense_id = payload.get("sense_id")
        target_sense = None
        for sense in entry.get("senses", []):
            if sense_id is None or sense.get("id") == sense_id:
                target_sense = sense
                break
        if target_sense is None:
            raise _PromotionError("E_NO_SUCH_SENSE", f"no sense {sense_id!r} on {entry['id']}")
        target_sense.setdefault("examples", []).append(
            {
                "text": payload["text"].strip(),
                "translation_en": payload["translation_en"].strip(),
                "source": payload.get("source", "proposal"),
            }
        )
        return _target_file("example", pack.code)

    def _apply_rule(self, pack: Pack, payload: dict[str, Any], provenance: dict[str, Any]) -> str:
        from .rules import Rule, RuleValidationError

        # Rule.from_payload runs the same checks the registry uses, so the two
        # paths cannot drift apart.
        try:
            rule = Rule.from_payload(payload, provenance=provenance)
        except RuleValidationError as exc:
            raise _PromotionError("E_RULE_INVALID", "; ".join(exc.problems)) from exc

        if pack.find_rule(rule.id) is not None:
            raise _PromotionError("E_RULE_EXISTS", f"rule {rule.id!r} is already registered")
        pack.rule_list.append(rule.to_dict())
        return _target_file("rule", pack.code)

    def _apply_exception(self, pack: Pack, payload: dict[str, Any], provenance: dict[str, Any]) -> str:
        exception = {
            "id": payload["id"],
            "rule": payload["rule"],
            "scope": payload.get("scope", {"language": pack.code, "module": _module_of_rule(pack, payload["rule"])}),
            "statement": payload["statement"],
            "example": payload.get("example", {}),
            "provenance": provenance,
        }
        pack.exception_list.append(exception)
        return _target_file("exception", pack.code)


class _PromotionError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def _slug(text: str) -> str:
    out = []
    for ch in text.lower():
        if ch.isalnum():
            out.append(ch)
        elif out and out[-1] != "_":
            out.append("_")
    return "".join(out).strip("_")


def _target_file(kind: str, code: str) -> str:
    if kind in ("word", "sense", "example"):
        return f"packs/{code}/lexicon.json"
    if kind == "rule":
        return f"packs/{code}/grammar/rules.json"
    return f"packs/{code}/grammar/exceptions.json"


def _module_of_rule(pack: Pack, rule_id: str) -> str:
    rule = pack.find_rule(rule_id)
    if rule:
        return (rule.get("scope") or {}).get("module", "general")
    parts = rule_id.split(".")
    return parts[1] if len(parts) > 1 else "general"
