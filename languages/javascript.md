# JavaScript

**एक नज़र में (हिंदी):** ब्राउज़र की एकमात्र भाषा — और अब सर्वर पर भी। 1995 में दस दिनों में बनी, आज दुनिया का सबसे ज़्यादा चलने वाला कोड।

| | |
|---|---|
| पहला रिलीज़ | 1995 — Brendan Eich, Netscape (in ten days) |
| Paradigm | Multi-paradigm: prototype-based OOP, functional, event-driven |
| Typing | Dynamic and weak; types only through TypeScript or JSDoc |
| Memory | Garbage collected (mark-and-sweep in V8 and friends) |
| File extension | `.js, .mjs, .cjs, .jsx` |
| Current version | ECMAScript 2026 (annual releases) |
| TIOBE, Dec 2026 | 6 (2.72%) — but No. 1 on GitHub and in npm |

## 1. What it is and where it is used

JavaScript is the language of the web platform: every browser ships it, and Node.js, Deno, Bun and edge runtimes put it on the server too. It is single-threaded with an event loop, and its awkward parts (loose equality, `this`, implicit coercion) are historical, not necessary.

**Used for:** web front ends (React, Vue, Svelte), Node backends, serverless and edge functions, build tooling, desktop apps (Electron, Tauri), mobile via React Native.

## 2. Syntax foundations

```javascript
// A tiny order total with async data
const GST = 0.18;

async function fetchOrders(userId) {
  const res = await fetch(`/api/orders?user=${userId}`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

export async function bill(userId) {
  const orders = await fetchOrders(userId);
  const subtotal = orders
    .filter((o) => o.status !== "cancelled")
    .reduce((sum, o) => sum + o.amount, 0);

  return { count: orders.length, total: +(subtotal * (1 + GST)).toFixed(2) };
}

console.log(await bill(42));
```

Curly braces and semicolons (optional, but be consistent). `const` and `let` replaced `var`; arrow functions and promises are the modern default. `await` at the top level works in modules and modern runtimes.

## 3. Syntax highlighting — this language's tokens

How JavaScript source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in JavaScript | Colour |
|---|---|---|
| Keyword | `const, let, function, class` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, await, if, throw` | #C586C0 mauve / #C678DD purple |
| String | ``total ${n}`` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `fetchOrders` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Error` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `subtotal` | #9CDCFE light blue / #E06C75 red |
| Operator | `===` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Template literals are coloured as strings but `${}` inside them is parsed as code in good themes — a quick way to spot injection risks. `this` is a keyword; `undefined` and `null` are constants.

## 4. Strengths

- Runs everywhere: browser, server, mobile, desktop, edge, embedded (Espruino).
- The npm ecosystem is the largest in software.
- Async/await makes I/O-heavy work pleasant.
- Instant feedback loop — no build step needed for simple pages.
- One language for front end and back end reduces context switching.

## 5. Weaknesses and traps

- Loose typing and coercion produce surprising results (`[] + {}`, `0 == ""`).
- Single-threaded: CPU-heavy work blocks everything; needs workers or a different language.
- Dependency trees are enormous and a supply-chain risk.
- Frameworks change every few years — churn is the tax.
- Weak numeric model: all numbers are doubles (BigInt helps but is awkward).

## 6. Common mistakes

- Using `var` and relying on hoisting.
- Forgetting to await a promise, or awaiting inside a loop serially.
- Mutating objects passed into functions instead of returning new ones.
- Using `==` instead of `===`.
- Blocking the event loop with heavy synchronous computation.

## 7. Best practices in 2026

- Write TypeScript for anything larger than a script, or at least add JSDoc types and `// @ts-check`.
- Prefer `const`, pure functions and immutable updates (`{...obj, key: value}`).
- Handle promise rejections; add a global handler and structured logging.
- Pin dependencies and audit them; lockfiles in version control.
- Use `structuredClone` for deep copies, `Intl` for numbers, dates and currency.
- Test with Vitest or Jest; end-to-end with Playwright.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Runtime | Node.js, Deno, Bun, browsers |
| Package manager | npm, pnpm, yarn, bun |
| Framework | React, Vue, Svelte, Solid, Next.js |
| Bundler | Vite, esbuild, webpack, Rollup |
| Testing | Vitest, Jest, Playwright |
| Lint / format | ESLint, Biome, Prettier |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the JavaScript idiom: the event loop, promises, closures and immutable updates | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you need anything in a browser, a fast full-stack product, real-time interfaces, or a huge library ecosystem.
- **Avoid when:** CPU-bound numerical work, hard real-time systems, or anything that needs precise memory control.
- **Compared with:** more flexible but less safe than TypeScript; slower than Go or Rust on servers; more portable than any other language because of the browser.
