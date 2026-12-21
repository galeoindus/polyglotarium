# APL and J

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Array-oriented, functional, tacit-capable; every value is a multidimensional array (rank, shape, elements); one numeric type family (`bool`, `int`, `float`, `complex`, `char`, boxed) promoted automatically; no scalar loop primitives |
| Runtime or VM | Dyalog APL (commercial, free for non-commercial), GNU APL, April (Common Lisp), BQN and Q as descendants; J is a separate free implementation (Jsoftware) with ASCII-only syntax |
| Package and build tool | Tatin (Dyalog package manager), `]load`/`)load` of workspaces, `.dyalog`/`.apl` script files; J: `jconsole`, project folders, `load` of `.ijs` scripts |
| Test runner | Dyalog's `]test` framework (unit tests in a namespace) or a hand-rolled `assert` verb; J: `test.ijs` scripts with `assert.` |
| Linter | None standard; `]box on` for readable display and `]rows`/`]cols` to see shape truncation honestly |
| Formatter | None; APL's right-to-left evaluation and glyph density make formatting a matter of line length and naming, not whitespace |
| Debugger | `⎕STOP`/`⎕TRAP` (APL), `]trace` and `]dbg` in Dyalog, `)si`/`)sic` for the state indicator; J: `13!:0` error suspension and `dbg` locale |
| Profiler | Dyalog `⎕PROFILE` / `]profile`, J `6!:2` (time) and `7!:2` (space) around an expression |

## Snapshot

APL and J are array languages: there are no loops in the usual sense, because most primitive functions apply to a whole array at once. `+/⍳100` sums the first hundred integers; `⍋x` grades a vector; `∘.×` is an outer product. The mental shift is not syntactic but structural — you stop asking "how do I iterate" and start asking "what is the shape of the answer", because shape (rank and dimensions) is part of every value and every primitive has rules for aligning shapes, broadcasting, or refusing with a `RANK ERROR`/`LENGTH ERROR`. APL's primitives are single glyphs (`⍳ ⍴ ⌽ ↑ ↓ ⌈ ⌊ ⊂ ⊃ ⍋ ⍒ ⌹ ⍕ ⍎ ? | ∊ ⍷`) and its evaluation is strictly right-to-left with no operator precedence, so `2×3+4` is 14 and parentheses are how you control meaning. J keeps the same model but spells everything in ASCII: `+` plus, `+/` sum, `i.` iota, `$` shape, `|.` reverse, `#` tally, `{~` indexing, `^:` power, `@:` composition, `&.` under. Both languages reward the same discipline: write small named verbs with an explicit rank, test the shape of intermediates, and keep a comment explaining the intent of a dense line, because dense lines are unreadable six months later even to their author. Where they earn their keep: financial and actuarial modelling, time-series analysis, simulation, protocol and binary data, and any problem that is naturally a table transformation. Where they hurt: GUI code, I/O-heavy services, and anything a new team member must maintain without training.

## Project structure

```
project/
  src/
    Main.dyalog          namespace with the public functions; ]load Main
    Analysis.dyalog      one concern per file, exported names in a namespace
    Tests.dyalog         ]test cases; run in CI with a headless interpreter
  data/
    input.csv            ⎕CSV / ⎕NGET read; never hard-code paths
  build/
    build.dyalog         ]build or a shell script that loads, tests, exports
  README.md              the shape contract: what each verb takes and returns
```

In J the same layout uses `.ijs` scripts and locales: one file per locale (`coclass`), a `test/` folder run by `test.ijs`, and a `project.ijs` that loads everything in order. In both, the README must state each public verb's argument ranks — an array language's API is its shape contract, and a verb that works on a vector but silently does something odd on a matrix is the equivalent of an untyped function.

## Toolchain

```bash
# Dyalog APL: script mode, headless, for CI
dyalog -script tests.dyalog
dyalog -script build.dyalog

# inside a Dyalog session
#   ]load src/Main.dyalog
#   ]box on -style=max        readable nested display
#   ]rows on                  show all rows, not the first few
#   ]test                     run the test framework
#   ]profile Application      timing per function
#   )si                       state indicator: where the error happened

# GNU APL (free implementation)
apl --script tests.apl
apl --noColor --silent -f program.apl

# J
jconsole project.ijs
#   6!:2 '+/i.1e6'       time an expression (seconds)
#   7!:2 '+/i.1e6'       space an expression (bytes)
#   load 'debug/dissect'  visual dataflow debugging
```

Pin the interpreter version in CI: Dyalog's `⎕SE` and newer primitives (`⌺` stencil, `⍠` variant, namespace scripting `]` commands) are version-dependent, and GNU APL does not implement all of Dyalog's extensions.

## Idioms that matter

- **Right to left, no precedence.** `⍳2+3` is `⍳5`. Parenthesise whenever the reading order is not obvious; a wrong reading is a silent wrong answer, not an error.
- **Monadic and dyadic forms are different functions.** `⌽x` reverses; `a⌽x` rotates. `⍴x` is shape; `a⍴x` reshapes. Learn both columns of the primitive table before writing anything long.
- **Shape is the type.** `⍴` tells you rank and dimensions; `≡` compares with shape; `∊` flattens. When a result looks wrong, print `⍴` of the intermediate first.
- **`⍤` (rank) is how you control application.** `+⌿⍤2` sums along a chosen axis of a higher-rank array; without rank, a primitive applies at its natural rank and surprises you on matrices.
- **`∘.` (outer product) builds tables.** `a∘.+b` is the addition table; `∘.=` gives a comparison matrix that is the idiomatic way to test membership across arrays.
- **`⍣` (power) replaces loops.** `f⍣n` applies `f` n times; `f⍣≡` applies until the result stops changing — the array-language `while`.
- **`⌺` (stencil) is the sliding window.** Moving averages, neighbour counts and cellular automata are stencils, not index loops.
- **`⊂`/`⊃` box and unbox.** A ragged collection is a boxed vector; remember that arithmetic does not go inside a box without `¨` (each).
- **`¨` (each) is not vectorisation.** It is a loop in disguise: correct but slow. If a hot path is mostly `¨`, restructure to an array operation.
- **J's tacit style is composition, not obfuscation.** `mean =: +/ % #` is a fork; write it when it reads as "sum divided by count", not to compress a paragraph.
- **`@:` vs `@` in J is a rank decision.** `u@:v` applies `u` to the whole result of `v`; `u@v` applies it at `v`'s rank. Choosing wrong gives a plausible but wrong shape.
- **`⎕IO` changes everything.** Index origin 0 or 1 flips `⍳` and indexing; set it once at the top of the workspace and never mix.
- **Keep a comment line above every dense line.** `⍝ weighted mean of the last n columns` above the expression is not optional in a shared codebase.
- **Name intermediate results.** `avg←(+/x)÷⍴x` then use `avg`; a 60-glyph one-liner is unmaintainable even when it is correct.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Misreading right-to-left evaluation | A plausible but wrong number; no error at all | Parenthesise; add a comment showing the grouping |
| `LENGTH ERROR` | Dyadic function on arrays whose shapes do not conform | Print `⍴` of both arguments; use `⍤` rank or scalar extension deliberately |
| `RANK ERROR` | A verb applied to a higher rank than it handles | Specify rank with `⍤`; check the natural rank of the primitive |
| Scalar loop built with `¨` | Correct output, very slow on large arrays | Rewrite as a whole-array operation or a stencil `⌺` |
| Index origin confusion | Off-by-one throughout; results shifted by one row | Fix `⎕IO` at the workspace level and document it |
| Silent truncation in display | `]rows`/`]cols` hide rows; a bug looks like correct output | `]rows on`, and assert on shape rather than eyeballing |
| Comparing boxed with unboxed | `0` or `1` where a vector was expected | `⊃`/`∊` before comparison; `≡` for deep comparison |
| Numeric promotion surprises | `÷` on integers gives floats; `⌈` on floats gives floats | Use `⌊`/`⌈` deliberately; test with `⎕DR` (data representation) |
| Integer division expectation | `5÷2` is `2.5`, not `2` | Use `⌊5÷2` for floor division |
| Tacit definition misread in J | Wrong rank or wrong order of composition | Write it as an explicit verb first, then refactor to tacit with a test |
| Global variables in a workspace | Two functions fight over a name; tests interfere | Namespaced/`coclass` state, explicit arguments |
| No tests because "it's a one-liner" | A refactor silently changes behaviour | `]test` cases per verb, asserting on shape and value |
| `⎕TRAP` left enabled | Errors swallowed; the program continues with bad data | Clear traps after debugging; assert instead of trapping |
| Untested on empty arrays | `⍴x` is `0`; reductions on empty give identity values, sometimes wrong ones | Explicitly test the empty case; `+/⍳0` is `0`, `⌈/⍳0` is not what beginners expect |

## Debugging

Errors in an array language name the primitive and the line, not the value — so the useful habit is to reproduce with small arrays and print shapes at every step. `)si` shows the suspended stack; `⎕STOP` breaks inside a function; `]trace` shows the values a function received and returned. In J, `dissect` is the strongest tool: it renders the parse tree and the value of every sub-expression, which is the only practical way to read a dense line.

```apl
      )si                       ⍝ where did it stop
      ⍴x                        ⍝ shape of the argument
      ⎕STOP 'MyFunc'            ⍝ break on entry
      ]trace 'MyFunc'           ⍝ trace arguments and results
      ]box on -style=max        ⍝ see nested structure honestly
      5 5⍴⍳25                   ⍝ small reproducible case
```

```j
   load 'debug/dissect'
   dissect '+/ % # 1 2 3'      NB. every sub-expression, with values
   6!:2 'verb big'             NB. time it before optimising
   7!:2 'verb big'             NB. space it
```

Three tells:

1. **A wrong number with no error** — almost always a rank or parenthesisation mistake. Print the shape of every intermediate.
2. **`LENGTH ERROR` on data that worked yesterday** — an input changed rank (a one-row table became a vector). Normalise with `⍴`/`,` at the boundary.
3. **Unexplained slowness** — count the `¨`. Each is an interpreted loop; replace with rank or a stencil.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `SYNTAX ERROR` | Malformed expression — unbalanced parenthesis, an operator with no operand | Check the caret position; APL operators take operands on both sides |
| `VALUE ERROR` | A name is undefined, or a function is used as a value | Define it, or check the namespace it was loaded into |
| `DOMAIN ERROR` | Argument outside the primitive's domain (`⍟0`, `÷0`, `⍳¯1`) | Guard the input; check for a zero or negative length |
| `INDEX ERROR` | Index out of range — usually `⎕IO` or an off-by-one | Check `⎕IO` and `⍴` of the indexed array |
| `LENGTH ERROR` | Shapes do not conform for a dyadic function | `⍴` both sides; align, or use `⍤` rank |
| `RANK ERROR` | Wrong rank for the function's frame | Specify rank explicitly; reshape at the boundary |
| `WS FULL` | Workspace memory exhausted | Process in chunks, use `⎕WC`/`⎕EX` to free, or increase the workspace limit |
| `NONCE ERROR` | A construct the interpreter does not allow (e.g. assignment to a derived function) | Restructure the expression; check the version's rules |
| `LIMIT ERROR` | A system limit (nesting depth, array size) exceeded | Reduce recursion depth; chunk the work |
| `INTERRUPT` | Manual break or a `⎕TRAP` firing | Clear the trap; `)reset` if the stack is corrupted |
| `Unable to load package` (Tatin) | Dependency not resolved or a version conflict | `]tatin.ListPackages`, pin versions, check the registry |
| `Uncaught System Error` in J | An error inside a script that the loader could not attribute | Run the script line by line in `jconsole`; check `13!:11` for the last error |

## Performance

Array languages are fast when the work stays inside primitives and slow when it drops back into interpreted per-element application.

1. **Replace `¨` with rank or array operations.** This is the single biggest win, often two orders of magnitude.
2. **Do not build arrays by appending.** `x,←y` in a loop is quadratic; collect into a list and `↑`/`⍪` once, or preallocate with `⎕NEW`/`n⍴0`.
3. **Use `⍣≡` and `⌺` for iteration and windows** instead of hand-rolled index arithmetic.
4. **Keep data in the interpreter's own representation.** Reading a CSV with `⎕CSV` and converting to numeric once beats converting per operation; `⎕DR` tells you what you actually have.
5. **Sort and group with `⍋`/`⍒`/`⊂` rather than repeated comparisons** — grade-then-index is the idiomatic fast path.
6. **Measure with `⎕PROFILE` or `6!:2`/`7!:2`** before and after each change; dense code makes "obvious" optimisations unreliable.
7. **Memory matters more than in scalar languages**: an outer product of two 100 000-element vectors is a 10¹⁰-element array. Compute reductions, not the full table.

## Security

Array-language code is usually internal analysis, which is exactly where secrets and unvalidated input slip in.

- **Validate shapes and ranges at the boundary.** A file or API response that arrives with the wrong rank produces either an error or a silently wrong answer; check `⍴` and element domains explicitly.
- **Treat `⍎` (execute) as code injection.** Building an expression from a string and executing it is arbitrary code execution; never do it with user input, and prefer a data-driven dispatch table.
- **Careful with `⎕FIO`, `⎕SH`, `⎕CMD` and J's `2!:` family.** These call out to the shell; a path built from input is a command injection.
- **Do not commit connection strings in workspace variables.** `.dyalog` files are plain text; use environment variables read at start-up.
- **Licence and distribution**: Dyalog is commercial — check that the runtime you ship is licensed for the deployment, and that GNU APL or J (both free) meets the feature need.
- **Log without dumping data.** Array display can print an entire dataset into a log file; truncate with `]rows`/`]cols` deliberately.

## Review checklist

- `⎕IO`/`⎕ML` fixed at the top of the workspace and documented.
- Every public verb's expected ranks and result shape are stated in the README or a comment.
- Dense lines carry a one-line intent comment; intermediates are named.
- No `¨` in hot paths without a measurement showing it is fine.
- Tests cover empty arrays, single-element arrays, matrices, and the shape of results — not only values.
- No `⍎`/`⎕SH`/`2!:` on user-supplied data.
- Numeric types checked at boundaries (`⎕DR`), with deliberate floor/ceiling where integers are required.
- Index origin, data representation and locale state are explicit, not inherited from a workspace someone saved years ago.
- Interpreter version pinned in CI; GNU APL/J/Dyalog differences noted if more than one is supported.
- Secrets read from the environment, never stored in the workspace.

## Primary sources and version checks

- [Dyalog APL documentation](https://help.dyalog.com/latest/)
- [Dyalog APL primitive glossary](https://help.dyalog.com/latest/#Language/Primitive%20Functions/Primitive%20Functions.htm)
- [GNU APL](https://www.gnu.org/software/apl/)
- [Jsoftware documentation](https://code.jsoftware.com/wiki/Main_Page)
- [J vocabulary](https://code.jsoftware.com/wiki/Vocabulary/Nouns)
- [BQN, a modern descendant](https://mlochbaum.github.io/BQN/)
- [Dyalog releases](https://www.dyalog.com/download-zone.htm)

Version-sensitive: primitives added recently (`⌺` stencil, `⍠` variant, `⊆` partition) are Dyalog-specific and absent from GNU APL; `⎕CSV`, `⎕JSON`, `⎕XML` and `⎕R` are system functions whose behaviour has changed across Dyalog releases. Confirm the interpreter version (`⎕VER`/`]version`) before relying on a primitive or a system function, and test J's `@`/`@:` rank behaviour against the installed J version.
