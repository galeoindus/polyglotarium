#!/usr/bin/env python3
"""cm_triage.py — classify an error/log and print the next diagnostic commands.

The Python twin of tools/rust/src/bin/cm_triage.rs. Heuristic front-end to
references/core/error-message-decoder.md and debugging-playbook.md: it narrows
the search, it does not replace reading the message.

Usage
  python3 cm_triage.py error.txt
  some-command 2>&1 | python3 cm_triage.py -
  python3 cm_triage.py error.txt --json

Exit codes: 0 ok, 1 empty input, 2 IO error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CATEGORIES: list[dict] = [
    {
        "name": "dependency / resolution",
        "why": "The code was never compiled, so the code is not the suspect yet.",
        "signals": [
            "could not resolve", "no matching version", "unable to find package",
            "cannot find module", "modulenotfound", "package not found",
            "missing go.sum", "failed to select a version", "nu1101",
            "could not find a version that satisfies", "peer dependency",
            "unable to satisfy", "could not find compatible versions",
        ],
        "next": [
            "Check the lockfile is committed and consistent with the manifest.",
            "Clean install from the lockfile: npm ci / pip install -r / cargo build --locked.",
            "Check registry reachability and proxy vars (HTTP_PROXY, HTTPS_PROXY, NO_PROXY).",
            "Find duplicates: pipdeptree / npm ls <pkg> / cargo tree -d / mvn dependency:tree.",
        ],
    },
    {
        "name": "toolchain / version mismatch",
        "why": "A version mismatch explains a large share of 'works on my machine'.",
        "signals": [
            "unsupported class file", "unsupportedclassversion", "invalid syntax",
            "requires python", 'engine "node"', "this version of the jvm",
            "target framework", "linker 'cc' not found", "gcc: not found",
            "no such file or directory: 'cc'", "msb3644",
        ],
        "next": [
            "Print the real versions: python --version / node -v / java -version / rustc --version.",
            "Read the project's pin (.nvmrc, .python-version, rust-toolchain.toml, global.json).",
            "Switch to the pinned toolchain, then rebuild from clean.",
        ],
    },
    {
        "name": "compile / type error",
        "why": "The compiler already localised it; the work is reading, not searching.",
        "signals": [
            "error[e0", "typeerror", "cannot find name", "is not assignable",
            "undefined reference", "undeclared", "no overload matches",
            "cannot borrow", "does not live long enough", "incompatible types",
            "unresolved reference", "expected `", "mismatched types",
        ],
        "next": [
            "Read the FIRST error only — the rest are usually cascade.",
            "Open the file and line named in the first error, not the last.",
            "For linker errors, the first undefined symbol is the cause (missing -l or source).",
            "Check the types on both sides of the failing expression before changing anything.",
        ],
    },
    {
        "name": "runtime: null / undefined",
        "why": "The crash is at the use site; the defect is at the source.",
        "signals": [
            "nullpointerexception", "nonetype", "cannot read propert", "undefined is not",
            "nil pointer", "null reference", "attempt to index a nil", "is not a function",
            "undefined method", "no method", "unexpectedly found nil",
            "null check operator", "option::unwrap",
        ],
        "next": [
            "Find who was supposed to provide the value, not the line that dereferenced it.",
            "Print the value at the boundary where it enters the program.",
            "Add an explicit absence check in the producer, not a default in the consumer.",
        ],
    },
    {
        "name": "runtime: memory / bounds",
        "why": "Memory defects are silent until a sanitizer names the site.",
        "signals": [
            "segmentation fault", "sigsegv", "out of memory", "outofmemory",
            "index out of range", "indexerror", "buffer overflow", "stack smashing",
            "use after free", "double free", "invalid pointer", "killed",
            "addresssanitizer", "undefinedbehaviorsanitizer", "stack overflow",
        ],
        "next": [
            "Rebuild with -g -fsanitize=address,undefined (or valgrind) and reproduce.",
            "For a bare 'Killed', check dmesg | tail — that is the OOM killer.",
            "Check the size arithmetic for overflow before blaming the allocation.",
        ],
    },
    {
        "name": "concurrency",
        "why": "Concurrency bugs need a stack of every participant, not just the reporter.",
        "signals": [
            "deadlock", "data race", "race detected", "concurrent modification",
            "all goroutines are asleep", "threadsanitizer", "database is locked",
            "concurrent map writes", "lock wait timeout", "deadlock detected",
            "collection was modified",
        ],
        "next": [
            "Dump every thread: jstack, py-spy dump, dotnet-stack, kill -QUIT (Go), gdb -p.",
            "Look for two parties each waiting on what the other holds — that is the ordering.",
            "Stress it (1000 iterations, 8+ workers) so the failure rate is measurable.",
        ],
    },
    {
        "name": "network / timeout / permission",
        "why": "Usually outside the code; changing code hides it instead of fixing it.",
        "signals": [
            "econnrefused", "etimedout", "timed out", "connection reset", "certificate",
            "ssl", "tls", "permission denied", "eacces", "403", "401", "502", "503",
            "too many connections", "getaddrinfo", "proxy", "unauthorized",
        ],
        "next": [
            "Identify WHICH timeout fired (connect, read, pool, gateway) by setting each explicitly.",
            "Test the hop directly: curl -v, openssl s_client, dig, ss -tpn.",
            "Check credentials and scopes before changing code — an expired token is not a bug.",
        ],
    },
    {
        "name": "test failure",
        "why": "A failing test is the cheapest bug report: it already has an input.",
        "signals": [
            "assertionerror", "assertion failed", "tests failed", "failures:",
            "failing", "test failed", "assert_eq", "expected: ", "left:",
        ],
        "next": [
            "Run only the failing test at maximum verbosity (-vvv / --testdox / --nocapture).",
            "Print the assertion's inputs from inside the test and reproduce them by hand.",
            "Decide whether the test or the code is wrong by reading the test's name.",
        ],
    },
    {
        "name": "configuration / environment",
        "why": "Configuration defects look like code defects and are fixed in another file.",
        "signals": [
            "environment variable", "not set", "missing required", "invalid configuration",
            "no such file or directory", "enoent", "cannot open file", "parse error",
            "unexpected token '<'", "unbound variable", "keyerror",
        ],
        "next": [
            "Diff the environment: env | sort on both sides, especially PATH, LANG, TZ, proxy vars.",
            "Check the working directory — most 'no such file' errors are a relative path.",
            "Validate the config file against the schema the app expects.",
        ],
    },
]

FILE_LINE = re.compile(r"(?<![\w/])([\w./\\-]*[\w-]\.[A-Za-z0-9]+):(\d{1,6})\b")
# Python tracebacks say: File "src/app.py", line 12
TRACEBACK_LINE = re.compile(r'File "([^"]+)", line (\d{1,6})')
# Rust / some compilers say: --> src/main.rs:3:9
ARROW_LINE = re.compile(r"-->\s+(\S+\.\w+):(\d{1,6})")


def read_input(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8", errors="replace")


def main() -> int:
    ap = argparse.ArgumentParser(description="Classify an error message or log.")
    ap.add_argument("path", help="file, or - for stdin")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    try:
        text = read_input(args.path)
    except OSError as exc:
        print(f"cm_triage: {exc}", file=sys.stderr)
        return 2

    if not text.strip():
        print("cm_triage: input is empty", file=sys.stderr)
        return 1

    lower = text.lower()
    scored = []
    for cat in CATEGORIES:
        hits = [s for s in cat["signals"] if s in lower]
        if hits:
            scored.append((len(hits), cat, hits))
    scored.sort(key=lambda t: -t[0])

    refs: list[str] = []
    for pattern in (FILE_LINE, TRACEBACK_LINE, ARROW_LINE):
        for match in pattern.finditer(text):
            entry = f"{match.group(1)}:{match.group(2)}"
            if entry not in refs and len(refs) < 25:
                refs.append(entry)

    first_line = next((l.strip() for l in text.splitlines() if l.strip()), "")

    if args.json:
        print(json.dumps({
            "first_line": first_line[:300],
            "primary_category": scored[0][1]["name"] if scored else None,
            "categories": [{"name": c["name"], "score": n, "hits": h} for n, c, h in scored[:3]],
            "next_steps": scored[0][1]["next"] if scored else [],
            "file_references": refs,
        }, indent=2))
        return 0

    print("# Error triage")
    print()
    print(f"**First line:** `{first_line[:300]}`")
    print()

    if not scored:
        print("**Category:** unrecognised — fall back to the method, not a guess.")
        print()
        print("1. Reproduce the exact case; capture the full error text.")
        print("2. Shrink it to the smallest input that still fails.")
        print("3. Print the values you assume are true, at the boundary.")
        print("4. Read references/core/debugging-playbook.md section 3.")
    else:
        _, cat, hits = scored[0]
        print(f"**Category:** {cat['name']}")
        print()
        print(f"_{cat['why']}_")
        print()
        print("## Next commands")
        print()
        for i, step in enumerate(cat["next"], 1):
            print(f"{i}. {step}")
        if len(scored) > 1:
            print()
            print("Also possible:")
            for n, other, _ in scored[1:4]:
                print(f"- {other['name']} ({n} signals matched)")

    print()
    print("## File references found")
    print()
    if refs:
        for r in refs:
            print(f"- `{r}`")
        print()
        print("Start at the first reference in YOUR code, not the framework's.")
    else:
        print("_none — the message carries no file:line, so reproduce it first_")

    if scored:
        print()
        print("## Signals")
        print()
        for n, cat, hits in scored[:3]:
            print(f"- {cat['name']} ({n}): {', '.join(hits[:8])}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
