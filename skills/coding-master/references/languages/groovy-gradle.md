# Groovy / Gradle

## Snapshot
Dynamic JVM language, optionally typed (`@CompileStatic`), closures, Groovy truth (empty collections are false), builders and DSLs. Its main modern use is **Gradle build scripts** (`build.gradle`, `build.gradle.kts`), Jenkins pipelines and legacy Java-adjacent code.

## Commands
```bash
groovy script.groovy
./gradlew tasks
./gradlew build --scan
./gradlew dependencies --configuration runtimeClasspath
./gradlew clean build --refresh-dependencies
./gradlew build -i            # info logging
./gradlew build --stacktrace --debug
groovyConsole
```

## Gradle specifics worth knowing
- **`build.gradle` (Groovy) vs `build.gradle.kts` (Kotlin)** — different syntax, same model. Match the file you are in.
- `plugins { }` block first; avoid the legacy `apply plugin:` form in new code.
- Prefer `implementation` over `api` (smaller compile classpath, faster builds).
- Use the wrapper (`./gradlew`) and the version catalog (`gradle/libs.versions.toml`) if present — never a global Gradle.
- The build cache and configuration cache change behaviour; a "works locally, fails in CI" build is often a cache difference (`--no-build-cache` to test).
- `tasks.register` (lazy) over `task` (eager) for performance.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Dynamic typing surprise | `MissingPropertyException` | `@CompileStatic` on classes that matter |
| Groovy truth | `[]`/`0`/`""` treated as false | explicit `!= null`, `!isEmpty()` |
| GString vs String as a map key | key not found | `.toString()` on the key |
| Closure delegate confusion | `delegate` calls the wrong object | `@DelegatesTo`, explicit `owner`/`delegate` |
| Gradle configuration-time work | slow builds | move to execution time (`doLast`, providers) |
| Version conflict on the classpath | `NoSuchMethodError` | `dependencyInsight`, `resolutionStrategy` |
| `+=` on a collection in a loop | O(n²) | `addAll`, or a builder |
| Swallowed exception in a pipeline step | green build, broken deploy | fail the stage, log the cause |
| Unpinned plugin version | non-reproducible build | pin every plugin version |

## Debugging
`./gradlew build --stacktrace --info` (and `--debug` when that is not enough). `./gradlew dependencyInsight --dependency <lib>` to find who pulls a version. `groovy -e 'println 1+1'` for a quick expression. Jenkins: `sh 'set -x; ...'` for tracing, and read the stage log, not just the summary. For a closure that "does nothing", print `owner`, `delegate` and `thisObject`.

## Error decoder
`Could not resolve all dependencies` → repository/auth/network/version. `NoSuchMethodError` at runtime → two versions of a library. `MissingPropertyException` → a typo or an undeclared variable. `Unsupported class file major version` → Gradle's JVM is too old for the target. `Execution failed for task ':compileJava'` → the real error is above that line. Full table: `../core/error-message-decoder.md`.

## Performance
Gradle: enable the build cache and configuration cache, use `implementation`, avoid `allprojects { }` scans, keep the build script declarative, and measure with `--profile`. Groovy runtime: `@CompileStatic` gives near-Java speed; dynamic dispatch in a hot loop does not.

## Review checklist
1. `@CompileStatic` on performance-sensitive or large classes.
2. GStrings converted to `String` when used as keys or stored.
3. Build scripts declarative; no work at configuration time.
4. Dependencies pinned (catalog or explicit versions); `implementation` over `api`.
5. Exceptions in pipeline steps fail the stage and log context.
6. Groovy truth not used where `null` must be distinguished from empty.
7. `./gradlew build` reproducible from a clean checkout.
8. No credentials in build scripts; use environment variables or a credentials plugin.
