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

Each hazard has a cheap detection, before you extract anything:

```bash
# traversal and absolute paths in the member list
unzip -l archive.zip | awk '{print $4}' | grep -E '^(/|\.\./)' 
# symlinks: the 7th character of the permission field is 'l'
zipinfo -l archive.zip | awk '$1 ~ /^l/'
# the claimed total uncompressed size, which is only a claim
unzip -l archive.zip | tail -1
# compression ratio per member: anything above ~1000:1 is suspicious
zipinfo -v archive.zip | grep -E 'compressed size|uncompressed size'
```

For tar the equivalent is `tar -tvzf archive.tar.gz`, where a leading `l` in the mode column marks a symlink and `h` a hardlink — hardlinks matter because a hardlink to `/etc/shadow` followed by a write is a write to `/etc/shadow`.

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

`cm_unpack.py` and `cm_scan.py` are this repository's own scripts, and they exist because the system tools do not enforce limits. If they are not available, the portable equivalent in Python is short enough to write and is the honest fallback:

```python
import os, sys, zipfile
dest = os.path.realpath(sys.argv[2])
budget = 200_000_000
with zipfile.ZipFile(sys.argv[1]) as z:
    total = 0
    for info in z.infolist():
        if info.is_dir():
            continue
        target = os.path.realpath(os.path.join(dest, info.filename))
        if os.path.commonpath([dest, target]) != dest:
            print("SKIP traversal:", info.filename); continue
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            print("SKIP symlink:", info.filename); continue
        total += info.file_size
        if total > budget:
            sys.exit("abort: uncompressed size budget exceeded")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with z.open(info) as src, open(target, "wb") as out:
            out.write(src.read(min(info.file_size, 50_000_000)))
```

That is roughly the whole of the hazard set: containment, symlink refusal, and a size budget. It is thirty lines because the problem is thirty lines, and it is worth having rather than trusting a tool whose traversal behaviour varies by build.

For nested archives, repeat — and be more suspicious, not less: nesting is a common way to hide a payload from a single-file inspection. A `.zip` containing a `.tar.gz` containing a `.7z` is not a packaging accident in a project that has any other way to ship.

### If you must use system tools

```bash
unzip -l archive.zip                 # list first
unzip -q archive.zip -d dest/        # modern Info-ZIP strips '..' and leading '/', but older builds and other implementations do not
tar -tzf archive.tar.gz              # list
tar -xzf archive.tar.gz -C dest/ --no-same-owner --no-same-permissions
7z l archive.7z ; 7z x archive.7z -odest
bsdtar -tf archive.zip ; bsdtar -xf archive.zip -C dest/   # libarchive, handles many formats
```

The `--no-same-owner` and `--no-same-permissions` flags on tar are not cosmetic: a tarball can carry a setuid bit or a UID, and extracting as root with those honoured is a privilege escalation in one command. Extract as an unprivileged user, into a directory that user owns, and never as root.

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

The commands that answer each, in one pass:

```bash
# 1. languages by line count (extension-agnostic, skips build output)
rg --files -g '!node_modules' -g '!vendor' -g '!dist' -g '!.venv' \
  | sed 's/.*\.//' | sort | uniq -c | sort -rn | head -15

# 2 + 4. the manifest, and the exact build command it declares
cat package.json | jq '{name,scripts,engines,dependencies:(.dependencies|keys)}' 2>/dev/null
cat pyproject.toml 2>/dev/null | head -40 ; cat go.mod 2>/dev/null | head -20

# 3. entry points
rg -l 'func main\(|if __name__ == .__main__.|^fn main\(' --type-add 'any:*' -tany .

# 5. dependency count and native deps
jq '.dependencies|length' package.json 2>/dev/null
rg -n 'gcc|cmake|node-gyp|libpq|openssl' package.json pyproject.toml Cargo.toml 2>/dev/null

# 6. tests
rg --files -g '*test*' -g '*spec*' -g '!node_modules' | head -30
```

Question 5 is the one people under-weight. A dependency that needs a native build toolchain, a private registry, or a running service turns "just run it" into an hour. Find that out from the manifest, not from a failed install.

## Part 3 — Trust checks on the code itself

Before running anything, and especially before `npm install` / `pip install -e .` / `make`:

- **Read the install/build hooks.** `postinstall`, `preinstall`, `setup.py` custom commands, `build.rs`, Gradle `plugins` blocks, `Makefile` default target. A build script is arbitrary code execution.
- **Look for network calls at import time** — telemetry, licence checks, phone-home.
- **Look for obfuscation** — base64 blobs, minified-only sources, hex strings, `eval`/`exec` on decoded data. A legitimate project has readable source.
- **Check for secrets** already committed (`.env`, `config/*.json`, hardcoded keys) — and do not echo them back.
- **Check the licence** if the code will be reused. No `LICENSE` file means all rights reserved, whatever the README says.
- **Check size anomalies**: one file with 40,000 lines, or a binary blob in a source repo.

The exact greps for the first three:

```bash
# install hooks that run before you have read anything
jq '.scripts | with_entries(select(.key|test("pre|post")))' package.json
rg -n 'cmdclass|install_requires|subprocess|urllib|requests\.' setup.py
rg -n 'Command::new|include!|env!' build.rs | head

# network at import time
rg -n 'requests\.get|urllib|fetch\(|http\.Get' --max-count 3 -g '*.py' -g '*.js' -g '*.go' | head -20

# obfuscation signals
rg -n 'eval\(|exec\(|Function\(|atob\(|base64 -d|fromCharCode' -g '!node_modules' | head -20
rg -n --pcre2 '[A-Za-z0-9+/]{200,}={0,2}' -g '*.py' -g '*.js' | head

# binaries in a source tree
rg --files | while read f; do file -b "$f" | grep -q ELF && echo "$f"; done
```

Any single hit is not proof. A base64 blob in a test fixture is normal; a base64 blob piped into `exec` at import time is not. Read the surrounding ten lines before deciding, and never run a build hook you have not read.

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

The isolation is worth being deliberate about, because "carefully" is not a procedure:

- **A fresh directory per project**, outside any path the project's own scripts might glob.
- **No credentials in the environment.** Run with a scrubbed env (`env -i PATH="$PATH" HOME="$PWD/home" ...`) so a build hook cannot read your cloud tokens.
- **No network if the build does not need it.** `unshare -n` or a container with `--network=none` proves the install does not phone home.
- **`npm ci`, not `npm install`.** `ci` respects the lockfile and fails if it and `package.json` disagree; `install` silently rewrites the lockfile, which destroys your ability to compare.
- **`pip install --no-deps` first**, to see the declared dependencies before any of them run a build hook, then install the rest.
- **Time-box the attempt.** If the install has not converged in ten minutes, stop and report the exact failure rather than fighting it.

```bash
# the isolated run, as one sequence
mkdir -p /scratch/work/run && cd /scratch/work/run
env -i PATH="$PATH" HOME="$PWD" bash --noprofile --norc -c '
  set -eux
  python3 -m venv .venv && . .venv/bin/activate
  pip install --no-deps -r requirements.txt && pip install -r requirements.txt
  pytest -q || echo "TESTS FAILED: exit $?"
'
```

## Part 5 — Report the inventory, then work

Before you change or clone anything, give the user a short map:

```text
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

Two lines in that template do the most work. **"Tests"** tells the reader whether the project is trustworthy at all: 84 tests with 13 failures is a project mid-refactor, and any change you make is on top of unknown state. **"Not run"** tells them how much of the map is evidence and how much is inference — a map built from file names is a different artifact from one built from a passing suite, and conflating them is how confident-sounding wrong reports happen.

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

Three more that come up often enough to be worth the commands:

```bash
# a zip with a single top-level directory, which you probably want to flatten
unzip -q archive.zip -d out && mv out/*/ . 2>/dev/null

# an archive split into parts (archive.zip.001, .002, ...)
7z x archive.zip.001          # 7z reassembles parts automatically

# a tar.gz that is actually a tar of tars, or a gzip of something else
file archive.tar.gz           # says "gzip compressed data" — the inner type matters
tar -tzf archive.tar.gz | head -3
```

## Part 7 — Git history forensics

A repository's history is evidence, and it is usually more informative than the working tree: what was removed, what was force-pushed, what was committed and then deleted, and who touched the risky file last.

```bash
# the shape of the repo in ten seconds
git log --oneline -20
git shortlog -sn --no-merges | head
git log --stat -5
git diff HEAD~5 --stat
git tag --sort=-creatordate | head -5
git branch -a
```

Then the questions that matter for a review:

```bash
# what changed recently in the file I am about to change, and why
git log --follow -p -- path/to/file.py | head -200
git log -S 'the_function_name' --oneline          # commits that added/removed a string
git log --since='6 months ago' --pretty='%h %ad %s' --date=short -- src/

# deleted files, which are often the interesting ones
git log --diff-filter=D --name-only --pretty=format:'%h %s' | head -40

# files that change together (hidden coupling)
git log --name-only --pretty=format: | sort | uniq -c | sort -rn | head -20

# a secret that was committed and then removed
git log --all --oneline -- '*.env' '*.pem' '*.key'
git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(rest)' \
  | awk '/^blob/ {print $2}' | grep -Ei '\.(env|pem|key|p12)$'
```

Four things this finds that reading the tree cannot:

1. **A secret in history but not in the tree.** Deleted in a later commit, still in every clone. Rotation is the fix, not deletion.
2. **A vendored dependency with a CVE** that was removed from the manifest but whose code is still present.
3. **The reason for a strange line.** `git log -S` finds the commit that introduced it, and the message usually explains it.
4. **A force-push or a rewrite.** `git reflog` on a local clone, or a `git log` whose hashes all share a suspiciously recent date, tells you the history is not the original.

Check the size of the history too, because a repository that is 2 GB for 40 MB of source is carrying something:

```bash
git count-objects -vH
git rev-list --objects --all | git cat-file --batch-check='%(objectsize) %(rest)' \
  | sort -rn | head -20
```

The largest blobs are almost always a committed build artefact, a database dump, or a video — and any of them may contain data that should not be in the repository.

## A worked example

An archive arrives with "our service, please fix the login bug".

```text
1  list        cm_unpack.py app.zip --list
               -> 1,204 members, one named '../../.bashrc', two symlinks, and a
                  14 MB 'app.bin' inside a directory of Python sources
2  extract     rejected the traversal member and both symlinks; extracted 1,201
               members, 38 MB, inside /scratch/work/incoming/app
3  inventory   Python 78%, SQL 9%, JS 5%. FastAPI + Postgres + a Vue frontend.
               Entry: app/main.py. Tests: 61 pytest, 3 vitest.
4  hooks       package.json has "postinstall": "node scripts/patch-env.js"
               -> read it: it writes .env from a template. Benign, but it would
                  have overwritten a real .env if one had been present.
               setup.py has no custom commands. No build.rs. Makefile default
               target runs tests only.
5  secrets     rg found a live-looking Stripe key in config/dev.py, committed.
               Not echoed into the report; flagged for rotation.
6  run         venv + pip install -r requirements.txt (no lockfile, 41 packages)
               pytest -q -> 58 passed, 3 failed: two need a live Postgres, one
               asserts on a timezone that differs from this machine's
7  report      the map above, plus: "the login bug is in app/auth.py:118, a
               bcrypt verify against a hash truncated by a VARCHAR(50) column"
```

Two hours, of which the actual bug was twenty minutes. The other hundred minutes were the traversal member, the live key, and the three failing tests — none of which were in the request, and all of which mattered more than the bug.

The counter-case, which happens just as often: an archive with no manifest, no tests, and a single 9,000-line `main.py` with a base64 blob at the top. The right output there is a two-line report — "no manifest, no tests, one obfuscated module; I will not run this" — and a question about provenance. Not every archive deserves an hour.

## What to record

The inventory note is the deliverable, and it should survive the session:

```text
Source       app.zip, received 2026-12-20, no checksum provided
Integrity    SHA-256 of the archive: <hash>  (recorded so a resend can be compared)
Hazards      1 traversal member (rejected), 2 symlinks (rejected), 1 14 MB blob
Kind         FastAPI + Postgres + Vue; entry app/main.py
Build        pip install -r requirements.txt (no lockfile); npm ci in frontend/
Tests        58 pass / 3 fail (2 need live DB, 1 timezone-dependent)
Findings     live Stripe key in config/dev.py:12 — rotate, then remove
             postinstall writes .env; would clobber an existing one
Not verified no run of the frontend; no Docker build; no migration run
```

Record the hash. It costs one command and it is the only way to answer "is this the same file I reviewed last week" when someone resends the archive with a different name.

## When to stop

Forensics is unbounded — every archive contains another archive, and every repository has one more branch. Stop when the map is good enough to act on.

Stop when:

- **The eight inventory questions are answered** and the build either runs or has a stated reason it cannot. That is a complete first pass.
- **The trust checks are clear or the risk is named.** "One obfuscated module, unread, therefore not run" is a finished conclusion, not an incomplete one.
- **The remaining unknowns need the owner.** A private registry credential, a database dump, a licence question — report and ask, do not guess.
- **You are reading code to understand the project rather than to answer the question you were asked.** The inventory is for orientation; the task is the task.
- **The archive cannot be run at all.** Say so in the report, work from source, and make clear which conclusions are static.

Two things are never optional, whatever the time pressure: **do not extract outside the destination**, and **do not run a build hook you have not read**. Everything else in this file is a heuristic; those two are the floor.
