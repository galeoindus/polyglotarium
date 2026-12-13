# TypeScript

**एक नज़र में (हिंदी):** JavaScript पर टाइप की परत — बड़े कोडबेस में गलतियाँ लिखते समय ही पकड़ लेती है। 2026 में फ्रंटएंड का डिफ़ॉल्ट।

| | |
|---|---|
| पहला रिलीज़ | 2012 — Anders Hejlsberg, Microsoft |
| Paradigm | Multi-paradigm with a structural type system |
| Typing | Static, structural, gradual; erased at run time |
| Memory | Same as the JavaScript runtime it compiles to |
| File extension | `.ts, .tsx, .mts, .cts` |
| Current version | 5.x line (annual releases) |
| TIOBE, Dec 2026 | 42 (0.23%) — the index undercounts it because it is searched as JavaScript |

## 1. What it is and where it is used

TypeScript is JavaScript plus a static type system that is checked at build time and erased before execution. It adds interfaces, generics, unions, narrowing and strict null checks, which is why most professional front-end and Node code is written in it.

**Used for:** large front-end apps, Node/edge backends, shared types between client and server, SDKs and libraries, monorepos, infrastructure tooling.

## 2. Syntax foundations

```typescript
type Order = { id: string; amount: number; status: "paid" | "open" | "cancelled" };

interface Bill { count: number; total: number }

const GST = 0.18;

export function bill(orders: readonly Order[]): Bill {
  const live = orders.filter((o) => o.status !== "cancelled");
  const subtotal = live.reduce((sum, o) => sum + o.amount, 0);
  return { count: live.length, total: Math.round(subtotal * (1 + GST) * 100) / 100 };
}

const orders: Order[] = [
  { id: "A1", amount: 1000, status: "paid" },
  { id: "A2", amount: 500, status: "cancelled" },
];

console.log(bill(orders)); // { count: 1, total: 1180 }
```

Types are erased, so there is no run-time validation — pair types with a schema validator at the boundary. `unknown` plus narrowing is safer than `any`. `satisfies` checks a value without widening its type.

## 3. Syntax highlighting — this language's tokens

How TypeScript source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in TypeScript | Colour |
|---|---|---|
| Keyword | `interface, type, export` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, throw` | #C586C0 mauve / #C678DD purple |
| String | `"paid"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `bill` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `subtotal` | #9CDCFE light blue / #E06C75 red |
| Operator | `|` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Type names and interfaces colour as class/type tokens; string-literal union members colour as strings — that contrast is how you spot a typo in a union at a glance.

## 4. Strengths

- Catches whole classes of bugs before run time: nulls, typos, wrong shapes.
- Editor intelligence — autocomplete and rename across a codebase.
- Types double as documentation and as a client/server contract.
- Gradual adoption: rename a `.js` file to `.ts` and go.
- Structural typing fits JavaScript's actual idioms.

## 5. Weaknesses and traps

- Build step and configuration (`tsconfig`) add friction.
- The type system is powerful enough to be its own puzzle (conditional and mapped types).
- Types vanish at run time, so bad external data still crashes you.
- Compile times grow in very large monorepos.
- Third-party types are sometimes wrong or missing.

## 6. Common mistakes

- Using `any` to silence an error instead of fixing the shape.
- Assuming types validate JSON coming from an API.
- Non-null assertions (`!`) on values that really can be missing.
- Turning off `strict` in `tsconfig`.
- Over-engineering generic types nobody can read.

## 7. Best practices in 2026

- Enable `strict`, `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes`.
- Validate at boundaries with Zod or Valibot and infer types from the schema.
- Prefer `unknown` over `any`; narrow with type guards.
- Keep domain types in one shared package for monorepos.
- Use discriminated unions for state machines instead of loose booleans.
- Run `tsc --noEmit` in CI so type errors block merge.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Compiler | tsc, SWC, esbuild |
| Framework | React, Next.js, NestJS, Angular |
| Validation | Zod, Valibot, io-ts |
| Testing | Vitest, Playwright |
| Lint / format | ESLint with typescript-eslint, Biome |
| Package manager | pnpm, npm, bun |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the TypeScript idiom: unions, narrowing, generics and boundary validation | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** the codebase will live longer than a week, more than one person touches it, or you want types shared across client and server.
- **Avoid when:** throwaway scripts where the setup costs more than the script.
- **Compared with:** safer than JavaScript, less strict than Rust or Haskell, more pragmatic than Scala for web work.
