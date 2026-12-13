# Module — audit: read a whole repository and say what is wrong

**Trigger:** "deep audit", "check everything", "review the whole repo", "find the defects", "is anything broken", a repo you have not seen before, or a hand-off where you inherit code.

`modules/review.md` reviews a diff. This reviews a repository you did not write, where nobody has told you what changed. The job is to find what is actually wrong, rank it by consequence, and be honest about coverage.

## 1. Before you read a single file

1. **Establish what it is.** Read `README`, `package.json` / `pyproject.toml` / `wrangler.toml`, and the deploy config. Write one sentence: what this system does and who uses it. If the repository cannot answer that, that is finding one.
2. **Find the entry points.** Every file loaded by a page, a server route, or a cron. Everything else is either a library or dead — and telling those apart is half the audit.
3. **Find the gates that already exist.** Tests, linters, CI workflows, a `doctor` script. Run them first: a green suite tells you where *not* to spend the time, and a red one hands you the first findings for free.
4. **Note the shape.** Count the files by type. A 500-file repo is not read line by line; it is read by lane.

## 2. Read by lane, not by file order

Split the work into lanes and finish one before starting the next. Parallel agents are fine, one per lane, each told to *report only* — never to fix — so their findings can be compared before anything changes.

| Lane | What it covers | What it finds |
|---|---|---|
| Runtime | the JavaScript/Python actually loaded | dead code, unhandled rejections, leaks, races, dead listeners |
| Markup and metadata | every page | duplicate ids, broken anchors, missing alt, canonical/OG/JSON-LD drift |
| Styles | every sheet | undefined custom properties, dead selectors, specificity fights, contrast |
| Data and content | generated files, fixtures, JSON | stale counts, silent fallbacks, extraction that stopped matching |
| Build and deploy | scripts, headers, redirects, CI, env | a check that cannot fail, a rule that shadows another, a secret in the wrong place |
| Limits and failure | API routes, rate limits, error paths | quotas for the wrong caller, missing timeouts, internal detail in responses |

For each lane, the questions that pay:

- **Is this file reachable?** Build the graph from the entry points (static `import`, dynamic `import()`, `<script src>`, `require`). Anything unreachable is dead until proven otherwise.
- **Does this check ever fail?** Delete the thing it checks and see if it goes red. A gate that passes on broken input is worse than no gate.
- **What happens on the failure path?** Every `catch`, every ignored return, every retry.
- **Who can call this, and should they?** Authorisation on the server, per object, not per route.

## 3. Verify every finding before you report it

A sub-agent's finding is a hypothesis. For each one, open the file and prove it. In one audit of a real repository, roughly a fifth of the reported findings were artefacts of how the code had been packaged for review (images excluded from the archive, a comment read as a reference). Reporting those wastes the user's trust.

Three tests a finding must pass:

1. **The line exists** as quoted, at that path.
2. **The consequence follows** — you can name the user-visible effect, not just the smell.
3. **The fix is local** — you can say what to change, in which file, without redesigning the system.

## 4. Rank by consequence

| Severity | Meaning | Examples |
|---|---|---|
| Critical | breaks a flow, or is a security hole | unhandled exception on the main path, SSRF, secret in a response, deploy that ships the wrong tree |
| High | wrong behaviour a user will hit | stale data served as truth, a control that does nothing, a check that cannot fail |
| Medium | latent bug or accessibility failure | contrast under AA, missing timeout, quota for the wrong caller |
| Low | cleanliness | dead rule, unused export, a comment that lies |

Fix in that order, and stop adding findings once you are fixing — an audit that never ships is a hobby.

## 5. Report what you did not cover

State the lanes you ran, the files you skipped and why (generated, vendored, binary), and the behaviours you could not exercise (a runtime you cannot start, a device you do not have). "I read 490 of 512 files; the 22 generated article pages were checked structurally, not line by line" is a real audit. "Everything is fine" is not.

## 6. The audit output

```
Found        — the lane, the count, the worst three
Blocking     — path:line — what is wrong, why it matters, what to do
Suggestions  — path:line — the smaller point
Fixed        — what changed, one line each, with the test that proves it
Checked      — the commands that ran, and what they covered
Not checked  — the lanes you skipped and the question that would settle them
```

Never mix a suggestion into the blocking list, and never claim a lane was clean when it was only quick.
