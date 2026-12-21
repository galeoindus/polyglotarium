# Build Systems and Toolchains

Most "it doesn't build" problems are not code problems. They are environment, dependency or cache problems, and they are diagnosable in a fixed order.

## The build systems, per ecosystem

| Ecosystem | Build / package | Manifest | Lockfile | Run tests |
|---|---|---|---|---|
| Python | pip, uv, poetry, hatch | `pyproject.toml`, `requirements.txt` | `uv.lock`, `poetry.lock`, `requirements.lock` | `pytest` |
| Rust | cargo | `Cargo.toml` | `Cargo.lock` | `cargo test` |
| Node | npm, pnpm, yarn, bun | `package.json` | `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock` | `npm test` |
| Java | maven, gradle | `pom.xml`, `build.gradle(.kts)` | (none by default) | `mvn test`, `gradle test` |
| C# | msbuild, dotnet | `*.csproj`, `*.sln`, `Directory.Build.props` | `packages.lock.json` | `dotnet test` |
| C/C++ | make, cmake, meson, bazel, autotools | `Makefile`, `CMakeLists.txt`, `meson.build`, `BUILD` | (none) | `ctest`, `meson test` |
| Go | go tool | `go.mod` | `go.sum` | `go test ./...` |
| Kotlin | gradle | `build.gradle.kts` | `gradle.lockfile` | `gradle test` |
| Swift | swiftpm, xcodebuild | `Package.swift`, `*.xcodeproj` | `Package.resolved` | `swift test` |
| Ruby | bundler | `Gemfile`, `*.gemspec` | `Gemfile.lock` | `rspec` |
| PHP | composer | `composer.json` | `composer.lock` | `phpunit` |
| Elixir | mix | `mix.exs` | `mix.lock` | `mix test` |
| Dart | pub | `pubspec.yaml` | `pubspec.lock` | `dart test` |
| Scala | sbt, mill | `build.sbt` | (none) | `sbt test` |
| Haskell | cabal, stack | `*.cabal`, `stack.yaml` | `cabal.project.freeze`, `stack.lock` | `cabal test` |

**Always use the project's own command.** If a `Makefile` has `make dev`, that is the run command, not `npm run dev`.

## The diagnosis ladder

Work top to bottom; each step rules out a whole class.

```
1  Read the FIRST error            not the last, not the summary
2  Check the toolchain version     the project's pinned version, not yours
3  Check dependencies resolve      clean install from the lockfile
4  Clear the cache                 a stale build artefact is a top-3 cause
5  Check the environment           env vars, PATH, proxies, locale
6  Check native/system deps        headers, libs, compilers, Python dev headers
7  Check permissions and disk      write access, inodes, free space
8  Only now read the code          if 1–7 are clean, it is a real code error
```

### 1. Read the first error

Compilers cascade. One missing import produces forty errors, the first of which is the real one. Same for linker errors (the first undefined symbol is the cause), TypeScript (the first type error usually explains the rest), and C++ templates (the *instantiation* line names the real type).

### 2. Toolchain version

```bash
node -v ; npm -v ; python --version ; rustc --version ; go version
java -version ; dotnet --info ; ruby -v ; php -v ; gcc --version ; cmake --version
```

Look for the project's pin: `.nvmrc`, `.tool-versions`, `rust-toolchain.toml`, `.python-version`, `global.json`, `engines` in `package.json`, `<TargetFramework>` in a csproj, `sourceCompatibility` in gradle. A mismatch explains an enormous share of "works on my machine".

### 3. Dependencies

```bash
rm -rf node_modules && npm ci                 # ci = from the lockfile, deterministic
python -m venv .venv && pip install -r requirements.txt --no-cache-dir
cargo build --locked
go mod download && go mod verify
mvn -U clean install -DskipTests
dotnet restore --force
```

"No matching version found" / "unable to resolve dependency" is a registry, version-range or network problem, not a code problem. Check the registry reachable, the proxy settings, and whether the lockfile is consistent with the manifest.

### 4. Caches

The single most common cause of "it built fine yesterday".

```bash
cargo clean            # Rust
npm cache clean --force; rm -rf node_modules .next dist
go clean -modcache -cache
mvn clean; gradle clean --refresh-dependencies
dotnet nuget locals all --clear
rm -rf build/ .venv/ __pycache__/ *.pyc
pip cache purge
```

CI caches are a separate cache and are the usual culprit when local builds pass and CI fails.

### 5. Environment

- `PATH` — is the tool you think you are calling the one being called? `which -a python3 node java`.
- **Proxies** — `HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`; a proxy that intercepts TLS breaks package managers.
- **Locale** — `LANG=C` breaks UTF-8 source files; Turkish locale breaks case-insensitive comparisons in build scripts.
- **Env vars the build needs** — a missing `API_URL` at build time fails the frontend build with a message about a different thing.
- **Case-insensitive filesystem** — a file named `Button.tsx` imported as `button` works on macOS and fails on Linux CI.

### 6. Native and system dependencies

The classic messages and what they mean:

| Message | Meaning | Fix |
|---|---|---|
| `Python.h: No such file or directory` | Python dev headers missing | `apt install python3-dev` (needs root; else use a wheel or a container) |
| `linker command failed` / `cannot find -lfoo` | library or its dev package missing | install the `-dev`/`-devel` package |
| `error: linker 'cc' not found` | no C toolchain | install build-essential / xcode-select |
| `pkg-config: command not found` | pkg-config missing | install it |
| `gyp ERR! stack Error: not found: make` | node-gyp needs a toolchain | install make + a compiler |
| `Could not find a version that satisfies` | wrong Python version, or no wheel for the platform | pin, or build from source |
| `incompatible architecture (have 'arm64', need 'x86_64')` | native module built for another CPU | reinstall under the right arch, or use Rosetta |
| `GLIBC_2.xx not found` | binary built on a newer distro | build in an older image / a container matching production |

### 7. Permissions and disk

`EACCES`, `Permission denied`, `Read-only file system`, `No space left on device` (also the cause of bizarre compile errors and of "database is locked"). Check `df -h`, `df -i` (inodes), and whether the build directory is owned by another user (a classic after `sudo npm install`).

## Reproducibility — the fix for all of the above

- **Commit the lockfile.** Always. It is the only record of what actually built.
- **Pin the toolchain** in a file the project carries (`.nvmrc`, `rust-toolchain.toml`, `global.json`, `.python-version`).
- **Build in the same container as production** — the same base image, the same OS, the same arch.
- **No global installs.** Everything project-local (`npx`, `uv run`, `./mvnw`, `./gradlew` — the wrapper is there for a reason; use it).
- **`-Werror` and warnings as failures** in CI, so the build does not silently rot.

## Monorepos and workspaces

- Run the target's own task runner (`turbo`, `nx`, `bazel`, `melos`, `pnpm -r`), not the raw tool per package — it knows the dependency graph and the cache.
- A change in a shared package must rebuild its dependents; if CI did not, that is the bug.
- Check for **two copies of the same library** at different versions (`npm ls <pkg>`, `cargo tree -d`, `mvn dependency:tree -Dverbose`). Duplicate copies cause type mismatches, double registration and singleton bugs.

## CI-specific failures

| Symptom | Likely cause |
|---|---|
| Passes locally, fails in CI | toolchain version, missing env var, case sensitivity, network egress |
| Fails only on the first run | cache empty; a build step assumed a previous artefact |
| Fails only on the second run | a test left state behind, or a lock/cache is stale |
| Timeout | a test waiting on a real network or a real clock |
| "No such file" | the working directory differs; use paths relative to the script |
| Intermittent | port collision, parallel tests sharing a DB, resource limits |

Always reproduce CI locally with the same container image before changing code.
