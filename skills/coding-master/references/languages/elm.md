# Elm

## Snapshot
Statically typed functional language for the browser, compiled to JavaScript. No runtime exceptions by design: no `null`, no `undefined`, no unhandled effects — the compiler forces every `Maybe`, `Result` and `Cmd` to be handled. Architecture is `Model` / `Msg` / `update` / `view`.

## Commands
```bash
elm make src/Main.elm --output=main.js
elm make --optimize --output=main.js
elm repl
elm-test
elm-format src --yes
elm-review
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| `Maybe`/`Result` unwrapped with `Maybe.withDefault` in a place where absence matters | wrong UI state | handle the `Nothing`/`Err` branch explicitly |
| Message not handled in `update` | a click does nothing | the compiler warns on a non-exhaustive `case`; handle it |
| `Cmd` ignored | side effect never runs | return it from `update` |
| Subscriptions not managed | listeners leak | manage in `subscriptions` with the model state |
| Decoder too strict | the whole app fails on one bad field | `Decode.andThen`, defaults, or a `Result` in the model |
| Decoder too lax | silently wrong data | required fields, explicit types |
| `Html.map`/`Cmd.map` confusion in a child component | messages go to the wrong place | map consistently; consider a flat architecture |
| Huge `Model` with no sub-modules | unmaintainable | split by feature with `Msg`/`update` composition |
| Recursive type with no base case | compile error or infinite loop | add the base case |
| `Debug.log` left in | noisy console, and it is banned in `--optimize` | remove before release |

## Debugging
The compiler is the primary tool — read the error top-down: it names the type mismatch and often suggests the fix. `Debug.log "label" value` for values (dev only; `--optimize` rejects it). `elm repl` for expressions. Time-travel debugger in `elm reactor`/`elm-live` for state changes over time. A decoder failure is almost always a shape mismatch: log the raw `Value` before decoding.

## Error decoder
`TYPE MISMATCH` → the two types are named; the fix is usually in the function above. `NAMING ERROR` → a typo or a missing import. `MISSING PATTERNS` → a non-exhaustive `case`. `-- NO ELM.JS FILE --` → run `elm make` first. Full table: `../core/error-message-decoder.md`.

## Performance
`elm make --optimize` for release (dead-code elimination + minification). Wins: keep the model small, avoid recomputing derived data in `view` (compute in `update`), use `Html.Lazy.lazy` for expensive subtrees, `Keyed` nodes for long lists, paginate instead of rendering thousands of rows.

## Review checklist
1. Every `Maybe`/`Result` handled meaningfully, not defaulted away.
2. Every `Msg` variant handled in `update`.
3. Subscriptions scoped to the model state.
4. Decoders explicit; failures surfaced to the user, not swallowed.
5. `Debug.log` removed.
6. `elm-format` and `elm-review` clean.
7. `elm-test` covers `update` transitions and decoder edge cases.
8. Release build made with `--optimize`.
