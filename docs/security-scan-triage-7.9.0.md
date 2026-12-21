# Security scan triage — 7.9.0

## Scope

The repository's built-in Sutra scan was run by `python3 tools/check.py` after the final source changes. It reported 178 heuristic findings: 4 medium, 174 low and 0 high. A scanner severity is a prioritisation signal, not proof that a vulnerability is reachable.

## Medium findings reviewed

| Match | Context | Triage | Reason |
|---|---|---|---|
| `open_without_encoding` in `tools/build_site.py` (two matches) | Embedded service-worker JavaScript calls the browser Cache Storage API `caches.open(CACHE)`. | False positive | This is not Python's built-in `open()` and has no text-file encoding parameter. The source is a JavaScript string emitted into the service worker. |
| `loose_equality` in `tools/sutra.js` (two matches) | Sutra's documented operator set and parser regular expression include `==` and `!=`. | False positive for this match | These tokens are part of Sutra's rule-language grammar and are parsed as text. They are not JavaScript equality comparisons between runtime values. |

These four medium matches were reviewed in context and are not confirmed vulnerabilities. They remain visible in the raw scan so that the heuristic's limitations are not hidden.

## Low findings

The scan also reports 174 low-severity heuristic matches. Examples include a large site-builder file, broad exception handlers in defensive file readers, intentional CLI build output, and `var` declarations in the browser rule engine. These were not all individually adjudicated in this pass. Do not treat the low count as a confirmed defect count or as a clean bill of health.

## What this scan does not establish

- No high-severity pattern was reported by this rule set; this does not prove there are no high-impact vulnerabilities.
- The scan is not a dependency audit, dynamic test, penetration test, OS sandbox assessment or formal verification.
- The agent runtime still launches child processes with the host process's operating-system identity and ambient permissions. Workspace path guards are not an OS-level sandbox.
- Secret detection and redaction are heuristic and can miss unknown formats.

## Required follow-up

Review remaining low findings in context, add targeted regression tests for confirmed defects, and run dependency/security tooling appropriate to the deployment environment. Preserve the raw scanner output alongside any future triage decisions.
