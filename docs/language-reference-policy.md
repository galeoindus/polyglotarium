# Language reference verification policy

## Purpose

The 60 language pages are practical engineering guides. They combine stable language concepts with fast-changing toolchains, runtimes and ecosystems. This policy prevents an old command or implementation detail from being presented as a timeless language guarantee.

## Source hierarchy

1. Normative language specification or standards body, where one exists.
2. Official language project documentation and standard-library reference.
3. Official vendor documentation for the implementation in use (for example, a compiler, runtime, SDK or database).
4. Official package/tool documentation for third-party build, test, lint and profiling tools.
5. Secondary material only for context, never to override primary evidence.

Each language guide now has a **Primary sources and version checks** section with authoritative starting points. Release 7.10.0 also includes [`seven-language-claim-audit-7.10.0.md`](seven-language-claim-audit-7.10.0.html), which maps the version-sensitive poster/snapshot claims in the first seven principal references to official evidence. A link alone is not evidence that every tool command or third-party package recommendation has been executed.

## Required review record

For each review, record: language page; reviewer; review date; compiler/runtime and exact version; OS/architecture where relevant; source URL; section or claim checked; command/API tested; result; and unresolved caveats. Do not record a version as checked unless it was observed from the target project or official release material.

## Editorial checklist

- Separate specification guarantees from implementation-specific behaviour.
- Verify commands and flags with the exact installed tool's `--help` or versioned manual.
- Verify APIs and signatures against the installed version, not a latest-docs page alone.
- Check deprecations, support windows, platform differences and security advisories.
- Prefer runnable minimal examples; state prerequisites and expected output.
- Avoid blanket claims such as “thread-safe”, “zero-cost”, “memory-safe” or “secure” without naming the conditions.
- Keep code examples internally consistent and avoid commands that overwrite data or publish packages unless clearly labelled.
- Regenerate `ALL-LANGUAGES.md` after edits; never edit the generated bundle directly.

## Status semantics

- **Structure checked**: required sections and source entry points exist.
- **Version checked**: named version-sensitive claims were checked against primary sources for a recorded version/date.
- **Example tested**: the example was executed in a recorded environment.
- **Editorial complete**: the full page was reviewed, claims triaged and remaining caveats recorded.

These statuses are independent. Passing `tools/audit_language_refs.py` establishes only structural checks and source-link presence. It does not certify factual accuracy or security.
