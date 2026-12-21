# Reviewing Code in the AI Era

A model writes plausible code fast, and plausibility is exactly what review is supposed to check. The output is fluent, consistently formatted, and confident — which removes the three signals reviewers have always used to find trouble: odd formatting, hesitant comments, and inconsistent naming. What is left is the diff itself, and the failure modes below are specific and repeatable. A review that walks this list catches the great majority of them.

Two numbers set the frame. A generated patch that touches ten files takes about ninety seconds to produce and about forty minutes to review properly. If the review is not budgeted at that ratio, the code ships unreviewed with a reviewer's name on it, which is worse than shipping it with nobody's name on it.

## The seven failure modes of generated code

**1. The API that does not exist.** A method with a name that is *almost* right (`read_text_file` for `readFileSync`, `str.split_str` for `split`, `array.filter_map` where the language has `compactMap`), a parameter that moved position, a flag from a newer version than the project pins, a package that is not a dependency, an import from a module that never exported that name. This is the single most common defect and the one most likely to survive review, because it reads exactly like code that works. It compiles or fails at runtime depending on the language, which is why dynamically typed ecosystems suffer most and why TypeScript with `strict` and Go's unused-import rule catch a chunk of it for free.

*Check:* for every external call in the diff, open the installed source or the version-pinned documentation and confirm the signature. Not the docs for the latest release — the version in the lockfile.

```bash
# Python: where is the module actually installed, and does the function exist?
python3 -c "import stripe, inspect; print(stripe.__version__, stripe.__file__); print(inspect.signature(stripe.Charge.create))"
rg -n "def create\(" "$(python3 -c 'import stripe,os;print(os.path.dirname(stripe.__file__))')"

# Node: read the shipped types, not the README
rg -n "export (declare )?function|export interface" node_modules/zod/lib/index.d.ts | head -20

# Rust: the registry source for the locked version
rg -n "pub fn " ~/.cargo/registry/src/*/serde_json-*/src/lib.rs | head

# Go: the module cache, not pkg.go.dev
rg -n "func New" "$(go env GOMODCACHE)"/github.com/foo/bar@*/client.go
```

The tell that this failure mode is present: the diff imports something the project never imported before, or calls a method the rest of the codebase never calls. Both are worth a minute of verification each.

**2. Plausible-but-wrong logic.** The code reads well and does the wrong thing: the condition is inverted (`if (!ready) return` where it should be `if (ready) return`), the boundary is inclusive when the spec says exclusive, the aggregation uses the mean where the median was asked for, the sort is descending, the retry multiplies the delay instead of backing off, the percentage is computed against the wrong denominator, the cache key omits the tenant. Syntax-level review never catches this. Only a worked example does.

*Check:* take one concrete input and trace it by hand through the new code, writing down the value of each variable at each line. Then run it with that input. If the output differs from your trace, one of the two is wrong — find out which before reading further. The trace is not busywork; it is the only mechanism that reliably distinguishes "reads correctly" from "is correct".

```python
# Trace with an input the author did not try: two items, one with a discount.
# cart = [Item(price=1000, qty=2), Item(price=333, qty=3, discount=0.1)]
# Write the expected total on paper first: 2000 + 899.10 = 2899.10
# Then run:
print(compute_total(cart))   # 2899.1000000000004 -> float money defect, see failure mode 2b
```

**2b. The arithmetic flavour is wrong.** A sub-case worth its own line: floats for money, integer division where a fraction was wanted, `int` overflow in a language that wraps, `round()` where the requirement said "round half up" and the language rounds half to even (Python's `round(2.5)` is `2`; Java's `Math.round(2.5)` is `3`). Generated code defaults to whatever the training data did most often, and the training data did not know your currency.

*Check:* grep the diff for `float`/`f64`/`double`/`number` on any field whose name contains `amount`, `price`, `total`, `balance`, `rate`, `fee`. Each hit needs a justification or an integer-minor-unit type.

**3. Silent error handling.** `try { ... } catch (e) {}`, `except Exception: pass`, `.unwrap_or_default()` on a parse, `if err != nil { return nil }`, `catch (e) { console.log(e) }` followed by the happy path. The code "works" because it never reports failure. In generated code this often appears as a defensive wrapper the model added because the call *can* fail, without any decision about what should happen when it does.

*Check:* every `catch`/`rescue`/`except`/`if err != nil` in the diff must either handle the error (change behaviour, retry with a bound, fall back to a documented default) or propagate it with context. Logging and continuing is only acceptable when the operation is genuinely optional and the log line names what was lost. A swallowed error in a write path is a data-integrity defect, not a style nit.

```bash
rg -n --hidden -g '!**/.git/**' \
  'catch\s*(\([^)]*\))?\s*\{\s*\}|except\s*:\s*pass|except Exception:\s*pass|_ = err|unwrap_or_default\(\)' .
```

**4. Tests that assert nothing.** The test calls the function and asserts it did not throw. Or asserts on a mock the test itself configured, so it verifies the mock. Or the snapshot is regenerated on every run (`--ci` missing from the Jest invocation). Or the test is skipped with a reason that says "flaky". A green suite from generated code is close to no information, and worse than no suite because it is quoted as evidence.

*Check:* for each new test, name the behaviour and the assertion that would fail if that behaviour broke. Then break it — comment out the implementation line, or flip the operator — and confirm the test goes red. If it stays green, the test is decoration.

```bash
# Count assertions per new test file; a 400-line test file with 3 asserts is a smell.
rg -c 'assert|expect\(|should\.|t\.(Error|Fatal)' path/to/new_test.go
# Mutation-check one line by hand, or mechanically:
#   Python: mutmut run --paths-to-mutate src/billing
#   JS:     npx stryker run
#   Go:     go test -cover ./... (coverage alone is not enough, but 0% is decisive)
```

**5. Over-engineering and speculative generality.** A config class, a factory, an interface with one implementation, a retry policy, a cache, an event bus and a plugin registry for a function that formats a date. Generated code loves ceremony because ceremony is well represented in training data: it looks like "production code". The cost is real — review time, indirection at every debugging session, and the actual logic buried two files down.

*Check:* delete every abstraction that has exactly one user and one implementation in this diff. If nothing breaks, it should not ship. A related tell: the diff introduces a `Protocol`/`interface` for a dependency that has one caller and no test double.

**6. Copy-paste drift.** The same helper pasted into four files with slightly different behaviour — one validates, one does not; one logs, one raises; one handles the empty case, one crashes. The bug then gets fixed in two of them. Generated code does this because each prompt is answered in isolation and the model cannot see that a near-identical function already exists three directories away.

*Check:* grep for the new function's distinctive lines across the repo. If they already exist, the diff should reuse or refactor, not duplicate. Also check whether the diff re-implements something already in the standard library or an existing dependency.

```bash
# Take a distinctive string from the new function body and find its siblings
rg -n -F 'strip_currency_suffix' --type py .
# Or by shape: functions whose first three lines are near-identical
rg -n -U 'def \w+\([^)]*\):\n(    .*\n){3}' . | head -40
```

**7. Environment and secret leakage.** Absolute paths from the authoring machine (`/Users/ada/projects/...`, `C:\Users\...`), a real-looking key, a hardcoded URL to a staging host, `localhost` in a default, a `--insecure` flag, `verify=False`, a debug print of a token or a full request body, a `.env` file committed, a test fixture containing a live credential.

*Check:* grep the diff for the obvious patterns and read every hit.

```bash
rg -n -i 'https?://[^ )"]*(staging|internal|localhost|127\.0\.0\.1|ngrok)' .
rg -n '/Users/|C:\\\\Users|/home/[a-z]+/' .
rg -n 'BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{36}' .
rg -n -i '(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*["'"'"'][^"'"'"']{8,}' .
gitleaks detect --source . --no-git     # scans the working tree, not just the diff
```

A secret that reached a commit needs rotation, not deletion: the object stays in the reflog, in forks, and in any CI cache. See `../core/zip-and-repo-forensics.md` for scrubbing history properly.

## The review order that catches the most

Review in this sequence; stop and fix when a step fails, because later steps are meaningless on broken foundations.

1. **Does it do the thing?** Read the request or the issue first, then the diff. Name the behaviour in one sentence. If you cannot, the diff is unclear — ask, do not guess.
2. **Does it compile and run?** Build it, run it, run the tests. Not "it looks fine". If the author's own message claims tests pass, run them yourself; the claim is unverified data.
3. **Do the external calls exist?** Failure mode 1, checked against installed versions.
4. **Trace one real input** end to end, including one failure path.
5. **Boundaries and absence** — 0, 1, empty, null, maximum, duplicate, negative, unicode.
6. **Error paths** — what happens on timeout, on a 500, on partial data, on a retry.
7. **Resources** — closed on every path; no leak on the exception branch.
8. **Concurrency** — shared state, check-then-act, blocking calls in async code.
9. **Tests** — can they fail? do they cover the reported case?
10. **Diff hygiene** — smallest correct diff, no drive-by rewrites, no new dependency that was not needed, style matches the surrounding file.
11. **Secrets and environment** — nothing baked in.
12. **Docs** — if the change alters public behaviour, the docstring, README or CHANGELOG says so.

Steps 2, 3, 9 and 11 are mechanical and can be scripted. Steps 4 to 8 need your attention and are where the review time should go. Steps 10 and 12 take two minutes and are the ones most often skipped.

## The diff is the unit of review, not the file

Reading the changed file instead of the diff is how reviewers miss deletions. A diff shows what was removed; a file shows only what is. Generated patches frequently delete a guard clause or an `else` branch as a side effect of "simplifying", and the file still looks coherent afterwards.

```bash
git diff --stat main...HEAD                     # scope: how many files, how many lines
git diff -U10 main...HEAD -- src/billing/       # more context around each hunk
git diff --word-diff main...HEAD -- src/x.py    # inline edits inside long lines
git log --oneline main..HEAD                    # is this one commit or forty?
```

Read the diff with `-U10` or more when the change is small. Default context of three lines hides the fact that a deleted `return` was the only early exit.

Two hygiene checks that catch real problems:

- **Unrelated changes.** `git diff --stat` showing a formatting-only churn in files the task never mentioned means a formatter ran over the repo. Ask for it to be split out; it makes the real change unreviewable and pollutes `git blame` for years.
- **Generated artefacts.** A committed `dist/`, a `*.lock` change with no manifest change, a minified bundle. Each needs its own justification.

## A worked example

A generated patch adds "retry with exponential backoff" to an HTTP client. Forty lines, one test, no new dependencies. Walk the order above.

```python
# The diff, abridged
def get(url, retries=3):
    for attempt in range(retries):
        try:
            return requests.get(url, timeout=5)
        except requests.RequestException as e:
            time.sleep(2 ** attempt)
    return None
```

1. **Behaviour in one sentence:** retry a GET up to three times with backoff. The sentence is clear, so continue.
2. **Run it.** Point it at a URL that returns 500. It returns a 500 response object on the first attempt and never retries, because `requests` does not raise on HTTP status. The stated behaviour is not implemented — failure mode 2, not a subtle one.
3. **External calls.** `requests.get(timeout=5)` is real and the signature is correct.
4. **Trace a connection-refused input.** Attempt 0 sleeps 1, attempt 1 sleeps 2, attempt 2 sleeps 4, then returns `None`. Total worst case 7 seconds of sleeping plus timeouts.
5. **Boundaries.** `retries=0` returns `None` without ever calling — probably not intended. `retries=1` makes exactly one call, which matches "no retry".
6. **Error paths.** The final `return None` discards the exception entirely: the caller cannot distinguish "gave up" from "returned nothing". Failure mode 3.
7. **Resources.** `requests.get` without a session closes the connection per call; fine at this volume, worth noting at high volume.
8. **Concurrency.** No shared state. Fine.
9. **Tests.** The one test mocks `requests.get` to raise once then succeed, and asserts the return is the second response. It passes. It would also pass if the backoff were removed, if `retries` were ignored, and if the exception were swallowed. The test cannot fail for the reasons that matter — failure mode 4.
10. **Hygiene.** The patch also reformats two unrelated imports. Ask for that to be dropped.
11. **Secrets.** None.
12. **Docs.** The docstring says "raises after retries exhausted", which the code does not do.

The review outcome: one blocking comment on status-code handling, one on the discarded exception, one on the untestable test, and a note that the docstring lies. None of those needed deep expertise in the codebase — they needed the order.

## Tooling that does the mechanical part

Run these before reading, so your attention goes to the parts a tool cannot judge. All of them are cheap.

| Tool | What it is for | What its output looks like |
|---|---|---|
| `ruff check`, `eslint`, `clippy`, `staticcheck` | style, unused imports, obvious logic errors | file:line: rule code and a one-line explanation |
| `mypy --strict`, `tsc --noEmit` | type errors, including calls to non-existent members | `error: "Foo" has no attribute "bar"` with the call site |
| `semgrep --config auto` | pattern-based security and correctness rules | findings grouped by rule, with a fix suggestion |
| `gitleaks`, `trufflehog` | committed secrets, including in history | secret type, commit, file, line |
| `pip-audit`, `npm audit`, `cargo audit`, `osv-scanner` | known-vulnerable dependency versions | advisory id, package, installed version, fixed version |
| `diff-cover` | which new lines the tests actually execute | percentage of new lines covered, plus the uncovered line numbers |
| `git diff --check` | trailing whitespace, conflict markers | one line per offending hunk |

`diff-cover` is the highest-value one for generated patches: it turns "the suite is green" into "these twelve new lines were never executed", which is the concrete form of failure mode 4.

## Writing code with a model without producing garbage

- **Give it the real context.** The actual file, the installed versions, the exact error text, the project's conventions, the schema. Most hallucination comes from a request with no ground truth attached: asked to "add pagination", a model invents a page-token scheme rather than using the one already in `api/client.py`.
- **Ask for the smallest diff**, and say "change only these lines, do not reformat, do not add comments to unchanged code".
- **Make it prove it.** "Run the tests and paste the output" — an unverified claim is worth nothing, and a claim that a command succeeded without output is not evidence.
- **One concept per change.** A prompt that asks for a feature, a refactor and a rename produces a diff nobody can review, and if it breaks, nobody can bisect.
- **Never accept a version number, flag or config key from the model without checking it** against the installed tool. Versions drift faster than training data: a model trained on material up to mid-2025 will happily emit a flag removed in 2024.
- **Ask for the failing case first.** "Write a test that reproduces this bug and fails" is a much better first prompt than "fix this bug", because a failing test is checkable and a fix is not.
- **Treat generated code as a draft by an unfamiliar contributor**: correct shape, unknown reliability, no context on the constraints that shaped the surrounding code.

## Attribution and licensing

Generated code can reproduce memorised fragments, sometimes whole functions with their original variable names. In a commercial codebase:

- Check whether the project's policy allows model-generated code at all, and whether it must be disclosed (many enterprises require a trailer on the commit or a marker in the PR description). The policy usually lives in `CONTRIBUTING.md`, an ADR, or an internal wiki — if you cannot find it, ask rather than assume permission.
- Do not paste code from a source you cannot license: a blog post, a Stack Overflow answer without checking its licence terms, a repository with no `LICENSE` file. No licence means all rights reserved, not public domain.
- When a snippet is lifted from an existing project, keep the attribution its licence requires; when in doubt, rewrite from the specification rather than from the source.
- A distinctive comment, an unusual identifier, or an intact docstring block in generated code is a signal worth a search. `rg -F "the distinctive sentence"` across the web and the repo is thirty seconds.

The honest position for a review: you cannot audit provenance from the diff. You can require disclosure, keep the licence inventory current, and remove anything that looks copied.

## What a good review comment looks like

```
src/billing/invoice.py:84  [blocking] total is a float; a 3-item invoice at
  33.33 each returns 99.99000000000001. Use Decimal or integer paise.
src/billing/invoice.py:97  [blocking] catch swallows the gateway timeout, so
  the caller records a successful charge. Re-raise with context.
src/billing/invoice.py:120 [nit] name `d` -> `discount`.
src/billing/invoice.py:12  [question] is 3 retries the right bound here? The
  gateway SLA says 10s and the client timeout is 5s, so this can block 15s.
```

Four properties, in order of importance:

1. **Severity**, so the author knows what blocks the merge. Use two or three levels and say which is which in the repo's contributing guide; a comment without a severity gets argued about instead of fixed.
2. **Location**, exact enough to click.
3. **The mechanism** — why it is wrong, in one sentence, with the concrete input or value that demonstrates it.
4. **The fix**, or a direction toward one. If you do not know the fix, say that and ask the question.

"This looks wrong" is not a review; it is homework for the author. "I don't like this" is not a review either. If the objection is taste, label it as taste and let the author decide.

## What to record

A review that leaves no trace repeats itself on the next patch. Record, in the PR or a linked note:

- **What you checked and how.** "Ran the suite under `-race`; traced the 3-item invoice case; verified `stripe` 11.2 signatures against the installed wheel." This is what lets a second reviewer skip the parts already covered.
- **What you deliberately did not check**, and why. "Did not exercise the webhook path; it needs a signed payload and there is no fixture."
- **Every accepted risk**, with a name and a date. "Accepted float rounding in the report total — display-only, never summed." Accepted risks that are not written down become folklore.
- **Follow-ups you declined to block on**, as issues with links, not as comments that scroll away.

## When to stop reviewing and reject outright

Most patches deserve comments; a few deserve a closed tab. Reject and ask for a restart when:

- The diff is larger than the problem and you cannot identify a subset that is independently correct. Reviewing 2,000 lines of generated code is not review, it is reading.
- The approach is wrong at the level of design — it puts a write in a read path, or duplicates a service that already exists. Line comments on a wrong architecture waste both people's time.
- The tests were written to match the implementation rather than the requirement, and the implementation is the thing in doubt. There is nothing to verify against.
- The author cannot state what the change does in one sentence, or answers a question about behaviour with a restatement of the code.
- It adds a dependency for something the standard library or an existing dependency already does. Generated code reaches for a package reflexively; `is-number`, `left-pad` and their descendants are the cautionary tales.

## The one-line test

Before approving anything, ask: **if this code were wrong, which check would have caught it?** If the answer is "none", the review is not finished — add the check (a test, a build, a manual run with a real input, an assertion in staging) rather than reading the diff a third time. Reading again does not add information. A check does.

The corollary for generated code specifically: the checks you add are the deliverable. The patch is cheap to regenerate; the test that pins its behaviour is the thing that cost something and is worth keeping.
