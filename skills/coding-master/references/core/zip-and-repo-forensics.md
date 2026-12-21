# ZIP and Repository Forensics

When an archive or an unknown repository arrives, the goal is: unpack it safely, understand it before reading code, and never execute something hostile. Order matters — safety first, then inventory, then study.

## Part 1 — Unpack safely

An archive from an untrusted source is executable content. Treat it that way.

### The four hazards

| Hazard | What it is | Guard |
|---|---|---|
| **Zip-slip / path traversal** | a member named `../../.ssh/authorized_keys` or `/etc/cron.d/x` escapes the target | resolve each member and verify it stays inside the destination; reject absolute paths and `..` |
| **Archive bomb** | a small file that expands to petabytes (nested, or a 10⁹:1 deflate ratio) | cap total uncompressed bytes and member count; cap per-member size |
| **Symlink escape** | a member that is a symlink to `/` or to a parent, so later writes follow it | skip symlinks (or verify their target stays inside) |
| **Executable payload** | a `.sh`/`.exe`/`install` script, or a build file that runs code on install | read build files before building; never run a script you have not read |

### The safe procedure

```bash
# 1. Inspect without extracting
python3 scripts/py/cm_unpack.py archive.zip --list

# 2. Extract into a fresh directory with limits enforced
python3 scripts/py/cm_unpack.py archive.zip --dest /scratch/work/incoming --max-bytes 200000000

# 3. Inventory
python3 scripts/py/cm_scan.py /scratch/work/incoming --format md

# 4. Read the build files BEFORE building
cat incoming/*/package.json incoming/*/Makefile incoming/*/setup.py incoming/*/build.gradle 2>/dev/null
```

For nested archives, repeat — and be more suspicious, not less: nesting is a common way to hide a payload from a single-file inspection.

### If you must use system tools

```bash
unzip -l archive.zip                 # list first
unzip -q archive.zip -d dest/        # note: unzip itself does NOT stop traversal in all builds
tar -tzf archive.tar.gz              # list
tar -xzf archive.tar.gz -C dest/ --no-same-owner --no-same-permissions
7z l archive.7z ; 7z x archive.7z -odest
```

`cm_unpack.py` is preferred because it enforces the limits. If you use system tools, list first and read the names.

## Part 2 — Inventory before reading code

Answer these eight questions from files, not from guessing. `cm_scan.py` prints most of them.

1. **What languages, how much of each?** File count and line count per extension. This decides which language reference to open.
2. **What kind of project?** Library · CLI · web service · frontend · mobile · data pipeline · monorepo · exercise/assignment. The manifest tells you (`package.json`, `Cargo.toml`, `pom.xml`, `go.mod`, `pyproject.toml`, `*.csproj`, `pubspec.yaml`, `Gemfile`, `composer.json`, `mix.exs`, `CMakeLists.txt`, `build.zig`).
3. **Where does it start?** Entry points: `main.*`, `index.*`, `app.*`, `server.*`, `__main__`, `cmd/*/main.go`, `bin/*`, a Dockerfile `CMD`, a `package.json` `scripts.start`.
4. **How is it built and run?** The exact commands from the project's own files — not your favourite ones. Note the version constraints (`rust-toolchain.toml`, `.nvmrc`, `.python-version`, `engines`).
5. **What does it depend on?** Manifest plus lockfile. Look for native deps, private registries, services it expects (DB, queue, S3).
6. **What tests exist?** Test directories and the framework. Tests are the executable specification — read them before the implementation.
7. **What is documented?** README, docs/, ADRs, CHANGELOG, comments at the top of modules. `CHANGELOG` tells you what recently broke.
8. **What is the state of the repo?** `git log --oneline -20`, `git status`, `git branch -a`, `git tag`. A single "initial commit" means no history to mine. Recent commits name the current work.

```bash
git log --oneline -20
git shortlog -sn --no-merges | head
git log --stat -5
git diff HEAD~5 --stat
```

## Part 3 — Trust checks on the code itself

Before running anything, and especially before `npm install` / `pip install -e .` / `make`:

- **Read the install/build hooks.** `postinstall`, `preinstall`, `setup.py` custom commands, `build.rs`, Gradle `plugins` blocks, `Makefile` default target. A build script is arbitrary code execution.
- **Look for network calls at import time** — telemetry, licence checks, phone-home.
- **Look for obfuscation** — base64 blobs, minified-only sources, hex strings, `eval`/`exec` on decoded data. A legitimate project has readable source.
- **Check for secrets** already committed (`.env`, `config/*.json`, hardcoded keys) — and do not echo them back.
- **Check the licence** if the code will be reused. No `LICENSE` file means all rights reserved, whatever the README says.
- **Check size anomalies**: one file with 40,000 lines, or a binary blob in a source repo.

If the project cannot be run safely here (it needs Windows, a GPU, a database you do not have, or network access that is blocked), say so and work from the source instead — do not fake a run.

## Part 4 — Run it, carefully

```bash
# isolated directory, no writes outside it
cd incoming/project
cat README* | head -80                       # the author's own instructions first
ls -a                                        # look for .env.example, docker-compose, Makefile
# install with the project's own tool, into a local venv/node_modules
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
npm ci                                       # ci, not install: uses the lockfile
cargo build
```

Rules: never `sudo`, never install globally, never run an unknown script with network access you have not read. If the tests pass, you have a working baseline; if they fail, that is your first finding, and the failure text is the map.

## Part 5 — Report the inventory, then work

Before you change or clone anything, give the user a short map:

```
Languages     Python 62%, SQL 8%, shell 3%
Kind          FastAPI service + Postgres
Entry point   app/main.py:create_app
Build/run     pip install -r requirements.txt ; uvicorn app.main:app
Tests         pytest, 84 tests, 71 pass / 13 fail (2 fixtures need a live DB)
Deps          41 (2 native: psycopg2, pillow) — 3 outdated, 1 flagged by pip-audit
Notable       no lockfile; secrets read from env; a 2,400-line models.py
Not run       nothing executed (deps not installed yet)
```

That map is what makes the next hour efficient. Without it, people read files at random for an hour and then rewrite something that already worked.

## Part 6 — Common archive situations

| Situation | Move |
|---|---|
| Windows-created zip, mangled names | `cm_unpack.py` decodes with UTF-8 then CP437 fallback; if names are still broken, `unzip -O cp437` |
| `.rar` / `.7z` | `7z x` if available; otherwise report the limitation and ask for a zip |
| Password-protected | ask for the password; never attempt to crack |
| Nested archives | unpack one level at a time into separate directories, listing each |
| Huge archive (GBs) | `--list` first, then extract only the paths you need (`--include`) |
| `node_modules`/`.venv`/`dist` inside | exclude on extract; they are build output, not source |
| Git repo with no working tree (bare) | `git --git-dir=repo.git log`, then `git clone repo.git work/` |
| Only a binary, no source | decompile only if asked and permitted; otherwise treat as a black box and test behaviour |
