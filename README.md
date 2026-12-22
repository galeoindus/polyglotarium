# Polyglotarium

A reference library for people who write and fix software. Sixty language
references, fourteen playbooks, ninety-one defect rules, and the tooling that
checks them. It ships twice: as a static site, and as an agent skill called
**Coding Master**.

- **Read it:** https://polyglotarium.pages.dev
- **Use it as a skill:** copy `skills/coding-master/` into your agent's skills folder
- **Site version:** 8.6.2 · **Skill version:** 2.3.0 · **Licence:** MIT
- **Visual system:** `docs/design-system-8.6.0.md` · **Screenshots:** `design-previews/`

---

## What is in here

| Path | Count | What it is |
| --- | --- | --- |
| `skills/coding-master/references/languages/` | 60 + one combined file | One reference per language, each with the same parts in the same order |
| `skills/coding-master/references/core/` | 14 | Playbooks: debugging, defect taxonomy, static analysis, testing, profiling, concurrency, secrets, review, archives, cloning, porting, build systems, error decoding, APK analysis |
| `skills/coding-master/language/sutra/` | 91 rules | Sutra, a small declarative language for defects: condition, severity, message, fix |
| `skills/coding-master/scripts/py/` | 8 | `cm_apk`, `sutra`, `cm_scan`, `cm_triage`, `cm_unpack`, `cm_bundle`, the `cm` wrapper and the MCP server — standard library only |
| `skills/coding-master/tools/rust/` | 4 binaries | `cm-scan`, `cm-triage`, `cm-map`, `sutra-check` — no external crates |
| `skills/coding-master/evals/` | 10 | Worked prompts, each stating what a good answer must contain |
| `tools/build_site.py` | 1 | Renders the pack into `dist/` |
| `tools/styles/` | 5 | The stylesheet in five layers — tokens, layout, components, modules, responsive — concatenated in order at build time into one file, so the browser still makes one request |

### The parts of a language reference

**Poster** · **Snapshot** · **Project structure** · **Toolchain** · **Idioms that matter** · **Top defects** · **Debugging** · **Error decoder** · **Performance** · **Security** · **Review checklist** · **Primary sources and version checks**

The poster is the set of facts you want before reading prose: paradigm, runtime,
package and build tool, test runner, linter, formatter, debugger, profiler. The
defect table is twelve to eighteen rows of *what it looks like* and *the fix*.
The error decoder takes the message you actually got and says what it means and
what to do next. Every page ends with the primary sources it was checked
against, and says which claims depend on the version you are running.

## The agent runtime

`polyglotarium/` is a coding-agent runtime: one workspace, seven tools, four
permission modes, five hooks, an append-only session transcript, subagents and
an MCP client. Standard library only. It has deny-first permissions,
re-authorised hook rewrites, sensitive-file exclusions, transcript redaction,
schema validation and bounded subprocess and MCP operations.

Read the [trust model](docs/trust-model.md) before enabling command execution.
The [language reference policy](docs/language-reference-policy.md) explains how
primary sources and version-sensitive claims are checked.

```bash
python3 -m polyglotarium.cli run "add a retry to the uploader" --workspace . --mode edit
python3 -m polyglotarium.cli tools
python3 -m polyglotarium.cli mcp -- python3 skills/coding-master/scripts/py/cm_mcp.py
```

`POLY_BASE_URL`, `POLY_API_KEY` and `POLY_MODEL` point it at any OpenAI-shaped
endpoint; nothing is written to a file. `docs/agent.md` has the design, the
[trust model](docs/trust-model.md) has the security boundaries, and the
[independent design notes](docs/independent-design-notes.md) record what was
researched and rejected.

## What the site does

- **Full-text search** — `⌘K`, `Ctrl+K` or `/` anywhere. Searches section-level
  document text, headings, tags and technical identifiers, with weighted lexical
  ranking and contextual excerpts. Scoped prefixes: `lang:rust`, `pb:security`,
  `rule:credential`, `tool:scan`, `doc:install`, `eval:`. Results open their source
  section. Search runs locally against a prebuilt static JSON index; no query is
  uploaded and no paid search or AI service is used. This is lexical retrieval,
  not semantic or generative AI search.
- **Problem router** — paste an error or a task on the home page and it names
  the playbook and the language to open. Client-side; nothing is uploaded.
- **Copy buttons** on every command block.
- **Agent rules exporter** — pick a stack at `agent-rules.html` and download an
  `AGENTS.md`.
- **Installable and offline** — manifest, service worker, print stylesheet.
  Visible keyboard focus, touch-sized controls, reduced-motion support, responsive
  layouts, light/dark themes and restrained interaction/scroll animations throughout.
- **Before and after** — twelve defects with the code that causes each one and
  the code that removes it, at `sutra/diffs.html`.
- **Playground** — run any rule against your own code in the browser, at
  `playground/`. No server, no upload.
- **MCP server** — `cm_mcp.py` exposes the references, the scanner and the rule
  engine to a coding agent over stdio.

## Use it

```bash
git clone https://github.com/galeoindus/polyglotarium.git
cp -r polyglotarium/skills/coding-master ~/.your-agent/skills/
```

As a pre-commit hook, a scanner or an MCP server:

```bash
python3 skills/coding-master/scripts/py/cm_scan.py .
python3 skills/coding-master/scripts/py/sutra.py skills/coding-master/language/sutra/rules/*.sutra --check
python3 skills/coding-master/scripts/py/cm_mcp.py
```

## Build the site

```bash
python3 tools/build_site.py     # renders dist/
python3 tools/qa_site.py        # structure, links, accessibility, contrast
python3 tools/check.py          # everything: tests, audit, build, QA, rules, scan
```

`build_site.py` is defensive: a missing or malformed reference renders an empty
state on that page instead of failing the build, so editing one file cannot take
the site down. `qa_site.py` is the gate that stops a broken link, a missing
landmark or a low-contrast theme token from reaching `main`.

## Deployment

Cloudflare Pages, project **polyglotarium**, serving `dist/`. Push to `main` and
the project rebuilds.

## Contributing

Read `CONTRIBUTING.md`. In short: one claim per sentence, a source for anything
that could rot, and run `python3 tools/check.py` before you open a pull request.
