# Studying and Cloning a Codebase

Two jobs that look alike and are not: **understanding** someone's project, and **cloning** its behaviour in new code. Both fail the same way — reading files at random — so both use a map first.

The distinction matters because they have different definitions of done. Understanding is done when you can predict what a change will break. Cloning is done when a differential test suite agrees on a corpus you did not tune the new code against. Neither is "I have read most of it".

## Before you read anything: get it running

An hour spent getting the thing to build and run saves four hours of reading. The running program answers questions the source cannot: what the output actually looks like, what the default config is, which code path the common case takes.

```bash
# 1. What is this, at all?
ls -a                                  # .git, CI config, editor config, container files
cat README* 2>/dev/null | head -60     # what it claims to be
ls .github/workflows .gitlab-ci.yml 2>/dev/null   # the real build+test recipe
cat Makefile justfile Taskfile.yml 2>/dev/null | head -60

# 2. Language census
tokei .                                # or: scc . / cloc .
# Output: a table of language, files, lines, comments, blanks. The first two
# languages are what this project actually is; a 4% "Shell" is glue.

# 3. Run it
make dev || npm run dev || cargo run || go run ./cmd/app || ./gradlew bootRun
```

If it does not build, that is itself information: an unbuildable repo tells you the maintainers do not run it, which changes how much you trust the tests. `../core/build-systems-and-toolchains.md` is the ladder for that.

## Part 1 — Understand, in the right order

### The 90-minute map

Work outside-in. Each step is cheaper than the next and eliminates work.

**0–10 min · Shape.** Inventory (`zip-and-repo-forensics.md`, Part 2): languages, kind, entry point, build/run, tests, dependencies. `cm_scan.py` prints this. Look for the entry point specifically: `main.go`, `if __name__ == "__main__"`, `func main`, `int main(`, `@SpringBootApplication`, `bin/` in `package.json`, the `[project.scripts]` table, the `console_scripts` entry point, the Dockerfile `ENTRYPOINT`.

**10–25 min · Boundaries.** Find the edges of the system: HTTP routes / CLI commands / message consumers / exported public API. This is what the program *promises*, and it is the smallest surface that explains the most behaviour. Grep for the framework's registration idiom.

```bash
rg -n '@(app|router|bp|api)\.(get|post|put|patch|delete)|app\.(get|post|use)\(|#\[(get|post)|func \w+Handler|public function |@(Get|Post)Mapping' .
rg -n 'route|endpoint|handler|controller|subscribe|consumer|queue' \
   --type-add 'src:*.{py,js,ts,go,rs,java,kt,rb,php}' -tsrc -l | head -30
```

For a CLI, the boundaries are the subcommands: `rg -n 'add_argument|@click.command|\.command\(|cobra\.Command|clap::|subcommand'`.

**25–40 min · Data.** The schema or the domain types are the spine of the program. Read the models, migrations, or `struct`/`class`/`interface` definitions. Then find where they are read and written. Migrations are the best documentation of intent that survives: `ls migrations/ | tail -20` shows what changed recently in the data model, which is usually where the bugs are.

```bash
rg -n 'CREATE TABLE|ALTER TABLE' --type sql . | head -40
rg -n 'class .*(Base|Model|Schema)|@dataclass|struct \w+ \{|type \w+ struct|interface \w+ \{' . | head -40
```

**40–60 min · The main path.** Follow one real request or command end to end, writing the call chain on paper: route → handler → service → repository → DB → response. One complete path teaches more than twenty files read in isolation, because it shows you the conventions the codebase actually follows, which files are ceremony and which are logic.

**60–75 min · Tests as specification.** Tests name the behaviour and the edge cases. Read the test names first (`rg -n 'def test_|it\(|describe\(|func Test|#\[test\]' .`), then the assertions of the ones that touch your path. This is the fastest way to learn the intended semantics, including the ones the docs forgot. A directory with no tests is a directory whose behaviour nobody knows, which is worth knowing before you change it.

**75–90 min · History and hot spots.** `git log --oneline -20` for the recent shape of change, then churn per file, then the file you will touch.

```bash
git log --format=%s | sort | uniq -c | sort -rn | head     # what kinds of change happen
git log --numstat --format='' | awk '{a[$3]+=$1+$2} END {for (f in a) print a[f], f}' | sort -rn | head -20
git log --all --oneline -- path/to/file      # every change to this file
git blame -w -C -C -L 40,80 path/to/file     # who, when, and in which commit
git log -L 40,80:path/to/file                # how those lines evolved
git shortlog -sn --no-merges                 # who knows this code
```

Files that are both large and frequently changed are the risk surface. A file changed 300 times is either central or contested; either way, read its history before its code.

Write the map down as you go. A map you keep in your head is a map you lose, and the act of writing it exposes the gaps.

### Reading techniques that pay

| Technique | Use it for |
|---|---|
| Call chain from the entry point | understanding flow |
| Callers of a function (`rg -n 'func_name\('`) | understanding *why* it exists — one caller means it is not an abstraction, many means it is a contract |
| Tests of a module | understanding the contract |
| `git blame` on a suspicious line | understanding intent and constraints; the commit message often names the incident |
| The type definitions / schema | understanding what the data really is |
| Configuration and env defaults | understanding real behaviour in production, which is defaults plus env, not the code |
| Error strings (`rg -n 'throw|raise|Error\('`) | understanding what can go wrong, and in whose vocabulary |
| Log statements | understanding what the author was debugging |
| `git log --diff-filter=A -- <path>` | when a file appeared, and what it replaced |
| `git log -S 'identifier'` (pickaxe) | when a symbol was added or removed, and why |

Two of these are underused. The pickaxe (`git log -S`) finds the commit that introduced a string, which is often the commit that explains it. And reading the config schema — `rg -n 'getenv|process\.env|os\.environ|config\.'` — tells you what the code actually varies on, which is the real parameter list of the program.

### Questions to answer before you change anything

1. What breaks if this function is wrong — who calls it?
2. What is the contract: inputs, outputs, errors, side effects, idempotency?
3. Where is the state, and who owns it?
4. What is tested, and what is not?
5. What conventions does this file follow (naming, error style, logging, DI)?
6. What would the author have done — is there a sibling implementation to copy?

If you cannot answer 1 and 2, you are not ready to change the code. Question 6 is the one that keeps a change reviewable: matching the surrounding idiom is worth more than a better idea applied locally.

## Part 2 — Cloning: behaviour, not syntax

"Clone this project" almost always means one of three things. Ask which, because they are different jobs.

| Reading | What you produce | How you prove it |
|---|---|---|
| **Fork** — take over the code | the same repo, changed | the existing tests still pass |
| **Reimplement** — same behaviour, new code | a new project that behaves identically | a differential test suite: same inputs, same outputs |
| **Rebuild** — same idea, modern stack | a new project with the same purpose | the user's acceptance list |

Only the second and third are "cloning" in the sense of rewriting. Both need a behavioural specification first. A fork needs none of this file — fork it and read Part 1.

A fourth case that people forget to name: **extract one feature** out of a large system into a small one. That is a reimplementation with a scope cut, and the scope cut is the hard part: the feature's real behaviour includes the parts of the host system it silently depends on (a retry policy in the HTTP client, a normalisation step in the ORM, a clock abstraction).

### The behavioural specification

Before writing new code, extract the old behaviour into a list you can test:

```markdown
## Behaviour inventory — `project`
| # | Operation | Input | Expected output | Edge cases observed | Source |
|---|-----------|-------|-----------------|---------------------|--------|
| 1 | parse_price("₹1,23,456.78") | Indian grouping | 123456.78 | empty → raises ValueError, not 0 | price.py:44 |
| 2 | login(bad pw) | wrong password | 401 + generic message | 3 tries → 429 for 60s | auth.py:88 |
| 3 | export(csv) | 0 rows | header row only, trailing newline | 1 row → no BOM | export.py:12 |
```

The value of the table is not documentation. It is that each row is a test case you can execute against both implementations, and that writing it forces you to notice the edge cases you would otherwise guess at.

Sources for this table, in order of trust:

1. **Tests** — they are executable truth. Run them; they define the contract as the authors understood it.
2. **The running program** — feed it inputs, record outputs. This is the gold standard, and it is how you catch behaviour nobody documented. It is also the only way to catch behaviour that lives in a dependency.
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

Rules that make the harness trustworthy:

- **Generate the corpus from real usage plus the boundary cases.** Real inputs from logs or fixtures find the odd shapes; boundaries (empty, one, max, duplicate, unicode, negative, null) find the crashes. A corpus of fifty hand-written happy paths proves almost nothing.
- **Compare exit codes and stderr too, not just stdout.** A clone that produces the right output and the wrong exit code breaks every shell script that consumes it.
- **Compare normalised output** where the original is nondeterministic: sort lines if order is not part of the contract, strip timestamps and durations, replace absolute paths. Decide the normalisation explicitly and write it down, because each normalisation is a behaviour you have decided not to clone.
- **Decide explicitly which differences are *intended*, and record them** in a file next to the harness. An unexplained difference becomes an unexplained bug three months later.
- **Keep the harness in the repo** so future changes are checked against the original. The original binary or a frozen container image is part of the test fixture; commit the corpus and a way to build the reference.
- **Run it in CI.** A differential suite that runs once, manually, on the day of the port, is a one-off experiment, not a proof.

For services, the harness is HTTP: capture real requests (a proxy log, a fixture file), replay them against both, diff the responses. For CLIs, it is argv plus stdin. For libraries, it is the unit tests themselves, ported.

### Porting order

1. Data model and schema first — everything else follows the shape of the data. Getting this wrong is the only mistake that is expensive to reverse.
2. The pure core (parsers, calculations, validators) — easiest to test in isolation, highest defect density.
3. The I/O boundary (HTTP, DB, files) — the part that must adapt to the new ecosystem's idioms, and the part where a "faithful" port produces unidiomatic code.
4. The orchestration and configuration last.
5. Never port dead code. If nothing calls it, it does not exist. Check with a reachability grep before spending a day on a module.

Details of semantic differences between languages: `porting-between-languages.md`. The three that bite hardest are integer division (Python floors, C truncates), string indexing (code points vs UTF-16 units), and truthiness (`""`, `[]`, `0` are false in Python and JS but not in Go or Rust).

## Legal and licensing before you clone

Check the licence before you write a line, because the answer changes the shape of the work:

- **Permissive** (MIT, BSD, Apache-2.0): reimplementing is fine; keep the notice if you copy any code, and Apache-2.0 adds a patent grant and a `NOTICE` file requirement.
- **Copyleft** (GPL-2.0/3.0, AGPL): a derivative work inherits the licence. A clean-room reimplementation of *behaviour* is generally not a derivative, but a line-by-line translation of the source is, and so is copying the tests. AGPL extends to network use, which matters for a hosted service.
- **No licence file**: all rights reserved. You may read it for understanding; you may not copy it. Say so and let the user decide.
- **Source-available but restricted** (BUSL, SSPL, "Commons Clause"): read the terms; several forbid exactly the thing a clone is for.

Two habits that keep this clean:

- Work from the behaviour, not the source. If you have read a function closely, you cannot un-read it — which is why "clean room" means one person writes the specification and a different person implements from it. For a solo job, at minimum write the specification first and implement from that.
- Record where each non-obvious behaviour came from. "Matches `parse_price` in the original, including the Indian digit grouping" is provenance; "written from scratch" is a claim.

## A worked example

Task: reimplement a 2019 Python CLI that converts bank statement CSVs, because the original's only dependency no longer installs on Python 3.12.

```text
0-10   shape     3,400 lines Python; entry point [project.scripts] stmt = "stmt.cli:main";
                 tests/ has 41 test functions, 6 skipped; deps: click, pandas, pytz
10-25  boundary  `rg -n '@click'` gives 4 commands: convert, validate, merge, inspect.
                 The whole public surface is 4 functions plus their options.
25-40  data      stmt/models.py: Row(ts: datetime, amount: Decimal, currency: str,
                 ref: str|None). migrations/ is absent; the CSV schema is implicit
                 in stmt/schema.py, which is 30 lines of column mapping.
40-60  main path convert -> read_csv -> normalise -> validate_rows -> write_csv.
                 Normalise does three things: strip currency symbols, parse Indian
                 grouping, and coerce timestamps with pytz to Asia/Kolkata.
60-75  tests     test_names read like a spec: test_indian_grouping, test_crlf_input,
                 test_negative_in_parens, test_empty_amount_is_null, test_bom.
                 Two skips are marked "windows only" — those are unverified.
75-90  history   `git log --numstat` shows normalise.py changed 140 times in 6 years,
                 more than everything else combined. That is where the behaviour is.
```

The behaviour inventory ends up with 34 rows, of which 11 came from running the original with odd inputs rather than from reading it — including that it accepts `(1,234.00)` as negative, which appears nowhere in the docs or the code comments, only in a regex.

The differential corpus is 2,000 rows of real statements plus 300 synthetic boundary rows. The first run gives 41 differences. Of those, 38 are the new implementation's bugs, 2 are timestamp formatting the user explicitly asked to change, and 1 is a genuine bug in the original (a `-0.00` that should be `0.00`), which is cloned deliberately and recorded.

That is the whole shape of the job: 90 minutes of mapping, then the specification table, then code, then the harness as the definition of done.

## Part 3 — Reimplementing well

- **Keep the old version runnable** until the new one passes the differential suite. A rewrite that deletes the reference cannot prove anything. Containerise it if the toolchain no longer installs.
- **Port the tests too**, adapted to the new framework. Tests are the part of the old project that is most valuable and least fun to write. Port the assertions, not the mocking style.
- **Do not fix bugs silently.** If the old code has a defect, either clone it deliberately (and record why) or fix it deliberately (and record the behaviour change). Silent improvements break compatibility for whoever depended on the quirk, and there is always someone.
- **Match observable behaviour exactly**: output format, ordering, error codes, exit codes, rounding, timezone, whitespace, log format if anything parses it, HTTP header casing, and the exact wording of error messages that users grep for.
- **Do not clone the architecture with the behaviour.** The old layering exists because of a constraint that may no longer apply (a 2011 ORM, a synchronous driver, a 32-bit limit). Keep the behaviour, choose the architecture.
- **Say what you could not verify.** "Behaviour verified for the 2,340 cases in the corpus; concurrency, timezone handling and the SMS gateway path were not exercised" is an honest, useful sentence.
- **Write the migration note.** Anyone switching from the old tool needs the list of intended differences, in one place, before they upgrade.

## Part 4 — Anti-patterns

- Reading the whole codebase before running anything. Run it first; the behaviour teaches faster than the source.
- Rewriting from the README. The README is a wish; the tests are the contract.
- "Cleaning up" while cloning. Two changes at once and you cannot tell which broke compatibility. Land the faithful port, then improve it as a second change with the harness still green.
- Assuming the old behaviour was correct because it shipped. It shipped with the bugs too, and users have built workarounds around them.
- Cloning the architecture along with the behaviour.
- Trusting the docs over the tests. When they disagree, the tests run.
- Building the corpus from the cases you already understand. The corpus is only as good as its coverage of what you did not think of.
- Declaring done when the tests pass on the cases you wrote. Done is when the harness covers the behaviour inventory and the differences are all explained.

## What to record

Leave behind, in the repo:

- **The map** — entry point, boundaries, data model, main path, hot files — as a `NOTES.md` or a `docs/architecture.md`. The next person's 90 minutes become 20.
- **The behaviour inventory table**, as a real file. It is the specification, and it outlives the port.
- **The differential harness and its corpus**, runnable with one command, with the intended differences listed.
- **The licence finding**: what the original is licensed under, and what that permitted. One line, in the notes.
- **The unverified list**: what the harness does not cover, so nobody reads a green run as a full proof.

## When to stop

- **Studying**: stop when you can predict the blast radius of a change without reading further. More reading past that point is procrastination with a good reputation. The test is concrete: name the callers of the function you are about to change and what each does with the result.
- **Cloning**: stop when the differential suite is green on a corpus you did not tune against, and every remaining difference is written down as intended. Chasing the last unexplainable case is worth it only if a user can reach it.
- **Both**: stop and ask when the answer is a product decision — whether a quirk is a feature, whether an undocumented endpoint is supported, whether the licence permits the intended use. Those are not answerable from the code.
