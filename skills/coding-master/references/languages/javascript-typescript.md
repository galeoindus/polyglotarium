# JavaScript / TypeScript

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | JavaScript is dynamically typed with implicit coercions; TypeScript adds structural static analysis, with most type-only constructs erased from emitted JavaScript |
| Runtime or VM | Common engines include V8, SpiderMonkey and JavaScriptCore; host environments define event-loop scheduling, with workers/agents available for parallel execution |
| Package and build tool | `npm` / `pnpm` / `yarn` with a committed lockfile; `tsc` for types, `esbuild`/`tsup`/`vite`/`rollup` for bundling |
| Test runner | `vitest` (or `jest`); Node's built-in `node --test` with `node:test` + `node:assert` |
| Linter | `eslint` with `typescript-eslint` (flat `eslint.config.js`); `oxlint` for speed |
| Formatter | `prettier` (or `biome format`); `eslint --fix` is not a formatter |
| Debugger | `node --inspect-brk` + Chrome DevTools at `chrome://inspect`, or VS Code's `node`/`pwa-chrome` launcher; `debugger;` statement |
| Profiler | `node --cpu-prof` (writes `.cpuprofile`), Chrome DevTools Performance panel, `--heap-prof` for memory, `clinic` for a diagnosis |

## Snapshot

JavaScript is dynamically typed and performs implicit coercions in operations such as `+` and equality comparisons. For the `Number` type, values use IEEE-754 binary64; integers are exactly represented only through `Number.MAX_SAFE_INTEGER` (2^53−1) and its negative counterpart, while `BigInt` represents integers of arbitrary precision subject to implementation limits. Objects are property collections with prototype-based inheritance, not simply dictionaries; `undefined` and `null` are distinct values. TypeScript provides a structural static type system. Type annotations, interfaces and type aliases are erased from emitted JavaScript, but some TypeScript constructs (for example enums or namespaces, depending on compiler settings) can emit runtime code; no TypeScript type annotation validates untrusted input at runtime. Garbage-collection strategy is engine-specific, so application code must not rely on deterministic finalization. ECMAScript Jobs and Promise jobs are scheduled by the host; browsers and Node.js define broader event-loop/task behavior, so a universal “microtasks always before macrotasks” simplification is unsafe. CPU-heavy work can be moved to browser Web Workers, Node.js `worker_threads`, or child processes as appropriate. JavaScript runs in browsers and server/desktop/tooling environments; choose the runtime and build pipeline for the target host.

## Project structure

```
repo/
  package.json             scripts, deps, "type": "module", engines
  package-lock.json | pnpm-lock.yaml    committed; npm ci / pnpm --frozen-lockfile in CI
  tsconfig.json            base config: strict, noEmit (the bundler emits, not tsc)
  tsconfig.build.json      extends base; emit + excludes tests
  eslint.config.js         flat config (ESLint 9); .eslintrc.* is legacy
  .prettierrc
  src/
    index.ts               library entry / server bootstrap — thin
    app.ts                 wiring: routes, middleware, dependency construction
    domain/
      order.ts             pure types and functions — no I/O, no framework imports
    adapters/
      db.ts                the only module that knows the ORM
      http.ts              the only module that knows fetch/axios
    routes/
      orders.ts            HTTP in, domain call, HTTP out
  tests/
    order.test.ts          co-located unit tests are also fine; pick one convention
    e2e/                   slower tests, separate script
  dist/                    build output — gitignored, never edited
  node_modules/            deps — gitignored, never edited
  .env.example             documents required vars; .env itself is gitignored
```

The commonest mistake is importing across `src/` by relative path (`../../../domain/order`) until the layout is unmaintainable — configure `paths` in `tsconfig.json` once and use `@/domain/order`, and remember the bundler needs the same alias. The second is editing files in `dist/` or `node_modules/` to test a fix, then losing it on the next build. The third is a `.env` committed by accident because it was not in `.gitignore` from the first commit — rotate every secret in it, since history is forever.

## Toolchain

```bash
# create a project
npm init -y
npm pkg set type=module
npx tsc --init                       # then set strict: true
npm create vite@latest my-app -- --template react-ts
npm install -D typescript @types/node tsx vitest eslint prettier

# install dependencies
npm ci                               # deterministic, from the lockfile — use this in CI
npm install lodash-es
npm install -D @types/lodash-es
pnpm install --frozen-lockfile       # pnpm equivalent
npm ls <pkg>                         # which version, and why it is there
npm outdated
npm audit --omit=dev

# run
npm run dev                          # whatever the project's script does
npx tsx src/index.ts                 # run TS directly, no build step
node --enable-source-maps dist/index.js
node --env-file=.env dist/index.js   # Node 20.6+

# build
npx tsc -p tsconfig.build.json
npx tsup src/index.ts --format esm,cjs --dts
npx esbuild src/index.ts --bundle --platform=node --outfile=dist/index.js
vite build

# test
npx vitest run                       # one shot; `vitest` alone is watch mode
npx vitest run --coverage
npx vitest run src/order.test.ts -t "rejects negative"
node --test                          # built-in runner, finds *.test.js
node --test --experimental-test-coverage

# lint, format, type-check
npx eslint . --max-warnings 0
npx eslint . --fix
npx prettier --check .
npx prettier --write .
npx tsc --noEmit                     # type-check without emitting — run it in CI

# package
npm pack --dry-run                   # what would go into the tarball
npm version patch && npm publish --access public

# debug and profile
node --inspect-brk dist/index.js     # then chrome://inspect, or attach VS Code
node --trace-warnings dist/index.js
node --trace-deprecation dist/index.js
node --cpu-prof --cpu-prof-dir=./prof dist/index.js
node --heap-prof dist/index.js
node --max-old-space-size=4096 dist/index.js
DEBUG=app:* node dist/index.js       # for the `debug` package
npx clinic doctor -- node dist/index.js
```

## Idioms that matter

- `const` by default, `let` only when reassigned, never `var`. `var` is function-scoped and hoisted, so a `for (var i ...)` loop with closures captures one variable — a defect that vanished with `let`.
- `===` and `!==` always. `==` coerces: `"" == 0`, `"0" == false`, `null == undefined` and `[] == false` are all true, and the rules are not worth memorising.
- `??` for defaults, `||` only for booleans. `x || fallback` also replaces `0`, `""`, `false` and `NaN` — a real bug when `0` is a valid count. `??=` and `?.` for the same reason.
- `a?.b?.c` guards a missing intermediate, but it does not guard a missing `c`; it returns `undefined` and moves the failure downstream. Validate the shape once at the boundary instead of scattering `?.`.
- `Promise.all` for independent work (fail fast), `Promise.allSettled` when partial success is acceptable, `Promise.race` for timeouts. Never `await` inside a `forEach` — the callback returns a promise nobody awaits.
- ESM everywhere (`import`/`export`), one module system per project. Mixing `require` and `import`, or a package with both `main` and `exports` fields, is the top source of "x is not a function" and `ERR_REQUIRE_ESM`.
- Immutability at boundaries: `{ ...obj, field }` and `[...arr, item]` for updates, `structuredClone` for a real deep copy (`JSON.parse(JSON.stringify(x))` drops `Date`, `Map`, `Set` and `undefined`). `Object.freeze` is shallow.
- `Array` methods over index loops: `map`/`filter`/`reduce`/`find`/`some`/`every`/`flatMap`. Use `for...of` with `break` when you need early exit, because `forEach` cannot break.
- At the type level: `unknown` at boundaries then narrow; avoid `any` (it disables checking for everything downstream); `readonly T[]` and `Readonly<T>` for data that must not change; discriminated unions (`{ kind: "ok", value } | { kind: "err", error }`) for state instead of optional-field soup.
- Never trust `JSON.parse` output. Type the parsed value as `unknown` and validate it with `zod`/`valibot` or a hand-written type guard; a cast is a lie the compiler cannot check.
- `Number.isFinite` and `Number.isSafeInteger` before trusting arithmetic; `Intl.NumberFormat` for display and integer minor units for money.
- Name errors and add context: `throw new Error("order 42: gateway timeout", { cause: err })`. `cause` preserves the chain, and a stack trace without a message that identifies the record is a support ticket waiting to happen.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Reading a property of `undefined` | `TypeError: Cannot read properties of undefined (reading 'id')` | Optional chaining plus a real check; validate the payload at the boundary |
| `await` inside `forEach` | The function returns before the work finishes; results are empty | `for...of` with `await`, or `await Promise.all(items.map(...))` |
| `||` used as a default | `0`, `""` and `false` are replaced by the fallback | `??` |
| `sort()` without a comparator | `[10, 9, 1].sort()` gives `[1, 10, 9]` — lexicographic | Always pass `(a, b) => a - b`, or `localeCompare` for strings |
| Float money | `0.1 + 0.2 === 0.30000000000000004`; totals drift | Integer minor units (paise/cents), or a decimal library |
| Precision loss on IDs | A 19-digit numeric ID from JSON becomes a different number | `BigInt` at the boundary, or keep IDs as strings |
| Mutating state instead of replacing it | React does not re-render, or renders stale data | New objects/arrays; `setState(prev => ...)`; `structuredClone` before mutating a copy |
| Stale closure in a handler | The handler reads a value from an earlier render | Functional updates, a ref, or add the value to the dependency array |
| Unhandled promise rejection | Process exits or a failure is silently unlogged | `await` everything; a `process.on("unhandledRejection")` handler that logs and exits non-zero |
| Losing `this` | `const f = obj.method; f()` throws or reads the wrong object | Arrow function bound at definition, or `.bind(obj)`, or `obj.method()` |
| Blocking the event loop | Every request stalls while one CPU task runs | `worker_threads`, a child process, or chunk the work with `setImmediate` |
| `parseInt` on a dirty string | `parseInt("12px")` is `12`; `parseInt("08")` was octal in old engines | `Number()` plus `Number.isFinite`, or a schema |
| Mutating a `Date` in place | `setDate`/`setHours` change the shared object | Create a new `Date`; prefer a date library's immutable API |
| Prototype pollution | `Object.assign({}, JSON.parse(input))` with `__proto__` changes every object | Validate keys with a schema, use `Object.create(null)` for maps, `Object.hasOwn` when reading |
| Circular import | One side is `undefined` at module evaluation time | Move shared types to a leaf module; import types with `import type` |
| `for...in` over an array | Iterates inherited properties and string keys | `for...of`, or `Object.entries` for objects |
| Unawaited async in an event handler | Errors vanish; Express never sends a response | Wrap handlers, or `express-async-errors`/a `try/catch` around the body |
| `JSON.parse` on a huge or hostile payload | Memory spike, or a stack overflow on deep nesting | A size limit at the edge, and a depth-limited parser |

## Debugging

Attaching a debugger: `node --inspect-brk dist/index.js` pauses on the first line and prints a WebSocket URL; open `chrome://inspect`, click "inspect", and you get breakpoints, the call stack, scope inspection and the console in the same process. For an already-running process, send `SIGUSR1` (`kill -USR1 <pid>`) to start the inspector on port 9229. In VS Code, the `node` launch config with `"sourceMaps": true` maps breakpoints back into TypeScript; for tests, `npx vitest --inspect-brk` or `--no-file-parallelism` keeps the run debuggable. In the browser, DevTools Sources breakpoints plus `debugger;` are equivalent, and the Network tab answers most "why is the data wrong" questions before any code is read.

What a stack trace tells you: frames marked `at async` are the awaited boundaries, so the synchronous frame above an `at async` is where the rejection was created, not where it was thrown. `node_modules` frames between your two frames usually mean a library callback — the interesting frame is the first one in your code. `--enable-source-maps` is what turns a minified `dist` trace back into file and line; without it, a production stack trace is unreadable and that is a deployment defect in itself.

```bash
node --inspect-brk dist/index.js                  # break on entry, then attach DevTools
kill -USR1 <pid>                                  # open the inspector on a running process
node --trace-warnings dist/index.js               # the stack trace behind each warning
node --enable-source-maps dist/index.js           # readable stacks from a built bundle
node --cpu-prof --cpu-prof-dir=./prof dist/index.js   # then load the .cpuprofile in DevTools
node --max-old-space-size=4096 dist/index.js      # if you are debugging OOM, not fixing it
npx tsc --noEmit                                  # rule out type errors before runtime guesses
DEBUG=* node dist/index.js                        # only if the project uses `debug`
```

The three tells: (1) `x is not a function` on an import almost always means a module interop problem — check whether the package is ESM/CJS and whether the export is `default` or named, then look at the actual `require` result with a temporary `console.log`; (2) `Unexpected token '<'` means the server returned HTML (a 404 or index.html) where JavaScript was expected, so the path or the dev-server proxy is wrong; (3) a hang with no error is an unresolved promise — an `await` on something that never settles, usually a missing `resolve` or a socket with no timeout.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `TypeError: Cannot read properties of undefined (reading 'x')` | The object is `undefined`; a lookup or a parse failed earlier | Find where it should have been set; validate at the boundary |
| `TypeError: x is not a function` | Wrong import shape, stale build, or `this` lost | Check the export (`default` vs named), rebuild, check the receiver |
| `ReferenceError: x is not defined` | A typo, a missing import, or a TDZ access before initialisation | Import it; move the `const` above its use |
| `SyntaxError: Unexpected token '<'` | The server returned HTML where JS was expected | Check the asset path, the dev-server proxy, and the base URL |
| `SyntaxError: Cannot use import statement outside a module` | ESM syntax in a CJS context | `"type": "module"`, `.mjs`, or transpile |
| `ERR_REQUIRE_ESM` | `require()` of an ESM-only package | Switch to `import`, or upgrade Node (20.19+/22.12+ allow `require(esm)`) |
| `ERR_MODULE_NOT_FOUND` | Missing extension in an ESM import, or a wrong path | Add `.js` to relative imports, or set `moduleResolution: "bundler"` |
| `EADDRINUSE` | The port is already bound, often a stale dev server | Find and kill the process, or pick another port |
| `ERR_OSSL_EVP_UNSUPPORTED` | An old bundler using MD4 on Node 17+ with OpenSSL 3 | Upgrade the bundler; do not set `--openssl-legacy-provider` as a fix |
| `FATAL ERROR: Reached heap limit Allocation failed - JavaScript heap out of memory` | The process exceeded the heap; usually an unbounded buffer or a leak | Stream or paginate; find the retention with `--heap-prof`; raise the limit only as a stopgap |
| `TS2322` / `TS2345` | Type not assignable at an assignment or a call argument | Read the two types; narrow with a guard instead of casting |
| `TS18048: 'x' is possibly 'undefined'` | `strictNullChecks` caught an unchecked access | Guard, default with `??`, or use `noUncheckedIndexedAccess`-aware code |
| `TS2307: Cannot find module` | Missing types, wrong `moduleResolution`, or a path alias not configured | `npm i -D @types/x`, fix `paths`, check `include` in tsconfig |
| `TS7006: Parameter implicitly has an 'any' type` | No annotation and no inference source | Annotate the parameter, or type the callback's container |

## Performance

Where the cost usually is: bundle size and parse/compile time on the client (a megabyte of JavaScript costs more than any micro-optimisation), unnecessary re-renders in a UI framework, unbounded data (rendering 10 000 rows, holding a growing array in memory), synchronous JSON of large payloads, and N+1 network requests. On the server, the event loop being blocked by one CPU-heavy handler degrades every concurrent request, so tail latency explodes long before average latency moves.

Measure first: the DevTools Performance panel for a recorded interaction (look at long tasks over 50 ms and the main-thread flame chart), `node --cpu-prof` for a server (load the `.cpuprofile` in DevTools), `--heap-prof` for memory growth, and a bundle analyser (`vite-bundle-visualizer`, `source-map-explorer`) before touching any code. Measure the metric you actually care about — p95 latency, time to interactive — not operations per second on a synthetic loop.

Wins, in order: (1) send less code — drop or lazy-load a dependency, dynamic `import()` below-the-fold routes, check what the bundle analyser says is biggest; (2) stop doing work repeatedly — memoise an expensive computation, cache a fetch, use `useMemo`/`React.memo` where a profile shows re-render cost (not by default); (3) virtualise long lists instead of rendering every row; (4) batch and debounce — one request instead of one per keystroke, `Promise.all` instead of sequential awaits; (5) use `Map`/`Set` for lookups instead of `Array.find`/`includes` inside a loop, turning O(n²) into O(n); (6) stream large responses and process with async iteration rather than buffering the whole body; (7) move genuinely CPU-bound work to `worker_threads`.

The waste of time: micro-optimising `for` loops versus `forEach`, caching `array.length`, or hand-rolling memoisation in a function the profiler never shows. V8's optimiser already handles those, and the measurement noise between runs exceeds the gain. Equally wasteful is `useMemo`/`React.memo` applied everywhere as a default — the dependency comparison is itself work, and it makes the component harder to reason about while fixing nothing.

## Security

- **Prototype pollution.** `Object.assign({}, JSON.parse(body))`, a recursive merge, or a `lodash.merge` on unvalidated input with a `__proto__` or `constructor.prototype` key mutates `Object.prototype` process-wide — an authentication bypass when the check reads `user.isAdmin`. Fix: validate with a schema that strips unknown keys, reject `__proto__`/`constructor`/`prototype`, use `Object.create(null)` for dictionary data, and read with `Object.hasOwn`.
- **XSS through HTML sinks.** `innerHTML`, `outerHTML`, `document.write`, `dangerouslySetInnerHTML` and a template that interpolates user data into markup all execute attacker script in your origin, which is full account takeover. Fix: `textContent` for text, framework escaping for markup, and `DOMPurify.sanitize` only where rich HTML is genuinely required; a CSP without `unsafe-inline` is the second layer.
- **`eval`, `new Function`, and `vm` used as a sandbox.** `eval` on any input is code execution; `node:vm` is explicitly not a security boundary and is escapable. Fix: never evaluate data as code; parse it. For untrusted computation, isolate in a separate process or a WASM sandbox.
- **Path traversal on file operations.** `path.join(root, req.params.name)` with `../../etc/passwd`, or `res.sendFile(userPath)`, reads outside the root; `path.join` normalises but does not confine. Fix: `path.resolve` then verify the result starts with the resolved root plus a separator, reject absolute paths and `..` components, and never pass user input to `child_process.exec` (use `execFile` with an argument array).
- **Weak randomness and broken token checks.** `Math.random()` is not cryptographically secure — session IDs and reset tokens built from it are predictable. `jsonwebtoken.verify` without an explicit `algorithms: ["RS256"]` accepts the token's own header, and `jwt.decode` does not verify at all. Fix: `crypto.randomUUID()` or `crypto.randomBytes(32).toString("base64url")`, always pass `algorithms`, always use `verify`, and compare secrets with `crypto.timingSafeEqual`.
- **SSRF from user-supplied URLs.** `fetch(req.body.webhookUrl)` reaches internal metadata endpoints and admin panels; redirects make an allow-list by string prefix insufficient. Fix: parse the URL, allow only `https:` and an explicit host allow-list, resolve DNS and reject private/link-local ranges, and set `redirect: "manual"`.
- **Catastrophic backtracking (ReDoS).** A user-controlled string against `/(a+)+$/` or a nested-quantifier email regex pins a core for minutes — and because the event loop is single-threaded, it blocks every request. Fix: use RE2-style linear engines (`re2`) or `re2-wasm` for untrusted input, keep regexes simple, and cap input length before matching.
- **Dependency supply chain.** `npm install` runs `postinstall` scripts with full user privileges, and a typosquatted or compromised transitive package is the standard attack. Fix: `npm ci` from a committed lockfile, `--ignore-scripts` where the project allows it, `npm audit --omit=dev` in CI, pinned versions, and a review step for any new package that has an install script.

## Review checklist

1. `strict: true` in tsconfig; no `any` in new code and no `as` cast used to silence an error instead of narrowing.
2. Every external payload (HTTP body, `localStorage`, env var, third-party response) is parsed as `unknown` and validated at runtime, not cast.
3. Every promise is awaited or explicitly handled; no `async` callback passed to `forEach`.
4. No `==`/`!=`; no `||` where `??` is meant.
5. Money, IDs and counters are not in `number` where precision matters — integer minor units, `BigInt`, or strings.
6. No mutation of props, state, or objects imported from another module; updates create new values.
7. Every `useEffect` that subscribes, listens, or starts a timer returns a cleanup function, and the dependency array is complete.
8. No user data reaches `innerHTML`, `eval`, `new Function`, a `child_process` shell string, or a filesystem path without validation.
9. Tokens and session IDs come from `crypto`, not `Math.random`; JWT verification pins `algorithms`; secrets are compared in constant time.
10. No blocking CPU work on the event loop; anything over a few milliseconds goes to a worker or is chunked.
11. Lockfile is committed and unchanged in the diff unless a dependency was intentionally added; `npm audit --omit=dev` reports nothing new.
12. `npx tsc --noEmit`, `eslint --max-warnings 0` and `prettier --check` all pass, and new tests would fail if the change were reverted.

## Primary sources and version checks

The release/standard statements and core language/runtime semantics in this reference were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler/runtime matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [ECMAScript 2027 current draft specification (2026-12-17 snapshot)](https://tc39.es/ecma262/)
- [TypeScript handbook — erased types and runtime behavior](https://www.typescriptlang.org/docs/handbook/typescript-from-scratch.html)
- [TypeScript 7.1.2 official release](https://github.com/microsoft/TypeScript/releases/tag/v7.1.2)
- [TypeScript everyday types](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html)
