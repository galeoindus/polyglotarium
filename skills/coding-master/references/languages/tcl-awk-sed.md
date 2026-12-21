# Tcl / AWK / sed

Three small text-processing languages that still run a lot of the world's plumbing. Grouped because their defects are the same shape: unquoted text, silently wrong field splitting, and a missing error check.

## Tcl
```tcl
puts "hello $name"          ;# variables interpolate in double quotes
set x [expr {$a + $b}]      ;# braces prevent a second substitution — always use them
if {[string equal $a $b]} { ... }
proc f {a b} { return [expr {$a*$b}] }
```
| Defect | Shows as | Fix |
|---|---|---|
| Missing braces in `expr`/`if` | a value is substituted twice; injection | `expr {$a + $b}` always |
| Unquoted `$var` with spaces | wrong argument count | quote it |
| `list` built by string concatenation | broken on spaces/braces | `lappend`, `list`, `lindex` |
| `exec` with user input | command injection | pass a list, never a string |
| Missing `catch` | script aborts | `if {[catch {cmd} err]} { ... }` |
| `puts` to the wrong channel | output lost | `puts stderr` explicitly |

Debug: `puts stderr` with a tag, `-verbose` on `catch`, `tclsh` interactively, `info level`/`info frame` for the call context.

## AWK
```awk
awk -F, 'NR>1 { sum[$1] += $3 } END { for (k in sum) print k, sum[k] }' data.csv
```
| Defect | Shows as | Fix |
|---|---|---|
| Wrong `FS` | every field is `$0` | set `-F` or `BEGIN{FS=...}` |
| CSV with quoted commas | fields split wrongly | use a real CSV parser (`python -c`), not awk |
| `$0` vs `$1` | whole line printed | be explicit |
| Uninitialised variable | treated as 0/"" silently | `BEGIN { }` initialise |
| String vs number comparison | `"10" < "9"` is true | force numeric with `+0` |
| Locale decimal separator | `1,5` parses as 1 | `LC_ALL=C` |
| `for (k in arr)` order | nondeterministic | pipe through `sort` |
| Missing `END` for a summary | no output | add it |
| Huge file into memory | OOM | stream; do not build giant arrays |

Debug: `awk '{ print NF, $0 }'` to see field counts, `--dump-variables` (gawk), and test on three lines before running on a million.

## sed
| Defect | Shows as | Fix |
|---|---|---|
| In-place edit without a backup | data loss | `sed -i.bak` first, then remove |
| Greedy regex surprises | wrong span replaced | anchor with `^`/`$`, be specific |
| Basic vs extended regex | `+`/`?` not special | `sed -E` |
| Special characters in the pattern | broken command | choose a different delimiter (`s|a|b|`) |
| Escaping the replacement `&` | the match is re-inserted | `\&` |
| Line endings (CRLF) | pattern does not match | `tr -d '\r'` or `sed 's/\r$//'` |
| Binary file edited as text | corruption | never; use the right tool |
| Non-idempotent script | running twice changes the file again | check with `grep -c` before/after |

Debug: `sed -n '1,10p'` to preview, always run without `-i` first and diff (`sed ... file | diff - file`), and prefer `python -c` once the logic has branches.

## Shared review checklist
1. Every value quoted; every regex anchored and tested on real data.
2. No `exec`/`system` with concatenated user input.
3. Encoding and locale explicit (`LC_ALL=C` for parsing, UTF-8 for output).
4. Preview before an in-place edit; keep a backup.
5. Idempotent: running it twice produces the same file.
6. The right tool: awk for fields, sed for substitutions, Python the moment there is CSV quoting, JSON or logic.
7. Exit codes checked in a pipeline; `set -o pipefail` in the surrounding shell.
8. Tested on a 3-line sample and on the real file's edge cases (empty lines, last line without a newline).
