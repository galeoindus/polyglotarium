# Tcl / AWK / sed

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Tcl: command-based, everything is a string, dynamic. AWK: pattern–action over records, dynamic (strnum). sed: line-oriented stream editor, no types and no variables |
| Runtime or VM | `tclsh` / `wish` (Tcl 8.6, 9.0); `gawk` / `mawk` / busybox `awk`; GNU `sed` — all interpreters, no compile step |
| Package and build tool | Tcl: `pkg_mkIndex` generates `pkgIndex.tcl`, `auto_path` loads it (tcllib); AWK and sed: the system binary, nothing to build |
| Test runner | Tcl: `tcltest`; AWK/sed: `bats` or a shell harness diffing actual against expected output |
| Linter | Tcl: `nagelfar`; AWK: `gawk --lint`; sed: none |
| Formatter | None standard in any of the three; formatting is a hand-maintained convention |
| Debugger | Tcl: `tclsh` REPL, `info level`/`info frame`, `trace`. AWK: `gawk --profile`, `--dump-variables`. sed: `sed -n l` |
| Profiler | Tcl `time {}` and the `profiler` package; `gawk --profile` writes `awkprof.out` |

## Snapshot

Tcl has no types: every value is a string, and a command is a list of words separated by whitespace, with substitution performed exactly once before the command runs — integers and lists are strings with a cached internal representation that `expr` and `lindex` exploit. AWK is not a general language but a rule set: each input record is split into fields by `FS`, and each `pattern { action }` pair runs per record; values are numbers or strings decided per operand, and arrays are string-keyed and unordered. sed is a non-interactive editor with no variables at all — only a pattern space and a hold space — driven by a script of addresses and single-letter commands. All three are interpreted, single-file, single-threaded, shipped with the OS, and used today for log surgery, build glue, config templating and one-liners over a hundred million rows. All three are the wrong tool the moment the data contains quoting, nesting or JSON.

## Project structure

```
tools/
├── bin/
│   ├── report.tcl          # entry point; #!/usr/bin/env tclsh; argument parsing only
│   ├── fields.awk          # one program, one job, no side effects
│   └── rewrite.sed         # substitution script, idempotent, dry-run by default
├── lib/
│   ├── pkgIndex.tcl        # package ifneeded mylib 1.0 [list source [file join $dir ...]]
│   └── mylib/
│       └── parse.tcl       # namespace eval mylib { proc ... }
├── tests/
│   ├── all.tcl             # package require tcltest; ::tcltest::runAllTests
│   └── parse.test          # test parse-1.1 {desc} -body {...} -result {...}
├── fixtures/
│   ├── sample.csv          # three lines: a quoted comma, a CRLF, no final newline
│   └── sample.expected     # the golden output every tool is diffed against
└── Makefile                # pins LC_ALL=C, calls the three tools, runs the tests
```

Beginners leave Tcl procs at global scope instead of inside `namespace eval`, so two sourced files collide on `parse` and the second one silently wins. They inline awk programs into a Makefile or a shell loop, where the program cannot be tested or versioned on its own. And they bake `-i` into the sed invocation so the tool has no dry-run mode, which is discovered exactly once.

## Toolchain

```bash
# versions
tclsh <<<'puts [info patchlevel]'
awk -W version 2>/dev/null || awk --version
sed --version | head -1

# run
tclsh bin/report.tcl --input data.txt
awk -f bin/fields.awk data.txt
sed -f bin/rewrite.sed data.txt

# Tcl tests: all.tcl contains
#   package require tcltest; namespace import ::tcltest::*; runAllTests
tclsh tests/all.tcl -verbose pass

# lint
tclsh nagelfar.tcl bin/report.tcl          # static analysis, does not execute
gawk --lint -f bin/fields.awk data.txt     # warns on uninitialised use, regex issues

# profile
gawk --profile -f bin/fields.awk data.txt  # writes awkprof.out with per-rule counts
# in Tcl: time { myproc $x } 1000

# package a Tcl library: generate the index the loader reads
# (pkg_mkIndex -verbose <dir> <pattern...>; then put <dir> on auto_path)
tclsh <<<'pkg_mkIndex -verbose lib/mylib *.tcl'
tclsh <<<'lappend auto_path lib; puts [package require mylib]'

# golden-file tests for awk and sed, no framework required
awk -f bin/fields.awk tests/fixtures/sample.csv | diff - tests/fixtures/sample.expected
sed -f bin/rewrite.sed tests/fixtures/sample.conf | diff - tests/fixtures/sample.expected
# run the same program under a second awk to expose implementation-defined behaviour
mawk -f bin/fields.awk data.txt | diff - <(gawk -f bin/fields.awk data.txt)
set -o pipefail                            # in the caller: a failed awk must fail the build

# prove the edge cases before shipping
printf 'a,b\r\n1,"x,y"\r\nlast' > /tmp/edge.csv   # CRLF, a quoted comma, no final newline
awk -F, '{ print NR, NF }' /tmp/edge.csv          # fields per record: the split check

# sed, safely: preview, diff, then write with a backup
sed -n '1,10p' file
sed 's/a/b/g' file | diff - file
sed -i.bak 's/a/b/g' file
sed -n l file                              # show \r, tabs and a $ at each line end
```

## Idioms that matter

- In Tcl, brace every expression: `expr {$a + $b}`, `if {$x > 0}`, `while {$i < $n}`. Braces pass the expression as one word so it is compiled once and substituted only by `expr`; unbraced, the value is substituted first and can inject operators or an unset-variable error.
- Build Tcl lists with `list`, `lappend`, `lindex`, `llength`, `lrange` — never by string concatenation. A Tcl list is a string with quoting rules, so `"$a $b"` breaks the moment a value contains a space or a brace.
- Remember `{*}` is the only expansion operator. An unquoted `$x` holding `a b` becomes two arguments to the command; quote it, or `{*}` it deliberately.
- Always test `catch`. `if {[catch {cmd} msg opts]} { puts stderr [dict get $opts -errorinfo] }` gives you the Tcl stack and the failing line; an uncaught error aborts mid-write and leaves a truncated output file.
- In AWK, the comparison type is decided per operand, not per operator. A field or `getline` value that looks numeric is a *strnum* and compares numerically, but a string constant always compares as a string, so `"10" < "9"` is true while `$1 < "9"` on the field `10` is false. Force with `+0`.
- Set `FS` in `BEGIN` or with `-F`, and set `OFS` if you print with commas. A wrong `FS` makes every record one field and every `$2` empty — the silent wrong answer that costs a day.
- Know whether you are touching `$0` or a field: `$0` is the whole record, and assigning to any field rebuilds `$0` using `OFS`. Reading `$0` after a field assignment gives you the rebuilt line, not the input.
- AWK arrays are associative and unordered; `for (k in a)` order is implementation-defined. Pipe through `sort` whenever the output will be compared or committed.
- AWK numbers are doubles. Integers above 2^53 lose precision, so count money in cents and large ids as strings.
- In sed, use `-E` for extended regex — in basic regex `+`, `?`, `|` and `()` are literal characters — and anchor deliberately, because `s/foo/bar/` replaces the first occurrence per line and matches inside `foobar` too.
- Pin `LC_ALL=C` when parsing machine-generated data: the locale changes the decimal separator, collation order and character classes, so a script that works on your machine fails in the container.
- sed is line-oriented. It cannot match across a newline without `N` or `-z`, so multi-line records belong in awk or a real parser.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| AWK: wrong `FS` | `$2` empty for every record; sums are zero | `-F,` or `BEGIN { FS = "," }`, and print `NF` once to confirm |
| sed: `-i` with no backup, run twice | Data changed twice, unrecoverable | `-i.bak`, and make the script idempotent |
| AWK: CSV with quoted commas | Fields split inside quoted values; column count varies | Not an awk job — use a real CSV parser |
| Tcl: unbraced `expr` or `if` | Values substituted twice, wrong result or injection | Braces around every expression |
| sed: basic regex where extended was meant | `a+` matches a literal plus | `sed -E`, or escape as `a\+` |
| AWK: string vs numeric comparison | A boundary filter silently includes or drops rows | `$3 + 0 > 10`, never `$3 > 10` on unvalidated input |
| Tcl: list built by string concatenation | Argument count wrong once a value has a space | `lappend`, `list` |
| AWK: `for (k in a)` order | Output differs between runs and between awks | Pipe through `sort`, or write the file and sort it |
| sed: `&` in the replacement | The matched text is re-inserted, giving `a[b]c` | Escape it: `\&` |
| Tcl: `exec` with a concatenated string | Shell metacharacters in a filename run as commands | `exec {*}[list $cmd {*}$args]` |
| AWK: uninitialised variable | Silently 0 or `""`, so a counter starts wrong | Initialise in `BEGIN`; run with `gawk --lint` |
| sed: CRLF input | `$` never matches; the last field keeps a `\r` | `tr -d '\r'` first, or `sed 's/\r$//'` |
| Tcl: `puts` to the wrong channel | Output lost when the caller redirects stdout | `puts stderr` explicitly for diagnostics |
| AWK: giant array from a big file | Memory climbs until the process is killed | Stream; use a running total instead of storing records |
| sed: greedy `.*` | The replacement spans far more than intended | Narrow the pattern, or use `[^"]*` |
| AWK: `print $1 > $2` | Creates a file named after `$2` instead of comparing | Parenthesise: `print ($1 > $2)` |
| sed: `-i` on a symlink | The link is replaced by a regular file | Edit the target, or write a new file and move it |
| AWK: last line without a trailing newline | The final record is missed or merged | Check with `tail -c1`; `RS` handling differs between awks |

## Debugging

None of the three has a source-level debugger worth using. Tcl has the best substitute: an interactive `tclsh` where you `source` the file and call procs by hand, plus `info level` and `info frame` to reconstruct the call stack inside `catch`, and `trace add execution proc enter` to log every call. For AWK, the program itself is the debugger — print `NF`, `NR` and `$0` for the first few records and read the actual split. For sed, `-n l` is the only window you get.

- `awk '{ print NR": "NF" ["$0"]" }' file | head` — confirm the field split before writing any logic.
- `gawk --dump-variables` then read `awkvars.out` for every global's final value; it exposes the typo'd variable instantly.
- `gawk --profile` shows which rules and which statements actually ran, and how many times — the only cheap profiler here.
- In Tcl: `catch {myproc $arg} msg opts; puts stderr [dict get $opts -errorinfo]` prints the Tcl stack with the failing command.
- `trace add execution myproc enter {apply {{cmd op args} {puts stderr "$cmd $args"}}}` logs every call without editing the proc.
- `sed -n '1,20{=;l}'` prints line numbers and the escaped content together, which is how you see a stray `\r` or tab, and `sed -n '/pat/p' file | head` proves an address matches at all before you build a substitution on it.
- `strace -f -e trace=openat,execve` on a Tcl script tells you which file it actually opened when the path looked right.
- `tclsh` with `-encoding utf-8` removed from a reproduction, or `fconfigure $fh -encoding` printed before a read, settles every "the accents are mangled" report in one line.

Three tells that identify the usual culprit: an awk result that is all zeros or all empty means `FS`, not the arithmetic. A Tcl error naming a variable that clearly exists means scope — the proc needs `global` or `variable`, or the caller's `upvar`. A sed script that changes nothing at all, on data you can see, is a CRLF or a basic-versus-extended regex problem.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `awk: cmd. line:3: (FILENAME=data.txt FNR=17) fatal: division by zero attempted` | The line number is the *program* line; `FNR` is the record | Guard the divisor; add `if (d == 0) next` |
| `awk: cmd. line:1: syntax error` | Usually an unbalanced brace or a missing `}` on the last rule | Count braces; run `gawk --lint` |
| `awk: warning: escape sequence '\d' treated as plain 'd'` | Single backslash in a regex string | Double it: `"\\d"`, or use a regex literal `/…/` |
| `awk: fatal: cannot open file 'x' for reading` | Wrong path, or the file is a directory | Check the path; awk does not recurse |
| `sed: -e expression #1, char 12: unterminated 's' command` | The delimiter appears unescaped inside the pattern | Change the delimiter, e.g. `s#/usr/local#/opt#` |
| `sed: couldn't open temporary file /etc/sedAb12: Permission denied` | `-i` writes a temp file *in the target's directory* | Write where you have permission, then move |
| `sed: can't read x: No such file or directory` | Path or case is wrong | Verify before the loop, not inside it |
| `Tcl: invalid command name "parse"` | The proc was never sourced, or lives in another namespace | `source` it, or call it fully qualified `mylib::parse` |
| `Tcl: wrong # args: should be "f a b"` | An unquoted value with a space became two arguments | Quote the substitution, or pass a list |
| `Tcl: can't read "x": no such variable` | The variable is in a caller's scope | `global`/`variable`, or `upvar 1 x x` |
| `Tcl: invalid bareword "abc"` | Unbraced `expr` treated a string as an operator | `expr {$s eq "abc"}` |
| `Tcl: expected integer but got "1.0"` | An integer-only command received a float | Use `expr {int($x)}`, or the float-aware form |
| `Tcl: out of stack space` | Unbounded recursion, often a missing base case in a directory walk | Convert to an explicit stack, or bound the depth |
| `awk: fatal: attempt to use array 'a' in a scalar context` | The name is an array in one branch and a scalar in another | Rename one of them; awk has a single namespace per name |

## Performance

The cost is almost never the language: it is process count, I/O, and one accidentally quadratic string operation. Measure with `time` on the whole pipeline, then `gawk --profile` or `strace -c` to see whether you are spending the time in compute or in syscalls.

1. Run one process over the whole file. A `while read` loop that invokes awk, sed or grep per line spends nearly all its time in `fork`/`exec`.
2. Set `LC_ALL=C` for parsing. Byte comparison instead of multibyte collation is often several times faster on regex-heavy work.
3. In Tcl, build strings with `append`, not `set s "$s$x"` — the latter copies the whole string each time and is quadratic in the number of pieces.
4. In Tcl, brace expressions so the bytecode is cached, and prefer `foreach` over a `for` loop calling `lindex` (which walks the list from the front each time).
5. In awk, skip early: a cheap `$1 != "ERROR" { next }` before the expensive body is the single best win on log files.
6. In awk, avoid `substr` and repeated `split` in a hot loop; work with field references, and split once into an array if you need random access.
7. Keep only what you need: a running total instead of an array of every record turns an OOM into a linear pass.
8. For pure field extraction on very large files, `mawk` is usually faster than `gawk`; use `gawk` when you need its extensions.

The waste of time is rewriting a working awk program in C, or hand-optimising a regex, before measuring. When these scripts are slow the cause is nearly always one process per line, a shell loop around the tool, or a whole file held in memory. A second category is adding parallelism — splitting the file and running four awks — to a job whose real cost is the `sort` at the end, which is already the bottleneck.

## Security

- **`exec` with concatenated input** is command injection: any `;`, backtick or `$()` in a filename becomes shell. Pass a list — `exec {*}[list $prog $arg]` — which bypasses the shell entirely, and prefer `open` with a list for pipelines.
- **`system()` or `print | "cmd"` in awk with a field value** does the same thing one layer down. Never pipe data into a shell; validate against an allowlist or keep the work inside awk.
- **`eval` on data in Tcl** executes whatever the data says. Use `{*}` on a list, or `uplevel` with a list argument, and treat every string from a file or an argument as code until proven otherwise.
- **Sourcing from a writable directory** is code execution: `auto_path`/`TCLLIBPATH` pointing anywhere a non-root user can write lets them replace your library. Pin the search path to trusted directories.
- **Secrets in `argv` or the environment** are readable by every process through `ps` and `/proc/*/cmdline`. Read them from stdin or a mode-0600 file.
- **A path built from input and opened for writing** gives arbitrary file overwrite, and in a privileged script a symlink swap gives a TOCTOU write anywhere. Canonicalise, check the prefix, and refuse symlinks.
- **Unbounded regex on untrusted input** is a denial of service: nested quantifiers in awk or Tcl `regexp` backtrack catastrophically. Bound the input size and simplify the pattern.
- **`sed -i` in a privileged script** writes a temporary file beside the target, which inherits that directory's permissions and any attacker's symlink. Run it unprivileged and write to a directory you control.

## Review checklist

1. Every substitution used as an argument is quoted or deliberately `{*}`-expanded.
2. Every Tcl expression is braced; no `expr` or `if` takes an unbraced substitution.
3. Every `exec`, `open "|"` or `system()` argument comes from a list, never from string concatenation with input.
4. `FS`/`OFS` are explicit; a three-line sample was printed with `NF` to confirm the split.
5. Comparisons are explicitly numeric or explicitly string; no mixed-type comparison on unvalidated input.
6. Any `for (k in arr)` output is sorted, or its order genuinely does not matter.
7. sed scripts use `-E` where extended syntax is intended, and `&`/`\1` in replacements are escaped or intended.
8. In-place edits keep a backup on the first run and are idempotent on the second.
9. `LC_ALL` is pinned where the data format is machine-generated.
10. Every `catch`, `getline` and file `open` has its failure path handled and its exit code checked.
11. The tool is the right one: awk for fields, sed for substitutions, Tcl for logic — and a real parser the moment the data has quoting, JSON or nesting.
12. The script was run against the edge cases: empty file, header-only file, CRLF, and a last line with no trailing newline.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.tcl-lang.org/man/](https://www.tcl-lang.org/man/)
- [https://www.gnu.org/software/gawk/manual/](https://www.gnu.org/software/gawk/manual/)
- [https://www.gnu.org/software/sed/manual/](https://www.gnu.org/software/sed/manual/)
