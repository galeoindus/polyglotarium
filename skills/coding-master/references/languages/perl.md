# Perl

## Snapshot
Dynamic, context-sensitive (`scalar` vs `list` context changes everything), sigils per type (`$scalar`, `@array`, `%hash`), regex integrated into the language, mostly legacy code today — but still everywhere in bioinformatics, sysadmin and old web stacks. `use strict; use warnings;` is mandatory.

## Commands
```bash
perl -c script.pl               # syntax check
perl -Mstrict -Mwarnings script.pl
perl -d script.pl               # debugger: n, s, c, p $x, x $obj
perlcritic script.pl
prove -lv t/                    # run the test suite
cpanm Module::Name
perl -MData::Dumper -e 'print Dumper(\%h)'
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Scalar vs list context | a count where a list was expected | `scalar(@a)` or `@a` deliberately |
| `$` vs `@` vs `%` sigil | wrong variable | read the sigil as "one / many / hash" |
| Missing `use strict`/`warnings` | silent typo'd globals | both, always |
| `open` without checking the return | silent failure | `open(my $fh, '<', $f) or die "open $f: $!"` |
| Two-arg `open` | shell injection | three-arg `open` with a mode |
| Regex on an undefined variable | warning + no match | check `defined` |
| `=~` modifying `$1` unexpectedly | captured values overwritten | copy captures immediately |
| Hash slice vs array | wrong data | `@h{@keys}` |
| `chomp` on the wrong variable | trailing newline in output | `chomp(my $line = $input)` |
| `sort` without a comparator on numbers | string sort (`10` < `9`) | `sort { $a <=> $b }` |
| Autovivification | an unexpected nested structure | `no autovivification;` or check `exists` |
| `$!` read after another call | wrong errno | read it immediately |

## Debugging
`perl -d` (the built-in debugger) with `n`, `s`, `c`, `p EXPR`, `x EXPR`, `b line`, `L` (breakpoints). `Data::Dumper`/`Data::Printer` to see structures. `Carp::confess` for a stack trace. `Devel::NYTProf` for a real profile. The classic Perl bug is a context error — when a value looks like a count, check whether the expression was evaluated in scalar context.

## Error decoder
`Can't locate X.pm in @INC` → module not installed, or a wrong `use lib`. `Global symbol "$x" requires explicit package name` → `use strict` and an undeclared variable. `Use of uninitialized value` → a variable that was never set. `Can't call method "x" on an undefined value` → null receiver. `Wide character in print` → missing `binmode(STDOUT, ':encoding(UTF-8)')`. Full table: `../core/error-message-decoder.md`.

## Performance
`Devel::NYTProf` first. Wins: read files in chunks or with `while (<$fh>)` (streams, does not load the file), avoid list-returning functions in scalar context, compile regexes once with `qr//` and the `/o` modifier, use `index` instead of a regex for a literal search, `join` instead of repeated concatenation, and hashes for lookups rather than `grep` in a loop.

## Review checklist
1. `use strict; use warnings;` (or `use v5.36;`) at the top.
2. Three-arg `open` with the return checked and `$!` in the message.
3. Context explicit wherever it matters (`scalar`, `wantarray`).
4. Regex compiled once; captures copied before the next match.
5. UTF-8 explicit on every file handle.
6. Numeric sort comparators where numbers are sorted.
7. `perlcritic` clean at a sensible severity; `prove` green.
8. Tests cover the failure branch and malformed input.
