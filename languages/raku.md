# Raku

**एक नज़र में (हिंदी):** Perl 6 का नाम बदलकर Raku — grammar, junctions और बहुत सारी modern features।

| | |
|---|---|
| पहला रिलीज़ | 2015 (renamed from Perl 6 in 2019) — Larry Wall and the Perl community |
| Paradigm | Multi-paradigm: procedural, object-oriented, functional, with grammars |
| Typing | Gradual: optional type annotations, gradual typing |
| File extension | `.raku, .rakumod, .p6` |

## 1. What it is

Raku is a large, expressive language with built-in grammars for parsing, junctions for set-like comparisons, lazy lists and multiple dispatch. It is powerful and fun, but it never replaced Perl 5.

**Used for:** text parsing with grammars, scripting, concurrency experiments, teaching expressive language features.

## 2. Syntax at a glance

```raku
my $gst = 0.18;
my @amounts = 1000, 500;
my $total = @amounts.sum * (1 + $gst);
say "Total: $total.fmt('%.2f')";
```

`my` declares a lexical variable; sigils mark types. `say` prints with a newline. Grammars are defined with `grammar ... { token ... }`.

## 3. Token colours

| Token | Example in Raku | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `my, sub, grammar` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `sum` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `grammar` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `$total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Grammars make parsing genuinely pleasant; rich feature set.

**Weak at:** Slow runtime; tiny adoption; large and complex language.

## 5. Use it when

- **Use it when:** you parse complex text with grammars.
- **Avoid when:** performance-sensitive or team projects.

## 6. Ecosystem

Tools: Rakudo compiler, zef package manager, Comma IDE.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
