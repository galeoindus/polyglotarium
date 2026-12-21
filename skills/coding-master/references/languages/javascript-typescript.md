# JavaScript / TypeScript

## Snapshot
Dynamic, single-threaded event loop, prototype-based objects, `number` is a float64, GC'd, mutable by default. TypeScript adds a compile-time type layer that is erased at runtime — it protects you only where types actually reach, so validate at every boundary. `await` yields, and anything can change across it.

## Layout and commands
```
package.json               scripts + deps; lockfile next to it
tsconfig.json              strict: true, noImplicitAny, strictNullChecks
src/                       source
dist/ or build/            output (never edit by hand)
node_modules/              deps (never commit)
```
```bash
npm ci                        # deterministic install from the lockfile
npm run dev / build / test    # use the project's scripts
npx tsc --noEmit              # type check without emitting
npx eslint . --max-warnings 0
npx prettier --check .
npx vitest run --coverage     # or: npx jest
node --inspect-brk dist/index.js
node --cpu-prof app.js        # writes a .cpuprofile
node --trace-warnings app.js
npx clinic doctor -- node app.js
```

## Idioms that matter
- `const` by default, `let` when reassigned, never `var`.
- `===`/`!==` always. `==` coerces (`"" == 0` is true).
- Optional chaining `a?.b?.c` and nullish `??` (not `||`, which also swallows `0` and `""`).
- `async/await` with `try/catch`; `Promise.all` for parallel independent work; `Promise.allSettled` when partial failure is acceptable.
- Modules: ESM (`import`/`export`). Mixing with CommonJS (`require`) in one project is a top source of "x is not a function".
- Immutability at boundaries: `{ ...obj, field }` for updates, `structuredClone` for deep copies, `Object.freeze` where mutation would be a bug.
- `Array` methods over `for` with index, unless you need early exit (`for...of` + `break`).
- Types: `unknown` at boundaries then narrow; avoid `any`; `readonly` on data that must not change; discriminated unions for state.
- Never trust `JSON.parse` output — validate it (`zod`, `valibot`, a hand-written guard).

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `undefined` from a missing field | "cannot read properties of undefined" | optional chaining + a real check + boundary validation |
| `await` in a `forEach` | nothing waits, results empty | `for...of` or `Promise.all(map)` |
| Floating point money | 0.1+0.2 = 0.30000000000000004 | integer paise, or a decimal library |
| `this` binding lost | method passed as a callback fails | arrow function, or `.bind` |
| Mutating shared state in React | UI does not update, or updates wrongly | new objects/arrays, `setState(prev => ...)` |
| Stale closure | handler uses old state | functional updates, or a ref |
| `sort()` default | `[10,9,1].sort()` → `[1,10,9]` | always pass a comparator |
| Number precision on IDs | big int IDs lose precision | `BigInt`, or keep them as strings |
| Blocking the event loop | all requests stall | async IO, worker threads, streaming |
| Unhandled rejection | silent crash or unlogged failure | `await` everything; a process-level handler that logs |
| `parseInt` without radix / with garbage | `parseInt("12px")` = 12 | `Number()` + validation, or a schema |
| Date mutation | `setDate` mutates in place | create a new `Date`; prefer `Temporal`/`date-fns` |
| Prototype pollution | `Object.assign({}, userJson)` with `__proto__` | validate keys, `Object.create(null)`, schema |
| Import cycle | one side is `undefined` at load | restructure; move shared types to their own module |

## Debugging
```bash
node --inspect-brk app.js          # then chrome://inspect
node --trace-warnings app.js
DEBUG=* node app.js                # for the `debug` package
npx tsc --noEmit                   # TS errors first, before runtime guesses
```
Browser: DevTools console, Network tab (status, payload, timing), Sources breakpoints, `debugger;` statement, `console.table`/`console.trace`. A `TypeError` on a DOM element usually means the script ran before the element existed — check script placement and `defer`.

## Error decoder
`x is not a function` → wrong import shape or a stale build: check the export and rebuild. `Unexpected token '<'` → the server returned HTML (a 404 page) where JS was expected. `ERR_OSSL_EVP_UNSUPPORTED` → old webpack on Node 17+. `Hydration failed` → server and client rendered differently. `EADDRINUSE` → port taken. Full table: `../core/error-message-decoder.md`.

## Performance
Measure with the Performance panel or `--cpu-prof`; `clinic` for a diagnosis. Wins: reduce bundle size (dynamic import, drop a dependency), virtualise long lists, debounce input handlers, memoise expensive renders, avoid layout thrash (batch DOM reads then writes), stream large payloads, use `Set`/`Map` for lookups, paginate instead of `slice` on a huge array every render.

## Review checklist
1. `strict` in tsconfig, no `any` in new code, `unknown` narrowed at boundaries.
2. Every external payload validated, not cast.
3. Every promise awaited or explicitly handled.
4. No `==`; no `||` where `??` is meant.
5. Money and IDs not in `number` where precision matters.
6. No mutation of props/state/imported objects.
7. Cleanup returned from every `useEffect` that subscribes, listens or starts a timer.
8. `npm audit` clean for production deps; lockfile committed.
