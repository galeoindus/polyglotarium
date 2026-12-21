# Studying and Cloning a Codebase

Two jobs that look alike and are not: **understanding** someone's project, and **cloning** its behaviour in new code. Both fail the same way — reading files at random — so both use a map first.

## Part 1 — Understand, in the right order

### The 90-minute map

Work outside-in. Each step is cheaper than the next and eliminates work.

**0–10 min · Shape.** Inventory (`zip-and-repo-forensics.md`, Part 2): languages, kind, entry point, build/run, tests, dependencies. `cm_scan.py` prints this.

**10–25 min · Boundaries.** Find the edges of the system: HTTP routes / CLI commands / message consumers / exported public API. This is what the program *promises*. Grep for the framework's registration idiom.

```bash
rg -n '@(app|router|bp)\.(get|post|put|delete)|app\.(get|post)\(|#\[(get|post)|func .*Handler|public function ' .
rg -n 'route|endpoint|handler|controller' --type-add 'src:*.{py,js,ts,go,rs,java,kt,rb,php}' -tsrc -l | head -30
```

**25–40 min · Data.** The schema or the domain types are the spine of the program. Read the models, migrations, or `struct`/`class`/`interface` definitions. Then find where they are read and written.

**40–60 min · The main path.** Follow one real request or command end to end, writing the call chain on paper: route → handler → service → repository → DB → response. One complete path teaches more than twenty files read in isolation.

**60–75 min · Tests as specification.** Tests name the behaviour and the edge cases. Read the test names first (`rg -n 'def test_|it\(|describe\(|func Test' .`), then the assertions of the ones that touch your path. This is the fastest way to learn the intended semantics, including the ones the docs forgot.

**75–90 min · History and hot spots.** `git log --oneline -20`, then `git log --format=%s | sort | uniq -c | sort -rn | head` (what gets changed most = where the risk lives), and `git log --all --oneline -- <file>` for the file you will touch.

Write the map down as you go. A map you keep in your head is a map you lose.

### Reading techniques that pay

| Technique | Use it for |
|---|---|
| Call chain from the entry point | understanding flow |
| Callers of a function (`rg -n 'func_name\('`) | understanding *why* it exists |
| Tests of a module | understanding the contract |
| Git blame on a suspicious line | understanding intent and constraints |
| The type definitions / schema | understanding what the data really is |
| Configuration and env defaults | understanding real behaviour in production |
| Error strings (`rg -n 'throw\|raise\|Error\('`) | understanding what can go wrong |
| Log statements | understanding what the author was debugging |

### Questions to answer before you change anything

1. What breaks if this function is wrong — who calls it?
2. What is the contract: inputs, outputs, errors, side effects, idempotency?
3. Where is the state, and who owns it?
4. What is tested, and what is not?
5. What conventions does this file follow (naming, error style, logging, DI)?
6. What would the author have done — is there a sibling implementation to copy?

## Part 2 — Cloning: behaviour, not syntax

"Clone this project" almost always means one of three things. Ask which, because they are different jobs.

| Reading | What you produce | How you prove it |
|---|---|---|
| **Fork** — take over the code | the same repo, changed | the existing tests still pass |
| **Reimplement** — same behaviour, new code | a new project that behaves identically | a differential test suite: same inputs, same outputs |
| **Rebuild** — same idea, modern stack | a new project with the same purpose | the user's acceptance list |

Only the second and third are "cloning" in the sense of rewriting. Both need a behavioural specification first.

### The behavioural specification

Before writing new code, extract the old behaviour into a list you can test:

```markdown
## Behaviour inventory — <project>
| # | Operation | Input | Expected output | Edge cases observed | Source |
|---|-----------|-------|-----------------|---------------------|--------|
| 1 | parse_price("₹1,23,456.78") | Indian grouping | 123456.78 | empty → 0? tested: raises | price.py:44 |
| 2 | login(bad pw) | wrong password | 401 + generic message | 3 tries → 429 | auth.py:88 |
```

Sources for this table, in order of trust:

1. **Tests** — they are executable truth. Run them; they define the contract.
2. **The running program** — feed it inputs, record outputs. This is the gold standard, and it is how you catch behaviour nobody documented.
3. **The schema and types** — what shapes are possible.
4. **The code** — the implementation, read last, because it also contains bugs you may not want to clone.
5. **The docs** — often stale; treat as hints.

### Differential testing — the proof that a clone is a clone

Run old and new side by side on the same corpus and diff the outputs. Automate it.

```python
import json, subprocess
cases = json.load(open("corpus.json"))
diffs = []
for c in cases:
    old = subprocess.run(["./old", c["input"]], capture_output=True, text=True)
    new = subprocess.run(["./new", c["input"]], capture_output=True, text=True)
    if (old.stdout, old.returncode) != (new.stdout, new.returncode):
        diffs.append((c, old.stdout, new.stdout))
print(f"{len(diffs)}/{len(cases)} differ")
```

Rules: generate the corpus from real usage plus the boundary cases; compare exit codes and stderr too, not just stdout; decide explicitly which differences are *intended* (and record them); keep the harness in the repo so future changes are checked against the original.

### Porting order

1. Data model and schema first — everything else follows the shape of the data.
2. The pure core (parsers, calculations, validators) — easiest to test in isolation, highest defect density.
3. The I/O boundary (HTTP, DB, files) — the part that must adapt to the new ecosystem's idioms.
4. The orchestration and configuration last.
5. Never port dead code. If nothing calls it, it does not exist.

Details of semantic differences between languages: `porting-between-languages.md`.

## Part 3 — Reimplementing well

- **Keep the old version runnable** until the new one passes the differential suite. A rewrite that deletes the reference cannot prove anything.
- **Port the tests too**, adapted to the new framework. Tests are the part of the old project that is most valuable and least fun to write.
- **Do not fix bugs silently.** If the old code has a defect, either clone it deliberately (and record why) or fix it deliberately (and record the behaviour change). Silent improvements break compatibility for whoever depended on the quirk.
- **Match observable behaviour exactly**: output format, ordering, error codes, exit codes, rounding, timezone, whitespace, log format if anything parses it.
- **Say what you could not verify.** "Behaviour verified for the 340 cases in the corpus; concurrency, timezone handling and the SMS gateway path were not exercised" is an honest, useful sentence.

## Part 4 — Anti-patterns

- Reading the whole codebase before running anything. Run it first; the behaviour teaches faster than the source.
- Rewriting from the README. The README is a wish; the tests are the contract.
- "Cleaning up" while cloning. Two changes at once and you cannot tell which broke compatibility.
- Assuming the old behaviour was correct because it shipped.
- Cloning the architecture along with the behaviour. Keep the behaviour, choose the architecture.
