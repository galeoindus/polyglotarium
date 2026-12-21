# Security policy

## What this repository is

A static site, a set of written references, and small command-line tools that
read untrusted input: source trees, archives and Android packages. There is no
server, no database, no user accounts, no cookies and no analytics. The site is
plain HTML generated at build time.

The real surface is therefore the **tools**: `cm_unpack`, `cm_apk`, `cm_scan`,
`cm_triage` and the Rust binaries all parse files you point them at.

## Supported versions

| Version | Supported |
| ------- | --------- |
| 7.1.x   | Yes       |
| 7.0.x   | No        |
| 6.0.x and earlier | No — removed from this repository |

Older release lines were a different product (a multilingual pack library and a
translation engine) and no longer exist here. Only the current line is patched.

## Reporting a vulnerability

Open a private report through **Security → Advisories → Report a vulnerability**
on this repository. Do not open a public issue for something exploitable.

Please include: the tool and version, the exact command, the input that triggers
it (a minimal file if you can), and what you expected instead.

What to expect:

- acknowledgement within three working days;
- an assessment — accepted, needs more information, or out of scope — within ten;
- a fix or a documented mitigation in the next patch release if accepted, with
  credit in the release notes unless you ask otherwise.

## In scope

- A crafted archive or APK that makes a tool escape its output directory, write
  outside it, follow a symlink out of the tree, or exhaust memory or disk.
- A rule file that executes something rather than matching text.
- Anything in the build that would let a pull request publish unintended content
  to the live site.

## Out of scope

- A Sutra rule that misses a defect, or one that fires on harmless code. That is
  a quality issue — open a normal issue, and include the line that fooled it.
- A reference that is out of date with a newer language or tool release.
- Findings from a generic scanner that do not apply to the code in question.

## Running the tools safely

Treat every archive as hostile until it has been unpacked somewhere disposable.
`cm_unpack` is written to refuse path traversal and absolute paths, but run it in
a container or a throwaway directory anyway, and never as a privileged user.
