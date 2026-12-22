# Tcl / AWK / sed

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Tcl: command-based, everything is a string, dynamic, with cached internal representations. AWK: pattern-action rules over records, dynamic, with the strnum rule. sed: line-oriented stream editor, no types and no variables at all |
| Runtime or VM | `tclsh`/`wish` (Tcl 8.6, 8.7, 9.0); `gawk`, `mawk`, BSD `awk`, busybox `awk`; GNU `sed` or BSD `sed` — all interpreters, no compile step |
| Package and build tool | Tcl: `pkg_mkIndex` writes `pkgIndex.tcl`, `auto_path`/`TCLLIBPATH` loads it, tcllib for batteries. AWK and sed: the system binary, nothing to build or install |
| Test runner | Tcl: `tcltest` (`test`, `makeFile`, `runAllTests`). AWK and sed: `bats`, or a shell harness diffing output against golden files |
| Linter | Tcl: `nagelfar` (static, does not execute). AWK: `gawk --lint` and `gawk --posix`. sed: none exists |
| Formatter | None standard in any of the three; layout is a hand-maintained convention |
| Debugger | Tcl: interactive `tclsh`, `info level`, `info frame`, `trace`, `catch ... opts`. AWK: `--dump-variables`, `--profile`, print `NF`/`NR`. sed: `sed -n l` |
| Profiler | Tcl: `time {script} 1000` and the `profiler` package. AWK: `gawk --profile` writes `awkprof.out`. sed: none — time the pipeline |
| Release cadence | Tcl: major releases years apart (8.6 in 2012, 9.0 in 2024), patch releases as `8.6.x`. gawk: roughly annual minor releases. GNU sed: infrequent, versioned 4.x. Check each project's news file |
| Where it is used | Build systems, EDA and chip-design flows, network device scripts (Tcl); log and columnar text aggregation, report generation, one-off data surgery (AWK); config templating, bulk rewrites, in-place edits (sed) |
| Portability | Tcl is byte-identical across platforms given the same version. AWK is not — gawk-only features break on mawk and busybox. sed differs between GNU and BSD in flags, not just dialect |
| Data model | Tcl: values and lists, everything addressable by string name. AWK: string-keyed associative arrays, scalars are numbers or strings. sed: two buffers, pattern space and hold space, no storage |

## Snapshot

Tcl has no types: every value is a string, and a command is a list of words separated by whitespace, with substitution performed exactly once before the command runs — integers and lists are strings with a cached internal representation that `expr` and `lindex` exploit. AWK is not a general-purpose language but a rule set: each input record is split into fields by `FS`, and each `pattern { action }` pair runs per record; values are numbers or strings decided per operand, and arrays are string-keyed and unordered. sed is a non-interactive editor with no variables at all — only a pattern space and a hold space — driven by a script of addresses and single-letter commands.

All three are interpreted, single-file, single-threaded, shipped with the OS, and used today for log surgery, build glue, config templating and one-liners over a hundred million rows. All three are the wrong tool the moment the data contains quoting, nesting or JSON — that is not a style opinion, it is the point at which you need a parser with a stack.

The version you get is the version the machine has, which is why `tclsh <<<'puts [info patchlevel]'` and `awk --version` belong at the top of any script you intend to ship. A gawk-only `gensub` in a `#!/usr/bin/awk` script fails on Debian's default `mawk` and on macOS's BSD awk; a `sed -i` with no suffix fails on macOS; `\+` in a basic regular expression is a literal plus unless you are on GNU.

## Choosing between the three

The decision is almost mechanical, and getting it wrong is why these tools have a reputation for fragility.

- **Field extraction, aggregation, filtering by column, joins between two files** — AWK. It is a record loop with an implicit `while (getline)`, and it holds running totals in arrays without you writing any loop.
- **Substitution on a stream or a file, line by line, no memory between lines** — sed. It is the shortest thing that rewrites text, and `-i` makes it a bulk edit tool.
- **Branching, loops over files, argument parsing, calling other programs, building a report from several sources** — Tcl. It is a real language with real data structures; use it as the driver and keep awk and sed as leaf filters.
- **Anything with quotes, escapes, embedded newlines or nesting** — none of the three. Use Python, `jq`, `mlr` (Miller), or a CSV/JSON parser. This is the one rule that saves the most time.

The composition rule that keeps pipelines honest: each stage does one transformation, each stage is a file in `bin/` rather than an inline string, and the pipeline's exit status is checked with `set -o pipefail` — otherwise a failing `awk` in the middle of a pipe is invisible and the build passes with truncated output.

## Tcl: the language

A Tcl script is a sequence of commands, each a word list: `command arg1 arg2`. Substitution happens once, before the command runs — `$var`, `[command]`, and backslash escapes inside `"..."`, and nothing inside `{...}`. That single rule explains most of Tcl's behaviour, including why braces around expressions are mandatory.

```tcl
#!/usr/bin/env tclsh
namespace eval ::logparse {
    variable total 0
    namespace export count
}

proc ::logparse::count {path {needle ERROR}} {
    variable total
    set fh [open $path r]
    try {
        while {[gets $fh line] >= 0} {
            if {[string first $needle $line] >= 0} {
                incr total
            }
        }
    } finally {
        close $fh
    }
    return $total
}

if {[catch {::logparse::count [lindex $argv 0]} n opts]} then {
    puts stderr "failed: [dict get $opts -errorinfo]"
    exit 1
}
puts $n
```

Points that matter in that snippet. `namespace eval` gives the procs a qualified name, so two sourced files cannot silently overwrite each other's `count`. `{needle ERROR}` is a default argument. `try`/`finally` is 8.6 and guarantees the channel closes on error. `catch` returns 1 on error and fills `opts` with `-code`, `-level`, `-errorinfo`, `-errorcode` and (8.6+) `-errorstack` — `-errorinfo` is the Tcl stack, which is the only stack trace you get.

Lists and dictionaries are the data structures:

```tcl
set row [list alice 42 "two words"]
lappend row done
puts [llength $row]                  ;# 4
puts [lindex $row 2]                 ;# two words
puts [lrange $row 1 2]               ;# 42 {two words}

set rec [dict create name alice score 42]
dict set rec score 43
dict incr rec score
puts [dict get $rec score]           ;# 44
dict for {k v} $rec { puts "$k=$v" }
```

`lmap` is the functional workhorse, and `{*}` is the only expansion operator:

```tcl
set files [glob -nocomplain data/*.csv]
set sizes [lmap f $files { file size $f }]
puts [tcl::mathop::+ {*}$sizes]      ;# sum without a loop
```

Objects, when a proc and a dict are not enough: TclOO has been in the core since 8.6.

```tcl
oo::class create Counter {
    variable total
    constructor {} { set total 0 }
    method add {line} {
        if {[string first ERROR $line] >= 0} { incr total }
    }
    method total {} { return $total }
}
set c [Counter new]
$c add "ERROR disk full"
puts [$c total]
```

Channels, encodings and `exec`:

```tcl
set fh [open $path r]
fconfigure $fh -encoding utf-8          ;# chan configure in Tcl 9
set text [read $fh]
close $fh

# exec never goes through a shell when given a list; {*} expands it into words
set out [exec {*}[list git --no-pager log -1 --format=%H]]
puts [string trim $out]

# a pipeline needs open with a list, not exec with a string
set p [open [list |gzip -c] r]
```

Tcl 9.0 (2024) changed enough to matter: 64-bit integers are the default integer type (`expr` no longer truncates at 32 bits), channel encoding defaults to UTF-8 rather than the locale, `list` and `string` values no longer shimmer into each other as freely, and `lseq`, `lremove` and a `chan` command family were added. Code written for 8.6 mostly runs, but anything relying on platform encoding will change behaviour.

Error handling grew up in 8.6, and `catch` with `opts` is now the fallback rather than the idiom:

```tcl
try {
    set data [read_file $path]
} on error {msg opts} {
    puts stderr "read failed: $msg"
    puts stderr [dict get $opts -errorinfo]
    return -options $opts $msg          ;# re-raise with the original stack intact
} on ok {data} {
    return $data
} trap {POSIX ENOENT} {msg} {
    return {}                           ;# a missing file is not an error here
} finally {
    catch {close $fh}
}
```

`trap` matches on the `-errorcode` list, which is why library code should raise errors with a code rather than a bare message: `return -code error -errorcode {MYAPP PARSE} "bad record at $n"`. `-errorstack` (8.6+) carries the bytecode-level stack when `-errorinfo` is not enough. And `-options $opts` is how you re-raise without losing the original trace — a plain `error $msg` throws away where it came from, which is the single most common way Tcl stack traces get destroyed.

Two more pieces of the core worth using instead of writing yourself. Coroutines turn an event-driven callback chain into a straight-line function:

```tcl
proc reader {path} {
    set fh [open $path r]
    try {
        while {[gets $fh line] >= 0} {
            yield $line                 ;# suspends; caller resumes with [reader ...]
        }
    } finally { close $fh }
}

set c [coroutine lines reader data/big.log]
while {![catch {set line [$c]}]} { puts [string length $line] }
```

And `dict with` writes changes back to the dictionary, which removes the read-modify-store dance:

```tcl
set cfg [dict create host localhost port 8080 debug 0]
dict with cfg {
    set port 9090
    incr debug
}
puts $cfg                       ;# host localhost port 9090 debug 1

dict update cfg port p {        ;# named variable, easier to read in long bodies
    if {$p < 1024} { puts stderr "privileged port" }
}
```

Small commands that replace a lot of code: `string map {a b c d} $s` for parallel substitution in one pass (not sequential, unlike chained `string replace`), `lassign $argv first second` for positional destructuring, `clock format [clock seconds] -format %Y-%m-%d -timezone :UTC` for dates, `after 100 {set done 1}` for a delay and `after idle` for deferring work, and `apply {{x} {expr {$x*2}}} 21` for a lambda when a named proc would pollute a namespace.

Argument parsing is hand-rolled and that is fine, but do it once:

```tcl
set opts {-verbose 0 -input "" -limit 0}
if {[catch {array set args $argv} err]} { ... }   # wrong for flags
# instead:
foreach {flag value} $argv {
    switch -- $flag {
        -verbose { set verbose 1; continue }
        -input   { set input $value }
        -limit   { set limit $value }
        default  { puts stderr "unknown option $flag"; exit 2 }
    }
}
```

The `foreach {flag value}` form consumes two words at a time, so a flag that takes no value has to `continue` before `value` is used — that asymmetry is why real Tcl tools use `cmdline` from tcllib, which handles `--`, bundling and error messages correctly.

## AWK: the language

An AWK program is a list of `pattern { action }` pairs plus optional `BEGIN` and `END` blocks. For every input record, each pattern is tested in order and its action runs if the pattern is true; a bare pattern prints `$0`, a bare action runs on every record.

```awk
#!/usr/bin/env awk -f
BEGIN { FS = OFS = "," }
NR == 1 { next }                                  # skip header
NF < 3  { printf "short record at %s:%d\n", FILENAME, FNR > "/dev/stderr"; next }
{
    bytes[$1] += $3
    count[$1] += 1
}
END {
    for (key in bytes) {
        printf "%-12s %8d %8d %6.2f\n", key, count[key], bytes[key], bytes[key] / count[key]
    }
}
```

The field model is where the surprises are. `FS = " "` (the default) is special: runs of whitespace, leading and trailing stripped. `FS = ","` on a line with a quoted comma splits inside the quotes. `NF` is the field count, `$NF` the last field, `$(NF-1)` the second to last. Assigning any field rebuilds `$0` from the fields joined with `OFS`, so reading `$0` after a field assignment gives you the rebuilt line, not the input. Assigning `NF` truncates or extends the record.

Comparison types are decided per operand. A field or `getline` value that looks numeric is a strnum and compares numerically; a string constant is not a strnum and always compares as a string. So `"10" < "9"` is true, and `$1 < "9"` on a field containing `10` is *also* true — the field is converted to a string for the comparison. `$1 < 9` with a numeric constant gives the opposite answer on the same input. Force the issue with `+0` when the input is unvalidated.

Arrays are associative, unordered, and multi-dimensional through `SUBSEP`:

```awk
{ hits[$1, $2]++ }                     # key is $1 SUBSEP $2
END {
    PROCINFO["sorted_in"] = "@ind_str_asc"      # gawk: makes for-in deterministic
    for (k in hits) {
        split(k, parts, SUBSEP)
        print parts[1], parts[2], hits[k]
    }
}
```

Functions take locals by declaring extra parameters — the idiomatic trick, because AWK has no `local` keyword:

```awk
function pct(part, whole,    p) {       # p is a local, by convention after extra space
    if (whole == 0) return 0
    p = 100 * part / whole
    return p
}
```

`getline` has five forms with five different return conventions, and the return value is the thing people ignore:

- `getline` — next record into `$0`, updates `NF`, `NR`, `FNR`. Returns 1, 0 at EOF, -1 on error.
- `getline var` — next record into `var`, updates `NR`/`FNR` but not `NF`.
- `getline < file` — next record from a file into `$0`, does not touch `NR`.
- `getline var < file` — as above, into `var`.
- `cmd | getline var` — reads the output of a shell command. `close(cmd)` is required before re-running it.

Portability is the real constraint. POSIX awk has `split`, `substr`, `index`, `match`, `sub`, `gsub`, `sprintf`, `close`, `system`, `getline`, `tolower`, `toupper`, `length`. gawk adds `gensub`, `asort`, `asorti`, `strtonum`, `systime`, `strftime`, `mktime`, `and`/`or`/`xor`/`lshift`/`rshift`, `typeof`, `isarray`, `PROCINFO`, `ENVIRON`, `BEGINFILE`/`ENDFILE`, `RT`, `@include`, `@load`, and — from 5.3 — a `--csv` mode that parses RFC-4180-style quoting with `FS` handled for you. If the script must run anywhere, stay inside the POSIX list and test under `gawk --posix` and `mawk`.

Four awk features that change what you write, and one that changes whether the script is portable.

**`RS` as a paragraph separator.** `RS = ""` makes a blank line the record separator and sets `FS` to whitespace-run semantics, so each `$0` is a whole paragraph and `$1` is its first word. This is the only multi-line mode awk has, and it is the right tool for anything with stanza structure — `/etc/apt/sources.list` entries, PEM blocks split on blank lines, `dpkg` package stanzas:

```awk
BEGIN { RS = ""; FS = "\n" }
$1 ~ /^Package:/ { print $1, $2 }
```

**`nextfile`** skips the rest of the current input file without processing it, which turns "check the header, bail out early" into one statement:

```awk
FNR == 1 && $0 !~ /^# format=v2/ { nextfile }
```

gawk's `BEGINFILE`/`ENDFILE` blocks pair with it, and `ERRNO` inside `BEGINFILE` is how you handle an unreadable file instead of dying: `BEGINFILE { if (ERRNO) { print FILENAME ": " ERRNO > "/dev/stderr"; nextfile } }`.

**`OFMT` and `CONVFMT`** decide how numbers become strings, and they are different variables for a reason. `print x` on a non-integer uses `OFMT` (default `%.6g`); string concatenation and array subscripts use `CONVFMT` (also `%.6g`). That is why a counter that reached 1000000 prints as `1e+06` and why an id keyed by a large float collides:

```bash
$ awk 'BEGIN { x = 1234567; print x }'
1.23457e+06
$ awk 'BEGIN { OFMT = "%.0f"; x = 1234567; print x }'
1234567
```

Set `OFMT` when printing integers you computed, and use `printf "%d"` for anything that must not be reformatted.

**`--csv`** (gawk 5.3 and later) parses RFC-4180 quoting properly, including embedded commas and doubled quotes, and sets `FS` for you:

```bash
gawk --csv -f report.awk export.csv
```

That is the correct answer to the quoted-comma problem without switching tools — but it is gawk-only, so a portable script still cannot do it, and that is the honest reason to reach for `mlr` or Python instead.

**`close()` and `system()`.** A `print > file` in awk keeps the file open for the whole run; `close(file)` flushes and closes it, which matters when you write per-key output files and hit the open-file limit. `system()` returns the exit status shifted left by 8 on most awks, so `system(cmd) / 256` is the conventional decode — check it, because a silent failure here looks like missing output rather than an error.

The portability trap in all of this: `length(array)` is gawk 4.0+, `delete arr` (whole array) is gawk 4.0+ while POSIX only had `delete arr[i]`, `asort`/`asorti` are gawk, and `nextfile` is in POSIX 2018 but missing from older mawk. A script that runs on your laptop and not in the container is almost always one of these five.

Sorting: awk has no `sort` built in. `PROCINFO["sorted_in"]` (gawk 4.0 and later) makes `for (k in a)` deterministic, and everywhere else you pipe through `sort`, which is faster, uses the same collation as the rest of the pipeline, and is why that setting is a convenience rather than a requirement.

## sed: the language

sed reads a line into the pattern space, runs your script against it, prints the pattern space unless `-n`, and repeats. There is no other state except the hold space, which you can swap with `x`. That is the entire machine.

An address selects the lines a command applies to: a line number, `$` for the last line, `/re/` for a match, `first~step` for every step-th line from first, `addr1,addr2` for a range, `addr,+N` for N lines after a match, `0,/re/` for from the start through the first match, and `!` to negate any of them.

```sed
# strip trailing whitespace and CR, drop blank lines, rename TODO: to NOTE: outside comments
s/[[:space:]]*$//
s/\r$//
/^$/d
/^[[:space:]]*#/!s/^TODO:/NOTE:/I
```

The commands worth knowing: `s`, `y` (character transpose, no regex), `d`/`D` (delete / delete to first newline and restart), `p`/`P`, `n`/`N` (next line into pattern space), `h`/`H`/`g`/`G`/`x` (hold space), `b`/`t`/`T`/`:label` (branch, branch if a substitution succeeded, if it did not), `=`, `l`, `a`/`i`/`c` (append, insert, change), `r`/`w`, `q`/`Q`, `z` (GNU, clear the pattern space).

Multi-line records need `N` and a `D` loop, which is the one genuinely awkward part of sed:

```sed
# join lines ending in a backslash
:again
/\\$/ {
  N
  s/\\\n//
  b again
}
```

Substitution details that cause real bugs: `s/foo/bar/` replaces the first match on each line, not the only line; `&` in the replacement inserts the whole match, so a literal ampersand must be `\&`; `\1` to `\9` are capture groups, which in a basic regular expression are written `\(...\)`; the flags are `g`, a number for the nth match, `p`, `i`/`I` (case-insensitive), `m`/`M` (multi-line), `x` (extended spacing), `w file`, and `e` (GNU, execute the result as a command).

Extended versus basic regular expressions is the other trap: with `-E` (or `-r`), `+`, `?`, `|`, `(` and `)` are operators; without it they are literal characters and you must write `\+`, `\?`, `\|`, `\(` `\)`. GNU sed accepts the escaped forms in basic mode as an extension; BSD sed does not.

```bash
sed -n '1,10p' file                  # preview a range
sed 's/a/b/g' file | diff - file     # see the change before making it
sed -i.bak 's/a/b/g' file            # GNU: in place with a backup
sed -i '' 's/a/b/g' file             # BSD/macOS: the suffix argument is mandatory
sed -n l file                        # show \r, tabs and $ at end of line
```

Two more sed commands carry weight than people give them. `F` (GNU) prints the current input file name, so `sed -n 'F;/\t/p' *.conf` tells you *which* file a tab is in — a one-liner that replaces a shell loop. And `--debug` (GNU sed 4.2.2 and later) prints the compiled program and a per-line trace of which commands matched:

```bash
sed --debug -n '/ERROR/{s/x/y/;p}' file 2>&1 | head -30
```

That output is the answer to "why did this address match", which otherwise costs an hour of bisecting the script.

Flags that change semantics rather than output: `-s` treats each file argument as a separate stream, so `$` means the last line of *each* file rather than the last line overall — the difference between editing every file's trailer and only the last one. `-z` (GNU) makes the record separator NUL, which is how you edit a `find -print0` list safely and how you process files with embedded newlines. `-u` unbuffers output, which matters when sed is inside a pipeline you are watching. `-i` with `--follow-symlinks` keeps hard links and symlinks intact instead of replacing them; without it, `-i` writes a new file and renames over the old inode.

In a hot loop, remember that `s///g` rescans the line from the start after each replacement, so a script with three global substitutions makes three passes; combining them into one alternation with capture groups is usually faster and always clearer. And `q` after the last line you care about stops reading the file — `sed -n '1,/^## End/p'` on a 2 GB log reads 2 GB unless you add `q` inside the range's end action.

## Regular expressions across the three

Three different regex dialects behind one syntax, which is why a pattern that works in `grep` silently does nothing in `sed`. The single distinction that explains most of it: sed and grep default to **basic** regular expressions (BRE), where `+`, `?`, `|`, `(` and `)` are literal characters; awk and Tcl default to **extended** ones (ERE/ARE), where they are operators.

| Construct | BRE (sed, plain grep) | ERE (awk, `sed -E`, `grep -E`) | Tcl |
|---|---|---|---|
| one or more | `a\+` (GNU extension; literal on BSD) | `a+` | `a+` |
| alternation | `a\|b` (GNU extension) | `a\|b` | `a\|b` |
| group | `\(ab\)` | `(ab)` | `(ab)` |
| optional | `a\?` | `a?` | `a?` |
| interval | `a\{2,4\}` | `a{2,4}` | `a{2,4}` |
| non-greedy | not available | not available | `a+?` |
| word boundary | not portable | gawk `\y`, `\<`, `\>` | `\y`, `\m`, `\M` |
| backreference in pattern | `\1` | not in POSIX ERE | `\1` |

The escapes in that table are where the bugs are: `s/a\+/b/` under BSD sed matches a literal `a+`, and the same script under GNU sed matches one or more `a`. If a substitution behaves differently on macOS and Linux, this is why, and `-E` is the fix on both.

Character classes are the portable way to say "whitespace" or "digit" — `[[:space:]]`, `[[:alpha:]]`, `[[:digit:]]`, `[[:punct:]]`, `[[:blank:]]` (space and tab only), `[[:cntrl:]]`. They are defined by the locale, which is the reason `LC_ALL=C` changes what `[[:alpha:]]` matches: in the C locale it is ASCII letters; in `en_IN.UTF-8` it includes Devanagari, and in a Turkish locale `I` and `i` stop being case-equivalent.

gawk's extensions are the ones that make awk pleasant and portable scripts fragile:

```awk
$0 ~ /\<ERROR\>/        # word boundary, gawk and BSD awk
$0 ~ /ERROR\y/          # same, gawk only
{ print gensub(/(\w+)@(\w+)/, "\\2 at \\1", "g") }   # gawk only; sub/gsub in POSIX
{ if (match($0, /[0-9]+/, m)) print m[0] }            # gawk: match with an array, 4.2+
```

`gensub` is the one people miss: it returns the substituted string instead of mutating `$0`, and its third argument `"g"` or a number controls which occurrences, which `gsub` cannot do. In POSIX awk the equivalent is a copy plus `gsub` on the copy.

Tcl's regexps are AREs, a superset: `\d`, `\w`, `\s`, `(?i)` for case-insensitive, `(?n)` for newline-sensitive, `(?p)` for partial matching, `(?x)` for expanded syntax, and lazy quantifiers `*?`, `+?`, `??`. `regsub` takes a replacement where `&` and `\0` are the whole match and `\1` to `\9` are groups, and `-all` is not the default:

```tcl
set line "user=alice host=box1"
regexp {user=(\w+)} $line -> user          ;# -> is "ignore this variable"
puts $user                                  ;# alice

regsub -all {host=(\w+)} $line {host=[string toupper {\1}]} out
puts $out                                   ;# user=alice host=BOX1

# -inline returns the matches instead of a boolean
set pairs [regexp -all -inline {(\w+)=(\w+)} $line]
puts $pairs                                 ;# user alice host box1

# -indices gives {start end} pairs, -start skips a prefix
puts [regexp -indices {box(\d)} "box7" whole group]
```

Three rules that survive contact with real data. Anchor your patterns (`^ERROR` not `ERROR`) because an unanchored substitution on a large file matches in places you did not think about. Never build a regex by interpolating untrusted input without escaping it — Tcl has no `quote-regexp`, so write one; in awk, a field containing `[` turns the next pattern into a syntax error. And bound the input: every one of these engines backtracks, so `(a+)+b` against a long run of `a` is a denial of service whether it is Tcl, gawk or sed.

## Encodings, locales and binary data

The three tools disagree about what a "character" is, and the disagreement is silent until the data has non-ASCII in it.

Tcl is the only one that is Unicode-clean by design: strings are sequences of Unicode characters internally, `encoding` converts at the boundary, and since Tcl 9.0 channels default to UTF-8 rather than the platform encoding. Set it explicitly anyway, because "platform encoding" on a Windows runner is not what you tested:

```tcl
set fh [open $path r]
fconfigure $fh -encoding utf-8 -translation auto    ;# Tcl 9: chan configure
while {[gets $fh line] >= 0} { puts [string length $line] }
close $fh

puts [encoding names]                    ;# what this build supports
puts [string length "naïve"]             ;# 5, not 6: characters, not bytes
puts [string bytelength "naïve"]         ;# 6 in UTF-8
```

`-translation` decides what happens to CRLF: `auto` translates CRLF to LF on read and back on write, `lf` leaves bytes alone, `binary` disables translation and encoding entirely. Reading a binary file without `-translation binary` is how a PNG gets corrupted by a stray `\r` fixup.

Binary data uses the `binary` command rather than string indexing:

```tcl
set raw [read $fh]                              ;# with -translation binary
binary scan $raw cu4 magic                      ;# four unsigned bytes
binary scan $raw a4 tag i4 version
puts "$tag $version"
set out [binary format a4i4 "HDR1" 7]
```

AWK is byte-oriented or character-oriented depending on the implementation and the locale. gawk in a UTF-8 locale treats `length`, `substr`, `index` and `.` as character operations; mawk and busybox awk count bytes. `gawk -b` (`--characters-as-bytes`) forces the byte behaviour so a script behaves the same in both places — the right choice when you are slicing fixed-width binary records, the wrong one when you are counting characters in a name.

```bash
LC_ALL=C.UTF-8 gawk '{ print length($0) }' names.txt   # characters
LC_ALL=C       gawk '{ print length($0) }' names.txt   # bytes
gawk -b        '{ print length($0) }' names.txt        # bytes, regardless of locale
```

Invalid UTF-8 in the input makes gawk print `warning: Invalid multibyte data detected` and fall back to bytes for that record — so a single mojibake byte changes the behaviour of the whole record, not just that byte.

sed is a byte machine. `.` matches one byte, `[[:alpha:]]` is ASCII in the C locale, and `s/é/e/` on a UTF-8 file operates on the two bytes of `é` as a pattern, which happens to work for substitution but breaks any length arithmetic you do afterwards. GNU sed handles multibyte in a UTF-8 locale for character classes; BSD sed is less consistent. Use `sed -z` for NUL-separated records and never for anything where you need character counts.

The conversion you will actually need, done once at the boundary rather than inside the script:

```bash
iconv -f UTF-16LE -t UTF-8 export.csv > export.utf8.csv
sed -i '1s/^\xEF\xBB\xBF//' export.utf8.csv      # strip a UTF-8 BOM on line 1
sed -i 's/\r$//' export.utf8.csv                  # CRLF to LF
file -bi export.csv                               # what is it, really
```

Three habits: put `LC_ALL=C` in the Makefile for machine-generated data so collation and character classes are deterministic, put `LC_ALL=C.UTF-8` where you need character semantics, and check the first bytes of any file a human produced with `head -c 16 | od -c` before writing a script against it. A BOM at the start of a CSV makes the first header field `\xEF\xBB\xBFid`, which is why `awk -F, '$1 == "id"'` finds nothing on a file that visibly starts with `id`.

## Project structure

```text
tools/
  bin/
    report.tcl              # entry point; #!/usr/bin/env tclsh; argument parsing only
    fields.awk              # one program, one job, no side effects
    rewrite.sed             # substitution script, idempotent, dry-run by default
  lib/
    pkgIndex.tcl            # package ifneeded mylib 1.0 [list source [file join $dir ...]]
    mylib/parse.tcl         # namespace eval mylib { proc ... }
  tests/
    all.tcl                 # package require tcltest; ::tcltest::runAllTests
    parse.test              # test parse-1.1 {desc} -body {...} -result {...}
  fixtures/
    sample.csv              # three lines: a quoted comma, a CRLF, no final newline
    sample.expected         # the golden output every tool is diffed against
  Makefile                  # pins LC_ALL=C, calls the three tools, runs the tests
```

Two habits from that layout are worth copying. Every awk and sed program lives in its own file under `bin/`, invoked with `-f`, so it can be diffed, reviewed and tested — an inline awk string in a Makefile is untestable and unreadable a month later. And the fixtures include the three inputs that break naive scripts: a quoted comma, a CRLF line, and a last line with no trailing newline.

The mistakes that recur: Tcl procs left at global scope so two sourced files collide on `parse` and the second silently wins; `-i` baked into the sed invocation so there is no dry run; and a `while read` shell loop calling awk once per line, which spends all its time in `fork`.

## Toolchain

```bash
# versions first — the behaviour depends on which implementation you got
tclsh <<<'puts [info patchlevel]'
awk -W version 2>/dev/null || awk --version
sed --version | head -1

# run
tclsh bin/report.tcl --input data.txt
awk -f bin/fields.awk data.txt
sed -f bin/rewrite.sed data.txt

# Tcl tests (tests/all.tcl contains: package require tcltest; runAllTests)
tclsh tests/all.tcl -verbose pass
tclsh tests/all.tcl -match 'parse-*'

# lint and profile
tclsh nagelfar.tcl bin/report.tcl          # static analysis, does not execute
gawk --lint -f bin/fields.awk data.txt     # uninitialised use, regex issues
gawk --posix -f bin/fields.awk data.txt    # would this run on a strict awk?
gawk --profile -f bin/fields.awk data.txt  # writes awkprof.out with per-rule counts
# in Tcl: time { myproc $x } 1000

# package a Tcl library: generate the index the loader reads
tclsh <<<'pkg_mkIndex -verbose lib/mylib *.tcl'
tclsh <<<'lappend auto_path lib; puts [package require mylib]'

# golden-file tests for awk and sed, no framework needed
awk -f bin/fields.awk tests/fixtures/sample.csv | diff - tests/fixtures/sample.expected
sed -f bin/rewrite.sed tests/fixtures/sample.conf | diff - tests/fixtures/sample.expected

# the same program under a second awk exposes implementation-defined behaviour
mawk -f bin/fields.awk data.txt | diff - <(gawk -f bin/fields.awk data.txt)

# prove the edge cases before shipping
printf 'a,b\r\n1,"x,y"\r\nlast' > /tmp/edge.csv
awk -F, '{ print NR, NF }' /tmp/edge.csv        # fields per record: the split check
tail -c1 /tmp/edge.csv | od -c                  # is there a trailing newline?
```

`set -o pipefail` belongs in the caller: without it, a failed awk in the middle of a pipeline leaves the build green and the output truncated. `LC_ALL=C` belongs in the Makefile: it makes byte comparison the default, which changes collation order, character classes and the decimal separator, and it is measurably faster on regex-heavy work.

Pinning behaviour is a runtime check, not a build-time one, because there is nothing to build. If a script needs gawk, say so and exit:

```bash
awk --version 2>/dev/null | grep -q 'GNU Awk' || { echo "needs gawk" >&2; exit 1; }
```

That guard is worth more than a comment in the header, because the failure mode it prevents is a silently different answer rather than an error. The same idea for Tcl: `package require Tcl 8.6` at the top of the script makes an old `tclsh` fail immediately instead of at the first `dict` call. And remember that `#!/usr/bin/env awk` resolves through `PATH`, which on a developer laptop may be a different implementation than the one in the container — `command -v awk` in the failure message saves the next person ten minutes.

## Idioms that matter

- **Brace every Tcl expression.** `expr {$a + $b}`, `if {$x > 0}`, `while {$i < $n}`. Braces pass the expression as one word so it is compiled once and substituted only by `expr`; unbraced, the value is substituted first and can inject operators or raise an unset-variable error.
- **Build Tcl lists with `list`, `lappend`, `lindex`, `llength`, `lrange` — never by string concatenation.** A Tcl list is a string with quoting rules, so `"$a $b"` breaks the moment a value contains a space or a brace.
- **`{*}` is the only expansion operator.** An unquoted `$x` holding `a b` becomes two arguments; quote it, or `{*}` it deliberately.
- **Always test `catch`.** `if {[catch {cmd} msg opts]} { puts stderr [dict get $opts -errorinfo] }` gives you the Tcl stack and the failing command; an uncaught error aborts mid-write and leaves a truncated output file.
- **In AWK the comparison type is decided per operand, not per operator.** Force it with `+0` when the input is unvalidated, and never compare a field to a string constant expecting numeric order.
- **Set `FS` in `BEGIN` or with `-F`, and set `OFS` if you print with commas.** A wrong `FS` makes every record one field and every `$2` empty — the silent wrong answer that costs a day.
- **Know whether you are touching `$0` or a field.** Assigning to a field rebuilds `$0` with `OFS`; reading `$0` afterwards gives the rebuilt line.
- **AWK arrays are unordered.** `for (k in a)` order is implementation-defined; pipe through `sort`, or set `PROCINFO["sorted_in"]` in gawk, whenever the output will be compared or committed.
- **AWK numbers are doubles.** Integers above 2^53 lose precision, so count money in cents and keep large ids as strings. `printf "%d"` truncates toward zero.
- **`print $1 > $2` creates a file named after `$2`.** The redirection is not a comparison; parenthesise it as `print ($1 > $2)`.
- **In sed, use `-E` when you mean extended regex.** In basic regex `+`, `?`, `|` and `()` are literal, and `s/foo/bar/` replaces the first occurrence per line and matches inside `foobar`.
- **Pin `LC_ALL=C` when parsing machine-generated data.** The locale changes the decimal separator, collation order and character classes, so a script that works on your machine fails in the container.
- **sed is line-oriented.** It cannot match across a newline without `N` or `-z`, so multi-line records belong in awk or a real parser.
- **Idempotence is the safety property for a rewrite script.** Running it twice must produce the same file, because it will be run twice.

## Pipelines: the three together

Each tool has one job in a pipeline, and the shapes below are the ones that keep coming up.

```bash
# top error paths from a web log: sed normalises, awk aggregates, sort orders
sed -E 's/[[:space:]]+$//' access.log \
  | awk '$9 >= 500 { path[$7]++ } END { for (p in path) printf "%8d %s\n", path[p], p }' \
  | sort -rn | head -20
```

```awk
# two-file join: FNR == NR means "still reading the first file"
FNR == NR { rate[$1] = $2; next }
{ printf "%-10s %10.2f\n", $1, $2 * rate[$1] }
```

```bash
awk -f rates.awk rates.tsv usage.tsv          # first file loads, second streams
```

A Makefile that ties it together and fails loudly:

```make
SHELL := /bin/bash
export LC_ALL := C

.PHONY: check
check:
	set -o pipefail; \
	awk -f bin/fields.awk fixtures/sample.csv | diff -u fixtures/sample.expected -
	set -o pipefail; \
	sed -f bin/rewrite.sed fixtures/sample.conf | diff -u fixtures/sample.expected -
	tclsh tests/all.tcl
```

And Tcl as the driver, where awk and sed stay as leaf filters and the error handling is real:

```tcl
set files [glob -nocomplain data/*.log]
set total 0
foreach f $files {
    if {[catch {
        set out [exec awk -f bin/fields.awk $f]
        incr total [llength [split [string trim $out] "\n"]]
    } msg opts]} then {
        puts stderr "$f: [dict get $opts -errorinfo]"
        continue
    }
}
puts "records: $total"
```

The one thing not to do: `while read line; do echo "$line" | awk ...; done < big.log`. That is one process per line, and it is the single largest cause of "awk is slow" reports.

Exit status in a pipeline is the last command's, which is why `set -o pipefail` appears in every example here: without it, `sed | awk | sort` returns `sort`'s status and a failed `awk` is invisible. In bash, `PIPESTATUS` keeps every stage's status after the fact — `echo "${PIPESTATUS[@]}"` — which is the right tool when you need to know *which* stage failed rather than that something did.

Buffering is the other pipeline trap. `awk` writing to a pipe block-buffers when stdout is not a terminal, so output appears in 4 KB chunks and a long-running pipeline looks stalled. `gawk` has `fflush()` and `fflush("")` to flush every open stream, and `stdbuf -oL` fixes the C programs around it. When a stage in the middle of a pipeline dies, the stages upstream get `SIGPIPE` on their next write and usually exit silently — which is why a truncated report with no error message is nearly always an early exit upstream, not a bug in the final `sort`.

## Real scripts, end to end

The job: given a directory of nginx access logs, produce the twenty slowest endpoints with their error rate, and fail the build if any endpoint's p95 exceeds a threshold. Three files, each doing one thing, each testable on its own.

The sed stage normalises the record so the later stages can assume a fixed shape — strip CR, drop the health check, collapse runs of spaces:

```sed
# bin/normalise.sed
s/\r$//
/^[[:space:]]*$/d
\|/healthz|d
s/  */ /g
```

Note the alternate delimiter `\|...|` for the address: with a path containing `/`, the default delimiter would need escaping and is unreadable.

The awk stage does the aggregation and the arithmetic, because that is what awk is for — one pass, running totals in arrays, no loop written by hand:

```awk
# bin/top-paths.awk — fields: $1 ip, $7 path, $9 status, $10 bytes, $NF seconds
BEGIN { FS = " "; OFS = "\t" }
NF < 10 { bad++; next }
{
    n[$7]++
    sum[$7] += $NF
    if ($9 >= 500) err[$7]++
    if ($NF > max[$7]) max[$7] = $NF
}
END {
    for (p in n) {
        printf "%s\t%d\t%.3f\t%.2f\t%d\n", p, n[p], sum[p]/n[p], max[p], err[p]
    }
    if (bad) printf "malformed records: %d\n", bad > "/dev/stderr"
}
```

Three details carry the correctness. `NF < 10 { bad++; next }` guards before any `$NF` arithmetic, so a truncated line cannot poison a division. `sum[p]/n[p]` divides by the per-key count, never by `NR`. And the diagnostic goes to `/dev/stderr` explicitly — `print "..." > "/dev/stderr"` is the portable form; `print ... | "cat 1>&2"` forks a process per record.

The Tcl stage is the driver: argument parsing, the loop over files, the threshold decision, and real error handling per file so one unreadable log does not abort the report:

```tcl
#!/usr/bin/env tclsh
namespace eval ::report { variable threshold 2.0 }

proc ::report::main {argv} {
    variable threshold
    set dir .
    foreach {flag value} $argv {
        switch -- $flag {
            -dir       { set dir $value }
            -threshold { set threshold $value }
            default    { puts stderr "usage: report.tcl ?-dir D? ?-threshold S?"; exit 2 }
        }
    }

    set files [glob -nocomplain -directory $dir *.log]
    if {![llength $files]} {
        puts stderr "no logs under $dir"; exit 1
    }

    set rows {}
    foreach f $files {
        if {[catch {
            set raw  [exec sed -f bin/normalise.sed $f]
            set out  [exec awk -f bin/top-paths.awk << $raw]
            foreach line [split [string trim $out] "\n"] {
                if {[llength [split $line "\t"]] == 5} { lappend rows $line }
            }
        } msg opts]} then {
            puts stderr "$f: [dict get $opts -errorinfo]"
            continue
        }
    }

    set worst 0.0
    foreach row [lsort -command ::report::byMean $rows] {
        lassign [split $row "\t"] path count mean max errors
        puts [format "%-40s %6d %7.3fs %6.2f%%" $path $count $mean \
                  [expr {100.0 * $errors / $count}]]
        if {$mean > $worst} { set worst $mean }
    }
    if {$worst > $threshold} {
        puts stderr [format "slowest mean %.3fs exceeds %.3fs" $worst $threshold]
        exit 1
    }
    return 0
}

proc ::report::byMean {a b} {
    set ma [lindex [split $a "\t"] 2]
    set mb [lindex [split $b "\t"] 2]
    if {$ma > $mb} { return -1 }
    if {$ma < $mb} { return 1 }
    return 0
}

exit [::report::main $argv]
```

`exec ... << $raw` feeds the string on stdin without a temp file, and it is the one place a `<<` heredoc is worth using instead of a pipe. `lassign` destructures the tab-split row in one line. The `catch` around the per-file body is what makes the tool usable on a directory where one log is truncated — it reports and continues rather than dying at file 3 of 400.

Wiring it up so it runs the same way locally and in CI:

```make
SHELL := /bin/bash
export LC_ALL := C

.PHONY: check
check:
	set -o pipefail; sed -f bin/normalise.sed tests/fixtures/access.log \
	  | awk -f bin/top-paths.awk | diff -u tests/fixtures/top-paths.expected -
	set -o pipefail; tclsh bin/report.tcl -dir tests/fixtures -threshold 2.0
	tclsh tests/all.tcl
```

The golden file makes the awk stage's behaviour visible in review — a changed number is a diff you can read, not a number you have to notice. And `set -o pipefail` is what makes a failing sed in the middle of the pipe an actual failure rather than an empty diff against a non-empty expected file.

Where it stops working: as soon as a path contains a tab, a status field is missing, or a log line is JSON. At that point the awk stage is parsing a format it cannot represent, and the correct move is to replace that stage — not to add another `if` to the awk program.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| AWK: wrong `FS` | `$2` empty for every record; sums are zero | `-F,` or `BEGIN { FS = "," }`, and print `NF` once to confirm |
| sed: `-i` with no backup, run twice | Data changed twice, unrecoverable | `-i.bak`, and make the script idempotent |
| AWK: CSV with quoted commas | Fields split inside quoted values; column count varies | Not an awk job — use a real parser, or gawk's `--csv` |
| Tcl: unbraced `expr` or `if` | Values substituted twice, wrong result or injection | Braces around every expression |
| sed: basic regex where extended was meant | `a+` matches a literal plus | `sed -E`, or escape as `a\+` |
| AWK: string versus numeric comparison | A boundary filter silently includes or drops rows | `$3 + 0 > 10`, never `$3 > 10` on unvalidated input |
| Tcl: list built by string concatenation | Argument count wrong once a value has a space | `lappend`, `list` |
| AWK: `for (k in a)` order | Output differs between runs and between awks | Pipe through `sort`, or `PROCINFO["sorted_in"]` |
| sed: `&` in the replacement | The matched text is re-inserted, giving `a[b]c` | Escape it: `\&` |
| Tcl: `exec` with a concatenated string | Shell metacharacters in a filename run as commands | `exec {*}[list $cmd {*}$args]` |
| AWK: uninitialised variable | Silently 0 or `""`, so a counter starts wrong | Initialise in `BEGIN`; run with `gawk --lint` |
| sed: CRLF input | `$` never matches; the last field keeps a `\r` | `tr -d '\r'` first, or `s/\r$//` |
| Tcl: `puts` to the wrong channel | Output lost when the caller redirects stdout | `puts stderr` explicitly for diagnostics |
| AWK: giant array from a big file | Memory climbs until the process is killed | Stream; use a running total instead of storing records |
| sed: greedy `.*` | The replacement spans far more than intended | Narrow the pattern, or use `[^"]*` |
| sed: `-i` on a symlink | The link is replaced by a regular file | Edit the target, or write a new file and move it |
| AWK: last line without a trailing newline | The final record is missed or merged | Check with `tail -c1`; `RS` handling differs between awks |
| Tcl: variable in the wrong scope | `can't read "x": no such variable` from a proc | `global`, `variable`, or `upvar 1 x x` |
| gawk-only feature in a portable script | `gensub` is undefined on mawk and busybox | Stay in POSIX awk, or check `awk --version` and bail |

## Debugging

None of the three has a source-level debugger worth using. Tcl has the best substitute: an interactive `tclsh` where you `source` the file and call procs by hand, plus `info level` and `info frame` to reconstruct the call stack inside `catch`, and `trace add execution` to log every call. For AWK, the program itself is the debugger — print `NF`, `NR` and `$0` for the first few records and read the actual split. For sed, `-n l` is the only window you get.

- `awk '{ print NR": "NF" ["$0"]" }' file | head` — confirm the field split before writing any logic.
- `gawk --dump-variables` then read `awkvars.out` for every global's final value; it exposes the typo'd variable instantly.
- `gawk --profile` shows which rules and statements actually ran, and how many times — the only cheap profiler here.
- In Tcl: `catch {myproc $arg} msg opts; puts stderr [dict get $opts -errorinfo]` prints the Tcl stack with the failing command.
- `trace add execution myproc enter {apply {{cmd op args} {puts stderr "$cmd $args"}}}` logs every call without editing the proc.
- `sed -n '1,20{=;l}'` prints line numbers and escaped content together, which is how you see a stray `\r` or tab.
- `sed -n '/pat/p' file | head` proves an address matches at all before you build a substitution on it.
- `strace -f -e trace=openat,execve` on a Tcl script tells you which file it actually opened when the path looked right.
- `tclsh` with the encoding printed (`fconfigure $fh -encoding`) settles every "the accents are mangled" report in one line.

Three tells identify the usual culprit: an awk result that is all zeros or all empty means `FS`, not the arithmetic. A Tcl error naming a variable that clearly exists means scope — the proc needs `global` or `variable`, or the caller's `upvar`. A sed script that changes nothing at all, on data you can see, is a CRLF or a basic-versus-extended regex problem.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `awk: cmd. line:3: (FILENAME=data.txt FNR=17) fatal: division by zero attempted` | The line number is the *program* line; `FNR` is the record | Guard the divisor; `if (d == 0) next` |
| `awk: cmd. line:1: syntax error` | Usually an unbalanced brace or a missing `}` on the last rule | Count braces; run `gawk --lint` |
| `awk: warning: escape sequence '\d' treated as plain 'd'` | Single backslash in a regex string | Double it, or use a regex literal `/.../` |
| `awk: fatal: cannot open file 'x' for reading` | Wrong path, or the file is a directory | Check the path; awk does not recurse |
| `awk: fatal: attempt to use array 'a' in a scalar context` | The name is an array in one branch, a scalar in another | Rename one; awk has one namespace per name |
| `sed: -e expression #1, char 12: unterminated 's' command` | The delimiter appears unescaped inside the pattern | Change the delimiter: `s#/usr/local#/opt#` |
| `sed: couldn't open temporary file /etc/sedAb12: Permission denied` | `-i` writes a temp file in the target's directory | Write where you have permission, then move |
| `sed: can't read x: No such file or directory` | Path or case is wrong | Verify before the loop, not inside it |
| `Tcl: invalid command name "parse"` | The proc was never sourced, or lives in another namespace | `source` it, or call it fully qualified `mylib::parse` |
| `Tcl: wrong # args: should be "f a b"` | An unquoted value with a space became two arguments | Quote the substitution, or pass a list |
| `Tcl: can't read "x": no such variable` | The variable is in a caller's scope | `global`/`variable`, or `upvar 1 x x` |
| `Tcl: invalid bareword "abc"` | Unbraced `expr` treated a string as an operator | `expr {$s eq "abc"}` |
| `Tcl: expected integer but got "1.0"` | An integer-only command received a float | `expr {int($x)}`, or the float-aware form |
| `Tcl: out of stack space` | Unbounded recursion, often a missing base case in a directory walk | Convert to an explicit stack, or bound the depth |

## Performance

The cost is almost never the language: it is process count, I/O, and one accidentally quadratic string operation. Measure with `time` on the whole pipeline, then `gawk --profile` or `strace -c` to see whether the time goes into compute or into syscalls.

1. Run one process over the whole file. A `while read` loop invoking awk, sed or grep per line spends nearly all its time in `fork` and `exec`.
2. Set `LC_ALL=C` for parsing. Byte comparison instead of multibyte collation is often several times faster on regex-heavy work.
3. In Tcl, build strings with `append`, not `set s "$s$x"` — the latter copies the whole string each time and is quadratic in the number of pieces.
4. In Tcl, brace expressions so the bytecode is cached, and prefer `foreach` over a `for` loop calling `lindex`, which walks the list from the front each time.
5. In awk, skip early: a cheap `$1 != "ERROR" { next }` before the expensive body is the single best win on log files.
6. In awk, avoid `substr` and repeated `split` in a hot loop; work with field references, and split once into an array for random access.
7. Keep only what you need: a running total instead of an array of every record turns an OOM into a linear pass.
8. For pure field extraction on very large files, `mawk` is usually faster than `gawk`; use `gawk` when you need its extensions.

The waste of time is rewriting a working awk program in C, or hand-optimising a regex, before measuring. When these scripts are slow the cause is nearly always one process per line, a shell loop around the tool, or a whole file held in memory. A second category is adding parallelism — splitting the file and running four awks — to a job whose real cost is the `sort` at the end, which is already the bottleneck.

## Security

- **`exec` with concatenated input** is command injection: any `;`, backtick or `$()` in a filename becomes shell. Pass a list — `exec {*}[list $prog $arg]` — which bypasses the shell entirely, and prefer `open` with a list for pipelines.
- **`system()` or `print | "cmd"` in awk with a field value** does the same thing one layer down. Never pipe data into a shell; validate against an allowlist or keep the work inside awk.
- **`eval` on data in Tcl** executes whatever the data says. Use `{*}` on a list, or `uplevel` with a list argument, and treat every string from a file or an argument as code until proven otherwise.
- **Sourcing from a writable directory** is code execution: `auto_path` or `TCLLIBPATH` pointing anywhere a non-root user can write lets them replace your library. Pin the search path to trusted directories.
- **Secrets in `argv` or the environment** are readable by every process through `ps` and `/proc/*/cmdline`. Read them from stdin or a mode-0600 file.
- **A path built from input and opened for writing** gives arbitrary file overwrite, and in a privileged script a symlink swap gives a TOCTOU write anywhere. Canonicalise, check the prefix, refuse symlinks.
- **Unbounded regex on untrusted input** is a denial of service: nested quantifiers in awk or Tcl `regexp` backtrack catastrophically. Bound the input size and simplify the pattern.
- **`sed -i` in a privileged script** writes a temporary file beside the target, which inherits that directory's permissions and any attacker's symlink. Run it unprivileged and write to a directory you control.

## Testing and CI

Keep test fixtures as small input/output pairs. Tcl has the `tcltest` package for named tests with setup, body, cleanup and expected-result checks. For AWK, run the same fixture through the exact implementation you support (for example GNU awk and the system `awk`) and compare output; GNU extensions can make a script fail under a POSIX awk. For sed, test both the intended GNU/BSD variants when portability is claimed: extended regular expressions, in-place editing and escape handling are common incompatibility points.

A Tcl suite can use `package require tcltest`, define cases with `test`, and finish with `::tcltest::runAllTests`; invoke the suite entry file with `tclsh tests/all.tcl`. For shell-driven fixtures, preserve the exit code and compare stdout and stderr separately. CI should run syntax checks, deterministic fixtures, locale-sensitive cases, CRLF input, empty files, final lines without newline, and filenames with spaces. Never test a destructive `sed -i` command against the repository checkout; copy fixtures into a temporary directory first.

Sources: [Tcl `tcltest` manual](https://www.tcl-lang.org/man/tcl/TclCmd/tcltest.html), [GNU awk manual: test suite](https://www.gnu.org/software/gawk/manual/gawk.html).

## Review checklist

1. Every substitution used as an argument is quoted or deliberately `{*}`-expanded.
2. Every Tcl expression is braced; no `expr` or `if` takes an unbraced substitution.
3. Every `exec`, `open "|"` or `system()` argument comes from a list, never from string concatenation with input.
4. `FS`/`OFS` are explicit, and a three-line sample was printed with `NF` to confirm the split.
5. Comparisons are explicitly numeric or explicitly string; no mixed-type comparison on unvalidated input.
6. Any `for (k in arr)` output is sorted, or its order genuinely does not matter.
7. sed scripts use `-E` where extended syntax is intended, and `&`/`\1` in replacements are escaped or intended.
8. In-place edits keep a backup on the first run and are idempotent on the second.
9. `LC_ALL` is pinned where the data format is machine-generated.
10. Every `catch`, `getline` and file `open` has its failure path handled and its exit code checked.
11. The tool is the right one: awk for fields, sed for substitutions, Tcl for logic — and a real parser the moment the data has quoting, JSON or nesting.
12. The script was run against the edge cases: empty file, header-only file, CRLF, and a last line with no trailing newline.
13. The awk program runs under `gawk --posix` or `mawk`, or its gawk-only requirements are documented and checked at startup.

## Primary sources and version checks

- [Tcl manual pages](https://www.tcl-lang.org/man/)
- [Tcl/Tk releases and downloads](https://www.tcl-lang.org/software/tcltk/download.html)
- [GNU Awk user's guide](https://www.gnu.org/software/gawk/manual/)
- [GNU Awk manual, single page](https://www.gnu.org/software/gawk/manual/gawk.html)
- [GNU sed manual](https://www.gnu.org/software/sed/manual/)
- [POSIX awk specification](https://pubs.opengroup.org/onlinepubs/9699919799/utilities/awk.html)
- [POSIX sed specification](https://pubs.opengroup.org/onlinepubs/9699919799/utilities/sed.html)
