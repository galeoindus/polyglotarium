# Bash / Shell

## Snapshot
Interpreted, untyped, string-based, no real data structures (arrays only), every command is a process, exit codes are the error channel, quoting is the whole game. `bash` is not `sh` — say which you target in the shebang.

## Layout and commands
```bash
#!/usr/bin/env bash
set -Eeuo pipefail          # errexit, errtrace, nounset, pipefail — the default for any real script
IFS=$'\n\t'                 # safer word splitting
```
```bash
bash -n script.sh           # syntax check without running
bash -x script.sh           # trace each command
shellcheck script.sh        # static analysis: run it, always
shfmt -i 2 -w script.sh
set -o pipefail             # a failure mid-pipe is not hidden
trap 'echo "failed at $LINENO"' ERR
```

## Idioms that matter
- Quote every expansion: `"$var"`, `"${arr[@]}"`, `"$(cmd)"`. Unquoted expansion is the number-one source of bugs.
- `[[ ]]` over `[ ]` in bash: no word splitting, `&&`/`||`, regex `=~`.
- `$()` over backticks; `(( ))` for arithmetic.
- `local` in every function; `readonly` for constants.
- `while IFS= read -r line` to read a file — never `for line in $(cat file)`.
- Check the exit code explicitly when it matters: `if ! cmd; then ...; fi`, `cmd || { echo fail; exit 1; }`.
- `mktemp` for temp files; `trap 'rm -f "$tmp"' EXIT` for cleanup.
- Prefer a small script to a clever one-liner; prefer Python once the logic has branches, JSON, or error handling.
- `command -v tool >/dev/null || { echo "tool missing"; exit 1; }` for dependencies.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Unquoted variable with spaces | word splitting, wrong args | always quote |
| `rm -rf $DIR/` with `DIR` empty | deletes `/` | `set -u`, `${DIR:?must be set}`, quote |
| `cd` failing and continuing | operations in the wrong directory | `cd x || exit 1` |
| Ignoring exit codes | "success" after failure | `set -e` + explicit checks |
| `set -e` with `&&`/`||` subtleties | a failing command not caught | `if !`/`|| exit`, or `set -Eeuo pipefail` |
| Pipe hides failure | last command succeeds | `set -o pipefail` |
| `for f in $(ls)` | breaks on spaces/newlines | globs or `find -print0` + `read -d ''` |
| CRLF line endings | `bad interpreter: ^M` | `dos2unix`, `.gitattributes` |
| Unquoted glob when no match | the literal `*.txt` passed as an argument | `nullglob`/`failglob`, or check |
| `[ $x = y ]` with empty x | `unary operator expected` | `[[ "$x" == y ]]` |
| Wrong shebang | runs under `sh` and fails | `#!/usr/bin/env bash` |
| No `trap` cleanup | temp files and locks left behind | `trap ... EXIT INT TERM` |
| Running as root unnecessarily | permissions chaos | least privilege, never `sudo` in scripts |

## Debugging
`bash -x` (or `set -x` around the suspect block) prints every expanded command — the fastest tool in the language. `PS4='+${BASH_SOURCE}:${LINENO}: '` makes the trace show file and line. `set -v` shows the source lines. For a script that dies silently, add `trap 'echo ERR $? at $LINENO' ERR`. `shellcheck` catches most quoting and logic errors before you run anything.

## Error decoder
`command not found` → PATH or a typo: `which -a`. `Permission denied` → `chmod +x`. `bad interpreter` → CRLF or a wrong shebang. `unbound variable` → `set -u` and an unset var; use `${X:-default}`. `argument list too long` → use `xargs -0` or a loop. `No such file or directory` from `./script.sh` → the shebang target is missing. Full table: `../core/error-message-decoder.md`.

## Performance
Shell is glue, not compute. If a loop runs thousands of iterations, use `awk` or Python. Wins: avoid a subprocess per iteration (`$(...)` in a loop is a fork), use built-ins (`${var//x/y}` instead of `sed`), `xargs -P` for parallelism, `find -print0 | xargs -0` over a `for` loop, avoid `cat | cmd` (useless use of cat), and buffer output.

## Review checklist
1. `#!/usr/bin/env bash` and `set -Eeuo pipefail` at the top.
2. Every expansion quoted; every array expansion `"${a[@]}"`.
3. Every `cd` guarded; every temp file via `mktemp` with an `EXIT` trap.
4. Destructive commands (`rm -rf`, `mv`, `>`) guard against empty variables.
5. `shellcheck` clean (no unexplained disables).
6. Exit codes meaningful and documented; errors go to stderr.
7. No parsing of `ls`; no `eval` on external data.
8. Idempotent: running it twice does not break anything.
