# Polyglotarium

**A coding knowledge library.** Sixty language references, fourteen cross-cutting playbooks, ninety-one defect rules and the tooling to run them — published as a static site and as an agent skill called **Coding Master**.

[![site](https://img.shields.io/badge/site-polyglotarium.pages.dev-4f46e5)](https://polyglotarium.pages.dev)
[![skill](https://img.shields.io/badge/skill-coding--master%202.3.0-0d9488)](skills/coding-master/SKILL.md)
[![license](https://img.shields.io/badge/license-MIT-f97316)](https://github.com/galeoindus/polyglotarium/blob/main/LICENSE)

- **Read it:** https://polyglotarium.pages.dev
- **Use it as a skill:** copy `skills/coding-master/` into your agent's skills folder
- **Release:** v7.9.0 · **Skill version:** 2.3.0

---

## What is inside

| Part | Count | What it is |
| --- | --- | --- |
| `skills/coding-master/references/languages/` | 60 + one combined file | Per-language reference, every file with the same eleven sections |
| `skills/coding-master/references/core/` | 14 | Playbooks: debugging, defect taxonomy, static analysis, testing, profiling, concurrency, security, review, archives, cloning, porting, build systems, error decoding, APK analysis |
| `skills/coding-master/language/sutra/` | 91 rules | Sutra, a small declarative language for defects — condition, severity, message, fix |
| `skills/coding-master/scripts/py/` | 8 | `cm_apk`, `sutra`, `cm_scan`, `cm_triage`, `cm_unpack`, `cm_bundle`, the `cm` wrapper and the MCP server — standard library only |
| `skills/coding-master/tools/rust/` | 4 binaries | `cm-scan`, `cm-triage`, `cm-map`, `sutra-check` — no external crates |
| `skills/coding-master/evals/` | 10 | Test prompts, each stating what a good answer must contain |
| `tools/build_site.py` | 1 | Renders the pack into `dist/` |

### The twelve sections in every language reference

**Poster** · **Snapshot** · **Project structure** · **Toolchain** · **Idioms that matter** · **Top defects** · **Debugging** · **Error decoder** · **Performance** · **Security** · **Review checklist** · **Primary sources and version checks**

The poster is eight facts you can scan before reading a line of prose: paradigm, runtime, package and build tool, test runner, linter, formatter, debugger, profiler. The defect table is twelve to eighteen rows of *what it looks like* and *the fix*. The error decoder turns the message you actually got into what it means and what to do.

## The agent runtime

`polyglotarium/` is a coding-agent runtime: one workspace, seven tools, four permission modes, five hooks, an append-only session transcript, subagents and an MCP client. Standard library only. It includes deny-first permissions, re-authorised hook rewrites, sensitive-file exclusions, transcript redaction, schema validation and bounded subprocess/MCP operations. Read the [runtime trust model](/docs/trust-model.html) before enabling command execution. The [language reference policy](/docs/language-reference-policy.html) explains how primary sources and version-sensitive claims are checked. Release 7.10.0 adds a dated claim audit for the seven principal language references, an individual scanner finding ledger, and a static accessibility pass; the manual device/browser matrix is explicitly outstanding.

```bash
python3 -m polyglotarium.cli run "add a retry to the uploader" --workspace . --mode edit
python3 -m polyglotarium.cli tools
python3 -m polyglotarium.cli mcp -- python3 skills/coding-master/scripts/py/cm_mcp.py
```

`POLY_BASE_URL`, `POLY_API_KEY` and `POLY_MODEL` point it at any OpenAI-shaped endpoint; nothing is written to a file. Read `docs/agent.md` for the design, the [trust model](/docs/trust-model.html) for security boundaries, and the [independent design notes](/docs/independent-design-notes.html) for the architectural research record.

## What the site does

- **Command palette** — `⌘K` / `Ctrl+K` / `/` anywhere. Scoped prefixes: `lang:rust`, `pb:security`, `rule:credential`, `tool:scan`, `doc:install`; keyboard focus is contained while open and returned to the opener when closed.
- **Problem router** — paste an error or a task on the home page and it names the playbook and the language to open. Client-side; nothing is uploaded.
- **Copy buttons** on every command block.
- **Agent rules exporter** — pick a stack at `/agent-rules.html` and download an `AGENTS.md`.
- **Installable and offline** — manifest, service worker and a print stylesheet. The interface includes visible keyboard focus, touch-sized controls, reduced-motion support and responsive layouts.
- **Before and after** — twelve defects with the code that causes them and the code that removes them, at `/sutra/diffs.html`.
- **Playground** — run any rule on your own code in the browser, at `/playground/`. No server, no upload.
- **MCP server** — `cm_mcp.py` exposes the references, the scanner and the rule engine to a coding agent over stdio.

## Use it

```bash
git clone https://github.com/galeoindus/polyglotarium.git
cp -r polyglotarium/skills/coding-master ~/.your-agent/skills/
```

An agent loads `SKILL.md` and opens a reference only when the turn needs it. As a person, start at the language you are working in, then the playbook that matches the failure.

## Run the tooling

```bash
# standard library only
python3 skills/coding-master/scripts/py/cm_scan.py .
python3 skills/coding-master/scripts/py/cm_triage.py .
python3 skills/coding-master/scripts/py/cm_apk.py app.apk
python3 skills/coding-master/scripts/py/sutra.py skills/coding-master/language/sutra/rules/*.sutra --root . --fail-on high
python3 skills/coding-master/scripts/py/cm_scan.py . --format sarif > findings.sarif   # GitHub code scanning

# or through the one command tree
python3 skills/coding-master/scripts/py/cm.py scan .

# Rust, no external crates
cd skills/coding-master/tools/rust && cargo build --release
```

## Build and check

Requires Python 3.10+. No third-party packages.

```bash
python3 tools/build_site.py             # writes dist/
python3 -m http.server 8000 --directory dist
python3 tools/check.py                  # tests + build + rule grammar + defect scan
```

`tools/check.py` runs the tests, builds the site, parses the rule grammar, and scans all four first-party code roots. Every current heuristic finding must have an individual fingerprinted triage record; new or stale records fail the gate. CI runs the same command on every push and pull request.

## Deploy

Cloudflare Pages project **polyglotarium** → https://polyglotarium.pages.dev

- Build command: `python3 tools/build_site.py`
- Output directory: `dist`
- No environment variables, no bindings, no secrets.

Every push to `main` rebuilds and republishes. If a build fails, the previous deployment stays live.

## Layout

```text
.
├── skills/coding-master/     the pack: SKILL.md, references, sutra, scripts, tools, evals
├── tools/build_site.py       renders the pack into dist/
├── tools/mdrender.py         the markdown renderer the site uses
├── polyglotarium/            the agent runtime: loop, tools, policy, hooks, session, MCP
├── tools/check.py            one command: tests, build, rules, defect scan
├── tests/                    pack and build checks
├── dist/                     generated site
└── README.md · ABOUT.md · CHANGELOG.md · SECURITY.md · LICENSE · VERSION
```

## Licence

MIT — see [LICENSE](https://github.com/galeoindus/polyglotarium/blob/main/LICENSE). It covers the code, the site and the written references in this repository.

Language names and tool names belong to their owners and are used descriptively. Every reference is original prose written for this pack; no documentation text is copied. Commands are given as they are documented by the tools themselves, and a reference is not a substitute for the tool's own `--help` at the version you run.

## History

Releases 1.0 to 6.0 of this repository carried a multilingual language-pack library, and 5.x/6.x carried a bounded English–Hindi translation engine. Both are gone: the packs, the engine, the transfer rules and their documentation were removed in 6.0.0 and 7.0.0. The earlier tree is still in the git history; the coding pack and runtime are now developed on the 7.x release line.
