# WebAssembly (WAT)

**एक नज़र में (हिंदी):** ब्राउज़र का असेंबली — C++, Rust, Go का कोड वेब पर native गति से चलता है।

| | |
|---|---|
| पहला रिलीज़ | 2017 (MVP); W3C standard 2019 — W3C WebAssembly Community Group (from asm.js work at Mozilla, Google, Microsoft, Apple) |
| Paradigm | Stack-based bytecode with a textual format (WAT) |
| Typing | Static, with a small set of numeric types (i32, i64, f32, f64) |
| File extension | `.wasm, .wat` |

## 1. What it is

WebAssembly is a portable binary instruction format that runs at near-native speed in browsers and outside them. Languages compile to it; the text format WAT is for reading and debugging.

**Used for:** browser apps needing native speed (Figma, AutoCAD web), game engines, serverless runtimes, plugin sandboxes, edge computing.

## 2. Syntax at a glance

```webassembly-wat
(module
  (func $total (param $a f64) (param $b f64) (result f64)
    local.get $a
    local.get $b
    f64.add
    f64.const 1.18
    f64.mul)
  (export "total" (func $total)))
```

S-expressions, a value stack, and explicit types. `local.get` pushes, arithmetic consumes. Modules export functions that JavaScript or a host can call.

## 3. Token colours

| Token | Example in WebAssembly (WAT) | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `module, func, param` | #569CD6 blue / #C678DD purple |
| String | `(data "text")` | #CE9178 orange / #98C379 green |
| Comment | `;; note` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `f64.add` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `f64` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `local.get` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Near-native speed in a sandbox; language-agnostic; increasingly used server-side.

**Weak at:** Not written by hand in practice; debugging needs source maps and tooling.

## 5. Use it when

- **Use it when:** you need portable high-performance code in a browser or sandbox.
- **Avoid when:** ordinary web UI logic.

## 6. Ecosystem

Tools: wasmtime, wasm-pack, Emscripten, WABT, Binaryen.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
