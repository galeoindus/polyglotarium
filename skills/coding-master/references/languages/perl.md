# Perl

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm: procedural, reference-based OO (`bless`), functional; dynamic, no type declarations; sigils per type (`$scalar`, `@array`, `%hash`, `&sub`); optional signatures since 5.20, on by default with `use v5.36` |
| Runtime or VM | The `perl` interpreter: source compiles to an optree, then the optree is walked. No separate build step, no JIT, no bytecode file |
| Package and build tool | CPAN via `cpanm`; authoring with ExtUtils::MakeMaker, Module::Build::Tiny or Dist::Zilla; pinning with `cpanfile` plus Carton |
| Test runner | TAP: `prove` (or `yath`) running Test::More or Test2 files under `t/` |
| Linter | `perl -c` for compilation, `perlcritic` (Perl::Critic) for policy |
| Formatter | `perltidy`, configured by `.perltidyrc` |
| Debugger | `perl -d` (the built-in perl5db), plus `Carp::confess` for traces |
| Profiler | `Devel::NYTProf` (`nytprofhtml`); `Devel::Cover` for coverage |
| Release cadence | One stable feature release a year, roughly in spring (5.36 in 2022, 5.38 in 2023, 5.40 in 2024); odd minor numbers are development releases. Check the current release |
| Where it is used | Bioinformatics (BioPerl), sysadmin and log glue, packaging and build tooling, mail filtering (SpamAssassin), a great deal of legacy CGI and mod_perl still serving traffic |
| Memory model | Reference counting with no cycle collector by default; `Scalar::Util::weaken` breaks cycles. Strings are bytes unless you declare an encoding |
| Concurrency | `ithreads` copy the whole interpreter per thread and are rarely used; parallelism in practice is `fork`, `Parallel::ForkManager`, or several processes |
| Strings and numbers | One scalar holds both; the internal flags decide which operators apply. `eq`/`cmp` compare strings, `==`/`<=>` compare numbers, and mixing them is the classic silent bug |

## Snapshot

Perl's defining feature is context: an expression evaluated in scalar context, list context or void context returns different things, and most "impossible" Perl bugs are a function called in the wrong one. `my $n = @array` gives the length; `my ($n) = @array` gives the first element; `my @c = @array` copies. That is the whole language in one line.

Variables carry a sigil that shows what they are — `$x` one value, `@x` a list, `%x` a hash — and references are ordinary scalars pointing at any of them, which is how nested data and objects are built. The sigil names the *shape of the thing being accessed*, not the variable: `$h{a}` and `@h{qw(a b)}` are both the hash `%h`.

Memory is reference-counted with no cycle collector by default, so a structure that points back at itself leaks until the process exits. `Scalar::Util::weaken` is how you break the cycle. Strings are byte strings unless you declare encodings, which is why encoding bugs are common and always look like corruption rather than errors.

Source is compiled to an optree once and then executed. `perl -c` performs exactly that compile without running the body — but `BEGIN` blocks and `use` statements still execute, so `perl -c` on a module that does real work at load time is not a safe check.

Threads are `ithreads`: each one copies the interpreter, so they are expensive and rarely used. Real parallelism is `fork`, `Parallel::ForkManager`, or simply several processes behind a queue.

It survives because it is installed everywhere and because text processing is still what it is best at. A surprising amount of the world's mail, packaging and monitoring is Perl, and that installed base is the honest reason to learn it: you will maintain Perl whether or not you write it.

## The 5.x line and version policy

Perl 5 has been one language with one versioning scheme since 1994. The minor number matters: an **even** minor (5.36, 5.38, 5.40) is a stable release, an **odd** minor (5.37, 5.39, 5.41) is a development release that should never be deployed. Stable releases get roughly two years of maintenance, and a new stable release appears about once a year, in northern spring. `perlhist` is the authoritative record of every release and its date. [cite:03130b5e]

`use v5.36` is the modern minimum and does five things at once: it enables `strict`, enables `warnings`, turns on `say`, `state` and subroutine signatures, and refuses to run on an older interpreter. Because it is a version check *and* a feature bundle, it is the one line that makes a file self-describing.

```perl
use v5.36;      # strict + warnings + say + state + signatures, and requires >= 5.36
```

Feature landmarks worth knowing, because they decide what you can write:

- **5.10** — `say`, `state`, `//` (defined-or), named captures, `given`/`when`.
- **5.14** — `s///r` (non-destructive substitution), `package Foo { }` blocks.
- **5.16** — `fc` (foldcase, the correct way to compare case-insensitively), `__SUB__`.
- **5.20** — subroutine signatures (experimental), `postderef`.
- **5.26** — `.` removed from `@INC`. This breaks every script that `require`s a sibling module without `-Ilib` or `use lib`.
- **5.32** — the `isa` infix operator.
- **5.34** — `try`/`catch` (experimental), `qr/{ }/` string delimiters.
- **5.36** — signatures no longer experimental and on by default, `use builtin` (`true`, `false`, `ceil`, `floor`, `indexed`, `created_as_string`), `use feature 'isa'` default.
- **5.38** — `use feature 'class'` (experimental object syntax), `builtin::` additions.
- **5.40** — `try`/`catch` stable, `builtin::inf`/`nan`, `use v5.40` enables signatures too.

Two version traps. A distro's `perl` is often years behind — RHEL and Debian stable pin a release for the life of the distribution — so `use v5.36` on an older system is a hard failure, not a degradation. And `use 5.036` and `use v5.36` mean the same thing; pick one and be consistent.

## Language tour

```perl
#!/usr/bin/env perl
use v5.36;

my $name  = 'world';                 # scalar
my @list  = (1, 2, 3);               # array
my %seen  = (a => 1, b => 2);        # hash
my $ref   = \%seen;                  # a reference is a scalar

say "hello, $name";                  # interpolates
say 'hello, $name';                  # does not: single quotes are literal
say scalar @list;                    # 3 — array in scalar context is its length
say $list[-1];                       # 3 — negative indices count from the end
say $ref->{a};                       # 1 — arrow dereference
say join ',', keys %seen;            # order is randomised per process

# context decides everything
my $count = @list;                   # 3
my ($first) = @list;                 # 1
my @copy = @list;                    # (1, 2, 3)
my $matches = () = 'aXbXc' =~ /X/g;  # 2 — the "goatse" count idiom

# truth is not boolean
for my $v (0, '0', '', '0.0', undef, 'a') {
    say defined $v ? "'$v' is " . ($v ? 'true' : 'false') : 'undef';
}
# '0.0' is TRUE; '0' and '' are FALSE; undef is FALSE and warns under -w

my %opts = (retries => 0, verbose => 0);
my $retries = $opts{retries} // 3;   # defined-or: 0 is kept, unlike ||
my $verbose = $opts{verbose} || 3;   # 0 is discarded: probably a bug

sub describe ($thing, $limit = 10) { # signature with a default
    return "many $thing" if @_ > $limit;
    return "some $thing";
}
say describe('widget');
```

The differences from other languages that decide whether your code is correct:

- `=` is assignment, `==` is numeric equality, `eq` is string equality. `"10" == "9"` is true; `"abc" == "def"` is also true, because both are 0. Use `eq`/`ne`/`cmp` for strings and `==`/`!=`/`<=>` for numbers, always.
- `||` tests truth, `//` tests definedness. `||` replaces `0`, `"0"` and `""`; `//` replaces only `undef`.
- `my` declares a lexical; `local` temporarily overrides a *global* (`local $/`, `local $SIG{__WARN__}`) and restores it at scope exit. `local` on a lexical is a compile error.
- `foreach my $x (@list)` aliases `$x` to each element, so assigning to it mutates the array. `for my $i (0 .. $#list)` gives indices.
- Arrays and hashes flatten into argument lists, so a sub receives one flat `@_`. Pass references to avoid copying and to keep structure.
- `sort` compares with `$a` and `$b` (package globals), not with parameters. `sort { $a <=> $b }` for numbers, `cmp` for strings.
- There is no `elseif`; it is `elsif`. There is no `switch` — use a dispatch hash.
- A block is a closure; `sub { ... }` captures lexicals. `$code->(...)` is the preferred call syntax.

## Project structure

```text
Foo-Bar/                        a CPAN distribution
├── lib/Foo/Bar.pm              the module: package Foo::Bar; ... and a true value at the end
├── lib/Foo/Bar/                submodules, one file per package
├── bin/ or script/             executables, .pl
├── t/                          00-load.t, 01-basic.t — prove runs every *.t here
├── xt/                         author and release tests, not run by installers
├── cpanfile                    runtime and test dependencies, for cpanm and Carton
├── Makefile.PL                 or Build.PL, or dist.ini for Dist::Zilla
├── MANIFEST / MANIFEST.SKIP    what goes into the release tarball
├── .perlcriticrc               policy configuration
└── .perltidyrc                 formatting configuration

myapp/                          a PSGI web application or script tree
├── bin/app.psgi                the application entry point
├── lib/MyApp.pm                application code
├── t/                          request-level tests
├── cpanfile
└── local/                      cpanm --local-lib target, never committed
```

Three misplacements account for most early failures. Tests go in `t/` with a `.t` extension — `prove` will not find `test/foo.pl` or `t/foo.pl`. A module must end with a true value (`1;`), or `use Foo::Bar` dies with "did not return a true value", which is confusing because the file looks complete. And `.` was removed from `@INC` in 5.26, so a script that `require`s a sibling module must run with `perl -Ilib`, `prove -l`, or an explicit `use lib 'lib'`; relying on the current directory no longer works.

The other structural rule: one file per package, and the path must match the package name (`Foo::Bar` lives in `lib/Foo/Bar.pm`). Two packages in one file is legal and works, and is how a module ends up loadable by nothing except `do`.

## Toolchain

```bash
# create
cpanm Dist::Zilla && dzil new Foo::Bar           # a full distribution skeleton
cpanm Module::Starter && module-starter --module=Foo::Bar --author="A B" --email=a@b.c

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
perl -Mstrict -Mwarnings script.pl
plackup -r bin/app.psgi                          # PSGI dev server with reload
perl -MO=Deparse script.pl                       # what the compiler actually saw

# test
prove -lrv t/                                    # -l adds lib, -r recurses, -v verbose
prove -l -j4 t/                                  # parallel
yath test t/                                     # the Test2 harness
cover -test && cover -report html                # Devel::Cover

# lint and format
perlcritic --severity 3 lib/ bin/                # 1 brutal .. 5 gentle
perltidy -b lib/Foo/Bar.pm                       # -b keeps a .bak of the original

# debug and profile
perl -d script.pl                                # n s c b L p x T r q h
PERL5OPT=-d perl script.pl                       # debug a program you cannot edit
perl -d:NYTProf script.pl && nytprofhtml --open
```

The one-liners are a real feature, not a party trick:

```bash
perl -pi -e 's/foo/bar/g' *.txt                  # in-place edit across files
perl -lane 'print $F[0]' access.log              # first field of every line
perl -MJSON::PP -0777 -ne 'print decode_json($_)->{name}' data.json
perl -e 'print join "\n", sort keys %INC'        # which modules are loaded
```

`-p` wraps the program in a `while (<>) { ... print }` loop, `-n` drops the print, `-l` chomps input and adds newlines to output, `-a` autosplits into `@F`, `-i` edits in place. Those five flags cover most shell text processing.

## CPAN and dependency management

CPAN is the reason Perl still works: tens of thousands of module distributions, each with a test suite, and a client (`cpanm`) that installs a dependency graph without a manifest of manifests. It is also why a Perl project used to be hard to reproduce, because "install the dependencies" meant "resolve whatever is current today".

`cpanfile` plus Carton fixes that. The `cpanfile` declares the requirements, `carton install` resolves them once and writes `cpanfile.snapshot`, and `carton exec` runs against exactly the pinned set. `cpm` is a much faster installer with the same semantics; `Pinto` and `Dist::Zilla`'s `[Prereqs]` handle the authoring side.

```perl
# cpanfile
requires 'perl', '5.036';
requires 'Mojolicious', '>= 9.0';
requires 'DBI', '~> 1.640';
requires 'JSON::MaybeXS';
on 'test' => sub {
    requires 'Test2::V0';
    requires 'Test::Deep';
};
```

Version specifiers follow CPAN::Meta::Spec: `>= 1.2`, `== 1.2`, `!= 1.2`, `~> 1.2` (at least 1.2, less than 2.0), `> 1.2, < 2.0`. A `perl` requirement is checked against `$]`, which is how a distribution refuses to install on an interpreter too old for its syntax.

What to prefer from the core, so you add fewer dependencies: `JSON::PP` (pure Perl, core), `HTTP::Tiny` (core), `File::Temp` (core), `File::Spec` and `Path::Tiny` (the latter is not core), `List::Util` (core, and its XS functions are fast), `Scalar::Util`, `Encode`, `Time::Piece` (core), `Getopt::Long`, `Test::More`, `Moo` for objects when you want something small, `Moose` when you want types and roles, `Mojolicious` for web work because it has no non-core dependencies at all.

## Idioms that matter

- `use v5.36;` (or `use strict; use warnings;`) at the top of every file. `use v5.36` enables strict, warnings, `say`, `state` and stable signatures in one line, which is why it replaced the pair.
- Three-argument `open` with a lexical handle and a checked return: `open(my $fh, '<', $path) or die "open $path: $!";`. Two-argument `open` reads a filename as a shell command and is the language's classic injection hole.
- `while (my $line = <$fh>)` streams; `foreach my $line (<$fh>)` slurps the whole file into a list first. The `while` form also stops correctly on a final line that is `"0"`.
- Read the sigil as "how many": `$` one value, `@` a list, `%` a hash. When a variable looks wrong, the sigil is usually the bug.
- `//` (defined-or) for defaults, not `||`: `0`, `"0"` and `""` are false, so `||` replaces legitimate values.
- `exists` and `defined` answer different questions: a hash key can exist with an `undef` value. `exists $h{k}` for presence, `defined $h{k}` for a usable value.
- Precompile repeated patterns with `qr//`, use `/x` for readable patterns, `\Q...\E` to quote a literal, and named captures (`(?<id>\d+)` with `%+`) instead of `$1`, which the next successful match overwrites.
- Pass references, not lists. Perl flattens arguments into `@_`, so passing a 100k-element array copies it; pass `\@array` and dereference once.
- Copy captures and error variables immediately: `$1` is reset by the next match, and `$!`/`$@` are globals that any intervening call can clobber.
- Handle exceptions with `Try::Tiny` or the now-stable core `try`/`catch`: `eval` plus `$@` is broken by `DESTROY` blocks that clobber `$@`.

## Common tasks, with code

A complete program — a word-frequency counter that checks every I/O call:

```perl
#!/usr/bin/env perl
use v5.36;

my $path = shift // die "usage: $0 FILE\n";

open(my $fh, '<:encoding(UTF-8)', $path)
    or die "open $path: $!\n";

my %count;
my ($lines, $words) = (0, 0);
while (my $line = <$fh>) {
    $lines++;
    $words += () = $line =~ /\S+/g;      # count of non-space runs
    $count{$_}++ for split ' ', $line;
}
close($fh) or die "close $path: $!\n";

say "$lines lines, $words words";
for my $w (sort { $count{$b} <=> $count{$a} or $a cmp $b } keys %count) {
    printf "%6d  %s\n", $count{$w}, $w;
}
```

A class the modern way, with signatures and a hand-written `bless`:

```perl
package Config;
use v5.36;

sub new ($class, %args) {
    return bless { path => $args{path}, values => {} }, $class;
}

sub load ($self) {
    open(my $fh, '<', $self->{path}) or die "open $self->{path}: $!\n";
    while (my $line = <$fh>) {
        chomp $line;
        next if $line =~ /\A\s*(?:#|\z)/;
        my ($k, $v) = split /\s*=\s*/, $line, 2;
        $self->{values}{$k} = $v // '';
    }
    close($fh) or die "close $self->{path}: $!\n";
    return $self;
}

sub get ($self, $key, $default = undef) {
    return exists $self->{values}{$key} ? $self->{values}{$key} : $default;
}

1;
```

Most new code writes that class in `Moo` instead, which generates the constructor, accessors and type checks: `has path => (is => 'ro', required => 1, isa => Str);`, and `Moo` is what to reach for before `Moose`.

Reading JSON, which is the shape most glue code takes:

```perl
use JSON::MaybeXS qw(decode_json encode_json);

my $data = decode_json($body);          # dies on malformed input
printf "%s has %d tags\n", $data->{name}, scalar @{ $data->{tags} // [] };
print encode_json({ ok => \1 });        # \1 is JSON true; \0 is false
```

A regex rewritten for review. Before:

```perl
if ($log =~ /(\d+\.\d+\.\d+\.\d+) - (\S+) \[([^\]]+)\]/) {
    my ($ip, $user, $ts) = ($1, $2, $3);
```

After — precompiled, named, and readable:

```perl
my $log_re = qr{
    (?<ip>   \d+\.\d+\.\d+\.\d+ ) \s+ - \s+
    (?<user> \S+ )                \s+
    \[ (?<ts> [^\]]+ ) \]
}x;

if ($log =~ $log_re) {
    my %m = %+;                 # named captures, copied out immediately
    printf "%s %s %s\n", @m{qw(ip user ts)};
}
```

## Testing and CI

A test file is a plain Perl program that prints TAP and ends with `done_testing`.

```perl
# t/config.t
use v5.36;
use Test::More;
use lib 'lib';
use Config;

my $cfg = Config->new(path => 't/data/app.conf')->load;

is $cfg->get('host'), 'db.internal', 'host is parsed';
is $cfg->get('absent'), undef, 'a missing key is undef';
ok !exists $cfg->{values}{'#comment'}, 'comments are skipped';

done_testing;
```

`Test2::V0` is the newer, stricter suite and does deep comparison without a separate module:

```perl
use Test2::V0;

is { host => 'db.internal', port => 5432 },
   { host => 'db.internal', port => 5432 },
   'config compares structurally';

like "GET /health", qr{\A(GET|HEAD)\s+/health}, 'request line matches';
done_testing;
```

Running them: `prove -lrv t/` for a readable run, `prove -l -j4 t/` for parallel, `prove -l --state=save` to rerun only the failures, and `yath test t/` for the Test2 harness with better diagnostics and structured output.

A CI pipeline:

```bash
set -euo pipefail
perl -v | head -2                                  # record the version in the log
cpanm --quiet --notest --installdeps . || cpanm --installdeps .
perl -c lib/Foo/Bar.pm                             # compile every module you ship
prove -l t/                                        # the suite
perlcritic --severity 3 --profile .perlcriticrc lib/ bin/ || true
perltidy --assert-tidy -b lib/ && git diff --exit-code -- lib/   # formatting is enforced
cover -test -report text && cover -report html
```

Two practical notes. `perl -c` on each shipped module catches syntax errors that `prove` only finds when the module is loaded — a module nothing tests can be broken for months. And `perltidy --assert-tidy` is how formatting gets enforced: it exits non-zero if the file is not already tidy.

## Honest notes on modern usage

Perl 5 is not a growth language. New projects mostly go elsewhere, the conference circuit is small, and "Perl is dead" is a claim you will hear from people who have never had to parse a 40 GB log with a one-liner. The accurate version:

- **The installed base is enormous and does not shrink.** Every Linux distribution, most BSDs and macOS ship a `perl`, and a great deal of system tooling, packaging, monitoring and mail infrastructure is Perl and will keep running. CPAN still resolves: old distributions install and their test suites run.
- **New code is rare but not absent.** Mojolicious keeps a real community, bioinformatics keeps BioPerl, and a lot of glue and ETL is still written in Perl because the text handling is unmatched for the effort.
- **Perl 6 is not the future of Perl 5.** It was renamed **Raku** in 2019 and is a separate language with a separate community; `perl` is Perl 5, and there is no migration path to plan for.
- **"Perl 7" was announced and then dropped.** The 2020 plan to bump the version number for marketing reasons did not happen; the line stayed 5.x, and `use v5.36` remains the way to declare a floor.
- **The syntax you can rely on depends on the oldest interpreter you must support.** If you ship to a distro package, you may be on 5.26 or 5.30 and cannot use signatures or `try`/`catch`. If you control the runtime, `use v5.36` is the right default.
- **Security support is a real process.** The interpreter and core modules are maintained by the Perl security team at `perl-security@perl.org`, and `perlsecpolicy` describes what counts as a vulnerability. Pin a supported release and watch the perldelta notes.
- **When you need C, you have two routes.** XS (via `Inline::C` while prototyping, or a hand-written `.xs` file with `ExtUtils::MakeMaker`) compiles against the interpreter's API and is the fast, fragile option; `FFI::Platypus` calls a shared library at runtime with no compiler and is the one to reach for first.

The practical stance: treat Perl as a maintenance language with an excellent text-processing core, write new modules when the problem is text or glue, and do not start a greenfield web product unless the team already knows it.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Scalar versus list context | A count where a list was expected, or a list where a count was; `my $x = f()` silently takes the last element | Be explicit: `scalar(@a)`, `my ($x) = f()`, and document what your own subs return |
| Two-argument `open` | A filename containing a semicolon or a leading pipe character executes a shell command | Three-argument `open` with a mode, and check the return |
| Unchecked `open`/`print`/`close` | A file is silently empty or truncated, no error anywhere | `or die "open $path: $!"` on every I/O call, `close($fh) or die` on close |
| Missing `strict` | A typo creates a global that is `undef`; the code runs and returns wrong data | `use strict; use warnings;` or `use v5.36;` |
| Aliasing in `foreach` | `for my $x (@list)` gives `$x` as an alias; assigning to it mutates the array | Copy first (`my $v = $x`) or iterate over a copy |
| Greedy or catastrophic regex | A pattern matches far more than intended, or hangs on a long line | lazy `.*?`, a negated character class instead of a dot, anchored patterns, no nested quantifiers, bounded input length |
| `$1` overwritten | Captured values change between the match and their use | Assign to `my` variables immediately after the match |
| String versus numeric comparison | `"10" == "9"` is true (both numeric), `"abc" == "def"` is true (both 0) | `eq`/`ne` for strings, `==`/`<=>` for numbers |
| Autovivification | A read creates nested empty hashes, and `exists` then lies about the data | Check with `exists` before descending; `no autovivification;` where it matters |
| Encoding mix-up | `Wide character in print`, mojibake, double-encoded UTF-8 | `use open ':std', ':encoding(UTF-8)'`, `binmode` on every handle, decode at input, encode at output |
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

A Perl error message names the file and line where the failure was *detected* — for a `die` in a library, that is inside the library, not at your call. `Carp::confess` prints the full caller chain, `Carp::cluck` a trace without dying, and `Devel::StackTrace` gives the same frames as an object. `perl -c` and `perl -MO=Deparse` answer "did the compiler see what I think it saw", which settles most precedence surprises.

```bash
perl -c lib/Foo/Bar.pm                       # compile only, no run
perl -MO=Deparse -e 'print $a ? 1 : 2'       # the parse tree, fully parenthesised
perl -MData::Printer -e 'p $obj'             # readable dump, unlike print
perl -d:NYTProf script.pl && nytprofhtml     # line-level time and call counts
perl -MDevel::Trace script.pl 2>&1 | head    # every executed line, no debugger
perl -we 'my $x; print $x + 1'               # reproduce a warning in isolation
```

Three tells that identify the usual culprit:

1. A value is a plausible but wrong number, or a list collapses to one element: it is a context error. Ask whether the sub was called in scalar context, and make the call site explicit.
2. `Use of uninitialized value` followed by wrong behaviour: a `my` was declared and never assigned, or a hash key was read without `exists`. The warning names the variable and line — start there, not at the symptom.
3. A file is empty, truncated, or contains another file's content, with no error at all: an unchecked `open` or a two-argument `open` with a mode character in the filename. Add the `or die` and the bug becomes visible immediately.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Can't locate Foo/Bar.pm in @INC` | The module is not installed, or the path is not on the include path | `cpanm Foo::Bar`; check the module name against the file path; `use lib` or `-Ilib` |
| `Global symbol "$x" requires explicit package name` | `use strict` is on and `$x` was never declared | Add `my $x`, or fix the typo; the compiler stops at the first one, so iterate |
| `Use of uninitialized value $x in concatenation (.)` | The variable is `undef` at that point | Trace where it should have been assigned; use `// ''` only when undef is legitimate |
| `Use of uninitialized value in numeric eq (==)` | A comparison against `undef`, often a missing hash key | `exists`, `defined`, or a default before the comparison |
| `Can't call method "save" on an undefined value` | Method call on `undef` | Check the constructor's return; a failed `new` that returned undef is the usual cause |
| `Can't use string ("foo") as a HASH ref while "strict refs" in use` | Dereferencing a string as a reference — a typo in a variable name, or a scalar where a ref was expected | Check the sigil and what was actually stored; `ref($x)` before dereferencing |
| `Bareword "foo" not allowed while "strict subs" in use` | An unquoted string, or a function called before it is defined | Quote the string, or move the sub above its call (or add parentheses) |
| `Argument "abc" isn't numeric in addition (+)` | A non-numeric string used in arithmetic | Validate with `looks_like_number`, and decide what a bad value should do |
| `Wide character in print` | A string with code points above 255 written to a byte handle | `binmode(STDOUT, ':encoding(UTF-8)')` or `use open ':std', ':encoding(UTF-8)'` |
| `Can't locate object method "new" via package "Foo"` | The module was not loaded, or the package name is misspelled | Add `use Foo;`; check case and the `package` line in the file |
| `Undefined subroutine &Foo::bar called` | The sub is not exported, not defined, or defined after the call | Check `@EXPORT`/`@EXPORT_OK`, the spelling, and the `use` order |
| `syntax error at ... near "..."` / `Can't find string terminator` | Unbalanced quotes, braces, or a heredoc terminator with trailing space | `perl -c` on the file; the heredoc terminator must be at column 0 with no trailing space |

## Performance

Cost concentrates in regular expressions (especially backtracking on long lines), in copying data at call boundaries, in slurping files that should be streamed, and in doing with a Perl loop what a hash lookup or an XS function does in one step. Database access is the usual external cost: row-at-a-time fetching and one query per item.

Measure with `Devel::NYTProf` and nothing else first: `perl -d:NYTProf script.pl && nytprofhtml --open` gives per-line time and call counts — the only reliable way to find the 5% of lines that own the runtime.

1. Stream large files: `while (my $line = <$fh>)` instead of `<$fh>` in list context or a `local $/` slurp.
2. Stop copying: pass references (`$obj->method(\@items)`), and avoid building large intermediate lists in a chain of `map`/`grep`/`sort`.
3. Replace linear scans with hash lookups: `grep { $_ eq $id } @ids` inside a loop becomes `%seen = map { $_ => 1 } @ids` once, then `exists`.
4. Precompile regexes with `qr//` in a variable used across iterations; use `index()` for literal substring search, `\Q...\E` for literal patterns, and anchor with `\A`/`\z` where possible.
5. Fix database access: `prepare` once outside the loop, `bind_columns` or `fetchall_arrayref` instead of `fetchrow_hashref` per row, and one query with `IN (...)` instead of N queries.
6. Build strings in one pass: `join` when the parts are known, `.=` for incremental appends (amortised, so it does not degrade quadratically).
7. Use the XS functions for hot loops (`List::Util`, `List::MoreUtils`), which run in C, and bound parallelism with `Parallel::ForkManager` rather than `ithreads`.

The waste: `study()` and rewriting regexes to avoid `$&` or `$'`. `study` has been a no-op for years, and the old penalty that made every match slow if the program used `$&` was removed in 5.18. Both are folklore repeated from 1990s books, and neither moves a modern profile.

## Security

- **Two-argument `open`, and shell metacharacters in filenames.** `open(FH, $file)` treats a leading or trailing `|` as a pipe to a command; a filename from a request becomes command execution. Fix: `open(my $fh, '<', $file)` and check the return; never let input supply the mode.
- **Shell invocation through `system`, `exec` or backticks.** `system("convert $file out.png")` runs a shell, so `;`, `$()` and backticks in `$file` execute. Fix: `system('convert', $file, 'out.png')` with a list, which skips the shell.
- **`eval` of strings.** `eval $code`, and the common disguised form `eval "require $module"`, executes arbitrary Perl. Fix: no string `eval` on any value a user can influence; map names to a fixed table.
- **User-supplied regexes.** A pattern with `(?{ ... })` or `(??{ ... })` executes code when `use re 'eval'` is in effect, and a backtracking pattern is a denial of service on its own. Fix: never compile a user pattern; if you must, restrict it to a literal search with `\Q...\E`, and bound input length.
- **Deserialisation.** `Storable::thaw`, `YAML::Load` and `Data::Dumper`-style round-trips on untrusted data can instantiate arbitrary blessed references and trigger their destructors. Fix: `JSON` or a validated parser, `Storable::thaw` only on data you wrote, `YAML::PP` in safe mode.
- **SQL injection with DBI.** Interpolated SQL, and the subtler case of `LIKE` with unescaped `%`/`_` wildcards from input. Fix: placeholders (`$dbh->prepare('... WHERE name = ?')` then `execute($name)`), and escape wildcards when building a `LIKE` pattern.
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

## Primary sources and version checks

- [perldoc — the Perl 5 documentation](https://perldoc.perl.org/)
- [perlhist — the Perl history records](https://perldoc.perl.org/perlhist)
- [perlsec — Perl security](https://perldoc.perl.org/perlsec)
- [perldelta — what changed in the current release](https://perldoc.perl.org/perldelta)
- [MetaCPAN — module search and release history](https://metacpan.org/)

Checked December 2026. The release cadence and the even/odd minor-number convention are long-standing and stable; the specific feature-to-version mapping above is the part that ages, so confirm it against `perldelta` for the release you target rather than against any summary, including this one. The `perlhist` record is the only authoritative list of release dates.
