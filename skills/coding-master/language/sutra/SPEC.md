# Sutra — a language for describing defects

**Sutra** (सूत्र, "thread" — the aphorism that holds a system together) is a small declarative language for writing down what a defect *looks like* in source code, so a checker can find it, explain it, and tell the author how to fix it.

It exists because a config file stops being expressive at exactly the point where defect rules start to matter. A TSV of substrings can say "this line contains `except:`". It cannot say "this line calls `requests.get` and the same line does not pass a `timeout`", or "this file has more than ten TODOs", or "this rule applies to Python and Ruby but not to C". Those are the rules that catch real defects. So: a real grammar, a real evaluator, and a one-screen spec.

- Specification version: 1.0
- Reference implementation: `scripts/py/sutra.py` (Python 3.9+, standard library only)
- Rust tooling: `tools/rust/src/bin/sutra_check.rs` (std-only Rust) — a full grammar checker for
  rule files, not a rule runner. Running rules is the reference implementation's job; see §9.
- Rule libraries: `rules/*.sutra`

---

## 1. A complete program

```sutra
# rules/python.sutra
severity high
language python

rule bare_except {
  message "A bare `except:` catches everything — Ctrl-C, SystemExit, and every bug you meant to see."
  fix     "Catch Exception, or something narrower, and either handle it or re-raise."
  when line matches /^\s*except\s*:/
}

rule http_without_timeout {
  severity high
  message "An outbound HTTP call with no timeout can block a worker forever."
  fix     "Pass an explicit timeout: requests.get(url, timeout=(3.05, 30))."
  when  line matches /requests\.(get|post|put|patch|delete)\s*\(/
  and   line not matches /timeout\s*=/
}
```

That is the whole shape: a header of defaults, then `rule` blocks of `property value` pairs and a `when` predicate.

## 2. Lexical structure

| Token | Form |
|---|---|
| Comment | `#` to end of line |
| Identifier | `[A-Za-z_][A-Za-z0-9_]*` |
| String | `"..."` with `\"` and `\\` escapes |
| Regex | `/.../` with `\/` escape, optional trailing `i` for case-insensitive: `/foo/i` |
| Number | `[0-9]+` |
| Keyword | `rule` `when` `unless` `and` `or` `not` `contains` `matches` `starts` `with` `ends` `count` `line` `file` `path` `text` |
| Punctuation | `{` `}` `(` `)` `<` `>` `<=` `>=` `==` `!=` |

Newlines are not significant. A rule ends at its closing `}`.

## 3. Grammar

```ebnf
program     = { statement } ;
statement   = rule | property ;

rule        = "rule" IDENT "{" { property } predicate "}" ;
property    = IDENT value ;
value       = STRING | IDENT ;

predicate   = "when" expr [ "unless" expr ] ;

expr        = term { ( "and" | "or" ) term } ;
term        = [ "not" ] atom
            | "(" expr ")" ;

atom        = subject test
            | count_test ;

subject     = "line" | "file" | "path" | "text" ;
test        = "contains" STRING
            | "matches" REGEX
            | "starts" "with" STRING
            | "ends" "with" STRING
            | "not" ( "contains" STRING | "matches" REGEX ) ;

count_test  = "count" "matches" REGEX compare NUMBER ;
compare     = "<" | ">" | "<=" | ">=" | "==" | "!=" ;
```

Notes on the grammar:

- `and` binds tighter than `or` in practice by left-to-right evaluation with short-circuit; use parentheses when you mean something else. (There is no precedence table to memorise: `a and b or c` is read as `(a and b) or c`, which is what people write.)
- `unless X` is exactly `and not X`. It exists because "unless" reads better in a rule.
- A rule may have at most one `when`.

## 4. Subjects

| Subject | Value |
|---|---|
| `line` | the current line, without its newline |
| `text` | the whole file, as one string |
| `file` | the base name of the file (`loader.py`) |
| `path` | the path relative to the scan root (`src/config/loader.py`) |

A predicate that only mentions `file`, `path`, `text` or `count` is evaluated **once per file**. A predicate that mentions `line` is evaluated **once per line**, and a match reports that line number. This is the only scoping rule in the language, and it is why `count matches` reports at line 1 with the count in the message context.

## 5. Tests

| Test | True when |
|---|---|
| `contains "s"` | the subject contains the literal substring `s` (no regex) |
| `matches /re/` | the regex `re` matches anywhere in the subject |
| `starts with "s"` | the subject starts with `s` |
| `ends with "s"` | the subject ends with `s` |
| `not contains` / `not matches` | the negation |

Regexes use the host engine's syntax (Python `re` in the reference implementation; Rust's `regex`-equivalent subset in the Rust one — see §9).

## 6. Properties

| Property | Values | Default | Meaning |
|---|---|---|---|
| `language` | a language name (`python`, `rust`, `javascript`, `*`) | `*` | which files this rule applies to; `*` means all text files |
| `severity` | `high` `med` `low` | inherited, else `med` | how loudly to report it |
| `message` | string | required | what is wrong, in one sentence a tired person can act on |
| `fix` | string | `""` | the concrete change to make |
| `id` | identifier | the rule name | override the reported id |

Program-level `language` and `severity` set defaults for every rule that follows. A rule-level property always wins.

## 7. Output

Each match produces one finding:

```json
{
  "rule": "http_without_timeout",
  "severity": "high",
  "language": "python",
  "file": "src/api/client.py",
  "line": 42,
  "message": "An outbound HTTP call with no timeout can block a worker forever.",
  "fix": "Pass an explicit timeout: requests.get(url, timeout=(3.05, 30)).",
  "snippet": "    resp = requests.get(url)"
}
```

The report groups findings by severity, then by file, and ends with the fixes — because the point of the tool is that the reader knows what to change.

## 8. Worked examples

**A rule that needs a second condition** (the common case — a pattern that is only a defect in a context):

```sutra
rule sql_string_built {
  language python
  severity high
  message "SQL built by string concatenation is an injection site."
  fix "Use a parameterised query: cur.execute(\"SELECT ... WHERE id = %s\", (id,))."
  when  line matches /(execute|executemany)\s*\(\s*[f"']/
  and   line contains "SELECT"
}
```

**A rule over the whole file** (a structural smell no single line shows):

```sutra
rule file_too_large {
  severity low
  message "This file is over 1,500 lines — hard to review, hard to test."
  fix "Split it by responsibility; extract the services it already implies."
  when count matches /\n/ > 1500
}
```

**A rule that excludes generated code:**

```sutra
rule no_debug_print {
  language "*"
  severity low
  message "Debug output left in."
  fix "Remove it, or use a logger at debug level."
  when  line contains "console.log"
  unless path contains "/generated/"
}
```

## 9. Implementation notes

**Reference implementation (Python).** `tokenize` → `parse` → `compile` (regexes compiled once) → `scan(root)`. Regexes are compiled at parse time so a bad pattern is an error before any file is read. Unknown properties are an error, not a silent default — a typo in a rule is a bug in the checker.

**Rust implementation.** `sutra-check` is the other half of the toolchain: the same tokenizer and
recursive-descent parser, hand-written with no dependencies, whose only job is to answer "do these
rule files parse?" — file, line and what was expected when they do not. That split is deliberate.
A parser is small enough to audit and fast enough to run as a pre-commit hook; the evaluator needs a
regex engine and a file walker, and reimplementing a correct regex engine for rule *execution* would
add a large, unverifiable surface for no benefit. So: Rust validates the language, Python executes it.

**Deliberate limits.** No loops, no variables, no functions, no imports, no code execution. A rule cannot do anything except look at text and report. That is a security property: a rule file from an untrusted repository is safe to load, which is not true of a config that runs code.

**Why not JSON/YAML?** Because the interesting part of a rule is a boolean expression with negation and a numeric threshold, and JSON makes that a nested object tree nobody can read. `when line matches /x/ and line not matches /y/` is the whole value of this language.

## 10. Versioning

The `sutra 1` grammar is frozen. Additions must be backward compatible: new properties, new tests, new subjects. A breaking change requires `sutra 2` and a migration note. A rule file may begin with `# sutra: 1` to state its target version; implementations must refuse a file that declares a version they do not implement.
