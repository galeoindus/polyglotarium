# Perl

**एक नज़र में (हिंदी):** टेक्स्ट और regex का बादशाह — 90 के दशक का इंटरनेट इसी पर चला। आज भी सिस्टम स्क्रिप्टिंग में ज़िंदा।

| | |
|---|---|
| पहला रिलीज़ | 1987 — Larry Wall |
| Paradigm | Multi-paradigm: procedural, object-oriented, functional; text-first |
| Typing | Dynamic, weak; sigils indicate type |
| Memory | Reference counted with garbage collection |
| File extension | `.pl, .pm, .t, .cgi` |
| Current version | 5.40–5.42 (2025–26) |
| TIOBE, Dec 2026 | 15 (1.14%) |

## 1. What it is and where it is used

Perl is the original practical extraction language: regular expressions at its core, sigils ($scalar, @array, %hash) that make data types visible, and CPAN — one of the largest library archives in existence. Its motto, TMTOWTDI, is also its reputation problem.

**Used for:** log parsing and text munging, system administration, bioinformatics (BioPerl), legacy web apps, network tooling, one-liners in shell pipelines.

## 2. Syntax foundations

```perl
use strict;
use warnings;

my $gst = 0.18;
my @orders = (
    { id => "A1", amount => 1000, status => "paid" },
    { id => "A2", amount => 500,  status => "cancelled" },
);

my $sum = 0;
for my $o (@orders) {
    next if $o->{status} eq "cancelled";
    $sum += $o->{amount};
}

printf "Total: %.2f\n", $sum * (1 + $gst);
```

`$` is a scalar, `@` an array, `%` a hash. `eq`/`ne` compare strings, `==`/`!=` numbers. `=~` applies a regex. `use strict; use warnings;` at the top of every file is non-negotiable.

## 3. Syntax highlighting — this language's tokens

How Perl source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Perl | Colour |
|---|---|---|
| Keyword | `my, use, sub, package` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, for, next` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `printf` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `package` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `$sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `=~` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Regex literals (`/pattern/`) get their own colour in good grammars — Perl has more distinct literal types than almost any other language, which is why themes look busy.

## 4. Strengths

- Unmatched text processing and regular expressions.
- CPAN has a module for almost everything, including ancient formats.
- Excellent for one-liners and system administration.
- Very stable and still maintained.
- Great at gluing heterogeneous systems together.

## 5. Weaknesses and traps

- Write-only reputation: dense code is easy to write, hard to read.
- Many ways to do everything (TMTOWTDI) hurts team consistency.
- Object system is bolted on and awkward.
- Modern alternatives (Python, Go) are usually better for new work.
- Legacy code bases are often unmaintained and insecure.

## 6. Common mistakes

- Omitting `use strict; use warnings;`.
- Confusing numeric and string comparison operators.
- Using `$_` implicitly until the code is unreadable.
- Shell interpolation without escaping (command injection).
- Ignoring the return value of `open`.

## 7. Best practices in 2026

- Always `use strict; use warnings;` and modern Perl (`use v5.36;`).
- Use `open my $fh, '<', $file or die` — three-argument open.
- Format with `perltidy`; lint with `perlcritic`.
- Test with `Test::More` and `prove`.
- Prefer named variables over `$_` in code others will read.
- Keep regexes small and commented with `/x`.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Packages | CPAN, cpanm |
| Testing | Test::More, prove |
| Lint / format | perlcritic, perltidy |
| Web | Mojolicious, Dancer |
| Data | DBI, DBIx::Class |
| Modern Perl | Perl 5.40+, Corinna OOP |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Perl idiom: sigils, regular expressions and CPAN modules | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you parse messy text, maintain legacy systems, or write quick system scripts with heavy regex work.
- **Avoid when:** new large applications, web products, or teams that need readable code and a modern hiring pool.
- **Compared with:** better at regex than Python, far worse at everything else for new code; Raku is its successor but never displaced it.
