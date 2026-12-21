# Bash / Shell

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative glue, untyped — every value is a string; indexed and associative arrays are the only structures |
| Runtime or VM | An interpreter process (bash 5.x, or `dash`/`sh`); each external command is a fork and an exec |
| Package and build tool | None — distribute one file; dependencies come from apt/dnf/brew/nix, `make` orchestrates |
| Test runner | `bats-core` (`bats`), or `shunit2` |
| Linter | ShellCheck (`shellcheck`) |
| Formatter | `shfmt` |
| Debugger | `bash -x` with a custom `PS4`; `bashdb` for breakpoints |
| Profiler | None built in — `time`, `strace -c`, and a `PS4` carrying `$EPOCHREALTIME` |

## Snapshot

Bash is untyped in the strong sense: assignments store strings, arithmetic happens only inside `(( ))`, `$(( ))`, `let`, or `declare -i`, and the type of a value is whatever the receiving command decides to parse it as. There is no memory model to reason about — every expansion is text substituted into an argument vector, and each external command costs a `fork` plus an `exec`, which is why loops that spawn processes are slow rather than merely inelegant. Concurrency is process-based: background jobs with `&`, `wait`, `jobs -p`, and `wait -n`; there are no threads and no shared memory beyond pipes, files, and exit codes. Exit codes are the error channel (`0` is success, everything else is a class of failure) and stderr is the diagnostic channel, so a script that ignores both is silently broken. It is built and run by nothing: you write a text file, make it executable, and the kernel hands it to the interpreter named in the shebang. Today it is the language of CI steps, container entrypoints, deploy and backup scripts, and the glue that makes other tools compose.

## Project structure

```
repo/
  bin/
    backup                  -- entry point on PATH; argument parsing only, then calls lib
  lib/
    common.sh               -- sourced helpers: log, die, require_cmd
    backup.sh               -- the actual logic, sourced so tests can load it
  conf/
    backup.env.example      -- documented variables; the real file is never committed
  tests/
    backup.bats             -- one .bats file per lib file
  scripts/
    lint.sh                 -- shellcheck + shfmt --diff, run in CI
  Makefile                  -- lint, format, test targets so CI and humans agree
```

Beginners put all the logic inside `bin/` so nothing can be sourced and therefore nothing can be tested, and then re-implement the same logging in six scripts. Config and secrets get hardcoded at the top of the file instead of read from the environment with a documented default. Scripts are sourced or invoked with a relative path, so they break the moment the caller's working directory differs.

## Toolchain

```bash
# create
mkdir -p bin lib tests
printf '%s\n' '#!/usr/bin/env bash' 'set -Eeuo pipefail' > bin/backup
chmod +x bin/backup

# install the toolchain
sudo apt-get install -y shellcheck            # Debian/Ubuntu
brew install shellcheck shfmt bats-core       # macOS
go install mvdan.cc/sh/v3/cmd/shfmt@latest    # formatter, any platform
npm install -g bats                           # alternative to brew for bats-core
```

```bash
# check, format, test
bash -n bin/backup                  # parse without executing; catches syntax errors in one second
shellcheck -x bin/backup lib/*.sh   # -x follows sourced files
shfmt -i 2 -ci -sr -d .             # diff mode for CI; -w to write, -i 2 indent, -sr redirect spacing
bats -r tests/                      # recursive; --tap for CI-consumable output

# run
./bin/backup --dry-run
bash bin/backup                     # explicit interpreter, ignores the shebang
env -i PATH=/usr/bin:/bin ./bin/backup   # prove it works with a clean environment

# a minimal test, in tests/backup.bats
#   setup()    { load '../lib/common.sh'; }
#   @test "require_cmd fails on a missing binary" { run require_cmd definitely_not_installed; [ "$status" -eq 1 ]; }
bats tests/backup.bats              # one file
bats --filter "require_cmd" tests/  # one test by name

# debug
bash -x bin/backup                  # trace every expanded command
PS4='+${BASH_SOURCE}:${LINENO}:${FUNCNAME[0]}: ' bash -x bin/backup
bash -n bin/backup && echo parse-ok
```

```make
# Makefile — the same three targets locally and in CI
lint:   ; shellcheck -x bin/* lib/*.sh scripts/*.sh
fmt:    ; shfmt -i 2 -ci -sr -w bin lib scripts
test:   ; bats -r tests/
check:  lint test
```

## Idioms that matter

- Quote every expansion — `"$var"`, `"${arr[@]}"`, `"$(cmd)"` — and pass `--` before user-supplied paths (`rm -- "$f"`). Unquoted expansion re-splits on `IFS` and globs, so a filename with a space becomes two arguments, a `*` becomes the directory listing, and a leading `-` becomes an option.
- Use `[[ ]]` rather than `[ ]`: no word splitting, working `&&`/`||`, and no `unary operator expected` on an empty variable. Inside it, `=~` gives regex matching with the groups in `BASH_REMATCH`, and a pattern containing spaces must be quoted into a variable first.
- Prefer `$()` to backticks and `(( ))` to `expr` — both nest without escaping, and `(( ))` gives real integer arithmetic with a meaningful exit status.
- Declare `local` in every function and `readonly` for constants: bash variables are global by default, so a loop counter in a helper silently overwrites the caller's. Guard required inputs with `${DB_URL:?DB_URL must be set}` and default optional ones with `${1:-default}` — `:-` treats empty as missing, `-` does not.
- Read files with `while IFS= read -r line; do ...; done < file`; `for line in $(cat file)` splits on whitespace and loses blank lines, and `read` without `-r` eats backslashes. When the loop must not consume the script's own stdin, use an explicit descriptor (`exec 3< "$file"`, then `read -r -u 3 line`).
- Write output with `printf '%s\n' "$x"` rather than `echo "$x"`: `echo` interprets `-n`, `-e`, and backslashes differently across shells and builds, and it mangles values that begin with `-`.
- Put `set -Eeuo pipefail` at the top and still check what matters explicitly: `set -e` is disabled inside `if`, `&&`, `||`, and `!` contexts, so a failure there does not abort anything.
- Clean up with `tmp=$(mktemp -d)` plus `trap 'rm -rf "$tmp"' EXIT INT TERM`, so an interrupted run leaves no locks or partial files, and make the cleanup idempotent so a double trap is harmless.
- Watch `((i++))` as the last statement of a loop body: post-increment returns the *old* value, so the arithmetic command exits 1 when `i` was 0 and `set -e` aborts the script. Use `i=$((i+1))` or `((i+=1))` with a trailing `:`.
- Parse arguments with `case` inside `while (($#)); do ...; shift; done`, or `getopts` for POSIX short flags, and put the default branch last as `*) die "unknown option: $1" ;;` — hand-rolled `$1`/`$2` indexing breaks as soon as a flag is optional, and an unmatched argument is a bug, not something to ignore.
- Make failures self-locating: a `die()` that prints `${BASH_SOURCE[0]}:${LINENO}` plus a message turns a CI failure into one line instead of a re-run with `-x`. Send diagnostics to stderr (`>&2`) and data to stdout, so `script.sh > out.json` does not corrupt the payload. Run the script as `bash script.sh` rather than sourcing it, and reset options you change, so it cannot corrupt or inherit the caller's state.
- Stop writing bash once the logic needs JSON, real data structures, or nested error handling — the honest upgrade is Python, not a cleverer one-liner.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Unquoted variable containing spaces | wrong number of arguments; `too many arguments`; a file treated as two | quote every expansion; run `shellcheck` (SC2086) |
| `rm -rf "$DIR"/` with `DIR` empty | deletes the current directory or `/` | `set -u`, `${DIR:?unset}`, and quote the whole path |
| `cd` fails and the script continues | every subsequent operation hits the wrong directory | `cd "$dir" \|\| exit 1`, or `cd -- "$dir"` under `set -e` |
| Exit code ignored | script reports success after a failed step | `set -Eeuo pipefail` plus explicit `if ! cmd` where the code matters |
| Failure hidden mid-pipeline | the last command succeeds so the pipeline "passes" | `set -o pipefail`; inspect `${PIPESTATUS[@]}` for per-stage codes |
| `set -e` not firing inside `&&`, `\|\|`, `if`, `!` | a genuine failure is treated as a tested condition | restructure to `if ! cmd; then ...` and handle it, or drop `set -e` for explicit checks |
| `for f in $(ls)` | breaks on spaces and newlines, hides dotfiles | `for f in ./*; do` with globs, or `find ... -print0 \| while IFS= read -r -d '' f` |
| Unmatched glob passed literally | a command receives the string `*.txt` | `shopt -s nullglob` (or `failglob`), or test `[[ -e $f ]]` |
| CRLF line endings | `bad interpreter: /usr/bin/env bash^M` | `dos2unix`, and `.gitattributes` with `*.sh text eol=lf` |
| Wrong shebang or none | runs under `dash` and fails on `[[ ]]`, arrays, `local` | `#!/usr/bin/env bash`; check with `readlink -f /bin/sh` |
| `[ $x = y ]` with empty or spaced `x` | `unary operator expected` or a syntax error | `[[ "$x" == y ]]` |
| Unquoted array expansion | only the first element is used | `"${arr[@]}"`; `"${arr[*]}"` only when you want one joined string |
| `IFS` changed and not restored | later `read`/`for` loops split wrongly | set `IFS` inside the loop or in a subshell `( IFS=,; ... )` |
| No `trap` cleanup | temp files, locks, and mounts leak after Ctrl-C | `trap 'cleanup' EXIT INT TERM`, idempotent cleanup |
| `eval` or `bash -c` on assembled input | command injection from a filename or a config value | pass arguments, not a string; use arrays for command lines |
| `((i++))` as the last command in a loop body | the script exits silently after the first iteration under `set -e` | use `((i+=1))`, or append `:` / `true` |
| Redirecting to a path from a variable without `set -o noclobber` | an existing file is truncated before the command fails | `>\|` deliberately, `noclobber` on, or write to a temp file and `mv` |
| `getopts`/`case` parsing that never `shift`s | an infinite loop, or the same argument handled twice | `shift` inside every branch, or `shift $((OPTIND - 1))` after `getopts` |

## Debugging

`bash -x` is the debugger: it prints each command after expansion, which is exactly the layer where shell bugs live. Set `PS4` to include the source file, line, and function so the trace is navigable:

```bash
PS4='+${BASH_SOURCE}:${LINENO}:${FUNCNAME[0]}: ' bash -x ./bin/backup
set -x; suspect_function; set +x       # trace only the suspect block
set -v                                  # echo source lines as read, to catch a heredoc problem
trap 'echo "ERR $? at ${BASH_SOURCE[0]}:${LINENO}" >&2' ERR
declare -p var arr                      # print the real value, quoting, and type
type -a python3; command -v jq          # which binary actually resolves
strace -f -e trace=execve ./bin/backup  # every exec, to find the command that is not what you think
declare -F                                # functions that actually got defined after sourcing
```

A stack trace in shell is a chain of exit codes, not frames: `$?` at each level, `$LINENO` at the failure, and `${FUNCNAME[@]}` with `${BASH_LINENO[@]}` if you print them from a trap. Read it bottom-up — the innermost command's exit code is the cause, everything above is who ignored it.

If the script dies with no output at all, run it with `set -x` redirected to a file (`bash -x script.sh 2>trace.log`) — a partially written trace tells you the last command that started, which is often a command substitution that never returned.

The three tells that identify the usual culprit: a value with a space or glob character that was expanded unquoted (the trace shows the argument split across two words); `^M` or a `bad interpreter` line pointing at the shebang (CRLF); and a command that works by hand but not in the script because `PATH`, `IFS`, or the working directory differs — compare with `env -i` and `pwd`.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `command not found` (127) | not on `PATH`, a typo, or the tool is not installed in this container | `command -v x`, `type -a x`, check `PATH` under `env -i` |
| `Permission denied` (126) | file is not executable, or a mount is `noexec` | `chmod +x`, or run via `bash script.sh` |
| `bad interpreter: No such file or directory` | shebang points at a missing path, usually CRLF or a wrong python/bash location | fix the shebang to `#!/usr/bin/env bash`, run `dos2unix` |
| `unbound variable` | `set -u` and an unset variable was expanded | initialise it, or use `${x:-}`, `${x:-default}` |
| `syntax error near unexpected token` | usually an unclosed quote or a missing `then`/`fi`/`done` | `bash -n script.sh` to locate it; `shfmt -d` for structure |
| `unary operator expected` | `[ ]` with an empty operand | switch to `[[ ]]` and quote |
| `Argument list too long` (E2BIG) | the glob expanded past the kernel's argument limit | `find ... -print0 \| xargs -0`, or a `while read` loop |
| `Text file busy` | the file is executing while being written | write to a temp file and `mv` into place |
| `No space left on device` | disk full, or an inode limit hit | `df -h`, `df -i`; clean temp files |
| `Cannot allocate memory` | fork failed under memory or process limits | reduce parallelism, check `ulimit -u`, `ulimit -v` |
| `write error: Broken pipe` | a downstream reader exited early, common with `\| head` | expected; suppress with `2>/dev/null` only after confirming it is benign |
| `set: pipefail: invalid option` | running under `sh`/`dash`, not bash | fix the shebang; re-exec with bash |
| `ambiguous redirect` | the redirection target expanded to more than one word | quote the target: `> "$file"` |

## Performance

The cost in shell is process creation and I/O, almost never the interpreter. Every `$(...)`, backtick, pipe stage, and external call is at least one `fork` plus an `exec`, so a loop over 50 000 files that calls `basename` and `sed` twice per iteration spends nearly all its time in the kernel. Measure with `time ./script.sh` first, then `strace -c -f ./script.sh` to see whether `execve` or `read` dominates, and only then optimise.

1. Remove subprocesses from loops: use parameter expansion (`${f##*/}`, `${f%.*}`, `${v//a/b}`) instead of `basename`, `dirname`, and `sed`.
2. Replace a per-line loop with one `awk` (or one `python3 -c`) that reads the whole stream — a single process instead of one per line.
3. Batch the file list: `find . -name '*.log' -print0 | xargs -0 gzip` instead of a `while` loop calling `gzip` each time.
4. Parallelise with `xargs -P "$(nproc)"` or `find ... -print0 | xargs -0 -P 8 -n 1 cmd`, and keep the concurrency bounded so you do not thrash I/O.
5. Use builtins where they exist: `printf`, `read`, `mapfile`, `[[ ]]`, `(( ))`, and `${var@Q}` all avoid a fork.
6. Read files once with `mapfile -t lines < file` when the whole file is needed, instead of re-opening it per pass.
7. Avoid `cat file | cmd` — it adds a process and a pipe; pass the filename, or redirect (`cmd < file`).
8. Buffer output: write once with `printf` and a single redirect rather than appending per line inside a loop.

The optimisation that wastes time: micro-tuning builtins (`${var//}` versus `sed`, `printf` versus `echo`) in a script whose runtime is one `find` over a network mount or one `curl` per item. Profile first; the top of the list is nearly always a per-iteration subprocess or an unbounded glob, not the choice of builtin.

## Security

- **Unquoted expansion into a command line** — a filename or variable containing `; rm -rf ~` or a leading `-` becomes an argument or a second command. Fix: quote everything, pass `--` before paths, and never build a command string and `eval` it.
- **`eval`, `bash -c "$str"`, or `source` on external data** — direct code execution from config, filenames, or API responses. Fix: pass arguments as an array (`cmd=("$bin" "$arg"); "${cmd[@]}"`), and never `eval` anything you did not generate.
- **`curl ... | bash` and unpinned downloads** — you execute whatever the network returned, with your privileges. Fix: download, verify a checksum or signature, then run; pin versions in CI.
- **Secrets in `argv` or the environment** — anything in `argv` is world-readable via `ps` and lands in shell history and CI logs. Fix: read secrets from a file descriptor or stdin (`--password-stdin`, `-K -`), and mark CI variables as masked.
- **Predictable temp files in `/tmp`** — `> /tmp/out` is a symlink attack and a race. Fix: `mktemp`/`mktemp -d`, keep the `umask` at `077`, and clean up in a `trap`.
- **`chmod 777` and world-writable directories** — any local user can replace your script or its data. Fix: `chmod 750` on scripts and directories, `600` on config and key files.
- **`PATH` trust** — a script that calls `python3` or `tar` by bare name can be hijacked by an earlier directory on `PATH`. Fix: absolute paths in privileged scripts, and `PATH=/usr/bin:/bin` set explicitly at the top.
- **`sudo` inside a script that reads user-controlled paths** — a symlink swap between check and use escalates to root. Fix: resolve with `realpath`, re-check ownership, and keep privileged sections minimal.

## Review checklist

1. Does the file start with `#!/usr/bin/env bash` and `set -Eeuo pipefail`, and does it actually run under bash (no `dash`-only assumptions)?
2. Is every expansion quoted, and is every array expansion `"${arr[@]}"`?
3. Is every `cd` guarded, and is any `cd` in a subshell where it cannot leak?
4. Are destructive commands (`rm -rf`, `mv`, `truncate`) protected against empty or unset variables, with `--` before paths?
5. Is `shellcheck` clean, and does every `# shellcheck disable=` have a stated reason?
6. Are temp files created with `mktemp` and removed by an `EXIT`/`INT`/`TERM` trap?
7. Is exit-code handling meaningful — non-zero on failure, errors on stderr, and no ignored failure mid-pipeline?
8. Is there any `eval`, `bash -c` on assembled input, or `source` of untrusted data?
9. Is nothing parsed out of `ls`, and are filenames handled with globs or `-print0`?
10. Are required environment variables validated up front with `${VAR:?}`, and are defaults documented?
11. Is the script idempotent — does running it twice leave the same state and not duplicate work?
12. Does it run under `env -i PATH=/usr/bin:/bin` and from a different working directory?

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.gnu.org/software/bash/manual/](https://www.gnu.org/software/bash/manual/)
