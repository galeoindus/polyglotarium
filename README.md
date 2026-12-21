# Polyglotarium

**A coding knowledge library, built around the Coding Master skill.** Write it, read it, break it, fix it, review it, port it — or open a stranger's archive or APK and tell the author exactly what is wrong and what to change.

This repository holds the skill pack and the static site generated from it. The site is titled Polyglotarium; the pack inside it is Coding Master.

- **Site:** https://polyglotarium.pages.dev
- **Skill version:** 2.0.0 · **Repository release:** 7.0.0

## What is in the pack

| Part | Count | What it is |
| --- | --- | --- |
| `references/languages/` | 60 + one combined file | Per-language reference: snapshot, layout and commands, idioms, top defects, debugging, review checklist |
| `references/core/` | 14 | Cross-cutting playbooks: debugging, defect taxonomy, static analysis, testing, profiling, concurrency, security, review, archives, cloning, porting, build systems, error decoding, APK analysis |
| `language/sutra/` | 89 rules | Sutra, a small declarative language for defects — condition, severity, message, fix |
| `scripts/py/` | 6 | `cm_apk`, `sutra`, `cm_scan`, `cm_triage`, `cm_unpack`, `cm_bundle` — standard library only |
| `tools/rust/` | 4 binaries | `cm-scan`, `cm-triage`, `cm-map`, `sutra-check` — no external crates |
| `evals/` | 8 | Test prompts, each stating what a good answer must contain |
| `tests/` | 1 fixture builder | Synthetic APK for the analysis tooling |

## Use it

```bash
git clone https://github.com/galeoindus/polyglotarium.git
cp -r polyglotarium/skills/coding-master ~/.your-agent/skills/
```

An agent loads `SKILL.md` and opens a reference only when the turn needs it. As a person, start at the language you are working in, then the playbook that matches the failure.

## Build the site

Requires Python 3.10+. No third-party packages.

```bash
python3 tools/build_site.py            # writes dist/
python3 -m unittest discover -s tests  # pack + build checks
python3 -m http.server 8000 --directory dist
```

## Check everything before you push

```bash
python3 tools/check.py
```

That runs the tests, the site build, the Sutra rule grammar, and a defect scan of this repository's own code with the skill's own rules — failing on any high-severity finding. CI runs the same command on every push and pull request, so a defect in this repo is caught by the rules this repo ships.

The builder is defensive: a missing or malformed reference renders as an empty state on that page instead of failing the build, so editing one file can never take the site down.

## Deploy

Cloudflare Pages project **polyglotarium**:

- Build command: `python3 tools/build_site.py`
- Output directory: `dist`
- No environment variables, no bindings, no secrets.

Every push to `main` rebuilds and republishes. If a build fails, the previous deployment stays live.

## Layout

```text
.
├── skills/coding-master/     the pack: SKILL.md, references, sutra, scripts, tools, evals
├── tools/build_site.py       renders the pack into dist/
├── tests/                    pack and build checks
├── dist/                     generated site
├── README.md · ABOUT.md · CHANGELOG.md · VERSION
└── LICENSE
```

## History

Releases 1.0 to 6.0 of this repository carried a multilingual language-pack library, and 5.x/6.x carried a bounded English–Hindi translation engine. Both have been removed: the repository now holds the coding skill and nothing else. The earlier tree is still in the git history.

## Licence

See `LICENSE`.
