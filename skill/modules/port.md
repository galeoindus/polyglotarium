# Module — port code between languages

**Trigger:** "port", "migrate to", "rewrite in", "translate this Python to Go".

## What to do

1. **Port the tests first.** They are the specification; if there are none, write them against the old code and prove they pass there.
2. **Re-decide every type.** A port is not a translation; it is a second design with the same behaviour.
3. **Run the numeric gate on both sides** (`references/numeric-safety.md`).
4. **Port the smallest vertical slice** end to end, including I/O and errors, then repeat.
5. **Diff the outputs**, not the code: same inputs, same outputs, byte for byte where possible.
6. **Keep the old code runnable** until the new path is proven.

## The six things that change meaning in a port

| Thing | Example |
|---|---|
| Integer width and overflow | Python never overflows; Go's `int` wraps |
| Decimal exactness | Java `BigDecimal` → Go has no decimal type; use paise |
| String length | Go counts bytes; Swift counts graphemes |
| Error mechanism | Exceptions → error values changes every signature |
| Null | `None`, `null`, `nil`, `undefined`, `Option` are five different things |
| Concurrency | Threads → goroutines changes the shape, not the syntax |

## Output shape

```
Type map (old → new), with the ones that changed meaning flagged.
Slices ported, and what is still old.
Behaviour checks: <same inputs, same outputs — how you proved it>.
Not ported: <what remains, and why>.
```

## Traps

- Mechanical translation that keeps the old language's idioms and the new one's syntax.
- Porting the architecture along with the code.
- Losing the error semantics: an exception becomes a silently ignored value.
- Rewriting everything at once so nothing is comparable.
- Dropping the tests because "the new language has types".
