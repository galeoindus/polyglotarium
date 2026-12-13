# WebAssembly (WAT) — A to Z (complete reference)

**एक नज़र में (हिंदी):** WebAssembly (WAT) में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 11 |
| Number / literal forms | 7 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://webassembly.github.io/spec/core/text/index.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |

WebAssembly is a portable binary format; WAT is its text form, used for reading and debugging. Languages compile to it.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `block` | Control keyword | Start a block | #C586C0 mauve / #C678DD purple |
| `br` | Control keyword | Branch to a label | #C586C0 mauve / #C678DD purple |
| `br_if` | Control keyword | Branch if true | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `call` | Keyword | Call a function | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `data` | Keyword | Initialise memory with bytes | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `elem` | Keyword | Initialise a table with functions | #569CD6 blue / #C678DD purple |
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `export` | Keyword | Expose a name to the host | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `f32` | Type / class | 32-bit float | #4EC9B0 teal / #E5C07B yellow |
| `f64` | Type / class | 64-bit float | #4EC9B0 teal / #E5C07B yellow |
| `func` | Keyword | Define a function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `global` | Keyword | Declare a module-level value | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `i32` | Type / class | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `i64` | Type / class | 64-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Take a name from the host | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `local` | Keyword | Declare a local variable | #569CD6 blue / #C678DD purple |
| `loop` | Control keyword | Start a loop | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `memory` | Keyword | Declare linear memory | #569CD6 blue / #C678DD purple |
| `module` | Keyword | The unit of deployment | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `param` | Keyword | Declare a parameter | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `result` | Keyword | Declare a return type | #569CD6 blue / #C678DD purple |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `start` | Keyword | Function run at instantiation | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `table` | Keyword | Declare a function table | #569CD6 blue / #C678DD purple |
| `type` | Keyword | Declare a function signature | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unreachable` | Control keyword | Trap immediately | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `i32.add / i32.sub` | Operator | Integer arithmetic, typed by width | #D4D4D4 grey / #56B6C2 cyan |
| `i32.mul / i32.div_s` | Operator | Multiply and signed divide | #D4D4D4 grey / #56B6C2 cyan |
| `i32.eq / i32.lt_s` | Operator | Comparison, returns 0 or 1 | #D4D4D4 grey / #56B6C2 cyan |
| `f64.add / f64.mul` | Operator | Floating-point arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `local.get` | Operator | Push a local onto the stack | #D4D4D4 grey / #56B6C2 cyan |
| `local.set` | Operator | Pop into a local | #D4D4D4 grey / #56B6C2 cyan |
| `global.get / global.set` | Operator | Read and write a global | #D4D4D4 grey / #56B6C2 cyan |
| `i32.load / i32.store` | Operator | Memory access | #D4D4D4 grey / #56B6C2 cyan |
| `drop` | Operator | Discard the top of the stack | #D4D4D4 grey / #56B6C2 cyan |
| `select` | Operator | Choose one of two values | #D4D4D4 grey / #56B6C2 cyan |
| `i32.const / f64.const` | Operator | Push a constant | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `i32.const 42` | 32-bit integer constant | #569CD6 blue / #D19A66 orange |
| `i64.const 42` | 64-bit integer constant | #569CD6 blue / #D19A66 orange |
| `f64.const 1.18` | 64-bit float constant | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal in WAT | #569CD6 blue / #D19A66 orange |
| `(memory 1)` | One page, 64 KiB | #569CD6 blue / #D19A66 orange |
| `(data "text")` | Bytes written into memory | #569CD6 blue / #D19A66 orange |
| `(; comment ;)` | Block comment in WAT | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `i32` | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `i64` | 64-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `f32` | 32-bit float | #4EC9B0 teal / #E5C07B yellow |
| `f64` | 64-bit float | #4EC9B0 teal / #E5C07B yellow |
| `v128` | 128-bit SIMD vector | #4EC9B0 teal / #E5C07B yellow |
| `funcref / externref` | Reference to a function or host value | #4EC9B0 teal / #E5C07B yellow |
| `memory` | Linear byte array | #4EC9B0 teal / #E5C07B yellow |
| `table` | Array of references | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `call` | Built-in function | Call a function | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `drop` | Built-in function | Discard the top of the stack | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `i32.add` | Built-in function | Add two 32-bit integers | #DCDCAA yellow / #61AFEF blue |
| `i32.load` | Built-in function | Read 4 bytes from memory | #DCDCAA yellow / #61AFEF blue |
| `i32.mul` | Built-in function | Multiply two 32-bit integers | #DCDCAA yellow / #61AFEF blue |
| `i32.store` | Built-in function | Write 4 bytes to memory | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `local.get` | Built-in function | Push a local onto the stack | #DCDCAA yellow / #61AFEF blue |
| `local.set` | Built-in function | Pop into a local | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.wasm` binary, `.wat` text |
| Encoding | Binary format; WAT is UTF-8 text |
| Comment | `;;` line, `(; ;)` block |
| Tooling | wat2wasm, wasmtime, wasm-pack, Emscripten, Binaryen |
| Model | Stack machine with typed instructions |

## Part 7 — What the machine actually runs

This *is* the portable binary: a stack machine with four numeric types, 64 KiB memory pages, and no pointers you can forge outside linear memory. Every instruction names its type, so `i32.add` cannot silently operate on a float. Overflow on integers wraps by definition, and division by zero traps — the runtime behaviour is fully specified, which is why the same module gives identical results everywhere.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Numeric instructions` | i32/i64/f32/f64 add, sub, mul, div, rem |
| `Comparison` | eq, ne, lt_s, gt_u, and bitwise counts |
| `Conversion` | wrap, extend, trunc, convert, reinterpret |
| `Control` | block, loop, if, br, br_table, return, call |
| `Variable` | local.get/set/tee, global.get/set |
| `Memory` | load, store, memory.size, memory.grow |
| `Table` | table.get/set, call_indirect |
| `Reference` | ref.null, ref.func, ref.is_null |
| `Parametric` | drop, select |
| `Saturating and SIMD` | i32.trunc_sat, v128 operations |
