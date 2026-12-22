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
| Release cadence | One stable feature release a year (5.36 in 2022, 5.38 in 2023, 5.40 in 2024, 5.42.0 on 3 July 2025, 5.44.0 on 15 July 2026); odd minor numbers are development releases. Check the current release |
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

Perl 5 has been one language with one versioning scheme since 1994. The minor number matters: an **even** minor (5.36, 5.38, 5.40) is a stable release, an **odd** minor (5.37, 5.39, 5.41) is a development release that should never be deployed. Stable releases get roughly two years of maintenance, and a new stable release appears about once a year, in northern spring. `perlhist` is the authoritative record of every release and its date.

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
    my ($ip, $user, $ts) = ($1, $2, $3);   # $1..$3 die on the next successful match
    print "$ip $user $ts\n";
}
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

## Objects: bless, Moo, Moose and native class

A Perl object is a reference that has been told what package it belongs to. That is the whole mechanism, and everything else — accessors, constructors, inheritance, roles — is convention on top of it.

```perl
package Point;
use v5.36;

sub new ($class, %args) {
    my $self = { x => $args{x} // 0, y => $args{y} // 0 };
    return bless $self, $class;      # the object is now a Point
}

sub x ($self) { $self->{x} }
sub norm2 ($self) { $self->{x} ** 2 + $self->{y} ** 2 }

1;
```

Three things follow from that. Method dispatch is `$obj->method(@args)` and the invocant arrives as `$_[0]` (or the first signature parameter), so `Point::x($p)` and `$p->x` are the same call. `ref($obj)` returns the class name, `$obj->isa('Point')` tests inheritance, `$obj->can('x')` tests for a method — and `can` is how you check an interface without an interface. And `DESTROY` is called when the last reference goes, which with reference counting means promptly and in an order you can mostly predict, unlike a tracing collector.

Writing that by hand for a real class gets old fast, so use `Moo`:

```perl
package Config::File;
use Moo;
use Types::Standard qw(Str HashRef);

has path => (is => 'ro', isa => Str, required => 1);
has values => (is => 'ro', isa => HashRef, default => sub { {} });
has encoding => (is => 'rw', isa => Str, default => 'UTF-8');

sub load ($self) {
    open(my $fh, '<:encoding(' . $self->encoding . ')', $self->path)
        or die "open @{[ $self->path ]}: $!\n";
    while (my $line = <$fh>) {
        chomp $line;
        next if $line =~ /\A\s*(?:#|\z)/;
        my ($k, $v) = split /\s*=\s*/, $line, 2;
        $self->values->{$k} = $v // '';
    }
    close($fh) or die "close: $!\n";
    return $self;
}

sub get ($self, $key, $default = undef) {
    return exists $self->values->{$key} ? $self->values->{$key} : $default;
}

1;
```

`has` generates the constructor, the accessors and the type check; `is => 'ro'` makes it read-only, `required => 1` makes a missing argument a constructor error naming the attribute, and `isa` from `Types::Standard` rejects a wrong type at the boundary rather than three calls later. `Moo` has no non-core dependencies, starts in about 5 ms, and is what to reach for by default. `Moose` adds roles, method modifiers, coercion and a metaclass you can introspect; it costs roughly 100 ms of startup and a lot of memory per object, which matters for a CGI-style process and does not matter for a daemon.

Roles are the reason to pay for `Moose`, and `Moo` supports them too:

```perl
package Role::Retryable;
use Moo::Role;
use Time::HiRes qw(sleep);

requires 'attempt';

sub with_retries ($self, $tries = 3) {
    my $last;
    for my $n (1 .. $tries) {
        my $ok = eval { $self->attempt; 1 };
        return 1 if $ok;
        $last = $@;
        sleep(0.1 * 2 ** $n);
    }
    die $last;
}

1;
```

Then `with 'Role::Retryable';` in a class composes the method in and the `requires` becomes a compile-time check that `attempt` exists. That is the closest Perl gets to an interface, and it is checked when the class loads rather than when the method is first called.

Native classes arrived experimentally in 5.38 (`use feature 'class'`) and are still experimental as of 5.40 — check the current release before adopting them:

```perl
use v5.38;
use feature 'class';

class Point {
    field $x :param = 0;
    field $y :param = 0;

    method norm2 () { return $x ** 2 + $y ** 2 }
}

my $p = Point->new(x => 3, y => 4);
say $p->norm2;      # 25
```

The value is real: `field` variables are true lexicals, so no hash and no typo-into-a-new-attribute bug, `:param` replaces the hand-written constructor, and `method` handles the invocant. The cost is that the syntax is still experimental and unavailable on any interpreter older than 5.38, which in 2026 rules out most distribution-packaged `perl`. For new code on a controlled interpreter it is the right choice; for anything that must run on RHEL's perl it is not yet.

Whichever route you take, two rules hold. `bless` a hashref, not an arrayref, unless you have measured that the memory matters — a hashref survives a new attribute, an arrayref does not. And never let a caller reach into `$obj->{field}` from outside the class: with `Moo` that is what `is => 'ro'` prevents, and with hand-written objects it is a discipline you enforce in review, because nothing else will.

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

## Regexes: the parts that actually cause incidents

Perl's regex engine is the reason a lot of the world's text processing is written in Perl, and the reason a lot of production incidents involve a `=~`. The dangerous parts are specific.

**Catastrophic backtracking.** A pattern with nested quantifiers over an ambiguous alternation is exponential in the input length: `/(\w+\s?)+$/` on a 30-character line of non-matching text takes minutes. The tells in review are `(a+)+`, `(a|a)*` and `.*.*`. Fixes, in order: rewrite so the alternation is anchored (`\A(?:word|phrase)\z`), use a possessive quantifier or an atomic group (`(?>...)`) where the engine supports it, or cap the input length before matching. A regex applied to an attacker-supplied field without a length cap is a denial-of-service primitive, and this is the single most common Perl security finding.

**`/g` in scalar versus list context.** In list context `my @all = $s =~ /(\d+)/g` returns every capture; in scalar context the same expression returns only the *count* of matches — the "goatse" idiom `my $n = () = $s =~ /x/g` exists because people get that wrong. And `while ($s =~ /(\w+)/g)` keeps position in `pos($s)`; a second regex on the same string resets it unless you use `/c`.

**`$1` is global and volatile.** It survives until the next successful match *anywhere*, including one inside a called function. Copy captures out immediately — `my ($id, $ts) = ($1, $2);` on the next line — or use named captures into `%+`, which is safer because a nested match clobbers `%+` too but at least the names document intent.

```perl
my $line_re = qr{
    \A
    (?<ip>    \d{1,3}(?:\.\d{1,3}){3} ) \s+
    (?<ident> \S+ )                     \s+
    (?<user>  \S+ )                     \s+
    \[ (?<ts> [^\]]+ ) \]               \s+
    " (?<req> [^"]* ) "
}x;

if ($line =~ $line_re) {
    my %f = %+;                      # snapshot, immediately
    printf "%s %s %s\n", @f{qw(ip ts req)};
}
```

**Anchors and newlines.** `^` and `$` match at internal newlines unless you use `\A` and `\z`; `/m` makes `^`/`$` per-line deliberately. `\Z` allows a trailing newline, `\z` does not. Use `\A`/`\z` for validation and you stop writing patterns that accept a valid first line followed by garbage.

**`\Q...\E` for literals.** A user-supplied string interpolated into a pattern is an injection: `.` and `+` become metacharacters and a crafted value changes what the pattern means. `qr/\Q$user_input\E/` escapes it; raw interpolation does not.

**`/x` and `/xx` for readability.** Whitespace and comments inside the pattern; `s///xx` also ignores whitespace inside character classes. Every pattern longer than about 40 characters should be `/x` and split across lines, because the alternative is a single line nobody reviews.

**Lookbehind must be fixed-width** (variable-length lookbehind is not supported in core Perl). `(?<=\d+)` is a compile error; `(?<=\d)` and `(?<=abc|def)` are fine. Reach for `\K` instead — `s/\bfoo\K\w+//` resets the match start and does what a variable lookbehind was meant to do.

**`(?{ ... })` and `(??{ ... })` execute Perl during matching** and require `use re 'eval'` unless the pattern is a literal. Never enable that on a pattern built from input: it is remote code execution. `use re 'strict'` (5.22+) warns about constructs with surprising semantics and is worth turning on in new modules.

**Substitution flavours.** `s///r` returns the new string and leaves the original alone — use it in functional code. `s///e` evaluates the replacement as code, a footgun over untrusted data. `tr///` is character translation, not regex, and `tr/a-z/A-Z/r` is the fast ASCII case fold. `fc($s)` is the correct fold for comparison (5.16+), because `lc` is not a fold and mishandles the German sharp s.

**Unicode in patterns.** `\w`, `\d` and `\s` follow Unicode rules on a decoded string and ASCII rules on a byte string; `/a` forces ASCII, `/u` forces Unicode, `/l` uses the locale (avoid). `\p{Script=Greek}` and `\p{Lu}` match properties, which is what you want instead of hand-written ranges. Sorting and case folding of decoded text needs `Unicode::Collate` and `fc`; `sort { $a cmp $b }` on decoded strings compares code points, not collation order.

One habit covers most of this: precompile every non-trivial pattern into a `qr//` at file scope, name the captures, and write a test with a line that should *not* match. The tests for a regex are the only specification it has.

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

## Unicode, encodings and the I/O layer

Perl's model is two-layered and the layers are explicit: a string is either a sequence of **bytes** or a sequence of **characters**, the internal `UTF8` flag says which, and every encoding bug is a place where the program assumed the wrong one.

The rules:

- **Decode on input, encode on output.** `:encoding(UTF-8)` in the `open` mode does both at once for a file handle; `Encode::decode('UTF-8', $bytes)` and `Encode::encode('UTF-8', $chars)` do it explicitly for a string. Nothing else converts. `use utf8;` only tells the *parser* that the source file is UTF-8; it does not affect I/O at all, and believing it does is the most common mistake in the language.
- **Set the standard streams once, at the top of the program.** `use open qw(:std :encoding(UTF-8));` makes `STDIN`, `STDOUT` and `STDERR` character streams. Without it, `print` of a decoded string emits a `Wide character in print` warning and writes UTF-8 bytes to a filehandle that was never told the encoding — which works by accident on Linux and breaks when the bytes are re-read as Latin-1.
- **Bytes out of a socket are bytes.** `HTTP::Tiny` gives you bytes; JSON is defined as UTF-8 bytes, so `decode_json` expects bytes and `encode_json` returns bytes. Passing it a decoded string double-encodes; passing it bytes that were already decoded somewhere else gives you `Malformed UTF-8 character`.
- **A decoded string's `length` is characters, `length(encode('UTF-8', $s))` is bytes.** `substr` on a decoded string is character-safe. `substr` on a byte string can split a multi-byte character in half, producing invalid UTF-8 that fails the next decode.

```perl
#!/usr/bin/env perl
use v5.36;
use open qw(:std :encoding(UTF-8));
use Encode qw(decode encode);
use Unicode::Collate;

my $path = shift // die "usage: $0 FILE\n";

open(my $fh, '<:encoding(UTF-8)', $path) or die "open $path: $!\n";
my %freq;
while (my $line = <$fh>) {
    chomp $line;
    $freq{$_}++ for grep { length } split /\s+/, $line;
}
close($fh) or die "close $path: $!\n";

my $coll = Unicode::Collate->new;
for my $w (sort { $freq{$b} <=> $freq{$a} or $coll->cmp($a, $b) } keys %freq) {
    printf "%6d  %s (%d chars, %d bytes)\n",
        $freq{$w}, $w, length($w), length(encode('UTF-8', $w));
}
```

Mojibake has a signature, and reading it backwards identifies the bug. `Ã©` where `é` belongs means UTF-8 bytes were decoded as Latin-1 — decode was applied to already-decoded data, or a `:encoding(ISO-8859-1)` layer was applied to a UTF-8 file. `?` where a character belongs means an encode into a charset that cannot represent it, with the default `Encode` check of 0 (silent replacement); pass `Encode::FB_CROAK` to turn that into an exception instead. And a `Wide character in print` warning means a decoded string reached a byte handle — add the layer, do not `binmode` the string away.

Two more places the model leaks. `lc`/`uc` on decoded strings handle Unicode, but `fc` is the one to use for comparison, because case folding is not lowercasing (`"STRASSE" fc` and `"straße" fc` agree; `lc` does not). And regular expressions on a decoded string are Unicode-aware, so `\w` matches `é` — if you meant ASCII identifiers, say `/a` or `[A-Za-z0-9_]`, or a validation pattern written against bytes will start accepting input it used to reject.

On the command line the encoding of `@ARGV` is bytes, always, whatever `use open` says — `use open` affects the standard streams and files you open, not arguments. Decode them yourself (`decode('UTF-8', $ARGV[0])`) or accept that filenames are bytes and pass them to `open` untouched, which is usually the correct answer on Linux.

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

## Where it hurts at scale

Perl scales by process, and every cost below is a consequence of that.

- **No types means no compiler as a reviewer.** `perl -c` checks syntax and nothing else; a typo in a hash key is a runtime `undef`, and a wrong argument order is silently accepted. The substitutes are `use strict`/`warnings` everywhere, signatures with defaults, boundary coverage in `Test::More`, and `perlcritic` at severity 3. None is a type checker, and a 200k-line codebase without a strong suite is one nobody refactors.
- **Memory per process is the unit of scale.** A mod_perl or PSGI worker holds one interpreter with every loaded module; a large app is 100–200 MB per worker before it serves a request, and the fix is fewer, longer-lived workers or splitting the app. Reference cycles leak until the process exits, so a long-running worker with a self-referential cache grows monotonically — `Scalar::Util::weaken` on the back-reference, or a bounded cache with `Cache::LRU`/`CHI`.
- **`ithreads` copy the interpreter.** `threads->create` duplicates every loaded module's data; a 150 MB process with four threads is 600 MB, and shared data needs `threads::shared` with its own locking. Real parallelism is `fork` (cheap, copy-on-write) plus a queue — `Parallel::ForkManager`, `Gearman`, `Minion`, or a job table.
- **Globals and `local` are how state leaks.** `$/`, `$,`, `$\`, `$|`, `$@`, `$!`, `$_` are per-process; a library that sets `local $/` inside a `while` loop, or leaves `$_` aliased to a caller's variable, is a bug that appears only under nesting. Never modify `$_` in a helper; take an argument.
- **Monkeypatching is load-order-dependent.** `sub Foo::bar { ... }` in two modules, or a `Moose`/`Moo` `around` applied from outside the class, behaves differently depending on which module loaded first. It is a legitimate technique for testing and a liability for production, and the difference is whether the patch lives behind `t/lib/`.
- **`@INC` is global.** `use lib` pushes onto it for the whole process, so a plugin that adds a path changes what every later `require` resolves. `local @INC` inside a `require` block, or `FindBin` plus an absolute path, is the containment.
- **Refactoring tools are weak.** There is no reliable rename across a Perl codebase; `perlcritic`, `PPI` and `App::PRT` cover parts of it, but the honest technique is small modules with tests, changed one at a time. A file over about 2,000 lines is unreviewable, and the fix is extraction, not discipline.
- **Profiling is not optional at this size.** `Devel::NYTProf` gives line-level timing and is the only tool that reliably finds the 5% of lines taking 80% of the time; `Devel::Size` answers "why is this hash 400 MB"; `Devel::Cycle` finds the reference loops that keep it alive.

What scales well: text munging, log and mail processing, anything fork-per-job, and anything whose bottleneck is a database or a network call. That is not a coincidence — those are the workloads the language was built for, and a Perl service doing something else is fighting its own shape.

## Security

- **Two-argument `open`, and shell metacharacters in filenames.** `open(FH, $file)` treats a leading or trailing `|` as a pipe to a command; a filename from a request becomes command execution. Fix: `open(my $fh, '<', $file)` and check the return; never let input supply the mode.
- **Shell invocation through `system`, `exec` or backticks.** `system("convert $file out.png")` runs a shell, so `;`, `$()` and backticks in `$file` execute. Fix: `system('convert', $file, 'out.png')` with a list, which skips the shell.
- **`eval` of strings.** `eval $code`, and the common disguised form `eval "require $module"`, executes arbitrary Perl. Fix: no string `eval` on any value a user can influence; map names to a fixed table.
- **User-supplied regexes.** A pattern with `(?{ ... })` or `(??{ ... })` executes code when `use re 'eval'` is in effect, and a backtracking pattern is a denial of service on its own. Fix: never compile a user pattern; if you must, restrict it to a literal search with `\Q...\E`, and bound input length.
- **Deserialisation.** `Storable::thaw`, `YAML::Load` and `Data::Dumper`-style round-trips on untrusted data can instantiate arbitrary blessed references and trigger their destructors. Fix: `JSON` or a validated parser, `Storable::thaw` only on data you wrote, `YAML::PP` in safe mode.
- **SQL injection with DBI.** Interpolated SQL, and the subtler case of `LIKE` with unescaped `%`/`_` wildcards from input. Fix: placeholders (`$dbh->prepare('... WHERE name = ?')` then `execute($name)`), and escape wildcards when building a `LIKE` pattern.
- **Path traversal and temp-file races.** `open` on `"$dir/$name"` with `..` in the name, or a predictable temp filename opened without `O_EXCL`. Fix: `File::Spec->rel2abs` plus a prefix check against the intended root, and `File::Temp` for anything temporary.

## Style and conventions

Perl has a culture of style guides (`perlstyle`, `Perl::Critic`, Damian Conway's *Perl Best Practices*) and the practical subset is short.

- **`use v5.36;` first line after the shebang**, in every file. It buys `strict`, `warnings`, `say`, `state`, signatures and a version floor in one statement, and it is the only line that tells a reader what dialect the file is.
- **`my` at the smallest scope that works**, never at the top of the file. A `my` that outlives its use is a variable someone will reuse for something else.
- **Sub names `snake_case`, verbs first**: `load_config`, `parse_line`, `is_valid`. Predicates return a boolean and start with `is_`/`has_`/`can_`; procedures that mutate say so. Classes are `Title::Case` and their file path matches the package name exactly.
- **Constants via `use constant`** (or `Readonly` when you need interpolation and object semantics), never a `our $CONSTANT` that anyone can reassign:

```perl
use constant MAX_RETRIES => 3;
use constant { OK => 0, WARN => 1, ERR => 2 };
```

- **Return early, fail loudly.** `open(...) or die "open $path: $!"` at the point of failure beats a nested `if` that returns a status nobody checks. Every `die` message carries the operation, the path and `$!`.
- **Postfix modifiers for one action, braces for more.** `next if $line =~ /^#/;` is idiomatic; a postfix `if` wrapping three statements is not.
- **`List::Util` and `List::MoreUtils` before a hand-written loop.** `sum`, `max`, `min`, `any`, `all`, `none`, `first`, `uniq`, `pairwise` are core, XS-fast, and clearer than the equivalent `for`.
- **Avoid `$_` in anything longer than a one-liner.** In a `for` loop over 30 lines, `$_` is a variable nobody can search for. Name it.
- **`sprintf`/`printf` for output formatting**, `join` for building strings, and never `$,`/`$\` to set output separators globally — they leak into every print in the process.
- **POD for the module's public interface** (`=head1 NAME`, `=head1 SYNOPSIS`, `=head1 METHODS`), placed after `__END__` or at the end of the file. `perldoc` and MetaCPAN both read it, and a module without a SYNOPSIS is a module nobody adopts.
- **`perltidy` with a committed `.perltidyrc`,** so the diff is about the change and not the whitespace. `perltidy --assert-tidy` in CI makes it enforced rather than suggested.

A module that passes review without discussion, and the one-line bug it avoids:

```perl
package Log::Line;
use v5.36;

use constant FIELDS => qw(ip ident user ts request status bytes);

# wrong: no limit, so a request line containing spaces shifts every later field
sub parse_naive ($class, $line) {
    my %self;
    @self{ FIELDS() } = split /\s+/, $line;
    return bless \%self, $class;
}

# right: cap the split, check the count, then build the object in one statement
sub parse ($class, $line) {
    my @parts = split /\s+/, $line, 7;      # 7th field keeps its internal spaces
    return undef if @parts < 7;              # a short line is not a log line
    my %self;
    @self{ FIELDS() } = @parts;
    return bless \%self, $class;
}

1;
```

`split` without a limit is the classic silent corruption in log and CSV parsers: the field with spaces inside it becomes two fields and everything after it moves one slot left, so `status` holds part of the request and nothing raises an error. That is the reason the style rules exist — the failures in this language are quiet, and the conventions that survive are the ones that make a wrong line look wrong.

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

Record the interpreter in the project's own metadata (`perl -V` prints the build, `perl -v` the version) and in CI, because a distribution's `perl` can be years behind the release notes you are reading; `perl -MExperimental` and `feature::compat::*` tell you which features are still gated. Checked December 2026. The release cadence and the even/odd minor-number convention are long-standing and stable; the specific feature-to-version mapping above is the part that ages, so confirm it against `perldelta` for the release you target rather than against any summary, including this one. The `perlhist` record is the only authoritative list of release dates.
