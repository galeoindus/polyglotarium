# Reviewing Code in the AI Era

A model writes plausible code fast, and plausibility is exactly what review is supposed to check. The failure modes below are specific and repeatable; a review that walks this list catches the great majority of them.

## The seven failure modes of generated code

**1. The API that does not exist.** A method with a name that is *almost* right (`read_text_file` for `readFileSync`), a parameter that moved, a flag from a newer version, a package that is not a dependency, an import from a module that never exported it. This is the single most common defect. It compiles or fails at runtime depending on the language, which is why dynamically typed ecosystems suffer most.

*Check:* for every external call in the diff, open the installed source or the version-pinned docs and confirm the signature. `grep -rn "def read_text_file" $(python -c "import site;print(site.getsitepackages()[0])")`. In JS, check `node_modules/<pkg>/dist/*.d.ts`. In Rust, `cargo doc --open` or the local registry source.

**2. Plausible-but-wrong logic.** The code reads well and does the wrong thing: the condition is inverted, the boundary is inclusive, the aggregation uses the mean where the median was asked for, the sort is descending, the retry multiplies instead of backing off. Syntax-level review never catches this; only a worked example does.

*Check:* take one concrete input and trace it by hand through the new code, writing the value of each variable. Then run it with that input. If the output differs from your trace, one of the two is wrong — find which.

**3. Silent error handling.** `try { ... } catch (e) {}`, `except Exception: pass`, `.unwrap_or_default()` on a parse, `if err != nil { return nil }`. The code "works" because it never reports failure.

*Check:* every `catch`/`rescue`/`except` in the diff must either handle the error (change behaviour) or propagate it with context. Logging and continuing is only acceptable when the operation is genuinely optional.

**4. Tests that assert nothing.** The test calls the function and asserts it did not throw. Or asserts on a mock the test itself configured. Or the snapshot is regenerated on every run. A green suite from generated code is close to no information.

*Check:* for each test, name the behaviour and the assertion that would fail if the behaviour broke. Then break it (comment out the line) and confirm the test goes red.

**5. Over-engineering and speculative generality.** A config class, a factory, an interface with one implementation, a retry policy, a cache and a plugin registry for a function that formats a date. Generated code loves ceremony; it costs review time and hides the actual logic.

*Check:* delete every abstraction that has exactly one user and one implementation in this diff. If nothing breaks, it should not ship.

**6. Copy-paste drift.** The same helper pasted into four files with slightly different behaviour. The bug then gets fixed in two of them.

*Check:* grep for the new function's distinctive lines across the repo. If they already exist, the diff should reuse or refactor, not duplicate.

**7. Environment and secret leakage.** Absolute paths from the authoring machine, a real-looking key, a hardcoded URL to a staging host, `localhost` in a default, a `--insecure` flag, a debug print of a token.

*Check:* grep the diff for `http://`, `localhost`, `/Users/`, `C:\\`, `BEGIN .*PRIVATE KEY`, `password`, `token`, `secret`, `api_key`, and for debug output left in.

## The review order that catches the most

Review in this sequence; stop and fix when a step fails, because later steps are meaningless on broken foundations.

1. **Does it do the thing?** Read the request, then the diff. Name the behaviour in one sentence. If you cannot, the diff is unclear — ask.
2. **Does it compile and run?** Build it, run it, run the tests. Not "it looks fine".
3. **Do the external calls exist?** (failure mode 1)
4. **Trace one real input** end to end, including one failure path.
5. **Boundaries and absence** — 0, empty, null, maximum, duplicate.
6. **Error paths** — what happens on timeout, on 500, on partial data.
7. **Resources** — closed on every path; no leak on the exception branch.
8. **Concurrency** — shared state, check-then-act, blocking calls in async code.
9. **Tests** — can they fail? do they cover the reported case?
10. **Diff hygiene** — smallest correct diff, no drive-by rewrites, no new dependency that was not needed, style matches the file.
11. **Secrets and environment** — nothing baked in.
12. **Docs** — if the change alters a public behaviour, the docstring/README/CHANGELOG says so.

## Writing code with a model without producing garbage

- **Give it the real context.** The actual file, the installed versions, the exact error text, the project's conventions. Most hallucination comes from a request with no ground truth attached.
- **Ask for the smallest diff**, and say "change only these lines, do not reformat".
- **Make it prove it.** "Run the tests and paste the output" — an unverified claim is worth nothing.
- **One concept per change.** A prompt that asks for a feature, a refactor and a rename produces a diff nobody can review.
- **Never accept a version number, flag or config key from the model without checking it** against the installed tool. Versions drift faster than training data.
- **Treat generated code as a draft by an unfamiliar contributor**: correct shape, unknown reliability, no context on the constraints.

## Attribution and licensing

Generated code can reproduce memorised fragments. In a commercial codebase:

- Check whether the project's policy allows model-generated code at all, and whether it must be disclosed.
- Do not paste code from a source you cannot license (a blog post, a Stack Overflow answer without checking its licence, a repository with no licence file).
- When a snippet is lifted from an existing project, keep the attribution its licence requires; when in doubt, rewrite from the specification rather than the source.

## What a good review comment looks like

```
src/billing/invoice.py:84  [blocking] total is a float; a 3-item invoice at
  33.33 each returns 99.99000000000001. Use Decimal or integer paise.
src/billing/invoice.py:97  [blocking] catch swallows the gateway timeout, so
  the caller records a successful charge. Re-raise with context.
src/billing/invoice.py:120 [nit] name `d` → `discount`.
```

Severity, location, the mechanism, the fix. "This looks wrong" is not a review; it is homework for the author.

## The one-line test

Before approving anything, ask: **if this code were wrong, which check would have caught it?** If the answer is "none", the review is not finished — add the check (a test, a build, a manual run with a real input) rather than reading the diff again.
