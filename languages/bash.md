# Bash

**एक नज़र में (हिंदी):** Linux का शेल — हर सर्वर पर मौजूद। छोटे काम के लिए बेहतरीन, बड़े काम के लिए खतरनाक।

| | |
|---|---|
| पहला रिलीज़ | 1989 — Brian Fox, Free Software Foundation |
| Paradigm | Imperative, string-oriented; glue between programs |
| Typing | Untyped: everything is a string, with arrays added later |
| Memory | Managed by the shell process |
| File extension | `.sh, .bash, .bashrc` |
| Current version | Bash 5.2–5.3 (2025–26) |
| TIOBE, Dec 2026 | not ranked (shells are excluded) |

## 1. What it is and where it is used

Bash is the default command interpreter on most Linux systems and macOS. Its real power is composition: small programs connected by pipes, with exit codes as the error channel. It is the language of deployment scripts, cron jobs and CI steps.

**Used for:** server automation, deployment and cron jobs, CI pipeline steps, log and file wrangling, Docker entrypoints, quick data fixes.

## 2. Syntax foundations

```bash
#!/usr/bin/env bash
set -euo pipefail

GST=0.18
total=0

while IFS=, read -r id amount status; do
  [[ "$status" == "cancelled" ]] && continue
  total=$(awk -v t="$total" -v a="$amount" 'BEGIN { printf "%.2f", t + a }')
done < orders.csv

awk -v t="$total" -v g="$GST" 'BEGIN { printf "Total: %.2f\n", t * (1 + g) }' 
```

`set -euo pipefail` should start every serious script: exit on error, on unset variable, and on a failed pipe. `$?` is the last exit code. Quote every variable (`"$var"`) or word-splitting will bite you.

## 3. Syntax highlighting — this language's tokens

How Bash source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Bash | Colour |
|---|---|---|
| Keyword | `if, then, fi, function` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, exit, while, for` | #C586C0 mauve / #C678DD purple |
| String | `"$status"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `awk` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `declare` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `$total` | #9CDCFE light blue / #E06C75 red |
| Operator | `&&` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Variables (`$var`, `${var}`) are the most common token; quoting matters so much that many themes subtly distinguish quoted from unquoted strings.

## 4. Strengths

- Available on virtually every Unix-like machine, no install needed.
- Perfect for gluing existing programs together.
- Pipes and redirection are unmatched for quick data work.
- Cron, systemd and CI all speak shell.
- Zero dependencies for simple automation.

## 5. Weaknesses and traps

- No types, no real data structures, error handling by exit code only.
- Quoting and word-splitting bugs are everywhere.
- Hard to test and debug; `set -x` is the main tool.
- Portability differences between sh, bash, dash and zsh.
- Grows into unmaintainable monsters beyond ~200 lines.

## 6. Common mistakes

- Unquoted variables causing word splitting and globbing.
- Parsing `ls` output instead of using globs or `find`.
- Ignoring `set -e` implications inside `if` blocks.
- Using `[` instead of `[[` in bash.
- Writing a 500-line script instead of a Python program.

## 7. Best practices in 2026

- Start with `#!/usr/bin/env bash` and `set -euo pipefail`.
- Quote everything; use `[[ ]]` for tests and `$()` for command substitution.
- Run `shellcheck` in CI — it catches most real bugs.
- Use `mktemp` for temporary files and `trap` for cleanup.
- Log with timestamps and fail with meaningful exit codes.
- Switch to Python or Go once logic passes a page or two.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Shell | bash, zsh, dash, fish |
| Lint | shellcheck |
| Format | shfmt |
| Testing | bats, shunit2 |
| Common tools | awk, sed, grep, jq, find, xargs |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the bash idiom: pipes, exit codes, quoting and process substitution | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you automate a machine: deployment, cron, backups, CI steps, or a quick pipe-based transformation.
- **Avoid when:** anything with real data structures, concurrency, or business logic that must be tested properly.
- **Compared with:** faster to write than Python for one-liners, far less safe for anything complex; zsh and fish are friendlier interactive shells.
