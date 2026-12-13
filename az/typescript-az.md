# TypeScript — A to Z (complete reference)

**एक नज़र में (हिंदी):** TypeScript में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 66 |
| Operators and punctuation | 15 |
| Number / literal forms | 12 |
| Data types | 14 |
| Built-ins listed | 33 |
| Official reference | https://www.typescriptlang.org/docs/handbook/2/everyday-types.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

TypeScript keeps every JavaScript keyword and adds type-level words. Most are contextual — legal as names outside type positions.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abstract` | Modifier / annotation | Class that cannot be instantiated | #569CD6 blue / #E06C75 red |
| `accessor` | Modifier / annotation | Auto accessor in class | #569CD6 blue / #E06C75 red |
| `any` | Type / class | Opt out of type checking, avoid | #4EC9B0 teal / #E5C07B yellow |
| `as` | Operator | Type assertion or import alias | #D4D4D4 grey / #56B6C2 cyan |
| `asserts` | Type / class | Assertion signature for type guards | #4EC9B0 teal / #E5C07B yellow |
| `async` | Keyword | Marks an async function | #569CD6 blue / #C678DD purple |
| `await` | Control keyword | Await a promise | #C586C0 mauve / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `bigint` | Type / class | Arbitrary-precision integer type | #4EC9B0 teal / #E5C07B yellow |
| `boolean` | Type / class | true or false type | #4EC9B0 teal / #E5C07B yellow |
| `break` | Control keyword | Exit loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle error | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Define class | #569CD6 blue / #C678DD purple |
| `const` | Keyword | Immutable binding | #569CD6 blue / #C678DD purple |
| `constructor` | Keyword | Initialiser of a class | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `declare` | Modifier / annotation | Ambient declaration, no output | #569CD6 blue / #E06C75 red |
| `default` | Control keyword | Default export or branch | #C586C0 mauve / #C678DD purple |
| `delete` | Operator | Remove property | #D4D4D4 grey / #56B6C2 cyan |
| `do` | Control keyword | Do-while loop | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Keyword | Named set of constants | #569CD6 blue / #C678DD purple |
| `export` | Keyword | Export a binding | #569CD6 blue / #C678DD purple |
| `extends` | Keyword | Inherit or constrain | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `finally` | Control keyword | Cleanup block | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `from` | Keyword | Module source in import | #569CD6 blue / #C678DD purple |
| `function` | Keyword | Define function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `get` | Keyword | Getter | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `implements` | Keyword | Class must satisfy an interface | #569CD6 blue / #C678DD purple |
| `import` | Keyword | Load module | #569CD6 blue / #C678DD purple |
| `in` | Operator | Membership or mapped-type iteration | #D4D4D4 grey / #56B6C2 cyan |
| `infer` | Type / class | Infer a type inside conditional type | #4EC9B0 teal / #E5C07B yellow |
| `instanceof` | Operator | Runtime class check | #D4D4D4 grey / #56B6C2 cyan |
| `interface` | Keyword | Named object shape | #569CD6 blue / #C678DD purple |
| `is` | Type / class | User-defined type guard result | #4EC9B0 teal / #E5C07B yellow |

### K

| Word | Category | What it does | Colour |
|---|---|---|---|
| `keyof` | Type / class | Union of an object's keys | #4EC9B0 teal / #E5C07B yellow |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Mutable block binding | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Named scope for code | #569CD6 blue / #C678DD purple |
| `never` | Type / class | Type with no possible value | #4EC9B0 teal / #E5C07B yellow |
| `new` | Operator | Construct instance | #D4D4D4 grey / #56B6C2 cyan |
| `null` | Literal / constant | Absent value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `override` | Modifier / annotation | Member overrides a base member | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `readonly` | Modifier / annotation | Cannot be reassigned | #569CD6 blue / #E06C75 red |
| `return` | Control keyword | Leave function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `satisfies` | Operator | Check type without widening | #D4D4D4 grey / #56B6C2 cyan |
| `set` | Keyword | Setter | #569CD6 blue / #C678DD purple |
| `static` | Modifier / annotation | Class-level member | #569CD6 blue / #E06C75 red |
| `string` | Type / class | Text type | #4EC9B0 teal / #E5C07B yellow |
| `super` | Keyword | Parent class access | #569CD6 blue / #C678DD purple |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `symbol` | Type / class | Unique primitive type | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `this` | Keyword | Current instance | #569CD6 blue / #C678DD purple |
| `throw` | Control keyword | Throw error | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Type alias declaration | #569CD6 blue / #C678DD purple |
| `typeof` | Operator | Type query or runtime check | #D4D4D4 grey / #56B6C2 cyan |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `undefined` | Literal / constant | Unassigned value | #569CD6 blue / #D19A66 orange |
| `unique` | Modifier / annotation | Unique symbol brand | #569CD6 blue / #E06C75 red |
| `unknown` | Type / class | Safe alternative to any | #4EC9B0 teal / #E5C07B yellow |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Legacy function-scoped binding | #569CD6 blue / #C678DD purple |
| `void` | Type / class | Function returns nothing | #4EC9B0 teal / #E5C07B yellow |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Generator yield | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `: ` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Arrow function | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Union type | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Intersection type | #D4D4D4 grey / #56B6C2 cyan |
| `< >` | Operator | Generic parameters | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Optional chaining | #D4D4D4 grey / #56B6C2 cyan |
| `??` | Operator | Nullish coalescing | #D4D4D4 grey / #56B6C2 cyan |
| `!` | Operator | Non-null assertion, avoid | #D4D4D4 grey / #56B6C2 cyan |
| `as` | Operator | Type assertion | #D4D4D4 grey / #56B6C2 cyan |
| `satisfies` | Operator | Check without widening | #D4D4D4 grey / #56B6C2 cyan |
| `keyof` | Operator | Union of keys | #D4D4D4 grey / #56B6C2 cyan |
| `typeof` | Operator | Type query | #D4D4D4 grey / #56B6C2 cyan |
| `extends` | Operator | Constraint or inheritance | #D4D4D4 grey / #56B6C2 cyan |
| `infer` | Operator | Infer a type variable | #D4D4D4 grey / #56B6C2 cyan |
| `readonly` | Operator | Immutable modifier | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | number literal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hex literal | #569CD6 blue / #D19A66 orange |
| `3.14` | Floating point | #569CD6 blue / #D19A66 orange |
| `42n` | bigint literal | #569CD6 blue / #D19A66 orange |
| `1_000` | Numeric separator | #569CD6 blue / #D19A66 orange |
| `'a' \| "b"` | String literal type | #569CD6 blue / #D19A66 orange |
| `true` | Boolean literal type | #569CD6 blue / #D19A66 orange |
| `null / undefined` | Literal types for absence | #569CD6 blue / #D19A66 orange |
| `never` | No possible value | #569CD6 blue / #D19A66 orange |
| `unknown` | Safe unknown value | #569CD6 blue / #D19A66 orange |
| `any` | No checking, avoid | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `number` | All numbers, integer or float | #4EC9B0 teal / #E5C07B yellow |
| `bigint` | Large integers | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `null / undefined` | Absence | #4EC9B0 teal / #E5C07B yellow |
| `any` | Opt out of checking | #4EC9B0 teal / #E5C07B yellow |
| `unknown` | Checked later | #4EC9B0 teal / #E5C07B yellow |
| `never` | Impossible value | #4EC9B0 teal / #E5C07B yellow |
| `void` | No return value | #4EC9B0 teal / #E5C07B yellow |
| `object` | Non-primitive | #4EC9B0 teal / #E5C07B yellow |
| `Array<T>` | List of T | #4EC9B0 teal / #E5C07B yellow |
| `Record<K,V>` | Object with typed keys | #4EC9B0 teal / #E5C07B yellow |
| `Promise<T>` | Async result | #4EC9B0 teal / #E5C07B yellow |
| `Readonly<T>` | Immutable view | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Array.isArray` | Built-in function | Narrow to an array | #DCDCAA yellow / #61AFEF blue |
| `Array<T>` | Built-in function | Array type and methods | #DCDCAA yellow / #61AFEF blue |
| `AsyncIterable<T>` | Built-in function | Asynchronously iterable | #DCDCAA yellow / #61AFEF blue |
| `Awaited<T>` | Built-in function | Unwrap a promise type | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Capitalize<S>` | Built-in function | Capitalise the first letter | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Exclude<T,U>` | Built-in function | Remove union members | #DCDCAA yellow / #61AFEF blue |
| `Extract<T,U>` | Built-in function | Keep union members | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Generator<T>` | Built-in function | Iterator with yield | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `InstanceType<T>` | Built-in function | Instance type of a constructor | #DCDCAA yellow / #61AFEF blue |
| `Iterable<T>` | Built-in function | Synchronously iterable | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `JSON` | Built-in function | JSON parsing and serialising | #DCDCAA yellow / #61AFEF blue |
| `JSON.parse` | Built-in function | Parse text, returns any | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Lowercase<S>` | Built-in function | Lowercase string type | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Map<K,V>` | Built-in function | Key-value collection type | #DCDCAA yellow / #61AFEF blue |
| `Math` | Built-in function | Mathematical functions | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `NonNullable<T>` | Built-in function | Remove null and undefined | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Object` | Built-in function | Base object type | #DCDCAA yellow / #61AFEF blue |
| `Object.keys` | Built-in function | Keys as string array | #DCDCAA yellow / #61AFEF blue |
| `Omit<T,K>` | Built-in function | Everything except K | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Parameters<F>` | Built-in function | Parameter tuple of a function | #DCDCAA yellow / #61AFEF blue |
| `Partial<T>` | Built-in function | All properties optional | #DCDCAA yellow / #61AFEF blue |
| `Pick<T,K>` | Built-in function | Subset of properties | #DCDCAA yellow / #61AFEF blue |
| `Promise<T>` | Built-in function | Asynchronous result | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Readonly<T>` | Built-in function | All properties readonly | #DCDCAA yellow / #61AFEF blue |
| `ReadonlyArray<T>` | Built-in function | Immutable array type | #DCDCAA yellow / #61AFEF blue |
| `Record<K,V>` | Built-in function | Object type from keys | #DCDCAA yellow / #61AFEF blue |
| `Required<T>` | Built-in function | All properties required | #DCDCAA yellow / #61AFEF blue |
| `ReturnType<F>` | Built-in function | Return type of a function | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Set<T>` | Built-in function | Collection of unique values | #DCDCAA yellow / #61AFEF blue |
| `structuredClone` | Built-in function | Deep copy | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Uncapitalize<S>` | Built-in function | Lowercase the first letter | #DCDCAA yellow / #61AFEF blue |
| `Uppercase<S>` | Built-in function | Uppercase string type | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WeakMap<K,V>` | Built-in function | Map with weakly held keys | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.ts`, `.tsx`, `.mts`, `.cts` |
| Source encoding | UTF-8 |
| Comment | `//` and `/* */` |
| Compiles to | JavaScript, types erased |
| Config | `tsconfig.json` with `strict: true` |
| Runtime check | None — types do not exist at run time |

## Part 7 — What the machine actually runs

TypeScript compiles to JavaScript, so the machine sees exactly what JavaScript produces: bytecode then JIT machine code in V8. Every type is erased, which is why you must validate JSON at the boundary with a schema library — a `User` type guarantees nothing about the bytes that arrived over HTTP.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `lib.es2023` | Built-in JavaScript types for the modern language |
| `lib.dom` | Browser DOM types: Element, Event, Fetch |
| `lib.esnext` | Proposed features available behind a flag |
| `Partial / Required` | Make properties optional or required |
| `Readonly / ReadonlyArray` | Immutable views of objects and arrays |
| `Record / Pick / Omit` | Build object types from keys |
| `Exclude / Extract / NonNullable` | Filter a union |
| `ReturnType / Parameters / Awaited` | Introspect function and promise types |
| `Promise / PromiseLike` | Async result types |
| `Map / Set / WeakMap` | Collection types |
| `Iterable / AsyncIterable` | Iteration protocols |
| `Generator / AsyncGenerator` | Generator types |
| `Array / ReadonlyArray` | Array types and methods |
| `Object / Function / Symbol` | Core JavaScript object types |
| `JSON / Math / Date` | Standard global types |
| `Intl` | Internationalisation types |
| `Error / TypeError` | Error types |
| `NodeJS (with @types/node)` | Node globals: process, Buffer, fs |
| `AbortSignal / AbortController` | Cancellation types |
| `URL / URLSearchParams` | URL parsing types |

## Reading tip

Generics use angle brackets, which themes often colour as punctuation. Union `|` and intersection `&` are operators. Type annotations after a colon usually share the type colour.
