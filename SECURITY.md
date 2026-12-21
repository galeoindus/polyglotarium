# Security policy

## What this repository is

A static site, a set of written references, a small agent runtime, and
command-line tools that read untrusted input: source trees, archives and
Android packages. There is no server, no database, no user accounts, no cookies
and no analytics. The published site is plain HTML generated at build time.

There are two surfaces worth attention:

1. **The tools** — `cm_unpack`, `cm_apk`, `cm_scan`, `cm_triage`, `sutra` and
   the Rust binaries all parse files you point them at.
2. **The runtime** — `polyglotarium/` can read and write files and run
   commands inside a workspace you nominate. It is not an operating-system
   sandbox; see [the trust model](docs/trust-model.md) before enabling command
   execution.

## Supported versions

| Version | Supported |
| ------- | --------- |
| 7.8.x   | Yes — current line |
| 7.7.x   | Security fixes only |
| 7.6.x and earlier | No |
| 6.x and earlier | No — removed from this repository |

Only the current line receives fixes. Older release lines were a different
product (a multilingual pack library and a translation engine) and no longer
exist here.

## Reporting a vulnerability

Open a private report through **Security → Advisories → Report a vulnerability**
on this repository. Do not open a public issue for something exploitable, and
do not paste a working exploit into a discussion thread.

Please include:

- the tool or module and the version (`cat VERSION`);
- the exact command you ran, and the mode if it is the runtime;
- the smallest input that reproduces it — a trimmed archive, APK or file;
- what happened, and what you expected instead;
- your platform and Python or Node version, if it matters.

What to expect:

- acknowledgement within three working days;
- an assessment — accepted, needs more information, or out of scope — within ten
  working days;
- for an accepted report, a fix or a documented mitigation in the next patch
  release, with credit in the release notes unless you ask otherwise;
- if the report is out of scope, a short explanation of why, not silence.

Please give us 90 days before publishing details of an accepted issue, or
sooner if a fix has already shipped.

## In scope

- A crafted archive or APK that makes a tool escape its output directory, write
  outside it, follow a symlink out of the tree, or exhaust memory or disk.
- A rule file, playbook or generated page that executes something rather than
  matching or displaying text.
- A path in the runtime that reads or writes outside the workspace it was given,
  or that exposes credentials the tool was not asked to touch.
- A way to make the runtime run a command, or reach a network endpoint, that the
  configured permission mode should have refused.
- Anything in the build or CI that would let a pull request publish unintended
  content to the live site or to a release.

## Out of scope

- A Sutra rule that misses a defect, or one that fires on harmless code. That is
  a quality issue — open a normal issue with the line that fooled it.
- A reference that is out of date with a newer language or tool release.
- Findings from a generic scanner that do not apply to the code in question;
  the project runs its own scanner and triages what it reports.
- The known, documented limits of the runtime: child processes inherit the
  user's permissions, secret redaction is heuristic, and path checks are not
  atomic. These are described in [the trust model](docs/trust-model.md).

## How this project checks itself

Every release runs the unit tests, a syntax pass over all Python and JavaScript,
the pack and grammar checks in `tools/check.py`, and a defect scan of the tree.
What that covers, the measured scan counts and the triage of high-severity
findings are recorded in [the security review record](docs/security-audit.md).
Those checks are not a security audit and are not presented as one.

## Running the tools safely

Treat every archive as hostile until it has been unpacked somewhere disposable.
`cm_unpack` refuses path traversal and absolute paths, but run it in a container
or a throwaway directory anyway, and never as a privileged user.

For the runtime, start in `--mode plan` (read-only), keep the workspace narrow,
leave `run_command` disabled unless you need it, and read the trust model first.
