# Build Systems and Toolchains

Most "it doesn't build" problems are not code problems. They are environment, dependency or cache problems, and they are diagnosable in a fixed order. The code is usually fine; the machine is usually not what the author's machine was.

The single most useful habit: treat the build as a program with inputs (toolchain, lockfile, source, environment, cache) and one output (an artefact or a failure). When the output changes and the source did not, one of the other four inputs changed. Naming which one is the whole job.

## The build systems, per ecosystem

| Ecosystem | Build / package | Manifest | Lockfile | Run tests |
|---|---|---|---|---|
| Python | pip, uv, poetry, hatch, pdm | `pyproject.toml`, `requirements.txt`, `setup.py` | `uv.lock`, `poetry.lock`, `pdm.lock`, `requirements.lock` | `pytest`, `python -m unittest` |
| Rust | cargo | `Cargo.toml` | `Cargo.lock` | `cargo test` |
| Node | npm, pnpm, yarn, bun | `package.json` | `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `bun.lockb` | `npm test`, `pnpm test` |
| Java | maven, gradle | `pom.xml`, `build.gradle(.kts)` | none by default; gradle can lock (`gradle.lockfile`) | `mvn test`, `./gradlew test` |
| C# / .NET | msbuild, dotnet | `*.csproj`, `*.sln`, `Directory.Build.props` | `packages.lock.json` (opt-in) | `dotnet test` |
| C / C++ | make, cmake, meson, bazel, autotools | `Makefile`, `CMakeLists.txt`, `meson.build`, `BUILD.bazel` | none; vendored deps or a superbuild | `ctest`, `meson test`, `bazel test //...` |
| Go | go tool | `go.mod` | `go.sum` (hashes, not a resolution lock) | `go test ./...` |
| Kotlin | gradle | `build.gradle.kts` | `gradle.lockfile` (opt-in) | `./gradlew test` |
| Swift | swiftpm, xcodebuild | `Package.swift`, `*.xcodeproj` | `Package.resolved` | `swift test` |
| Ruby | bundler | `Gemfile`, `*.gemspec` | `Gemfile.lock` | `bundle exec rspec` |
| PHP | composer | `composer.json` | `composer.lock` | `vendor/bin/phpunit` |
| Elixir | mix | `mix.exs` | `mix.lock` | `mix test` |
| Dart / Flutter | pub | `pubspec.yaml` | `pubspec.lock` | `dart test`, `flutter test` |
| Scala | sbt, mill | `build.sbt`, `build.sc` | none | `sbt test` |
| Haskell | cabal, stack | `*.cabal`, `stack.yaml` | `cabal.project.freeze`, `stack.yaml.lock` | `cabal test`, `stack test` |
| Android | gradle + AGP | `build.gradle(.kts)`, `settings.gradle` | `gradle.lockfile` (opt-in) | `./gradlew test` |

**Always use the project's own command.** If a `Makefile` has `make dev`, that is the run command, not `npm run dev`. If the repo has `./gradlew`, use it and not the system `gradle`: the wrapper pins the Gradle version, and the system one will be a different version than the build expects. Same for `./mvnw` and `mise run` / `just`.

Three notes on the lockfile column, because it is the column people get wrong:

- **`go.sum` is not a lockfile.** It records the hashes of the modules selected by MVS, and MVS is deterministic given `go.mod`, so there is nothing else to lock. `go mod tidy` changes `go.sum` when it changes the selection, which is why a diff there is meaningful.
- **Maven has no lockfile and this is a real reproducibility gap.** Version ranges and `LATEST`/`RELEASE` resolve at build time; a `SNAPSHOT` dependency can change under you between two builds an hour apart. `mvn versions:display-dependency-updates` shows what moved; pin every version to fix it.
- **Gradle locking is off by default.** `dependencyLocking { lockAllConfigurations() }` plus `./gradlew dependencies --write-locks` produces the lockfile. Without it, `+` ranges resolve to whatever is newest today.

## The diagnosis ladder

Work top to bottom; each step rules out a whole class.

```text
1  Read the FIRST error            not the last, not the summary
2  Check the toolchain version     the project's pinned version, not yours
3  Check dependencies resolve      clean install from the lockfile
4  Clear the cache                 a stale build artefact is a top-3 cause
5  Check the environment           env vars, PATH, proxies, locale
6  Check native/system deps        headers, libs, compilers, Python dev headers
7  Check permissions and disk      write access, inodes, free space
8  Only now read the code          if 1-7 are clean, it is a real code error
```

Steps 1 to 4 resolve the majority. The order is deliberate: each step is cheaper than the next, and step 8 is the expensive one.

### 1. Read the first error

Compilers cascade. One missing import produces forty errors, the first of which is the real one. Same for linker errors (the first undefined symbol is the cause, the rest are consequences), TypeScript (the first type error usually explains the rest because inference propagates the bad type), and C++ templates (the *instantiation* line names the real type; the "required from here" chain is the trail).

```bash
make 2>&1 | head -40                    # first error, not the tail
cargo build 2>&1 | rg -m1 '^error'      # cargo already orders well
tsc --noEmit 2>&1 | head -5
```

Also distinguish **error** from **warning** from **note**. A build that fails on a warning (`-Werror`) needs the warning read as an error; a build that fails with a wall of warnings usually has one error buried at the end of each file's block.

### 2. Toolchain version

```bash
node -v ; npm -v ; python3 --version ; rustc --version ; go version
java -version ; dotnet --info ; ruby -v ; php -v ; gcc --version ; cmake --version
swift --version ; dart --version ; mix --version
```

Look for the project's pin, in this order of authority:

| File | Ecosystem |
|---|---|
| `.tool-versions` (asdf, mise) | any |
| `.nvmrc`, `.node-version`, `engines` in `package.json`, `.npmrc` `use-node-version` | Node |
| `rust-toolchain.toml`, `rust-toolchain` | Rust |
| `.python-version`, `requires-python` in `pyproject.toml` | Python |
| `global.json` | .NET |
| `go` directive in `go.mod` | Go |
| `.sdkmanrc`, `gradle/wrapper/gradle-wrapper.properties`, `distributionUrl` | JVM |
| `mise.toml`, `flake.nix`, `devbox.json`, `.devcontainer/` | any |

A mismatch explains an enormous share of "works on my machine". The version in `go.mod`'s `go` line is a minimum, not a pin — Go 1.21+ toolchain directives (`toolchain go1.23.4`) do pin.

### 3. Dependencies

```bash
rm -rf node_modules && npm ci                 # ci = from the lockfile, deterministic
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt --no-cache-dir
uv sync --frozen                              # uv: frozen = refuse to update the lock
cargo build --locked                          # locked = fail if Cargo.lock would change
go mod download && go mod verify
mvn -U clean install -DskipTests              # -U forces snapshot/metadata refresh
dotnet restore --force
bundle install --frozen-deployment-mode 2>/dev/null || bundle install --frozen
composer install --no-dev --prefer-dist
```

"No matching version found", "unable to resolve dependency", "no version of X satisfies" are registry, version-range or network problems, not code problems. Check three things: the registry is reachable, the proxy settings are right, and the lockfile is consistent with the manifest. A lockfile that disagrees with the manifest is usually a merge artefact — two branches added dependencies and the lock was resolved from one side.

```bash
npm ci --dry-run 2>&1 | head             # does the lock match package.json?
cargo metadata --locked --format-version 1 >/dev/null && echo lock-ok
pip install --dry-run -r requirements.txt 2>&1 | tail -20
```

### 4. Caches

The single most common cause of "it built fine yesterday". Build systems cache aggressively and invalidate imperfectly, and the failures they produce look like source errors.

```bash
cargo clean                                    # Rust
rm -rf node_modules .next dist .turbo .parcel-cache   # Node
npm cache clean --force                        # only if the package cache is corrupt
go clean -modcache -cache                      # Go
mvn clean ; ./gradlew clean --refresh-dependencies
dotnet nuget locals all --clear
rm -rf build/ dist/ .venv/ __pycache__/ *.pyc  # Python/C
pip cache purge
bazel clean --expunge                          # Bazel, including the output base
```

CI caches are a separate cache and are the usual culprit when local builds pass and CI fails. A cache key that omits the lockfile hash, or that caches `node_modules` across OS versions, produces exactly this. Bump the key to test the hypothesis; the build either fixes itself (cache) or does not (not cache).

### 5. Environment

- `PATH` — is the tool you think you are calling the one being called? `which -a python3 node java gcc`. A virtualenv or a `pyenv shim` earlier in `PATH` is the classic.
- **Proxies** — `HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`; a proxy that intercepts TLS breaks package managers with `SELF_SIGNED_CERT_IN_CHAIN` or `certificate verify failed`. `NO_PROXY` must include the internal registry or the internal registry gets proxied and times out.
- **Locale** — `LANG=C` breaks UTF-8 source files in older toolchains; the Turkish locale breaks case-insensitive comparisons (`I`.lower() is `ı`) in build scripts and in some Java tooling.
- **Env vars the build needs** — a missing `API_URL` at build time fails a frontend build with a message about a different module. Compare `env | sort` between the two machines.
- **Case-insensitive filesystem** — a file named `Button.tsx` imported as `./button` works on macOS (APFS default is case-insensitive) and fails on Linux CI. `git config core.ignorecase` hides it further.
- **Line endings** — `core.autocrlf=true` on Windows rewrites files on checkout; a shell script then fails with `bad interpreter: /bin/bash^M`.
- **Shell** — `sh` vs `bash` vs `zsh`; a script with `[[ ]]` fails under `sh`. CI often uses `/bin/sh` (dash on Debian).

### 6. Native and system dependencies

The classic messages and what they mean:

| Message | Meaning | Fix |
|---|---|---|
| `Python.h: No such file or directory` | Python dev headers missing | `apt install python3-dev` (needs root; else use a wheel or a container) |
| `linker command failed` / `cannot find -lfoo` | library or its dev package missing | install the `-dev`/`-devel` package; check `-L` paths |
| `error: linker 'cc' not found` | no C toolchain | install `build-essential` / `xcode-select --install` |
| `pkg-config: command not found` | pkg-config missing | install `pkg-config` and the `.pc` files it looks for |
| `gyp ERR! stack Error: not found: make` | node-gyp needs a toolchain | install `make` and a compiler |
| `Could not find a version that satisfies the requirement` | wrong Python version, or no wheel for this platform | pin, or build from source, or use a different platform tag |
| `incompatible architecture (have 'arm64', need 'x86_64')` | native module built for another CPU | reinstall under the right arch; `arch -x86_64` on Apple silicon |
| `GLIBC_2.34 not found` | binary built on a newer distro than the runtime | build in an older image, or a container matching production |
| `error while loading shared libraries: libfoo.so.3` | runtime lib missing or wrong soname | install it, or set `LD_LIBRARY_PATH` deliberately |
| `ERR_OSSL_EVP_UNSUPPORTED` | Node 17+ and an old webpack/hash that needs the legacy OpenSSL provider | upgrade the tool, or `NODE_OPTIONS=--openssl-legacy-provider` as a stopgap |
| `JavaScript heap out of memory` | Node build exceeded the default old-space | `NODE_OPTIONS=--max-old-space-size=4096` |
| `Killed` with no message | OOM killer during compile | reduce parallelism (`-j2`), or add memory/swap |

For Python specifically, the wheel question decides most of these: `pip download --only-binary=:all: <pkg>` tells you whether a wheel exists for your platform and Python version before you spend time on headers. `manylinux` tags in the filename (`manylinux_2_28_x86_64`) name the minimum glibc, which is why a `manylinux_2_34` wheel will not install on Ubuntu 20.04.

### 7. Permissions and disk

`EACCES`, `Permission denied`, `Read-only file system`, `No space left on device`. The last one also causes bizarre compile errors, truncated `.o` files, and "database is locked" from SQLite.

```bash
df -h .            # space
df -i .            # inodes: a directory with a million tiny files runs out of these first
ls -ld node_modules target build   # owned by root after a sudo install?
find . -maxdepth 2 -user root -ls | head
```

A `sudo npm install` leaves root-owned files that a normal user cannot rewrite; the error appears on the next build, not on the install, which is why people do not connect the two. Fix with `chown -R $(id -u):$(id -g) .`, not with more `sudo`.

### 8. Only now read the code

If steps 1–7 are clean, it is a real code error: a genuine type mismatch, a genuine missing import, a genuine circular dependency. This is the step where reading the source is the right tool. Getting here without having done 1–7 is why people spend three hours on a stale `target/` directory.

## Reading a build log

A build log is 4,000 lines of which six matter. The shape:

```text
[1/214] Compiling src/foo.cc                       <- progress, ignore
src/foo.cc:41:12: error: no matching function for  <- THE error; note file:line:col
  call to 'parse'
    return parse(input, 3);
           ^~~~~
src/foo.cc:41:12: note: candidate expects 2       <- the reason, in a note
src/foo.cc:88:3: warning: unused variable         <- warning, ignore unless -Werror
make: *** [Makefile:22: foo.o] Error 1            <- consequence
```

Practical moves:

- `rg -n -m5 'error|Error|FAILED|fatal'` on the log to find the first real failure.
- `... | rg -v '^\s*$|progress|Downloading|Resolving'` to strip the noise.
- In CI, the failing step's log is what matters; earlier steps passing tells you the toolchain was fine up to that point.
- `--verbose`/`-v` when the error is a resolution decision ("why did it pick that version") and not a compile error. Without it, the resolver output is invisible.

## Dependency resolution: what a lockfile actually pins

A lockfile pins the *resolution*, not the *world*. What it does not pin:

- **The registry's contents.** A yanked version, a re-published artefact, or a compromised package at the same version. Hash pinning (`go.sum`, `npm ci` with `integrity`, `cargo`'s checksums in `Cargo.lock`) catches the third case; nothing catches a yank except having the artefact cached.
- **The platform-specific variant.** `package-lock.json` can hold optional dependencies for several platforms; an install on a different OS resolves a different subset. This is why `npm ci` on Alpine after macOS sometimes fails on `esbuild`/`sharp` native binaries — the classic fix is a fresh install on the target platform, not deleting the lock.
- **Build-time behaviour of the dependency.** A `postinstall` script, a `build.rs`, or a setup.py that downloads at install time. `npm ci --ignore-scripts` and `PIP_NO_BUILD_ISOLATION=1` test that.
- **Transitive resolution under ranges.** If two dependencies both declare `^1.2`, the resolver may pick different versions on different days. `npm ls <pkg>`, `cargo tree -d`, `mvn dependency:tree -Dverbose`, `pipdeptree -d 2` show the duplicates.

```bash
npm ls react                    # where does each copy come from
cargo tree -d                   # duplicate crate versions
mvn dependency:tree -Dverbose -Dincludes=com.google.guava
pipdeptree --warn silence | rg -A2 'guava|protobuf'
go mod graph | rg 'example.com/lib'
```

Duplicate copies at different versions cause the hardest-to-diagnose build errors: two type definitions that are structurally identical but nominally different, a singleton registered twice, a classloader conflict in Java, a native library loaded from two paths.

## A worked example

`cargo test` fails on CI, passes locally. The error is:

```text
error: failed to run custom build command for `openssl-sys v0.9.102`
--- stderr
Could not find directory of OpenSSL installation
```

Ladder:

1. **First error.** It is `openssl-sys`'s build script, not the crate under test. The test failure below it is a consequence.
2. **Toolchain.** `rust-toolchain.toml` pins 1.79; CI honours it. Not the cause, but confirms the pin works.
3. **Dependencies.** `cargo build --locked` reproduces locally — no, wait, it does not. Locally the same command succeeds. So the resolution is identical and the difference is environmental.
4. **Cache.** `cargo clean` locally, rebuild: still passes. Not cache.
5. **Environment.** `pkg-config --modversion openssl` locally returns 3.0.13. On CI, `pkg-config` is not installed at all, so `openssl-sys` falls back to a hardcoded search and fails. That is the cause, and it is step 5/6 territory: a missing system tool, not a missing crate.
6. **Fix.** `apt-get install -y pkg-config libssl-dev` in the CI image, or use `openssl-sys` with the `vendored` feature so it compiles OpenSSL itself (`cargo add openssl --features vendored`).

The lesson worth keeping: the error named a crate, and the cause was a missing binary in the image. Two hours can go into reading `openssl-sys`'s source before anyone checks whether `pkg-config` exists.

## Reproducibility — the fix for all of the above

- **Commit the lockfile.** Always, for applications. Libraries sometimes omit it deliberately; that is a choice with a cost, and it should be written down.
- **Pin the toolchain** in a file the project carries (`.nvmrc`, `rust-toolchain.toml`, `global.json`, `.python-version`, `.tool-versions`). A pin nobody enforces is a comment; enforce it in CI with a version check step that fails on mismatch.
- **Build in the same container as production** — the same base image, the same OS, the same architecture. `docker run --rm -v "$PWD:/src" -w /src <image> make` reproduces the CI build locally in one command.
- **No global installs.** Everything project-local: `npx`, `uv run`, `./mvnw`, `./gradlew`. The wrapper is there for a reason; use it. A global `pip install -e .` on a shared machine is how two projects end up fighting over a dependency version.
- **`-Werror` and warnings-as-failures in CI**, so the build does not silently rot. This needs the warnings cleaned up first, or the build is red forever and people stop reading it.
- **Deterministic outputs** where it matters: `SOURCE_DATE_EPOCH` for timestamps in archives, `--no-build-isolation` when the build downloads at install time, `pip install --require-hashes` with a fully hashed requirements file.

```bash
# a hashed lock for pip, and the install that enforces it
pip-compile --generate-hashes -o requirements.lock requirements.in
pip install --require-hashes -r requirements.lock
```

## Monorepos and workspaces

- Run the target's own task runner (`turbo`, `nx`, `bazel`, `melos`, `pnpm -r`, `buck2`), not the raw tool per package — it knows the dependency graph and the cache. `pnpm -r --filter ./packages/api test` is the command, not `cd packages/api && pnpm test`, because the former builds the dependencies first.
- A change in a shared package must rebuild its dependents; if CI did not, that is the bug. Check the runner's graph inputs: a `turbo.json` `inputs` that omits `tsconfig.base.json` means changes to it do not invalidate anything.
- **Check for two copies of the same library** at different versions, as above. In a monorepo this is the default state, not an accident, unless the workspace protocol is used (`"@acme/ui": "workspace:*"`).
- **Symlink resolution** differs: pnpm's store uses hardlinks and a virtual store; a tool that walks `node_modules` physically sees a different tree than one that follows symlinks. `node --preserve-symlinks` changes resolution order.
- **Hoisting.** npm and yarn hoist transitive dependencies to the root `node_modules`; pnpm does not by default. A package that imported an undeclared transitive dependency works under npm and fails under pnpm — correctly, but it looks like a build break.

## CI-specific failures

| Symptom | Likely cause |
|---|---|
| Passes locally, fails in CI | toolchain version, missing env var, case sensitivity, network egress, fewer cores |
| Fails only on the first run | cache empty; a build step assumed a previous artefact or a pre-created directory |
| Fails only on the second run | a test left state behind, or a lock/cache is stale, or a generated file is now committed |
| Timeout | a test waiting on a real network or a real clock; a build step waiting on input |
| "No such file or directory" | the working directory differs; use paths relative to the script, not the caller |
| Intermittent | port collision, parallel tests sharing a DB, resource limits, test order dependence |
| Works on the branch, fails on the merge commit | both sides changed the lockfile; the merge took one side's lock with the other's manifest |
| Disk full at 90% of the build | the runner's `/` is small; build artefacts in `$HOME` or `/tmp` fill it |

Always reproduce CI locally with the same container image before changing code. `act` runs GitHub Actions locally; a `docker run` of the job's image is usually simpler and more faithful.

## What to record

When you fix a build, leave the next person these four things:

- **The exact commands** that reproduce the working build, in a file the repo carries (`Makefile`, `justfile`, `scripts/setup.sh`). Not in a chat message.
- **The pin** that was missing, added to the right file, plus the CI check that enforces it.
- **The system packages** the build needs, in the Dockerfile or a documented `apt-get install` line. An undocumented `libssl-dev` is a build that only works on three machines.
- **One line on what the failure actually was**, in the commit message. "Fix CI" tells nobody anything; "CI image lacked pkg-config, so openssl-sys fell back to a hardcoded search" saves the next person the two hours.

## When to stop

Stop debugging the build and change the build when:

- The same class of failure has recurred three times. That is a missing pin or a missing container, and the fix is structural.
- The build only works on one machine. Copy that machine into a container rather than documenting its quirks.
- A step takes more than ten minutes and nobody knows why. Profile it (`--profile` for gradle, `--timings` for cargo, `--profile` for maven, `turbo --profile`) before optimising anything.
- The toolchain cannot be pinned because the project has no manifest for it. Add the file first; it is a one-line change that ends the class of problem.
