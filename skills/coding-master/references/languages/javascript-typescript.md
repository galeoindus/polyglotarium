# JavaScript / TypeScript

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | JavaScript is dynamically typed with implicit coercion; TypeScript adds structural static analysis, and most type-only constructs are erased from the emitted JavaScript |
| Runtime or VM | Engines: V8 (Chromium, Node, Deno), SpiderMonkey (Firefox), JavaScriptCore (Safari, Bun). Hosts: browsers, Node, Deno, Bun, workerd — each defines its own module loader, globals and event-loop scheduling |
| Package and build tool | `npm`/`pnpm`/`yarn` with a committed lockfile; `tsc` for types, `esbuild`/`tsup`/`vite`/`rollup` for bundling — or no bundler at all |
| Test runner | `vitest` or `jest`; Node's built-in `node --test` with `node:test` and `node:assert`; `deno test`; `bun test` |
| Linter | `eslint` with `typescript-eslint` (flat `eslint.config.js` since ESLint 9); `oxlint` and `biome lint` for speed |
| Formatter | `prettier`, or `biome format`; `eslint --fix` is a fixer, not a formatter |
| Debugger | `node --inspect-brk` plus Chrome DevTools at `chrome://inspect`, or VS Code's `node`/`pwa-chrome` launcher; the `debugger;` statement |
| Profiler | `node --cpu-prof` (writes `.cpuprofile`), `--heap-prof`, `--prof`, DevTools Performance panel, `clinic` |
| Release cadence | Node: six months in Current then LTS; up to v26 only even majors became LTS, and from v27 the cycle is annual with every major reaching LTS (v26 is the current LTS line in late 2026 — check nodejs.org). TypeScript: roughly quarterly minors. Browsers: every 4-6 weeks, no version to pin |
| Where it is used | Every browser UI, the server (Node, Deno, Bun, workerd/Cloudflare Workers), desktop shells (Electron, Tauri front ends), mobile (React Native), CLIs and build tooling |

## Snapshot

JavaScript is dynamically typed and coerces implicitly in `+`, comparison and property access. `Number` is IEEE-754 binary64: integers are exact only up to `Number.MAX_SAFE_INTEGER` (2^53−1), and `BigInt` covers arbitrary-precision integers. Objects are property collections with prototype-based inheritance, not dictionaries; `undefined` and `null` are distinct values and both exist.

TypeScript is a structural static type system layered on top. Type annotations, interfaces and type aliases are erased from the emitted JavaScript, but some constructs emit runtime code — `enum`, `namespace` with a value, parameter properties in a constructor, and decorators with the legacy flag. No annotation validates anything at runtime: a `fetch` response typed as `User` is still whatever bytes arrived. That single fact is the source of most TypeScript bugs in production.

Garbage collection is engine-specific and non-deterministic, so nothing may depend on a finalizer running. ECMAScript defines Jobs and Promise jobs; the host defines the broader task ordering. The common claim "microtasks always run before macrotasks" is a simplification that holds for the promise queue but not for `process.nextTick` in Node, rendering steps in a browser, or the ordering between `setImmediate` and timers.

The event loop is single-threaded per agent, so one CPU-bound function blocks every pending request and every render. Parallelism is explicit: Web Workers in browsers, `worker_threads` in Node and Bun, child processes, or several processes behind a load balancer. `SharedArrayBuffer` and `Atomics` are the only shared-memory primitives, and they are gated behind cross-origin isolation headers in browsers.

## Runtimes: Node, Deno, Bun, browsers

| | Node | Deno | Bun | Browser |
|---|---|---|---|---|
| TypeScript | type stripping (Node 22.6+ experimental, unflagged on recent releases), erasable syntax only | native, no flag | native, no flag | none; a build step is mandatory |
| Module resolution | `node_modules`, `exports` conditions | URL and `npm:`/`jsr:` specifiers, no `node_modules` by default | `node_modules`, npm-compatible, faster install | import maps or a bundler |
| Permissions | permission model, opt-in per capability | deny by default: `--allow-net`, `--allow-read`, `--allow-env` | no sandbox | same-origin policy |
| Test runner | `node --test` | `deno test` | `bun test` | Playwright or Vitest in a browser mode |
| Globals | `process`, `Buffer`, `require` (CJS) | `Deno`, web-standard `fetch`/`crypto` | `Bun`, `process`, `Bun.serve` | `window`, `document`, `fetch` |
| Formatter and linter | external | built in (`deno fmt`, `deno lint`) | external | external |

Practical consequences. Code that imports `node:fs` will not run in a browser, and code that touches `document` will not run in Node — the import graph is where this must be enforced, which is why "domain" modules must not import a framework or a host global. Type stripping only handles erasable syntax: `enum`, `namespace`, parameter properties and `import x = require()` need a real transform, which is why `erasableSyntaxOnly: true` in tsconfig is the setting that keeps a codebase runnable by Node, Deno and Bun directly. Deno's default-deny permissions catch a compromised dependency doing a network call in CI; Node's permission model is the equivalent, and it is off unless you turn it on.

Deno and Bun both ship a formatter, linter and test runner, so a small project needs no dev-dependency tree at all — the real argument for them, more than raw speed. Pick the runtime and module system before the framework: the same file behaves differently under Node ESM, a Vite bundle and a Cloudflare Worker.

## The event loop, scheduling and workers

One thread per agent, and everything about Node performance follows from it. Knowing the order is worth more than knowing the names.

Node's loop has phases — timers, pending callbacks, poll, check, close — and between each phase it drains two queues in order: `process.nextTick` callbacks first, then promise jobs. Browsers have no `nextTick`; they drain microtasks (promise jobs, `queueMicrotask`, `MutationObserver`) after each task and before rendering.

```js
console.log("1 sync");
setTimeout(() => console.log("2 timeout"), 0);
setImmediate(() => console.log("3 immediate"));
Promise.resolve().then(() => console.log("4 promise"));
process.nextTick(() => console.log("5 nextTick"));
queueMicrotask(() => console.log("6 queueMicrotask"));
console.log("7 sync");

// 1 7 5 4 6 2 3   — 2 and 3 swap run to run: the 1 ms timer may or may not
//                   have expired by the time the loop reaches the check phase
```

The practical consequences, in the order they bite:

- **A synchronous block stops everything.** `while (Date.now() - start < 5000) {}` freezes timers, sockets, and every queued request for five seconds. There is no preemption and no yield point. `node --prof` or `--cpu-prof` shows it as one frame at 100%.
- **`await` inside a loop is sequential by construction.** `for (const id of ids) await fetchOne(id)` is one round trip after another; `await Promise.all(ids.map(fetchOne))` is concurrent but unbounded, and 10 000 parallel requests will exhaust sockets or the upstream's rate limit. The correct shape is a bounded map — `p-limit`, or a small semaphore — and it is the single most common performance fix in a Node service.
- **`setImmediate` yields; `setTimeout(fn, 0)` is clamped to 1 ms.** Chunking a large computation with `setImmediate` keeps the loop responsive; chunking it with `setTimeout` adds a millisecond per chunk and is measurably slower.
- **`await` on a non-promise still yields** (it schedules a microtask), so a "fast path" that awaits a cached value still costs a tick. In a hot loop that is a real cost.

Off-thread work, in the two flavours. Node:

```js
import { Worker } from "node:worker_threads";

const worker = new Worker(new URL("./hash-worker.js", import.meta.url), {
  workerData: { rounds: 100_000 },
});
worker.on("message", (digest) => console.log(digest));
worker.on("error", (err) => console.error("worker failed", err));
```

```js
// hash-worker.js — one job per worker, no shared state
import { parentPort, workerData } from "node:worker_threads";
import { createHash } from "node:crypto";
let h = createHash("sha256");
for (let i = 0; i < workerData.rounds; i++) h = createHash("sha256").update(h.digest());
parentPort.postMessage(h.digest("hex"));
```

Browsers use the same idea with `new Worker(url, { type: "module" })` and `postMessage`. A `Transferable` (`ArrayBuffer`, `MessagePort`, `OffscreenCanvas`) moves ownership instead of copying — pass `[buffer]` as the second `postMessage` argument and the sending side's buffer becomes detached, which is the difference between a 200 MB copy and a pointer. `SharedArrayBuffer` shares memory for real, needs `crossOriginIsolated` (the `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp` headers) in browsers, and is the only way to use `Atomics.wait` — which is illegal on the main thread precisely because blocking it would deadlock the page.

What workers do not fix: state. A worker cannot touch the DOM, and a `node:worker_threads` worker gets its own module registry and heap, so an in-process cache is per-worker and a `Map` of sessions has to move to a shared store. Start a pool of them at boot (`os.availableParallelism()` of them), keep the messages coarse — one job per message, not one message per item — and the cost of serialisation disappears.

## Project structure

```text
repo/
  package.json             scripts, deps, "type": "module", engines, exports
  package-lock.json | pnpm-lock.yaml    committed; npm ci / pnpm --frozen-lockfile in CI
  tsconfig.json            base config: strict, noEmit (the bundler or Node emits, not tsc)
  tsconfig.build.json      extends base; emit + excludes tests
  eslint.config.js         flat config (ESLint 9); .eslintrc.* is legacy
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
  dist/  node_modules/     build output and deps — gitignored, never edited
  .env.example             documents required vars; .env itself is gitignored
```

The commonest mistake is importing across `src/` by relative path (`../../../domain/order`) until the layout is unmaintainable. Configure `paths` in `tsconfig.json` once and use `@/domain/order`, and remember the bundler needs the same alias and the runtime needs it resolved (`tsconfig-paths`, `vite-tsconfig-paths`, or an `imports` map in `package.json`). The second is editing files in `dist/` or `node_modules/` to test a fix, then losing it on the next build. The third is a `.env` committed by accident because it was not in `.gitignore` from the first commit — rotate every secret in it, since history is forever.

Two structural decisions that are hard to reverse: whether tests are co-located (fast, obvious, the build must exclude them) or in `tests/` (cleaner `dist`, easy to run separately), and whether the package is a library (needs `exports`, `types`, no bundler assumptions) or an application (can assume its own build).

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
npx tsx src/index.ts                 # run TS directly, no build step
node --experimental-strip-types src/index.ts   # no extra dependency, erasable syntax only
node --enable-source-maps dist/index.js
node --env-file=.env dist/index.js   # Node 20.6+

# build
npx tsc -p tsconfig.build.json
npx tsup src/index.ts --format esm,cjs --dts
npx esbuild src/index.ts --bundle --platform=node --outfile=dist/index.js
vite build
```

```bash
# test
npx vitest run                       # one shot; `vitest` alone is watch mode
npx vitest run --coverage
npx vitest run src/order.test.ts -t "rejects negative"
node --test --test-reporter=spec     # built-in runner, finds *.test.js and *.test.ts

# lint, format, type-check
npx eslint . --max-warnings 0
npx prettier --check .
npx tsc --noEmit                     # type-check without emitting — run it in CI

# package
npm pack --dry-run                   # what would go into the tarball
npm version patch && npm publish --access public

# debug and profile
node --inspect-brk dist/index.js     # then chrome://inspect, or attach VS Code
node --trace-warnings dist/index.js
node --cpu-prof --cpu-prof-dir=./prof dist/index.js
node --heap-prof dist/index.js
npx clinic doctor -- node dist/index.js
```

`npm install` runs lifecycle scripts from every dependency, so a lockfile plus `npm ci --ignore-scripts` is the default posture for a CI that only builds. `npx` downloads and runs whatever the name resolves to: keep tool versions in `devDependencies` so the command in CI is the command on the laptop.

A build that is one command, in the order that fails fastest, for a TypeScript service with no bundler:

```bash
npm ci --ignore-scripts                  # 5-20s: lockfile in sync, no lifecycle scripts
npx tsc --noEmit                         # 2-60s: the type check, no output
npx eslint . --max-warnings 0            # 3-20s: lint, type-aware rules included
npx vitest run --coverage                # tests
npx tsc -p tsconfig.build.json           # emit to dist/ — only after everything above is green
node --enable-source-maps dist/index.js  # the artefact, not tsx, is what ships
```

`tsc` twice is deliberate: `--noEmit` in CI proves the source type-checks; the build config emits with `declaration: true` and `sourceMap: true` for a library, or leaves emitting to a bundler for a browser app. Never let the build be the only type check — a bundler that transpiles per file (`esbuild`, `swc`, Vite's dev server) does not type-check at all, which is why `isolatedModules` exists.

For a monorepo, project references turn minutes into seconds:

```json
{ "compilerOptions": { "composite": true, "declaration": true, "incremental": true },
  "references": [{ "path": "../domain" }, { "path": "../adapters" }] }
```

```bash
npx tsc -b --verbose            # builds only what changed, in dependency order
npx tsc -b --clean              # drop the .tsbuildinfo files when they lie
```

`tsc -b` writes `.tsbuildinfo` next to each project; commit them or cache them in CI, and delete them when a rename produces "file not found" errors that survive a clean. `--generateTrace trace` writes a Chrome-tracing file showing which type is costing check time — the honest way to argue about a slow build.

Publishing is a separate sequence with its own ways to be wrong:

```bash
npm pack --dry-run                  # the exact file list; look for src/ or tests/ leaking in
npm publish --access public --dry-run
npm version minor && git push --follow-tags
```

`files` in `package.json` is an allowlist, so a missing entry means a package that installs and then fails to resolve. Publishing from CI with `--provenance` is the only supply-chain claim a consumer can verify; a tag pushed from a laptop is not.

## Modules: ESM, CJS, and type-checking without a bundler

Two module systems coexist, and most "x is not a function" reports are an interop problem rather than a logic bug.

- CJS: `require`/`module.exports`, synchronous, `.cjs` or `.js` without `"type": "module"`.
- ESM: `import`/`export`, static and hoisted, live bindings, top-level `await`, `.mjs` or `.js` with `"type": "module"`.

Rules that resolve nearly every case. ESM relative imports need the file extension (`./order.js`), because there is no resolution magic. ESM has no `__dirname` or `require` — use `import.meta.dirname` (Node 20.11+), `import.meta.url`, and `createRequire` when a CJS-only dependency forces it. `require()` of an ESM package failed with `ERR_REQUIRE_ESM` for years; recent Node releases allow it when the module graph has no top-level `await`, which is a compatibility improvement, not a reason to mix systems. A `package.json` with both `main` and `exports` is the dual-package hazard: a consumer can load two copies, and `instanceof` across them fails.

```json
{
  "name": "@acme/orders",
  "type": "module",
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",
      "import": "./dist/index.js",
      "require": "./dist/index.cjs"
    }
  },
  "files": ["dist"],
  "engines": { "node": ">=22" }
}
```

`types` must come first in each condition block; TypeScript reads the conditions in order and takes the first match.

Type-checking without a bundler is a supported, common setup:

```jsonc
// tsconfig.json
{
  "compilerOptions": {
    "target": "es2023",
    "lib": ["es2023", "dom"],           // drop "dom" for a server package
    "module": "nodenext",               // "bundler" when a bundler resolves for you
    "moduleResolution": "nodenext",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "noImplicitOverride": true,
    "verbatimModuleSyntax": true,       // import type must be explicit; required for stripping
    "isolatedModules": true,            // every file must be transformable alone
    "erasableSyntaxOnly": true,         // Node/Deno/Bun can run the output directly
    "noEmit": true,
    "skipLibCheck": true                // pragmatic: third-party .d.ts errors are not yours
  },
  "include": ["src", "tests"]
}
```

Then `npx tsc --noEmit` is the whole build for a Node service, `node --experimental-strip-types src/index.ts` runs it, and `tsc --watch --noEmit` gives a type-checker loop with no bundler in the path. A bundler is for the browser (bare specifiers, one file), not for types. `verbatimModuleSyntax` makes the type-only import discipline enforceable: without it, `import { User } from "./types"` may emit a real runtime import of a module with no runtime content.

## The type system in practice

TypeScript's checker is structural and unsound in specific, documented places. Knowing both halves is what separates "it compiles" from "it works".

**Structural, with one exception.** Assignability compares shapes, not names, so a `Dog` is an `Animal` if it has the fields. Excess property checking applies only to *fresh* object literals, which is why a typo'd field is caught at the literal but not when the same object arrives through a variable:

```ts
interface Point { x: number; y: number }

const viaVariable = { x: 1, y: 2, z: 3 };
const a: Point = viaVariable;              // ok — no excess check on a non-fresh value
const b: Point = { x: 1, y: 2, z: 3 };     // error TS2353: 'z' does not exist in type 'Point'
```

**Narrowing is control-flow analysis, not a cast.** `typeof`, `instanceof`, `in`, a discriminant field, a truthiness test and a user-defined guard all narrow; a cast does not. Prefer the guard, because it survives refactors and validates at runtime:

```ts
type Shape =
  | { kind: "circle"; r: number }
  | { kind: "rect"; w: number; h: number };

function area(s: Shape): number {
  switch (s.kind) {
    case "circle": return Math.PI * s.r ** 2;
    case "rect": return s.w * s.h;
    default: return assertNever(s);        // a new variant is a compile error here
  }
}

function assertNever(x: never): never {
  throw new Error(`unhandled variant: ${JSON.stringify(x)}`);
}

function isShape(v: unknown): v is Shape {
  return typeof v === "object" && v !== null && "kind" in v;
}
```

The `never` parameter is the whole trick: add a third variant and the `default` branch stops compiling, which is a build failure instead of a silently missing case. `asserts v is T` is the sibling form for validators that throw rather than return a boolean.

**`satisfies` checks without widening.** An annotation throws away the literal types the checker inferred; `satisfies` keeps them:

```ts
const routes = {
  home: "/",
  order: "/orders/:id",
} satisfies Record<string, `/${string}`>;

routes.home;            // type "/", not string — usable in a template literal type
```

**Variance is where the type system leaks.** Arrays are covariant and mutable, so this compiles and corrupts the array:

```ts
class Animal {}
class Dog extends Animal { bark() {} }
class Cat extends Animal { meow() {} }

const dogs: Dog[] = [];
const animals: Animal[] = dogs;
animals.push(new Cat());        // compiles; dogs now holds a Cat
dogs[0].bark();                 // TypeError at runtime
```

Method parameters are bivariant even under `strictFunctionTypes` (only function *properties* are checked contravariantly), and `readonly T[]` in the declaration is the practical mitigation. Nothing here is a bug in TypeScript; it is the price of modelling JavaScript.

**Strictness flags that change your code, not just your error count.** `noUncheckedIndexedAccess` makes `arr[0]` and `record[key]` include `undefined`, which is true at runtime and forces the check you were skipping. `exactOptionalPropertyTypes` distinguishes `{ a?: string }` from `{ a?: string | undefined }`, which catches `{ a: undefined }` being passed where absence was meant. `noImplicitOverride` and `noPropertyAccessFromIndexSignature` are cheap. Turn them on one at a time in a codebase that already builds; turning on all of them at once produces a thousand errors nobody reads.

**Type-level cost is real.** `tsc --extendedDiagnostics` prints check time and instantiation counts; a conditional-type-heavy helper instantiated per call site can add minutes to a large build. Deeply nested `Omit<Pick<...>>` chains and recursive template-literal types are the usual culprits. Measure before blaming the compiler, and prefer an interface over a mapped type when the mapped type is not buying anything.

## Idioms that matter

- `const` by default, `let` only when reassigned, never `var`. `var` is function-scoped and hoisted, so a `for (var i ...)` loop with closures captures one variable — a defect that vanished with `let`.
- `===` and `!==` always. `==` coerces: `"" == 0`, `"0" == false`, `null == undefined` and `[] == false` are all true, and the rules are not worth memorising.
- `??` for defaults, `||` only for booleans. `x || fallback` also replaces `0`, `""`, `false` and `NaN` — a real bug when `0` is a valid count. `??=` and `?.` for the same reason.
- `a?.b?.c` guards a missing intermediate, but it does not guard a missing `c`; it returns `undefined` and moves the failure downstream. Validate the shape once at the boundary instead of scattering `?.`.
- `Promise.all` for independent work (fail fast), `Promise.allSettled` when partial success is acceptable, `AbortSignal.timeout(ms)` for deadlines. Never `await` inside a `forEach` — the callback returns a promise nobody awaits.
- ESM everywhere, one module system per project. Mixing `require` and `import`, or a package with both `main` and `exports`, is the top source of "x is not a function" and `ERR_REQUIRE_ESM`.
- Immutability at boundaries: `{ ...obj, field }` and `[...arr, item]` for updates, `structuredClone` for a real deep copy (`JSON.parse(JSON.stringify(x))` drops `Date`, `Map`, `Set` and `undefined`). `Object.freeze` is shallow.
- `Array` methods over index loops, and `for...of` when you need `break`, because `forEach` cannot break.
- At the type level: `unknown` at boundaries then narrow; avoid `any` (it disables checking for everything downstream); `readonly T[]` and `Readonly<T>` for data that must not change; discriminated unions (`{ kind: "ok", value } | { kind: "err", error }`) for state instead of optional-field soup.
- Never trust `JSON.parse` output. Type the parsed value as `unknown` and validate it with `zod`/`valibot` or a hand-written type guard; a cast is a lie the compiler cannot check.
- `Number.isFinite` and `Number.isSafeInteger` before trusting arithmetic; `Intl.NumberFormat` for display.
- Name errors and add context: `throw new Error("order 42: gateway timeout", { cause: err })`. A stack trace without a message that identifies the record is a support ticket waiting to happen.
- `AbortController` for every cancellable operation — fetch, streams, timers — and pass the same signal down. A timeout that only rejects the outer promise leaves the socket open.
- `Object.hasOwn(obj, key)` instead of `key in obj`, so prototype-polluted properties do not count; `Map`/`Set` for object keys and insertion order.

The before/after that changed the most lines in most codebases — trust at the boundary:

```ts
// before: a cast, and a promise the compiler believes
type User = { id: string; name: string; email: string };

async function getUser(id: string): Promise<User> {
  const res = await fetch(`/api/users/${id}`);
  return (await res.json()) as User;      // lies: res may be a 404 HTML page
}

// after: parsed, so the type means something
const UserSchema = z.object({ id: z.string(), name: z.string(), email: z.string().email() });
type User = z.infer<typeof UserSchema>;

async function getUser(id: string): Promise<User> {
  const res = await fetch(`/api/users/${id}`);
  if (!res.ok) throw new Error(`GET /api/users/${id} -> ${res.status}`);
  return UserSchema.parse(await res.json());   // throws with a path to the bad field
}
```

And the async shape, where the defect is invisible in review:

```ts
// before: the function resolves before any work does
items.forEach(async (item) => { await save(item); });
return "done";                            // nothing has been saved yet

// after: one of these two, and never a bare forEach
await Promise.all(items.map((item) => save(item)));          // concurrent, unbounded
for (const item of items) await save(item);                  // sequential, ordered
```

`Promise.all` fails fast on the first rejection and leaves the rest running — fine for independent writes, wrong for a transaction. When partial success is acceptable, `Promise.allSettled` then inspect `status`, because a `Promise.all` that rejects tells you nothing about the eleven that succeeded.

## Common tasks, with code

Validate at the boundary, then work with typed values:

```ts
import { z } from "zod";

const OrderLine = z.object({
  sku: z.string().min(1),
  qty: z.number().int().positive(),
  unitPaise: z.number().int().nonnegative(),
});

const Order = z.object({
  id: z.string().uuid(),
  placedAt: z.coerce.date(),
  lines: z.array(OrderLine).min(1),
});

export type Order = z.infer<typeof Order>;

export function parseOrder(raw: unknown): Order {
  const result = Order.safeParse(raw);
  if (!result.success) {
    throw new Error("invalid order payload", { cause: result.error });
  }
  return result.data;
}

export function totalPaise(order: Order): number {
  return order.lines.reduce((sum, l) => sum + l.qty * l.unitPaise, 0);
}
```

`z.infer` keeps the type and the validator from drifting apart, which is the failure mode of hand-written guards. Money is in integer paise for the reason in the defects table.

A result type instead of exceptions for expected failures, with exhaustive handling and a deadline:

```ts
type Result<T> = { ok: true; value: T } | { ok: false; error: string };

async function fetchUser(id: string, signal: AbortSignal): Promise<Result<User>> {
  try {
    const res = await fetch(`${BASE}/users/${id}`, { signal, headers: { accept: "application/json" } });
    if (!res.ok) return { ok: false, error: `HTTP ${res.status}` };
    return { ok: true, value: User.parse(await res.json()) };
  } catch (err) {
    return { ok: false, error: err instanceof Error ? err.message : "unknown" };
  }
}

const result = await fetchUser("42", AbortSignal.timeout(5_000));
if (!result.ok) return log.warn("user fetch failed: %s", result.error);
console.log(result.value.name);   // narrowed by the discriminant
```

A test with the built-in runner — no dependency, no config:

```ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { totalPaise, parseOrder } from "../src/order.ts";

test("total sums qty times unit price", () => {
  const order = parseOrder({
    id: "0b9c1a52-3f0e-4a3c-9a8e-2a1b7c6d5e4f",
    placedAt: "2026-12-19T10:00:00Z",
    lines: [{ sku: "A", qty: 2, unitPaise: 1500 }, { sku: "B", qty: 1, unitPaise: 250 }],
  });
  assert.equal(totalPaise(order), 3250);
});

test("rejects an empty order", () => {
  assert.throws(() => parseOrder({ id: "x", placedAt: "nope", lines: [] }));
});
```

For a large response, stream it rather than buffering: `for await (const chunk of res.body.pipeThrough(new TextDecoderStream()))` gives backpressure for free and keeps the heap flat.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Reading a property of `undefined` | `TypeError: Cannot read properties of undefined (reading 'id')` | Optional chaining plus a real check; validate the payload at the boundary |
| `await` inside `forEach` | The function returns before the work finishes; results are empty | `for...of` with `await`, or `await Promise.all(items.map(...))` |
| `||` used as a default | `0`, `""` and `false` are replaced by the fallback | `??` |
| `sort()` without a comparator | `[10, 9, 1].sort()` gives `[1, 10, 9]` — lexicographic | Always pass `(a, b) => a - b`, or `localeCompare` for strings |
| Float money | `0.1 + 0.2 === 0.30000000000000004`; totals drift | Integer minor units (paise/cents), or a decimal library |
| Precision loss on IDs | A 19-digit numeric ID from JSON becomes a different number | `BigInt` at the boundary, or keep IDs as strings |
| Mutating state instead of replacing it | React does not re-render, or renders stale data | New objects/arrays; `setState(prev => ...)`; clone before mutating |
| Unhandled promise rejection | Process exits, or a failure is silently unlogged | `await` everything; a `process.on("unhandledRejection")` handler that logs and exits non-zero |
| Blocking the event loop | Every request stalls while one CPU task runs | `worker_threads`, a child process, or chunk the work with `setImmediate` |
| Prototype pollution | `Object.assign({}, JSON.parse(input))` with `__proto__` changes every object | Validate keys with a schema, use `Object.create(null)`, `Object.hasOwn` when reading |
| Circular import | One side is `undefined` at module evaluation time | Move shared types to a leaf module; `import type` |
| `tsc` passing but the runtime failing | A cast, a `!`, or a type that only exists in a `.d.ts` | Validate at the boundary; treat `any` and `as` as review findings |

## Debugging

Attaching a debugger: `node --inspect-brk dist/index.js` pauses on the first line and prints a WebSocket URL; open `chrome://inspect`, click "inspect", and you get breakpoints, the call stack, scope inspection and the console in the same process. For an already-running process, `kill -USR1 <pid>` starts the inspector on port 9229. In VS Code, the `node` launch config with `"sourceMaps": true` maps breakpoints back into TypeScript; for tests, `npx vitest --inspect-brk --no-file-parallelism` keeps the run debuggable. In the browser, DevTools Sources breakpoints plus `debugger;` are equivalent, and the Network tab answers most "why is the data wrong" questions before any code is read.

What a stack trace tells you: frames marked `at async` are the awaited boundaries, so the synchronous frame above an `at async` is where the rejection was created, not where it was thrown. `node_modules` frames between your two frames usually mean a library callback — the interesting frame is the first one in your code. `--enable-source-maps` is what turns a minified `dist` trace back into file and line; without it a production stack trace is unreadable, and that is a deployment defect in itself.

```bash
node --inspect-brk dist/index.js                  # break on entry, then attach DevTools
kill -USR1 <pid>                                  # open the inspector on a running process
node --trace-warnings dist/index.js               # the stack trace behind each warning
node --enable-source-maps dist/index.js           # readable stacks from a built bundle
node --cpu-prof --cpu-prof-dir=./prof dist/index.js   # then load the .cpuprofile in DevTools
npx tsc --noEmit                                  # rule out type errors before runtime guesses
```

The three tells. `x is not a function` on an import almost always means a module interop problem — check whether the package is ESM or CJS and whether the export is `default` or named, then log the namespace object (`console.log(Object.keys(mod))`). `Unexpected token '<'` means the server returned HTML (a 404 page or `index.html`) where JavaScript was expected, so the path or the dev-server proxy is wrong. A hang with no error is an unresolved promise — an `await` on something that never settles, usually a missing `resolve`, a socket with no timeout, or a `readline` waiting for input.

For a leak in a server: reproduce under load, take two heap snapshots ten minutes apart, compare by "objects allocated between snapshot 1 and 2", and look for a growing `Array`, `Map` or closure holding request objects. A leak is nearly always an unbounded cache, a listener added per request, or a global array used as a log.

A session. The report: "the API's memory grows all day and it OOMs around 3 a.m."

1. Confirm it is a leak and not a cache doing its job. A sawtooth that returns to the same floor after a major GC is healthy; a floor that rises every hour is a leak. Sampling `process.memoryUsage().heapUsed` on a timer answers it in ten minutes.
2. Reproduce under load rather than waiting for 3 a.m.: `npx autocannon -c 50 -d 120 http://localhost:3000/orders`, with a heap snapshot at the start and at the end.
3. Take the snapshots without a restart, so production is an option:

```bash
node --heapsnapshot-signal=SIGUSR2 dist/index.js &
kill -USR2 <pid>          # writes Heap.<timestamp>.heapsnapshot into cwd
```

4. Compare, do not read. In DevTools, Memory panel, load both snapshots into the Comparison view and sort by Delta. The useful question is never "what is big" — `(string)` and `Array` are always big — it is "what grew, and what retains it".
5. Follow the retainer chain. A `Map` of 400 000 entries is a symptom; DevTools' "Retainers" for the selected object names the module that owns it. The three causes, in order of frequency: an unbounded cache (`new Map()` as a memo with no eviction), a listener added per request (`emitter.on` in a handler, never removed), and a module-level array used as a log buffer.
6. Fix the retention, not the symptom: an LRU cache with `max` and `ttl`. `setMaxListeners` is not a fix, and `WeakMap` only helps when the key is the object whose lifetime you already trust.
7. Prove it. A test that runs the handler 50 000 times and asserts heap growth after a forced GC is within a few MB is ugly and catches the regression:

```ts
test("handler does not retain requests", async () => {
  const before = await settledHeapUsed();
  for (let i = 0; i < 50_000; i++) await handle({ id: String(i) });
  const after = await settledHeapUsed();
  assert.ok(after - before < 8 * 1024 * 1024, `grew ${(after - before) / 1e6} MB`);
});

async function settledHeapUsed(): Promise<number> {
  for (let i = 0; i < 3; i++) { global.gc?.(); await new Promise((r) => setTimeout(r, 50)); }
  return process.memoryUsage().heapUsed;
}
```

The transferable parts: compare two snapshots instead of reading one, follow the retainer rather than the size, and treat "it only happens at 3 a.m." as a reproduction problem. The other half of the job is the loop: when latency rises without CPU rising, sample `perf_hooks.monitorEventLoopDelay` — a p99 lag over 100 ms means a synchronous block, and `--cpu-prof` names it in one recording.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `TypeError: Cannot read properties of undefined (reading 'x')` | The object is `undefined`; a lookup or a parse failed earlier | Find where it should have been set; validate at the boundary |
| `TypeError: x is not a function` | Wrong import shape, stale build, or `this` lost | Check the export (`default` vs named), rebuild, check the receiver |
| `ReferenceError: x is not defined` | A typo, a missing import, or a TDZ access before initialisation | Import it; move the `const` above its use |
| `SyntaxError: Unexpected token '<'` | The server returned HTML where JS was expected | Check the asset path, the dev-server proxy, and the base URL |
| `SyntaxError: Cannot use import statement outside a module` | ESM syntax in a CJS context | `"type": "module"`, `.mjs`, or transpile |
| `ERR_REQUIRE_ESM` | `require()` of an ESM-only package, or one with top-level `await` | Switch to `import`, or upgrade Node (recent releases allow `require(esm)` without top-level await) |
| `ERR_MODULE_NOT_FOUND` | Missing extension in an ESM import, or a wrong path | Add `.js` to relative imports, or set `moduleResolution: "bundler"` |
| `ERR_OSSL_EVP_UNSUPPORTED` | An old bundler using MD4 on Node 17+ with OpenSSL 3 | Upgrade the bundler; do not set `--openssl-legacy-provider` as a fix |
| `FATAL ERROR: Reached heap limit Allocation failed - JavaScript heap out of memory` | The process exceeded the heap; usually an unbounded buffer or a leak | Stream or paginate; find the retention with `--heap-prof`; raise the limit only as a stopgap |
| `TS2322` / `TS2345` | Type not assignable at an assignment or a call argument | Read the two types; narrow with a guard instead of casting |
| `TS2307: Cannot find module` | Missing types, wrong `moduleResolution`, or a path alias not configured | `npm i -D @types/x`, fix `paths`, check `include` |

## Testing and CI

Three runners, all fine, different trade-offs. `node --test` needs nothing and finds `*.test.js`/`*.test.ts`; `vitest` gives watch mode, workspace projects, coverage and a browser mode; `jest` is what most existing repos use and needs a transform for ESM.

- Unit tests: pure functions and adapters with a fake at the boundary. `vi.mock` or `mock.module` for a module boundary, not for the thing under test.
- A real database via Testcontainers, or an in-memory SQLite only if your SQL is portable — it usually is not.
- `--test-reporter=spec` for humans, `tap` or `junit` for CI.
- Snapshot tests are for serialised output, not for whole rendered trees; a large snapshot gets accepted blindly and then asserts nothing.
- Fake timers for anything with a `setTimeout` or a retry, or the test is slow and flaky.
- One test per defect: write it failing first, then fix, so the next reader knows what broke.

CI order that fails fastest, and the four commands that catch almost everything:

```bash
npm ci --ignore-scripts            # lockfile in sync, no postinstall surprises
npx tsc --noEmit                   # types
npx eslint . --max-warnings 0      # lint
npx vitest run --coverage          # tests
npm audit --omit=dev --audit-level=high
```

`npm ci` fails if `package.json` and the lockfile disagree, which is the check that stops a "works on my machine" dependency. Add `--frozen-lockfile` for pnpm and `--immutable` for yarn. Cache `~/.npm` and `node_modules` keyed on the lockfile hash, and never cache `node_modules` without it.

## Performance

Where the cost usually is: bundle size and parse/compile time on the client (a megabyte of JavaScript costs more than any micro-optimisation), unnecessary re-renders in a UI framework, unbounded data (rendering 10 000 rows, holding a growing array), synchronous JSON of large payloads, and N+1 network requests. On the server, one CPU-heavy handler blocks the loop and degrades every concurrent request, so tail latency explodes long before average latency moves.

Measure first: the DevTools Performance panel for a recorded interaction (long tasks over 50 ms, main-thread flame chart), `node --cpu-prof` for a server, `--heap-prof` for memory growth, and a bundle analyser (`vite-bundle-visualizer`, `source-map-explorer`) before touching code. Measure the metric you care about — p95 latency, time to interactive — not operations per second on a synthetic loop.

Wins, in order:

1. Send less code — drop or lazy-load a dependency, dynamic `import()` for below-the-fold routes, check what the bundle analyser says is biggest.
2. Stop doing work repeatedly — memoise an expensive computation, cache a fetch, `useMemo`/`React.memo` where a profile shows re-render cost (not by default).
3. Virtualise long lists instead of rendering every row.
4. Batch and debounce — one request instead of one per keystroke, `Promise.all` instead of sequential awaits.
5. Use `Map`/`Set` for lookups instead of `Array.find`/`includes` inside a loop, turning O(n²) into O(n).
6. Stream large responses and process with async iteration rather than buffering the whole body; move genuinely CPU-bound work to `worker_threads` with one message rather than per-item chatter.

The waste of time: micro-optimising `for` loops versus `forEach`, caching `array.length`, or hand-rolling memoisation in a function the profiler never shows. V8's optimiser already handles those and the measurement noise exceeds the gain. Equally wasteful is `useMemo`/`React.memo` applied everywhere by default — the dependency comparison is itself work, and it fixes nothing.

## Security

- **Prototype pollution.** `Object.assign({}, JSON.parse(body))`, a recursive merge, or `lodash.merge` on unvalidated input with a `__proto__` or `constructor.prototype` key mutates `Object.prototype` process-wide — an authentication bypass when a check reads `user.isAdmin`. Fix: a schema that strips unknown keys, reject `__proto__`/`constructor`/`prototype`, `Object.create(null)` for dictionary data, `Object.hasOwn` when reading.
- **XSS through HTML sinks.** `innerHTML`, `outerHTML`, `document.write`, `dangerouslySetInnerHTML` and a template that interpolates user data into markup all execute attacker script in your origin, which is full account takeover. Fix: `textContent` for text, framework escaping for markup, `DOMPurify.sanitize` only where rich HTML is genuinely required; a CSP without `unsafe-inline` is the second layer.
- **`eval`, `new Function`, and `node:vm` as a sandbox.** `eval` on any input is code execution, and `node:vm` is explicitly not a security boundary and is escapable. Fix: never evaluate data as code — parse it; isolate untrusted computation in a separate process or a WASM sandbox.
- **Path traversal and command injection.** `path.join(root, req.params.name)` with `../../etc/passwd`, or `res.sendFile(userPath)`, reads outside the root, and `path.join` normalises but does not confine. Fix: `path.resolve`, then verify the result starts with the resolved root plus a separator; reject absolute paths and `..`; never pass user input to `child_process.exec` (use `execFile` with an argument array).
- **Weak randomness and broken token checks.** `Math.random()` is not cryptographically secure, so session IDs and reset tokens built from it are predictable; `jsonwebtoken.verify` without an explicit `algorithms: ["RS256"]` accepts the token's own header, and `jwt.decode` does not verify at all. Fix: `crypto.randomUUID()` or `crypto.randomBytes(32).toString("base64url")`, always pass `algorithms`, always use `verify`, compare secrets with `crypto.timingSafeEqual`.
- **SSRF from user-supplied URLs.** `fetch(req.body.webhookUrl)` reaches internal metadata endpoints and admin panels, and redirects make a string-prefix allowlist insufficient. Fix: parse the URL, allow only `https:` and an explicit host allowlist, resolve DNS and reject private and link-local ranges, set `redirect: "manual"`.
- **Catastrophic backtracking (ReDoS).** A user-controlled string against `/(a+)+$/` pins a core for minutes, and because the loop is single-threaded it blocks every request. Fix: RE2-style linear engines (`re2`, `re2-wasm`) for untrusted input, simple regexes, and a length cap before matching.
- **Dependency supply chain.** `npm install` runs `postinstall` scripts with full user privileges, and a typosquatted or compromised transitive package is the standard attack. Fix: `npm ci` from a committed lockfile, `--ignore-scripts` where the project allows it, `npm audit --omit=dev --audit-level=high` in CI, pinned versions, and a review step for any new package with an install script.

## Observability and production operations

Production Node is mostly about what happens after an unhandled failure, and the default behaviour of the runtime is worse than it looks.

**Logs.** Structured, one JSON object per line, with a request id on every line. `pino` is the default choice because it is fast enough to leave on:

```js
import pino from "pino";

export const log = pino({
  level: process.env.LOG_LEVEL ?? "info",
  redact: { paths: ["req.headers.authorization", "*.password", "*.token"], censor: "[redacted]" },
  base: { service: "orders", version: process.env.GIT_SHA },
});

log.info({ orderId, totalPaise, ms: Date.now() - t0 }, "order accepted");
```

The object goes first and the message second, so the fields are queryable rather than embedded in a string. Never interpolate a user-supplied value into the message: a newline in it forges a log line. `redact` is a safety net, not a licence to log request bodies.

**Errors, and the two categories.** An *operational* error (timeout, 503, validation) is handled and logged at `warn`. A *programmer* error (a `TypeError` from a null that should not be null) is a bug, and the process should not keep serving requests with corrupted state:

```js
process.on("unhandledRejection", (reason) => {
  log.fatal({ err: reason }, "unhandled rejection");
  process.exit(1);            // let the supervisor restart a clean process
});
process.on("uncaughtException", (err) => {
  log.fatal({ err }, "uncaught exception");
  process.exit(1);
});
```

Exiting looks drastic until you compare it with the alternative: a process with a half-applied state, an orphaned transaction and no idea which requests were affected. Kubernetes, systemd and PM2 all restart; nothing restarts a wedged process.

**Graceful shutdown** is six lines and prevents a class of 502s on every deploy:

```js
const server = app.listen(3000);

for (const signal of ["SIGTERM", "SIGINT"]) {
  process.once(signal, async () => {
    log.info({ signal }, "draining");
    server.close();                                   // stop accepting, finish in-flight
    const force = setTimeout(() => process.exit(1), 15_000).unref();
    await pool.end();                                 // close the database pool
    clearTimeout(force);
    process.exit(0);
  });
}
```

The timeout is the important part: a connection that never finishes must not hold the pod past the orchestrator's grace period, and `unref()` keeps the timer from holding the loop open itself.

**Traces and metrics.** `@opentelemetry/auto-instrumentations-node` via `node --require ./otel.js` instruments HTTP, `fetch`, gRPC and common database drivers with no code change, and propagates `traceparent` so a front-end span joins the server span. For metrics, use an OpenTelemetry `Histogram` on request duration with buckets that bracket the SLO, and export to Prometheus. Watch p99, not the mean; watch event-loop lag (`perf_hooks.monitorEventLoopDelay`) because it rises before latency does; and watch heap growth between GCs, which is the only early signal of the leak in the debugging section.

Two things not to do: a `/health` endpoint that queries the database on every liveness probe (a database blip then restarts every pod, turning a partial outage into a total one — separate liveness from readiness), and a `console.log` left in a hot path, which costs more than the logging library you avoided.

## Where it hurts at scale

- **Tail latency on one loop.** Average latency stays flat while p99 triples, because one slow synchronous operation queues everything behind it. The fix is architectural — workers, streaming, pagination — not a faster function.
- **`node_modules` and the audit treadmill.** A typical transitive tree is hundreds of packages, and every one is a maintenance and supply-chain cost. Fewer dependencies is the only durable security control; `npm audit` noise trains people to ignore it, so set `--audit-level=high` and fix those.
- **The dual-package hazard.** A library shipped as both ESM and CJS can be instantiated twice, so a singleton is not a singleton and `instanceof` fails across the boundary. Fix: one module format, or keep state out of module scope.
- **Type-check time.** `tsc` on a large monorepo takes minutes. Project references (`composite: true`, `tsc -b`) make it incremental, `skipLibCheck` cuts most of the rest, and TypeScript 7's native port is the step change — check the current release notes before planning a migration.
- **Framework churn.** A React major plus a router plus a state library is a quarterly project. The defence is keeping domain logic framework-free so a migration touches adapters only.
- **Monorepo install time.** pnpm's content-addressed store and workspace protocol are the difference between a 4-minute and a 40-second CI install. Whichever manager you use, commit one lockfile and enforce it.
- **Serverless cold starts.** Bundle size is the dominant term; a 40 MB deployment package costs seconds on every cold invocation. Ship one file, avoid `node_modules` when you can bundle, and keep top-level `await` off the critical path.

## Review checklist

1. `strict: true` in tsconfig; no `any` in new code and no `as` cast used to silence an error instead of narrowing.
2. Every external payload (HTTP body, `localStorage`, env var, third-party response) is parsed as `unknown` and validated at runtime, not cast.
3. Every promise is awaited or explicitly handled; no `async` callback passed to `forEach`.
4. No `==`/`!=`; no `||` where `??` is meant.
5. Money, IDs and counters are not in `number` where precision matters — integer minor units, `BigInt`, or strings.
6. No mutation of props, state, or objects imported from another module; updates create new values.
7. Every `useEffect` that subscribes, listens or starts a timer returns a cleanup function, and the dependency array is complete.
8. No user data reaches `innerHTML`, `eval`, `new Function`, a `child_process` shell string, or a filesystem path without validation.
9. Tokens and session IDs come from `crypto`, not `Math.random`; JWT verification pins `algorithms`; secrets are compared in constant time.
10. No blocking CPU work on the event loop; anything over a few milliseconds goes to a worker or is chunked.
11. Lockfile is committed and unchanged unless a dependency was intentionally added; `npm audit --omit=dev` reports nothing new.
12. `npx tsc --noEmit`, `eslint --max-warnings 0` and `prettier --check` all pass, and new tests would fail if the change were reverted.
13. `package.json` declares `engines` and the module format; a library also has `exports` with `types` first and a `files` allowlist.
14. Every `fetch` has a timeout or an `AbortSignal`, and every retry is bounded.

## Primary sources and version checks

The release and standard statements, and the core language and runtime semantics, in this reference were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported runtime matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee or security behaviour, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [ECMAScript language specification (TC39, current draft)](https://tc39.es/ecma262/)
- [Node.js API documentation](https://nodejs.org/api/)
- [Node.js previous releases and LTS schedule](https://nodejs.org/en/about/previous-releases)
- [TypeScript documentation](https://www.typescriptlang.org/docs/)
- [TypeScript tsconfig reference](https://www.typescriptlang.org/tsconfig)
- [TypeScript releases](https://github.com/microsoft/TypeScript/releases)
- [Deno documentation](https://docs.deno.com/)
- [MDN JavaScript reference](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
