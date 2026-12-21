# Perl

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm: procedural, reference-based OO (`bless`), functional; dynamic, no type declarations; sigils per type (`$scalar`, `@array`, `%hash`, `&sub`); optional signatures from 5.20, on by default with `use v5.36` |
| Runtime or VM | The `perl` interpreter (perl 5.40.x): source compiles to an optree, then the optree is walked; no separate build step, no JIT |
| Package and build tool | CPAN via `cpanm`; authoring with ExtUtils::MakeMaker, Module::Build::Tiny or Dist::Zilla; pinning with `cpanfile` + Carton |
| Test runner | TAP: `prove` running Test::More or Test2 files under `t/` |
| Linter | `perl -c` for compilation, `perlcritic` (Perl::Critic) for policy |
| Formatter | `perltidy`, configured by `.perltidyrc` |
| Debugger | `perl -d` (the built-in perl5db), plus `Carp::confess` for traces |
| Profiler | `Devel::NYTProf` (`nytprofhtml`); `Devel::Cover` for coverage |

## Snapshot

Perl's defining feature is context: an expression evaluated in scalar context, list context or void context returns different things, and most "impossible" Perl bugs are a function called in the wrong one.
Variables carry a sigil that shows what they are - `$x` one value, `@x` a list, `%x` a hash - and references are ordinary scalars pointing at any of them, which is how nested data and objects are built.
Memory is reference-counted with no cycle collector by default, so a data structure that points back at itself leaks until the process exits, and `Scalar::Util::weaken` is how you break the cycle; strings are byte strings unless you declare encodings, which is why encoding bugs are common and always look like corruption rather than errors.
Threads are `ithreads`: each one copies the interpreter, so they are expensive and rarely used; parallelism in practice is `fork`, `Parallel::ForkManager`, or several processes.
Source is compiled to an optree once and then executed, and `perl -c` performs exactly that compile without running the body (though `BEGIN` blocks and `use` statements still execute).
Today Perl is bioinformatics (BioPerl), system administration and log glue, packaging and build tooling, mail filtering such as SpamAssassin, and a great deal of legacy CGI and mod_perl still serving traffic.

## Project structure

```
Foo-Bar/                        a CPAN distribution
├── lib/Foo/Bar.pm              the module: package Foo::Bar; ... and a true value at the end
├── lib/Foo/Bar/                submodules, one file per package
├── bin/ or script/             executables, .pl
├── t/                          00-load.t, 01-basic.t - prove runs every *.t here
├── xt/                         author and release tests, not run by installers
├── cpanfile                    runtime and test dependencies, for cpanm and Carton
├── Makefile.PL                 or Build.PL, or dist.ini for Dist::Zilla
├── MANIFEST / MANIFEST.SKIP    what goes into the release tarball
├── .perlcriticrc               policy configuration
└── .perltidyrc                 formatting configuration

myapp/                          a PSGI web application or script tree
├── bin/app.psgi                the application entry point
├── lib/MyApp.pm                application code
├── lib/MyApp/Controller/
├── t/                          request-level tests
├── cpanfile
└── local/                      cpanm --local-lib target, never committed
```

Three misplacements account for most early failures. Tests go in `t/` with a `.t` extension - `prove` will not find `test/foo.pl` or `t/foo.pl`. A module must end with a true value (`1;`), or `use Foo::Bar` dies with "did not return a true value", which is confusing because the file looks complete. And `.` was removed from `@INC` in 5.26, so a script that `require`s a sibling module must be run with `perl -Ilib` (or `prove -l`, or an explicit `use lib 'lib'`); relying on the current directory no longer works.

## Toolchain

```bash
# create
cpanm Dist::Zilla && dzil new Foo::Bar           # a full distribution skeleton
cpanm Module::Starter && module-starter --module=Foo::Bar --author="A B" --email=a@b.c
cpanm --installdeps .                            # install what the project declares

# dependencies
cpanm Module::Name
cpanm --installdeps .                            # reads cpanfile / Makefile.PL
cpanm --local-lib-contained ./local --installdeps .
carton install                                   # writes cpanfile.snapshot, pins versions
carton exec -- perl bin/app.pl                   # run against the pinned set
cpanm --showdeps . | sort                        # the real dependency list

# build and package
perl Makefile.PL && make && make test && make dist
dzil build && dzil release
pp -o myapp bin/app.pl                           # PAR::Packer single-file executable

# run
perl -Ilib bin/app.pl
perl -c lib/Foo/Bar.pm                           # compile check; BEGIN blocks do run
perl -w script.pl                                # warnings on
perl -Mstrict -Mwarnings script.pl
plackup -r bin/app.psgi                          # PSGI dev server with reload
perl -MO=Deparse script.pl                       # what the compiler actually saw

# test
prove -lrv t/                                    # -l adds lib, -r recurses, -v verbose
prove -l t/foo.t
prove -l -j4 t/                                  # parallel
cover -test && cover -report html                # Devel::Cover

# lint and format
perlcritic --severity 3 lib/ bin/                # 1 brutal .. 5 gentle
perlcritic --profile .perlcriticrc lib/
perltidy -b lib/Foo/Bar.pm                       # -b keeps a .bak of the original
perltidy -st < lib/Foo/Bar.pm > /tmp/out.pm      # to stdout, for a diff

# debug and profile
perl -d script.pl                                # n s c b L p x T r q h
PERL5OPT=-d perl script.pl                       # debug a program you cannot edit
perl -d:NYTProf script.pl && nytprofhtml --open
perl -MData::Printer -e 'p \%ENV'
perl -MData::Dumper -e 'print Dumper(\@INC)'
```

## Idioms that matter

- `use v5.36;` (or `use strict; use warnings;`) at the top of every file. `use v5.36` enables strict, warnings, `say`, `state` and stable signatures in one line, which is why it replaced the pair.
- Three-argument `open` with a lexical handle and a checked return: `open(my $fh, '<', $path) or die "open $path: $!";`. Two-argument `open` reads a filename as a shell command and is the language's classic injection hole.
- `while (my $line = <$fh>)` streams; `foreach my $line (<$fh>)` slurps the whole file into a list first. The `while` form also stops correctly on a final line that is `"0"`.
- Read the sigil as "how many": `$` one value, `@` a list, `%` a hash. When a variable looks wrong, the sigil is usually the bug.
- `//` (defined-or) for defaults, not `||`: `0`, `"0"` and `""` are false, so `||` replaces legitimate values.
- `sort { $a <=> $b }` for numbers, `cmp` for strings, and `sort` alone for the default string order. Perl's `sort` has been stable since 5.8, so equal keys keep input order.
- `exists` and `defined` answer different questions: a hash key can exist with an `undef` value. `exists $h{k}` for presence, `defined $h{k}` for a usable value.
- Precompile repeated patterns with `qr//`, use `/x` for readable patterns, `\Q...\E` to quote a literal, and named captures (`(?<id>\d+)` with `%+`) instead of `$1`, which the next successful match overwrites.
- Pass references, not lists. Perl flattens arguments into `@_`, so passing a 100k-element array copies it; pass `\@array` and dereference once.
- Copy captures and error variables immediately: `$1` is reset by the next match, and `$!`/`$@` are globals that any intervening call can clobber.
- `my` declares a variable; `local` is dynamic scoping of a global - `local $/` or `local $SIG{__WARN__}` saves and restores the old value at scope exit, and `local` on a lexical is a compile error, not a no-op.
- Handle exceptions with `Try::Tiny` or core `try`/`catch` (`use feature 'try'`): `eval` plus `$@` is broken by `DESTROY` blocks that clobber `$@`.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Scalar versus list context | A count where a list was expected, or a list where a count was; `my $n = @array` works but `my $x = f()` silently takes the last element | Be explicit: `scalar(@a)`, `my ($x) = f()`, and document what your own subs return |
| Two-argument `open` | A filename containing a semicolon or a leading pipe character executes a shell command | Three-argument `open` with a mode, and check the return |
| Unchecked `open`/`print`/`close` | A file is silently empty or truncated, no error anywhere | `or die "open $path: $!"` on every I/O call, `close($fh) or die` on close |
| Missing `strict` | A typo creates a global that is `undef`; the code runs and returns wrong data | `use strict; use warnings;` or `use v5.36;` |
| Aliasing in `foreach` | `for my $x (@list)` gives `$x` as an alias; assigning to it mutates the array | Copy first (`my $v = $x`) or iterate over a copy (`@list`) |
| `each %hash` iterator state | A loop that `last`s early leaves the iterator mid-hash; the next `each` skips entries | Use `keys %h` in a list, which resets the iterator |
| Greedy or catastrophic regex | A pattern matches far more than intended, or hangs on a long line | `.*?`, `[^>]*`, anchor the pattern, avoid nested quantifiers, bound input length |
| `$1` overwritten | Captured values change between the match and their use | Assign to `my` variables immediately after the match |
| String versus numeric comparison | `"10" == "9"` is true (both numeric), `"abc" == "def"` is true (both 0) | `eq`/`ne` for strings, `==`/`<=>` for numbers, and `looks_like_number` at a boundary |
| Autovivification | A read creates nested empty hashes, and `exists` then lies about the data | Check with `exists` before descending; `no autovivification;` where it matters |
| Encoding mix-up | `Wide character in print`, mojibake, double-encoded UTF-8 | `use open ':std', ':encoding(UTF-8)'`, `binmode` on every handle, decode at input, encode at output |
| Reading `$!` too late | The errno shown belongs to a later call | Capture `$!` into a variable on the line that failed |
| `chomp` on the wrong variable | Trailing newlines in output, or a comparison that fails on the last field | `chomp(my $line = $input)` in one statement |
| Shallow copy of a nested structure | Editing a copy changes the original | `Storable::dclone`, or an explicit deep copy |
| `die` without a newline | The message gets "at script.pl line 42" appended and the exit code is not what you set | `die "message\n"` for a clean message, `exit 2` for a specific status |
| `$@` clobbered | A `DESTROY` or a nested `eval` erases the error before you read it | Read `$@` immediately, or use `Try::Tiny` |
| Numeric conversion of junk | `"10abc" + 1` gives 11 with a warning; `undef` becomes 0 | Validate with `looks_like_number` before arithmetic |

## Debugging

The built-in debugger needs no installation: `perl -d script.pl` stops before the first statement, and `PERL5OPT=-d perl script.pl` debugs a program you cannot edit. In a large system, set `$DB::single = 1;` on the line you want to break at, or `$DB::single = 2;` to step from there, rather than counting lines in the debugger.

```text
n            next statement, stepping over subs
s            step into
r            return from the current sub
c            continue to the next breakpoint
b 42         break at line 42 of the current file
b Foo::Bar::save   break on a sub
L            list breakpoints;  D to delete them
p EXPR       print in scalar context;  x EXPR dumps a structure
T            stack trace of the current call chain
w $x         watch a variable and stop when it changes
q            quit
```

A Perl error message names the file and line where the failure was detected - for a `die` in a library, that is inside the library, not at your call. `Carp::confess` prints the full caller chain, and `Carp::cluck` prints a trace without dying; both are the fastest way to find who passed the bad argument. `Devel::StackTrace` gives you the same frames as an object. `perl -c` and `perl -MO=Deparse` answer "did the compiler see what I think it saw", which settles most precedence surprises.

```bash
perl -c lib/Foo/Bar.pm                       # compile only, no run
perl -MO=Deparse -e 'print $a ? 1 : 2'       # the parse tree, fully parenthesised
perl -MData::Printer -e 'p $obj'             # readable dump, unlike print
perl -d:NYTProf script.pl && nytprofhtml     # line-level time and call counts
perl -MDevel::Trace script.pl 2>&1 | head    # every executed line, no debugger
perl -we 'my $x; print $x + 1'              # reproduce a warning in isolation
```

Three tells that identify the usual culprit:

1. A value is a plausible but wrong number, or a list collapses to one element: it is a context error. Ask whether the sub was called in scalar context, and make the call site explicit.
2. `Use of uninitialized value` followed by wrong behaviour: a `my` was declared and never assigned, or a hash key was read without `exists`. The warning names the variable and line - start there, not at the symptom.
3. A file is empty, truncated, or contains another file's content, with no error at all: an unchecked `open` or a two-argument `open` with a mode character in the filename. Add the `or die` and the bug becomes visible immediately.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Can't locate Foo/Bar.pm in @INC` | The module is not installed, or the path is not on the include path | `cpanm Foo::Bar`; check the module name against the file path; `use lib` or `-Ilib` |
| `Global symbol "$x" requires explicit package name` | `use strict` is on and `$x` was never declared | Add `my $x`, or fix the typo; the compiler stops at the first one, so iterate |
| `Use of uninitialized value $x in concatenation (.)` | The variable is `undef` at that point | Trace where it should have been assigned; use `// ''` only when undef is legitimate |
| `Use of uninitialized value in numeric eq (==)` | A comparison against `undef`, often a missing hash key | `exists`, `defined`, or a default before the comparison |
| `Can't call method "save" on an undefined value` | Method call on `undef` | Check the constructor's return; a failed `new` that returned undef is the usual cause |
| `Can't use string ("foo") as a HASH ref while "strict refs" in use` | Dereferencing a string as a reference - a typo in a variable name, or a scalar where a ref was expected | Check the sigil and what was actually stored; `ref($x)` before dereferencing |
| `Bareword "foo" not allowed while "strict subs" in use` | An unquoted string, or a function called before it is defined | Quote the string, or move the sub above its call (or add parentheses) |
| `Argument "abc" isn't numeric in addition (+)` | A non-numeric string used in arithmetic | Validate with `looks_like_number`, and decide what a bad value should do |
| `Wide character in print` | A string with code points above 255 written to a byte handle | `binmode(STDOUT, ':encoding(UTF-8)')` or `use open ':std', ':encoding(UTF-8)'` |
| `Modification of a read-only value attempted` | Assigning to `$1`, a constant, or an aliased literal | Copy to a `my` variable first; check `foreach` aliasing |
| `Can't locate object method "new" via package "Foo"` | The module was not loaded, or the package name is misspelled | Add `use Foo;`; check case and the `package` line in the file |
| `Undefined subroutine &Foo::bar called` | The sub is not exported, not defined, or defined after the call in a `BEGIN`-less context | Check `@EXPORT`/`@EXPORT_OK`, the spelling, and the `use` order |
| `syntax error at ... near "..."` / `Can't find string terminator` | Unbalanced quotes, braces, or a heredoc terminator with trailing space | `perl -c` on the file; check the heredoc terminator is at column 0 with no trailing space |
| `Deep recursion on anonymous subroutine` | Unbounded recursion | Find the base case; add a depth guard while debugging |

## Performance

Cost concentrates in regular expressions (especially backtracking on long lines), in copying data at call boundaries, in slurping files that should be streamed, and in doing with a Perl loop what a hash lookup or an XS function does in one step. Database access is the usual external cost: row-at-a-time fetching and one query per item.

Measure with `Devel::NYTProf` and nothing else first: `perl -d:NYTProf script.pl && nytprofhtml --open` gives per-line time and call counts, which is the only reliable way to find the 5% of lines that own the runtime.

1. Stream large files: `while (my $line = <$fh>)` instead of `<$fh>` in list context or `local $/` slurp.
2. Stop copying: pass references (`$obj->method(\@items)`), and avoid building large intermediate lists in a chain of `map`/`grep`/`sort`.
3. Replace linear scans with hash lookups: `grep { $_ eq $id } @ids` inside a loop becomes `%seen = map { $_ => 1 } @ids` once, then `exists`.
4. Precompile regexes with `qr//` in a variable used across iterations; use `index()` for literal substring search, `\Q...\E` for literal patterns, and anchor with `\A`/`\z` where possible.
5. Fix database access: `prepare` once outside the loop, `bind_columns` or `fetchall_arrayref` instead of `fetchrow_hashref` per row, and one query with `IN (...)` instead of N queries.
6. Build strings in one pass: `join` when the parts are known, `.=` for incremental appends (it is amortised, so it does not degrade quadratically).
7. Use the XS functions for hot loops: `List::Util` (`sum`, `max`, `min`, `first`, `any`, `uniq`) and `List::MoreUtils` run in C, not in Perl.
8. Bound parallelism: `Parallel::ForkManager` with a worker limit and `fork` for CPU work, because `ithreads` copies the whole interpreter per thread.

The waste: `study()` and rewriting regexes to avoid `$&` or `$'`. `study` has been a no-op for years, and the old penalty that made every match slow if the program used `$&` was removed in 5.18. Both are folklore repeated from 1990s books, and neither moves a modern profile.

## Security

- **Two-argument `open`, and shell metacharacters in filenames.** `open(FH, $file)` treats a leading or trailing `|` as a pipe to a command; a filename from a request becomes command execution. Fix: `open(my $fh, '<', $file)` and check the return; never let input supply the mode.
- **Shell invocation through `system`, `exec` or backticks.** `system("convert $file out.png")` runs a shell, so `;`, `$()` and backticks in `$file` execute. Fix: `system('convert', $file, 'out.png')` with a list, which skips the shell, and never interpolate input into a single string.
- **`eval` of strings.** `eval $code`, and the common disguised form `eval "require $module"`, executes arbitrary Perl. Fix: no string `eval` on any value a user can influence; map names to a fixed table.
- **User-supplied regexes.** A pattern with `(?{ ... })` or `(??{ ... })` executes code when `use re 'eval'` is in effect, and a backtracking pattern is a denial of service on its own. Fix: never compile a user pattern; if you must, restrict it to a literal search with `\Q...\E`, and bound input length.
- **Deserialisation.** `Storable::thaw`, `YAML::Load` and `Data::Dumper`-style round-trips on untrusted data can instantiate arbitrary blessed references and trigger their destructors. Fix: `JSON` or a validated parser, `Storable::thaw` only on data you wrote, `YAML::Tiny`/`YAML::PP` in safe mode.
- **SQL injection with DBI.** Interpolated SQL, and the subtler case of `LIKE` with unescaped `%`/`_` wildcards from input. Fix: placeholders (`$dbh->prepare('... WHERE name = ?')` then `execute($name)`), and escape wildcards when building a `LIKE` pattern.
- **Taint-mode gaps.** `-T` marks data from outside the program, and `untaint` with a broad regex launders anything. Fix: run setuid or privileged scripts with `-T`, untaint with a narrow allow-list (`/\A([\w.-]+)\z/`), and clear `%ENV` (`delete @ENV{qw(PATH IFS CDPATH ENV BASH_ENV)}`).
- **Path traversal and temp-file races.** `open` on `"$dir/$name"` with `..` in the name, or a predictable temp filename opened without `O_EXCL`. Fix: `File::Spec->rel2abs` plus a prefix check against the intended root, and `File::Temp` for anything temporary.

## Review checklist

1. `use strict; use warnings;` or `use v5.36;` at the top of every new file.
2. Every `open`, `close`, `print` and file operation checks its return and includes `$!` in the message.
3. No two-argument `open`; no `system`/`exec`/backticks with an interpolated string; no string `eval`.
4. Context is explicit at every call site that matters (`scalar`, list assignment, `wantarray` in your own subs).
5. Captures are copied to `my` variables before the next match; regexes used in loops are precompiled with `qr//`.
6. Every file handle has an encoding layer; input is decoded and output encoded exactly once.
7. Numeric comparisons use `<=>`/`==`, string comparisons use `cmp`/`eq`, and sorting matches the type.
8. `$!` and `$@` are read on the line after the call that sets them, or captured into a variable.
9. Hash access distinguishes `exists` from `defined`, and no read relies on autovivification.
10. `perlcritic` at the project's severity passes; `prove -l t/` is green.
11. Tests cover malformed input and the failure branch, not only the happy path.
12. No `print STDERR` debugging or `Data::Dumper` output left in the diff.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://perldoc.perl.org/](https://perldoc.perl.org/)
