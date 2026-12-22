# Bash / Shell

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative glue, untyped — every value is a string; indexed and associative arrays are the only structures |
| Runtime or VM | An interpreter process (bash 5.x, or `dash`/`sh`); each external command is a `fork` plus an `exec` |
| Package and build tool | None — distribute one file; dependencies come from apt/dnf/brew/nix, `make` orchestrates |
| Test runner | `bats-core` (`bats`), or `shunit2` |
| Linter | ShellCheck (`shellcheck`) |
| Formatter | `shfmt` |
| Debugger | `bash -x` with a custom `PS4`; `bashdb` for breakpoints |
| Profiler | None built in — `time`, `strace -c -f`, and a `PS4` carrying `$EPOCHREALTIME` |
| Release cadence | bash majors are years apart: 5.0 (2019), 5.1 (2020), 5.2 (2022), 5.3 (2025-07-05), with patch levels in between; `dash` is effectively frozen |
| Where it is used | CI steps, container entrypoints, deploy and backup scripts, cron jobs, build glue, wrappers around other tools |
| Portability targets | `bash` (Linux, macOS), `dash` (Debian/Ubuntu `/bin/sh`), BusyBox `ash` (Alpine), macOS `/bin/sh` which is bash 3.2 in POSIX mode |
| Error model | Exit status: `0` is success, anything else is a class of failure; stderr is the diagnostic channel and stdout is data |

## Snapshot

Bash is untyped in the strong sense: assignments store strings, arithmetic happens only inside `(( ))`, `$(( ))`, `let`, or `declare -i`, and the type of a value is whatever the receiving command decides to parse it as. There is no memory model to reason about — every expansion is text substituted into an argument vector, and each external command costs a `fork` plus an `exec`, which is why loops that spawn processes are slow rather than merely inelegant.

Concurrency is process-based: background jobs with `&`, `wait`, `jobs -p`, and `wait -n`; there are no threads and no shared memory beyond pipes, files, and exit codes. Exit codes are the error channel and stderr is the diagnostic channel, so a script that ignores both is silently broken.

It is built and run by nothing: you write a text file, make it executable, and the kernel hands it to the interpreter named in the shebang. That shebang is the single most consequential line in the file, because `#!/bin/sh` on Debian is `dash`, on macOS is bash 3.2 in POSIX mode, and on Alpine is BusyBox `ash` — three different languages with different feature sets wearing the same name.

Today it is the language of CI steps, container entrypoints, deploy and backup scripts, and the glue that makes other tools compose. The judgement call that matters most is knowing when to stop: shell is excellent at sequencing processes and terrible at data structures, arithmetic beyond integers, and error handling with context. When a script starts needing JSON, nested error propagation, or a real map, the honest upgrade is Python or Go, not a cleverer one-liner.

## History and versions

The Bourne shell (1979) defined the language POSIX later standardised; bash (1989) is its GNU reimplementation with interactive conveniences and extensions; `dash` is a small POSIX-only shell descended from the Almquist shell, and it is what `/bin/sh` points at on Debian and Ubuntu. BusyBox `ash` occupies the same niche on Alpine and in many container images.

Version facts that change what you can write:

- **bash 4.0** (2009) added associative arrays (`declare -A`), `mapfile`/`readarray`, and `${var^^}`/`${var,,}` case conversion. macOS ships bash **3.2** as `/bin/bash` for licensing reasons, so every one of those is unavailable there — this is the most common cross-platform bash bug in existence.
- **bash 4.4** added `shopt -s inherit_errexit`, which makes command substitutions inherit `set -e`, and `${var@Q}` for shell-quoting a value.
- **bash 5.0** (2019) added `$EPOCHSECONDS` and `$EPOCHREALTIME`, which removed the last excuse for `date +%s` inside a loop.
- **bash 5.1** added `$SRANDOM` and `wait -p`.
- **bash 5.2** (2022) is what Debian 12 and Ubuntu 22.04 ship; `patsub_replacement` changed how `&` behaves in `${var/pat/rep}` substitutions, and `globskipdots` made `*` stop matching `.` and `..`.
- **bash 5.3** (2025-07-05) added a forking-free command substitution — `${ cmd; }` captures stdout in the current shell, `${| cmd; }` reads the result from `REPLY` — plus `GLOBSORT` for controlling pathname-expansion order, `source -p PATH`, `read -E`, `trap -P`, and C23-conformant source that no longer compiles with K&R compilers.

The practical rule: if a script must run on macOS's stock `/bin/bash`, target bash 3.2 and test there. If it may run under `sh`, write POSIX and check with `dash -n` and `shellcheck --shell=sh`. Never assume that "bash" means the version on your laptop.

## Language tour

**Everything is a string until a command decides otherwise.** `x=42` stores the two characters `4` and `2`. `(( x + 1 ))` reinterprets it as an integer. `[[ $x -gt 41 ]]` compares numerically; `[[ $x > 41 ]]` compares as text.

**Four kinds of expansion** do almost all the work:

| Form | Meaning |
|---|---|
| `${var}` | value of `var`; `${var:-d}` default, `${var:=d}` assign default, `${var:?msg}` fail if unset, `${var:+x}` alternative |
| `${var#pat}` / `${var%pat}` | strip the shortest prefix / suffix match; `##` and `%%` take the longest |
| `${var/pat/rep}` / `${var//pat/rep}` | replace first / all matches |
| `${#var}`, `${var:off:len}`, `${var^^}`, `${var,,}` | length, substring, upper, lower |

**Arrays.** `arr=(a b c)` is indexed; `declare -A map=([k]=v)` is associative. `${arr[@]}` is every element as separate words, `${!arr[@]}` is the index list, `${#arr[@]}` is the count. Associative arrays need bash 4; indexed arrays work in bash 3.2 but not in `dash` or `ash`.

**Exit status.** `$?` holds the last command's status. `&&` and `||` chain on it; `if`, `while` and `!` consume it. A pipeline reports its *last* command's status unless `set -o pipefail` is on, and `${PIPESTATUS[@]}` holds every stage's status, but only until the next command runs — read it on the following line or not at all.

**Redirection.** `>` truncates, `>>` appends, `2>` redirects stderr, `&>` both, `>|` overrides `noclobber`, `exec 3< file` opens a descriptor for the life of the shell, `read -u 3` reads it. `<<'EOF'` is a heredoc, `<<-'EOF'` strips leading tabs, `<<<"$x"` is a herestring, `<(cmd)` is process substitution — a `/dev/fd` path that only bash and ksh provide.

**Where the language stops.** No floating point outside `printf` and external tools. No nested data structures. No exceptions. No lexical scoping beyond `local`. Anything that needs those is a signal to change language.

## Project structure

```text
repo/
  bin/
    backup                  # entry point on PATH; argument parsing only, then calls lib
  lib/
    common.sh               # sourced helpers: log, die, require_cmd
    backup.sh               # the actual logic, sourced so tests can load it
  conf/
    backup.env.example      # documented variables; the real file is never committed
  tests/
    backup.bats             # one .bats file per lib file
  scripts/
    lint.sh                 # shellcheck + shfmt --diff, run in CI
  Makefile                  # lint, format, test targets so CI and humans agree
```

Beginners put all the logic inside `bin/` so nothing can be sourced and therefore nothing can be tested, and then re-implement the same logging in six scripts. Config and secrets get hardcoded at the top of the file instead of read from the environment with a documented default. Scripts are sourced or invoked with a relative path, so they break the moment the caller's working directory differs.

The rule that makes the layout work: `bin/` contains argument parsing and nothing else, `lib/` contains functions that take arguments and touch no globals, and `bin/` sources `lib/` using a path derived from `BASH_SOURCE` rather than from `$PWD`:

```bash
readonly HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
# shellcheck source=../lib/common.sh
source "$HERE/../lib/common.sh"
```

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
dash -n bin/backup                  # would this also parse under /bin/sh?
shellcheck -x bin/backup lib/*.sh   # -x follows sourced files
shfmt -i 2 -ci -sr -d .             # diff mode for CI; -w to write, -i 2 indent, -sr redirect spacing
bats -r tests/                      # recursive; --tap for CI-consumable output

# run
./bin/backup --dry-run
bash bin/backup                     # explicit interpreter, ignores the shebang
env -i PATH=/usr/bin:/bin ./bin/backup   # prove it works with a clean environment

# one test, by name
bats tests/backup.bats
bats --filter "require_cmd" tests/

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

`shfmt`'s flags are worth setting once and never discussing again: `-i 2` two-space indent, `-ci` indent `case` branches, `-sr` space after redirect operators, `-d` print a diff instead of writing (use in CI), `-w` write in place (use locally). Add `-mn` only if you want minified output, which you do not for anything a human reads.

`shellcheck -x` is the difference between a linter and a useful linter: without `-x` it cannot see functions defined in a sourced file and reports a wall of false positives.

## Quoting and expansion, precisely

Word splitting and pathname expansion happen *after* parameter expansion, and quoting is the only thing that stops them. This is the whole subject, and almost every shell bug is a violation of it.

```bash
f="my report 2024.txt"
rm $f            # rm receives three arguments: "my", "report", "2024.txt"
rm "$f"          # rm receives one argument, correctly
rm -- "$f"       # also correct, and safe when $f begins with a dash
```

The same rule applies to command substitution (`"$(cmd)"`, not `$(cmd)`), to array expansion (`"${arr[@]}"`, not `${arr[@]}` or `${arr[*]}`), and to `for` loops over filenames.

```bash
# before: breaks on spaces and newlines, silently skips dotfiles
for f in $(ls *.log); do rm $f; done

# after: the glob is expanded by the shell, each result is one word
shopt -s nullglob
for f in ./*.log; do rm -- "$f"; done
```

`shopt -s nullglob` makes an unmatched glob expand to nothing instead of the literal pattern, so the loop body never sees `*.log` as a filename. `failglob` is the stricter alternative: it errors instead of silently iterating zero times. Which one you want depends on whether "no matches" is normal or exceptional, and you should choose deliberately.

**`[[ ]]` versus `[ ]`.** Use `[[ ]]` in bash. It does not word-split its operands, so an empty or spaced variable cannot produce `unary operator expected`; it supports `&&`, `||` and `=~`; and `=~` puts capture groups in `BASH_REMATCH`.

```bash
if [[ $path =~ ^/var/([a-z]+)/ ]]; then
  printf 'bucket: %s\n' "${BASH_REMATCH[1]}"
fi
```

Quote the pattern if it contains spaces or shell metacharacters, or put it in a variable first: `re='^a b$'; [[ $x =~ $re ]]`. An unquoted pattern with a space is a syntax error, and a quoted pattern on the right of `=~` becomes a literal string match, which is a subtle way to write a test that always fails.

**Read files line by line.** `for line in $(cat file)` splits on whitespace and drops blank lines. The correct form, and the one that survives trailing whitespace:

```bash
while IFS= read -r line; do
  printf '%s\n' "$line"
done < "$file"
```

`IFS=` stops leading and trailing whitespace being stripped, `-r` stops backslashes being eaten. When the loop must not consume the script's own stdin, open the file on its own descriptor:

```bash
exec 3< "$file"
while IFS= read -r -u 3 line; do
  printf '%s\n' "$line"
done
exec 3<&-
```

For a file whose lines may contain anything, `mapfile -t lines < "$file"` is faster and simpler, and for `find` output use NUL separation: `find . -print0 | while IFS= read -r -d '' f; do ...; done`.

**Write output with `printf`, not `echo`.** `echo` interprets `-n`, `-e` and backslashes differently across shells and builds, and it mangles any value beginning with `-`. `printf '%s\n' "$x"` is exact everywhere, and `printf '%q'` shell-quotes a value for reuse.

**Arrays, `$@`, and the two characters that decide everything.** `"$@"` expands to the positional parameters as separate words, each preserved exactly; `"$*"` joins them with the first character of `IFS`; unquoted `$@` re-splits every argument on whitespace and globs it. A wrapper script that writes `$@` instead of `"$@"` silently mangles every filename with a space in it, and one that writes `"$*"` turns three arguments into one.

```bash
#!/usr/bin/env bash
set -euo pipefail
# forward every argument untouched, including empty ones
exec real-tool --flag "$@"
```

Arrays repay the small amount of syntax. `arr=(a b c)`, `arr+=(d)` appends, `"${arr[@]}"` is every element as a word, `"${arr[@]:1:2}"` is a slice, `${#arr[@]}` is the count, `${!arr[@]}` is the index list. Associative arrays (`declare -A`, bash 4) iterate in an unspecified order, so sort the keys before printing them if the output is compared. Deleting an element leaves the index gap — `${arr[@]}` skips it, `${#arr[@]}` counts what is left, and `${!arr[@]}` shows the surviving indices.

**`IFS` splits, and it is a global.** Changing it affects every subsequent `read` and `for` in the shell. Split inside the command that needs it rather than around it:

```bash
IFS=, read -ra fields <<< "$line"      # no subshell, IFS scoped to this command
printf '%s\n' "${fields[1]}"
```

`<<<` is a herestring, so no pipe and no subshell — which is why `fields` survives. The same trick with a pipe (`printf ... | { IFS=, read -ra fields; }`) loses the array with the subshell unless `shopt -s lastpipe` is on and job control is off.

**Globs are expanded by the shell, before the command runs.** `*.log` in an argument position is replaced by the matching filenames, sorted by locale; that is why `for f in ./*.log` is correct and `for f in $(ls *.log)` is not. `globstar` makes `**` recursive, `dotglob` includes dotfiles, `extglob` enables `+(a|b)` inside `[[ ]]` and `case`.

**`printf` is the output primitive.** `printf -v var '%s' "$x"` assigns without a fork, `printf '%(%Y-%m-%d)T' -1` formats the current time without calling `date` (bash 4.2), `printf '%q'` shell-quotes a value so it can be re-read by a shell, and `${var@Q}` does the same inside an expansion.

```bash
v=$'a b\tc'
printf '%q\n' "$v"        # $'a b\tc'
echo "${v@Q}"             # $'a b\tc'
printf -v stamp '%(%Y-%m-%dT%H:%M:%S)T' -1
```

**Arithmetic has a trap at the front door.** `$(( ... ))` treats a leading zero as octal, so `$((08))` fails with `08: value too great for base (error token is "08")` — exactly the shape of a date field like `2024-08-09` split on `-`. Force base ten with `10#`:

```bash
month=08
echo $(( 10#$month + 1 ))     # 9; plain $((month)) is a syntax error
```

Integer only, 64-bit signed, and division truncates toward zero. Anything with a decimal point is `awk` or `bc`, or a different language.

## errexit and error handling

`set -e` does not mean "exit on any error". It means "exit when a command fails, except in the places the shell deliberately ignores failure", and the list of exceptions is longer than most people expect. Per the bash manual, the shell does not exit if the failing command is part of the command list following `while` or `until`, part of the test in `if` or `elif`, part of an `&&` or `||` list except the final command, any command in a pipeline but the last, or a command whose status is inverted with `!`.

```bash
set -e
count=$(grep -c '^ERROR' app.log)   # grep exits 1 when it matches nothing
echo "errors: $count"               # never reached — the script died here
```

`grep -c` returning 1 for "no matches" is not a failure in any useful sense, and `set -e` cannot tell. Handle the expected non-zero explicitly:

```bash
count=$(grep -c '^ERROR' app.log) || count=0
```

Two more traps in the same family:

```bash
(( i++ ))          # post-increment returns the OLD value: exits 1 when i was 0
(( i += 1 ))       # returns the new value; use this, or append ':' after the other
```

```bash
set -e
# a function's non-zero return aborts the caller, unless the call is itself
# in a condition context:
if ! do_thing; then
  die "do_thing failed"
fi
```

The baseline that works, and that you should be able to justify line by line:

```bash
set -Eeuo pipefail
```

- `-e` exit on unhandled failure, with the caveats above.
- `-u` error on an unset variable — this is what turns `rm -rf "$DIR"/` with an empty `DIR` from a disaster into an error message.
- `-o pipefail` make a pipeline fail if *any* stage fails, not just the last.
- `-E` make the `ERR` trap inherited by functions and subshells, which is what makes the trap actually fire where the failure happened.

Add a trap that reports where the failure occurred, so a CI log tells you the answer instead of requiring a re-run with `-x`:

```bash
trap 'printf "ERR %s at %s:%s in %s\n" "$?" "${BASH_SOURCE[0]}" "$LINENO" "${FUNCNAME[0]:-main}" >&2' ERR
```

Note that this trap prints and continues by default — it does not exit. `set -e` does the exiting, which is why the two are always used together.

`set -e` also does not propagate into command substitutions in bash before 4.4 unless `shopt -s inherit_errexit` is set, so `x=$(false; echo hi)` succeeds quietly in older bash. If you depend on that, set the option and test on the oldest bash you support.

**The exception nobody expects: a function called in a condition ignores `errexit` entirely.** It is not just the failing command that is exempt — the whole body of the function runs with `set -e` disabled while it is being tested by `if`, `while`, `until`, `&&` or `||`. Verified on bash 5.2:

```bash
set -e
f() { false; echo "still inside f"; }
if f; then echo "condition true"; fi
# output: still inside f
#         condition true
```

`false` inside `f` did not stop anything, and `f` returned the status of its last command, so the condition was true. This is documented behaviour and it is the reason a `check_*` function that returns early is more reliable than one that relies on `set -e`:

```bash
# fragile: the caller's set -e cannot help, and the body keeps going after a failure
check_env() { [[ -n ${DB_URL:-} ]] && [[ -n ${API_KEY:-} ]]; }

# honest: fail loudly inside, and say which variable is missing
check_env() {
  local v
  for v in DB_URL API_KEY; do
    [[ -n ${!v:-} ]] || { printf '%s is not set\n' "$v" >&2; return 1; }
  done
}
```

**Subshells and command substitution.** `( ... )` inherits `set -e`; `$( ... )` does not, unless `shopt -s inherit_errexit` (bash 4.4) is on. Without it, `x=$(false; echo hi)` succeeds and `x` is `hi`. Set the option at the top of any script whose command substitutions do more than one thing, and test on the oldest bash you support.

**Lists change the meaning of a failure.** `set -e` does not exit when the failing command is part of an `&&` or `||` list other than the last one — verified: `false && true` and `false || true` both continue. That is what makes `cmd || true` a deliberate way to ignore a status, and why `if ! cmd; then die; fi` is clearer than relying on `set -e` to catch it.

**A `local` assignment masks the status.** `local x=$(cmd)` returns the status of `local`, not of `cmd`, so a failure inside the substitution disappears — and under `set -e` the script keeps going. Declare and assign separately, which ShellCheck reports as SC2155:

```bash
local x
x=$(cmd) || return 1
```

**`ERR` traps and `set -e` are two mechanisms, and only one exits.** `trap ... ERR` runs on the same failures that `set -e` acts on, but the trap itself does not exit — `set -e` does. With `set -E` the trap is inherited by functions, subshells and command substitutions, which is what makes it fire at the point of failure rather than at the top level. If you want the trap to be the whole error handler, exit from inside it explicitly:

```bash
set -Eeuo pipefail
on_err() {
  local rc=$?
  printf 'FAILED rc=%d at %s:%d in %s: %s\n' \
    "$rc" "${BASH_SOURCE[0]}" "${BASH_LINENO[0]}" "${FUNCNAME[1]:-main}" "$BASH_COMMAND" >&2
  exit "$rc"
}
trap on_err ERR
```

`$BASH_COMMAND` is the text of the command that failed and `${FUNCNAME[1]}` is the function that was running — both more useful than `$LINENO` alone. One caveat: inside `bash -c`, `BASH_SOURCE` is unset, so under `set -u` the handler itself dies; use `${BASH_SOURCE[0]:-}`.

**Pipelines.** `pipefail` makes a pipeline fail if any stage fails, which is right almost always — but it also means `cmd | head` fails when `head` exits early and `cmd` gets `SIGPIPE`. That is the one case where the non-zero status is expected, so handle it explicitly rather than dropping `pipefail`.

## Portability: bash, sh, dash

The question is never "does this run in bash" but "which shell will actually execute this". A script with `#!/bin/sh` on Debian runs under `dash`; the same file on Alpine runs under BusyBox `ash`; on macOS it runs under bash 3.2 in POSIX mode. All three will reject different things.

| Feature | bash 5 | bash 3.2 (macOS) | dash | BusyBox ash |
|---|---|---|---|---|
| `[[ ]]`, `=~` | yes | yes | no | no |
| Arrays `arr=(a b)` | yes | yes | no | no |
| `declare -A` | yes | no | no | no |
| `(( ))` arithmetic command | yes | yes | no | no |
| `$(( ))` arithmetic expansion | yes | yes | yes | yes |
| `set -o pipefail` | yes | yes | no | no |
| Process substitution `<(cmd)` | yes | yes | no | no |
| `local` | yes | yes | yes (extension) | yes (extension) |
| `${var^^}`, `${var,,}` | yes | no | no | no |
| `mapfile` / `readarray` | yes | no | no | no |
| `$'...'` ANSI-C quoting | yes | yes | recent only | yes |
| `$EPOCHSECONDS` | yes | no | no | no |
| `function f()` keyword | yes | yes | no | no |
| `$RANDOM` | yes | yes | no | yes |

The practical consequences:

- If the shebang says `#!/bin/sh`, write POSIX: no `[[ ]]`, no arrays, no `local` assumptions, no `pipefail`, no `$'...'`, no `+=` on a variable you treat as a list. Check with `dash -n script.sh` and `shellcheck --shell=sh -s sh script.sh`.
- If it says `#!/usr/bin/env bash`, you get whatever bash is first on `PATH` — which on macOS may be 3.2. Either require bash 4+ explicitly at the top of the script or avoid the 4.0 features:

```bash
if (( BASH_VERSINFO[0] < 4 )); then
  printf 'needs bash 4+, found %s\n' "$BASH_VERSION" >&2
  exit 1
fi
```

- Never rely on `sh` being bash, and never "fix" a `sh` script by adding bash syntax — the error appears only on the machines whose `/bin/sh` is not bash, which is most of them. Check with `readlink -f /bin/sh`.
- `#!/bin/bash` is wrong on systems where bash lives at `/usr/local/bin/bash` (BSD) — `#!/usr/bin/env bash` is the portable form, at the cost of trusting `PATH`. For a privileged script, prefer the absolute path and verify it.
- `echo` is not portable in its handling of `-e` and backslashes; `printf` is. `test`/`[` differs on some edge cases; `[[` does not exist outside bash/ksh/zsh.

## Signals, traps and process control

A shell script is a process supervisor whether or not it meant to be. The signals that matter: `SIGTERM` (asked to stop), `SIGINT` (Ctrl-C), `SIGHUP` (terminal closed), `SIGQUIT`, `SIGKILL` (cannot be caught), `SIGPIPE` (a reader went away), `SIGCHLD` (a child finished). `SIGKILL` and `SIGSTOP` are the two you cannot trap, which is why cleanup must be idempotent: the machine can always be killed between your check and your write.

Traps run *between* commands, not during them. If the script is in the middle of a foreground `sleep 60` when `SIGTERM` arrives, the shell runs the handler once the foreground command returns — and the child usually receives the same signal from the terminal at the same time, because it is in the same process group.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

declare -a workers=()
stop() {
  printf 'terminating %d worker(s)\n' "${#workers[@]}" >&2
  if (( ${#workers[@]} )); then
    kill -TERM -- "${workers[@]}" 2>/dev/null || true
    wait || true            # collect them; their non-zero status is expected
  fi
  exit 143                  # 128 + 15, the conventional TERM status
}
trap stop TERM INT

for f in ./*.in; do
  worker "$f" &
  workers+=("$!")
done
wait
```

Four details in twelve lines. `kill -TERM -- "${workers[@]}"` signals each pid; `--` stops a pid being read as an option. `wait || true` is required under `set -e`, because a worker killed by a signal exits non-zero and the trap would otherwise abort before finishing. `exit 143` propagates the signal as a status, so a parent script or a supervisor sees a termination rather than a success. And `trap` replaces any earlier handler for the same signal, so set it once, near the top.

**Ignored signals are inherited across `exec`.** `trap '' TERM` is not the same as `trap - TERM`: the empty handler means "ignore", the ignore survives into every child the shell starts, and the child cannot be stopped politely either. In a container that manifests as a pod that takes the full grace period and then gets `SIGKILL`. Use `trap - TERM` to restore the default.

**Subshells reset traps to default**, except the ignored ones: a `( ... )` block does not inherit your `EXIT` handler, so cleanup registered in the parent runs once, in the parent.

**Be PID 1 properly.** In a container the entrypoint script is PID 1, and PID 1 has signals it did not install treated specially — a shell that does not trap `SIGTERM` can ignore it entirely, and the runtime waits out its grace period before killing the container. The fix is to not be the parent at all:

```bash
#!/usr/bin/env bash
set -Eeuo pipefail
# ... setup, then hand the process over: same pid, signals go straight to the app
exec "$@"
```

`exec` replaces the shell image with the command, so the app is PID 1 and receives `SIGTERM` directly. A script that runs `"$@"` and then waits is the version that needs a trap and a `wait`, and gets both wrong about half the time.

**Waiting and statuses.** `wait` with no arguments waits for every child and returns 0; `wait "$pid"` waits for one and returns its status; `wait -n` (bash 4.3) returns the status of the next child to finish; `wait -n -p var` (bash 5.1) also stores that child's pid in `var`, which is how you implement a bounded worker pool without polling. `kill -0 "$pid"` tests whether a process exists without signalling it, and `jobs -p` lists the current shell's children.

**Timeouts.** `timeout` from coreutils is the right tool and is not part of the shell: `timeout 10 cmd` sends `TERM` after ten seconds, `timeout -s KILL 10 cmd` sends `KILL` instead, and `timeout -s TERM -k 5 10 cmd` sends `TERM` at ten seconds and `KILL` five seconds later if it is still alive. Exit status 124 means the timeout fired, which is distinguishable from the command's own failure — verified: `timeout -s TERM -k 1 0.2 sleep 5` returns 124.

**Zombies and orphans.** A child that exits stays a zombie until its parent waits for it; a script that forks in a loop without `wait` accumulates them until it exits, and the symptom is a `ps` full of `[worker] <defunct>` — a missing `wait`, not a kernel problem.

## Idioms that matter

- Quote every expansion — `"$var"`, `"${arr[@]}"`, `"$(cmd)"` — and pass `--` before user-supplied paths (`rm -- "$f"`). Unquoted expansion re-splits on `IFS` and globs, so a filename with a space becomes two arguments, a `*` becomes the directory listing, and a leading `-` becomes an option.
- Declare `local` in every function and `readonly` for constants: bash variables are global by default, so a loop counter in a helper silently overwrites the caller's. Guard required inputs with `${DB_URL:?DB_URL must be set}` and default optional ones with `${1:-default}` — `:-` treats empty as missing, `-` does not.
- Prefer `$()` to backticks and `(( ))` to `expr` — both nest without escaping, and `(( ))` gives real integer arithmetic with a meaningful exit status.
- Parse arguments with `getopts` for short flags and `case` inside `while (($#)); do ...; shift; done` for long ones, with the default branch last as `*) die "unknown option: $1" ;;`. After `getopts`, `shift $((OPTIND - 1))` before reading positional arguments — forgetting it is the most common argument-parsing bug in shell.
- Clean up with `tmp=$(mktemp -d)` plus `trap 'rm -rf -- "$tmp"' EXIT INT TERM`, and make the cleanup idempotent so a double trap is harmless. `mktemp` also protects you from the symlink race that a fixed `/tmp/out` path invites.
- Keep stdout for data and stderr for diagnostics (`>&2`), so `script.sh > out.json` does not corrupt the payload.
- Set `umask 077` at the top of anything that writes credentials, and `chmod 600` the result — the default umask makes new files group- and world-readable.
- Use `command -v x >/dev/null || die "x not found"` to check a dependency, and `require_cmd` wrapping it so the check is one line and the message names the missing tool.
- Make failures self-locating: a `die()` that prints `${BASH_SOURCE[0]}:${LINENO}` plus a message turns a CI failure into one line instead of a re-run with `-x`.
- Prefer `case` to nested `if` for string dispatch, and `${var##*/}` / `${var%.*}` to `basename` and `sed` — parameter expansion is a builtin and costs no process.
- Stop writing bash once the logic needs JSON, real data structures, or nested error handling — the honest upgrade is Python, not a cleverer one-liner.

## Common tasks, with code

**A complete script skeleton** with the pieces that every real script needs: strict mode, logging, argument parsing, a temp directory, and cleanup that survives Ctrl-C.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

readonly PROG=${0##*/}
tmp=''

log()  { printf '%s %s\n' "${EPOCHSECONDS:-0}" "$*" >&2; }
die()  { log "error: $*"; exit 1; }
usage() { printf 'usage: %s [-n] [-d DIR] FILE\n' "$PROG" >&2; exit 64; }

cleanup() {
  local rc=$?
  trap - EXIT
  [[ -n $tmp && -d $tmp ]] && rm -rf -- "$tmp"
  exit "$rc"
}
trap cleanup EXIT INT TERM

dry_run=0
dir=.
while getopts ':nd:' opt; do
  case $opt in
    n) dry_run=1 ;;
    d) dir=${OPTARG:-} ; [[ -n $dir ]] || die 'option -d needs a value' ;;
    :) die "option -$OPTARG needs a value" ;;
    *) usage ;;
  esac
done
shift $((OPTIND - 1))
(( $# == 1 )) || usage
file=$1

[[ -r $file ]] || die "$file: not readable"
tmp=$(mktemp -d "${TMPDIR:-/tmp}/backup.XXXXXX") || die 'mktemp failed'

log "processing $file into $dir (dry-run=$dry_run)"
if (( dry_run )); then
  log 'dry run, nothing written'
  exit 0
fi
cp -- "$file" "$tmp/staged" || die "copy failed"
mkdir -p -- "$dir"
mv -- "$tmp/staged" "$dir/${file##*/}" || die "move failed"
log "done"
```

The `cleanup` function reads `$?` first, because the first command in a trap overwrites it; `trap - EXIT` prevents recursion when the function's own `exit` re-enters the trap.

**A test file** in `tests/backup.bats`:

```bash
#!/usr/bin/env bats

setup() {
  load '../lib/common.sh'
}

@test "require_cmd fails on a missing binary" {
  run require_cmd definitely_not_installed_xyz
  [ "$status" -eq 1 ]
  [[ $output == *"not found"* ]]
}

@test "parse_args rejects an unknown flag" {
  run parse_args --nope
  [ "$status" -eq 64 ]
}
```

`run` captures `$status`, `$output` and `$lines`, so assertions read naturally. Keep `load` paths relative to the test file — bats resolves them from there, not from `$PWD`.

**Count things without spawning a process per line.**

```bash
# slow: one awk per line is a fork per line
while IFS= read -r line; do
  n=$(printf '%s\n' "$line" | wc -c)
  total=$(( total + n ))
done < file

# fast: one awk for the whole file
total=$(awk '{ n += length($0) + 1 } END { print n + 0 }' file)
```

**Run N things in parallel with bounded concurrency.**

```bash
find . -name '*.log' -print0 |
  xargs -0 -P "$(nproc)" -n 1 gzip --
```

`-P` bounds the parallelism, `-n 1` gives each invocation one filename, and `-print0`/`-0` keeps filenames with spaces intact. Unbounded `&` in a loop will fork-bomb a small container.

**Retry with backoff**, because every network call in a deploy script needs it:

```bash
retry() {
  local -i n=0 max=${1:-5}
  shift
  until "$@"; do
    (( n += 1 ))
    (( n >= max )) && return 1
    sleep $(( 2 ** n ))
  done
}
retry 5 curl -fsSL --max-time 10 -o /dev/null https://example.com/health
```

## Text processing with the standard toolbox

Most "I need a script" problems are one filter away from being a one-liner, and the difference between a script that takes four seconds and one that takes four minutes is usually how many processes it starts per line. The toolbox, in rough order of usefulness: `awk`, `sed`, `sort`, `uniq`, `cut`, `tr`, `join`, `comm`, `xargs`, `jq`.

**`awk` for anything with columns, aggregation or conditional output.** It is a complete programming language with an implicit read loop, and it replaces most `while read` loops.

```bash
# sum a column, grouped by a key (tab-separated output)
awk -F, '{ sum[$1] += $2 } END { for (k in sum) printf "%s\t%s\n", k, sum[k] }' data.csv

# print the header and any line over 500 bytes
awk 'NR == 1 || length($0) > 500' access.log

```

`NR` is the line number across all files, `FNR` resets per file, `NF` is the field count, `$0` is the whole line, `OFS`/`FS` set the output and input separators. `-F,` on a CSV is wrong the moment a quoted field contains a comma — that is the point at which you use `python3 -c` with the `csv` module, not a cleverer regex.

**`sed` for line edits**, with `-E` for extended regex and `-i` for in-place. The `-i` flag is the classic portability trap: GNU `sed -i` takes no argument, BSD/macOS `sed -i` requires a backup suffix (`sed -i '' ...`). Write `sed -i.bak` and delete the backup, which works on both.

```bash
sed -E 's/^(GET|POST) +([^ ]+).*/\2/' access.log     # keep the path
tr -d '\r' < dos.txt > unix.txt                       # strip CRLF, no sed needed
```

**`sort` before `uniq` before `comm`.** `uniq` collapses only adjacent duplicates, `comm` needs both inputs sorted, and `sort -k2,2n` sorts a numeric column numerically (`9` before `10`, otherwise not).

```bash
cut -d, -f2 data.csv | sort | uniq -c | sort -rn | head
comm -23 <(sort a.txt) <(sort b.txt)      # lines only in a.txt
comm -13 <(sort a.txt) <(sort b.txt)      # lines only in b.txt
sort -t, -k3,3n -k1,1 data.csv            # numeric on field 3, then field 1
```

**`jq` for JSON**, with `-r` for raw strings (no quotes), `-e` to make the exit status meaningful, and `-s` to slurp a stream into an array. `jq -e` is what turns a filter into an assertion in a CI step.

```bash
jq -r '.items[] | select(.ok) | .id' resp.json
jq -e '.items | length > 1' resp.json > /dev/null || { echo 'too few items' >&2; exit 1; }
jq -r '[.items[] | .id] | @csv' resp.json
```

**`xargs` to batch and parallelise**, with `-0` reading NUL-separated input (which is the only safe separator for filenames), `-n` for arguments per invocation, `-P` for parallelism, and `-r` so an empty input does not run the command once with no arguments (GNU only).

```bash
find . -name '*.log' -print0 | xargs -0 -r -n 50 -P "$(nproc)" gzip --
```

**When to leave the toolbox.** The moment you need to parse a real format — JSON with error handling, CSV with quoting, XML, a binary protocol — `python3 -c` is shorter and correct. A pipeline of four tools that mostly works on the sample file is the most expensive script to own, because it fails on the input that matters.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Unquoted variable containing spaces | wrong number of arguments; `too many arguments`; a file treated as two | quote every expansion; run `shellcheck` (SC2086) |
| `rm -rf "$DIR"/` with `DIR` empty | deletes the current directory or `/` | `set -u`, `${DIR:?unset}`, and quote the whole path |
| `cd` fails and the script continues | every subsequent operation hits the wrong directory | `cd -- "$dir" \|\| exit 1`, or `cd` under `set -e` |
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
| `((i++))` as the last command in a loop body | the script exits silently after the first iteration under `set -e` | use `((i+=1))`, or append `:` |
| `getopts`/`case` parsing that never `shift`s | an infinite loop, or the same argument handled twice | `shift` inside every branch, or `shift $((OPTIND - 1))` after `getopts` |
| `local x=$(cmd)` | the command's exit status is masked by `local` succeeding | `local x; x=$(cmd)` (SC2155) |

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
declare -F                              # functions that actually got defined after sourcing
```

A stack trace in shell is a chain of exit codes, not frames: `$?` at each level, `$LINENO` at the failure, and `${FUNCNAME[@]}` with `${BASH_LINENO[@]}` if you print them from a trap. Read it bottom-up — the innermost command's exit code is the cause, everything above is who ignored it.

If the script dies with no output at all, run it with `set -x` redirected to a file (`bash -x script.sh 2>trace.log`) — a partially written trace tells you the last command that started, which is often a command substitution that never returned.

The three tells that identify the usual culprit: a value with a space or glob character that was expanded unquoted (the trace shows the argument split across two words); `^M` or a `bad interpreter` line pointing at the shebang (CRLF); and a command that works by hand but not in the script because `PATH`, `IFS`, or the working directory differs — compare with `env -i` and `pwd`.

For a script that hangs, `strace -f -p PID` or `cat /proc/PID/wchan` tells you whether it is blocked on a read, a `wait`, or a lock. For a script that exits with no message under `set -e`, run `set +e` and check `$?` after each line — the exit is happening where you least expect it, almost always inside a `&&` chain or a command substitution.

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
| `write error: Broken pipe` | a downstream reader exited early, common with `\| head` | expected; suppress with `2>/dev/null` only after confirming it is benign |
| `dash: 1: set: Illegal option -o pipefail` | the script is running under `sh`/`dash`, which has no `pipefail` — the shebang is being ignored or is wrong | fix the shebang to bash; `readlink -f /bin/sh` to see what `sh` really is |
| `ambiguous redirect` | the redirection target expanded to more than one word | quote the target: `> "$file"` |
| `declare: -A: invalid option` | bash 3.2 (macOS) has no associative arrays | require bash 4, or use indexed arrays plus a `case` |

## Performance

The cost in shell is process creation and I/O, almost never the interpreter. Every `$(...)`, backtick, pipe stage, and external call is at least one `fork` plus an `exec`, so a loop over 50 000 files that calls `basename` and `sed` twice per iteration spends nearly all its time in the kernel. Measure with `time ./script.sh` first, then `strace -c -f ./script.sh` to see whether `execve` or `read` dominates, and only then optimise.

1. Remove subprocesses from loops: use parameter expansion (`${f##*/}`, `${f%.*}`, `${v//a/b}`) instead of `basename`, `dirname`, and `sed`.
2. Replace a per-line loop with one `awk` (or one `python3 -c`) that reads the whole stream — a single process instead of one per line.
3. Batch the file list: `find . -name '*.log' -print0 | xargs -0 gzip` instead of a `while` loop calling `gzip` each time.
4. Parallelise with `xargs -P "$(nproc)"`, and keep the concurrency bounded so you do not thrash I/O.
5. Use builtins where they exist: `printf`, `read`, `mapfile`, `[[ ]]`, `(( ))`, and `${var@Q}` all avoid a fork.
6. Read files once with `mapfile -t lines < file` when the whole file is needed, instead of re-opening it per pass.
7. Avoid `cat file | cmd` — it adds a process and a pipe; pass the filename, or redirect (`cmd < file`).
8. Buffer output: write once with `printf` and a single redirect rather than appending per line inside a loop.

The optimisation that wastes time: micro-tuning builtins (`${var//}` versus `sed`, `printf` versus `echo`) in a script whose runtime is one `find` over a network mount or one `curl` per item. Profile first; the top of the list is nearly always a per-iteration subprocess or an unbounded glob, not the choice of builtin.

One number to keep in mind: a `fork`+`exec` on Linux costs on the order of a millisecond once you include dynamic linking, so a loop of 10 000 iterations with two subprocesses each is twenty seconds of pure overhead. That arithmetic, not the choice of expansion syntax, is what makes shell scripts slow.

## Security

- **Unquoted expansion into a command line** — a filename or variable containing `; rm -rf ~` or a leading `-` becomes an argument or a second command. Fix: quote everything, pass `--` before paths, and never build a command string and `eval` it.
- **`eval`, `bash -c "$str"`, or `source` on external data** — direct code execution from config, filenames, or API responses. Fix: pass arguments as an array (`cmd=("$bin" "$arg"); "${cmd[@]}"`), and never `eval` anything you did not generate.
- **`curl ... | bash` and unpinned downloads** — you execute whatever the network returned, with your privileges. Fix: download, verify a checksum or signature, then run; pin versions in CI.
- **Secrets in `argv` or the environment** — anything in `argv` is world-readable via `ps` and lands in shell history and CI logs. Fix: read secrets from a file descriptor or stdin (`--password-stdin`, `-K -`), and mark CI variables as masked.
- **Predictable temp files in `/tmp`** — `> /tmp/out` is a symlink attack and a race. Fix: `mktemp`/`mktemp -d`, keep the `umask` at `077`, and clean up in a `trap`.
- **`chmod 777` and world-writable directories** — any local user can replace your script or its data. Fix: `chmod 750` on scripts and directories, `600` on config and key files.
- **`PATH` trust** — a script that calls `python3` or `tar` by bare name can be hijacked by an earlier directory on `PATH`. Fix: absolute paths in privileged scripts, and `PATH=/usr/bin:/bin` set explicitly at the top.
- **`sudo` inside a script that reads user-controlled paths** — a symlink swap between check and use escalates to root. Fix: resolve with `realpath`, re-check ownership, and keep privileged sections minimal.

## Interactive shell, startup files and options

The file that configures your shell depends on how the shell was started, and the reason this matters in operations is that **scripts read neither `~/.bashrc` nor `~/.profile`**. A `PATH` entry or an exported variable that you added to `~/.bashrc` is present in your terminal and absent in cron, in systemd, in a CI step and in a container.

| Invocation | Files read |
|---|---|
| Interactive login (ssh, `bash -l`, a TTY login) | `/etc/profile`, then the first of `~/.bash_profile`, `~/.bash_login`, `~/.profile` |
| Interactive non-login (a new terminal tab) | `/etc/bash.bashrc` on Debian/Ubuntu, then `~/.bashrc` |
| Non-interactive (a script, `bash -c`) | `$BASH_ENV` if it is set; otherwise nothing |
| `sh` in POSIX mode | `/etc/profile`, and `$ENV` for interactive use |

The conventional arrangement is `~/.bash_profile` sourcing `~/.bashrc`, so a login shell gets both; on Debian, `~/.profile` also sources `~/.bashrc` when the shell is interactive. If a value must exist for a script, put it in the script, in the unit file, or in the container's environment — not in a dotfile.

**Options worth setting once**, in `~/.bashrc` for interactive use and explicitly in scripts that want them:

```bash
shopt -s globstar            # ** matches recursively (bash 4)
shopt -s nullglob            # no match expands to nothing, not the pattern
shopt -s failglob            # no match is an error instead
shopt -s dotglob             # * includes dotfiles
shopt -s extglob             # +(a|b), !(x) inside [[ ]] and case
shopt -s histappend          # append rather than overwrite history on exit
set -o noclobber             # > refuses to overwrite; >| overrides
set -o vi                    # or -o emacs
```

`nullglob` and `failglob` are two answers to the same question — is "no matches" normal or exceptional? Choose deliberately: `nullglob` for a cleanup loop over optional files, `failglob` for a build step that must find its inputs.

**Aliases or functions.** An alias is textual substitution performed when a line is *read*, so one defined after the line it affects does nothing, and aliases are off in non-interactive shells unless `shopt -s expand_aliases`. Functions are the right tool for anything with arguments or control flow.

**The prompt.** `PS1` escapes worth knowing: `\u` user, `\h` host, `\w` working directory, `\j` jobs, `\!` history number, `\$` `#` for root and `$` otherwise, and `\[ \]` around non-printing sequences so readline computes line length correctly. `PS4` is the `set -x` prefix, and `PROMPT_COMMAND` runs before each prompt — the standard place to print the previous command's `$?`, which is otherwise gone by the time you look.

**Finding what will actually run.** `type -a python3` lists every match in order, `command -v` prints the path or nothing, `hash -r` clears the remembered path table, `enable -n` disables a builtin. These answer most "why does it run the other one" questions, which are usually a stale `PATH` entry or a function shadowing a binary.

**Start clean when testing.** `--norc --noprofile` skips the dotfiles and `--posix` gives the `sh` mode — the honest way to check a script that will run in a bare container: `env -i PATH=/usr/bin:/bin bash --norc --noprofile ./bin/backup`.

## Style and conventions

`shfmt -i 2 -ci -sr` decides whitespace; everything below is what it cannot decide.

**Structure.** `bin/` parses arguments and calls one function; `lib/` holds functions that take arguments, touch no globals except declared `readonly` constants, and return their result on stdout with their status as the exit code. A library function that `cd`s, sets `IFS`, or writes to a fixed path is a function nobody else can call safely. `main "$@"` at the bottom of the entry point makes the script sourceable for tests and gives one place where the whole program starts.

**Names.** `snake_case` for functions and variables, `UPPER_SNAKE` for exported and `readonly` constants, `_leading_underscore` for file-internal functions. A variable holding a list is an array and its name is plural.

**Every function opens with `local` and closes with an explicit status.** Bash variables are global by default, and the classic bug is a loop counter in a helper overwriting the caller's. `local -r` for values that must not change, `local -i` for integers, `local -a`/`-A` for arrays — the declarations double as documentation of the type.

**Errors go to stderr, data goes to stdout, and the exit code carries the outcome.** The `log`/`die` pair from the skeleton under "Common tasks" is the whole vocabulary; `die "message" 64` for a usage error, `2` for a missing input. `64` is `EX_USAGE` from `sysexits.h`, while git uses `129` — match the tool you are imitating rather than inventing a scheme.

**Prefer `[[ ]]`, `(( ))`, `printf` and parameter expansion** to `[`, `expr`, `echo` and `sed`: builtins do not fork, and they have no quoting traps in their own syntax. Keep functions under about thirty lines — a shell function that needs a section header should be a script, and a script that needs sections should be Python.

**Comment the why, never the what.** Every `# shellcheck disable=` gets a reason on the same line or the line above — an unexplained disable is how a real bug gets waved through.

**Idempotence is a requirement.** Running a deploy twice must leave the same state and report the same success: `mkdir -p`, `rm -f`, "create if absent", and a `--dry-run` that shares the code path with the real run.

**Exit statuses are an API.** `0` success, non-zero failure, a distinct code per failure class a caller will branch on. A script that returns `1` for everything forces its caller to parse stderr.

## Testing and CI

Test shell scripts as processes, not by sourcing them into the test runner unless the script is explicitly a library. Give each test a temporary directory, controlled environment variables, fixed locale and known `PATH`; assert exit status, stdout, stderr, created files and cleanup after failure. Include paths with spaces, empty input, missing commands, unreadable files, interrupted pipelines and filenames beginning with `-`.

Bats is a TAP-compliant test framework for Bash. A typical project command is:

```bash
bats test/
shellcheck -x scripts/*.sh
shfmt -d -i 2 scripts/
for file in scripts/*.sh; do bash -n "$file"; done
```

Pin the shell dialect: `bash -n` does not prove POSIX `sh` portability, and a Bash test does not prove that a script works under `dash`. Run separate jobs for every shell the shebang or support policy promises. Keep ShellCheck suppressions local and explained; use formatter check mode in CI rather than rewriting files during a test job.

Sources: [Bats documentation](https://bats-core.readthedocs.io/en/stable/), [ShellCheck](https://github.com/koalaman/shellcheck), [shfmt](https://github.com/mvdan/sh).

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
13. If it claims POSIX `sh`, does `dash -n` pass and does `shellcheck --shell=sh` agree?

## Primary sources and version checks

- [GNU Bash Reference Manual](https://www.gnu.org/software/bash/manual/)
- [Bash NEWS (release notes for the current version)](https://tiswww.case.edu/php/chet/bash/NEWS)
- [POSIX Shell Command Language (Chapter 2)](https://pubs.opengroup.org/onlinepubs/9699919799/utilities/V3_chap02.html)
- [ShellCheck wiki (rule by rule)](https://www.shellcheck.net/wiki/)
- [bats-core documentation](https://github.com/bats-core/bats-core)
- [shfmt (mvdan/sh)](https://github.com/mvdan/sh)
- [BashGuide and BashPitfalls (wooledge)](https://mywiki.wooledge.org/BashPitfalls)
- [dash manual page](https://man7.org/linux/man-pages/man1/dash.1.html)
