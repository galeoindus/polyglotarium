# CoffeeScript

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm (functional and prototype/class-based) on top of JavaScript; dynamically typed, no type checker anywhere in the toolchain |
| Runtime or VM | None of its own — it compiles to JavaScript and runs on V8, SpiderMonkey or any browser engine; the compiled JS is the program |
| Package and build tool | npm for packages; `coffee -c` for compilation, wired into npm scripts or a bundler (`coffee-loader` for webpack, `coffeeify` for browserify) |
| Test runner | Mocha with `--require coffeescript/register`; anything else needs a transform or a compile step first |
| Linter | `coffeelint` (CLI, `coffeelint.json`), plus ESLint on the compiled JavaScript |
| Formatter | None in practice — no Prettier parser; `coffeelint` rules and indentation convention stand in |
| Debugger | Node inspector with source maps: `coffee --nodejs --inspect-brk`, or `node --inspect-brk` on the compiled JS |
| Profiler | Node's own — `node --cpu-prof` / `--prof` on the compiled output; CoffeeScript adds no profiler |

## Snapshot

CoffeeScript is dynamically typed and the compiler checks syntax only: a misspelled variable in an assignment silently creates a new one, and the mistake surfaces as `undefined` three functions later. Every `=`-assigned name is hoisted to the top of its enclosing function scope, which is JavaScript's `var` model dressed up, so a name declared inside an `if` is visible outside it. Memory and concurrency are entirely the host's: garbage-collected objects, closures that keep their captured scope alive, and a single-threaded event loop — CoffeeScript 2 emits `async`/`await` into the generated JavaScript, so concurrency is whatever Node or the browser gives you and nothing more. `coffee` either runs a `.coffee` file directly through its require hook or compiles it to `.js` with `-c`; production normally ships the compiled output, optionally passed through Babel with `--transpile`. Version 2 compiles to modern JavaScript (real `class`, arrow functions, destructuring) while 1.x generated ES5 with helper functions; today the language is maintenance-mode code — older Node services, Ember/Backbone-era front-ends, build scripts and Cakefiles — and new work almost always goes to modern JavaScript or TypeScript.

## Project structure

```
project/
  src/                        " .coffee sources; the only place you edit
    index.coffee              " package entry: module.exports = require './app'
    app.coffee                " wiring: build the object graph, start the server
    lib/                      " internal modules, imported with relative paths
      http-client.coffee
      parse-config.coffee
  lib/                        " compiled .js output — generated, gitignored, never edited
  test/
    app-test.coffee           " Mocha specs; run through coffeescript/register
  cakefile                    " optional Cakefile: tasks, run with `cake build`
  coffeelint.json             " lint rules; generate with `coffeelint --makeconfig`
  package.json                " "main": "lib/index.js", build and test scripts
  .babelrc                    " only if you use --transpile; preset-env config
```

Two misplacements that cost real time: editing a file in `lib/` (it is compiled output and the next build overwrites it — the source is in `src/`), and committing compiled JavaScript next to the source so the two drift apart and the deployed code no longer matches the repository. Keep one rule: `src/` is hand-written, `lib/` is generated and gitignored, and `package.json` points at `lib/`.

## Toolchain

```bash
# Install
npm install --global coffeescript        # provides the `coffee` command
npm install --save-dev coffeescript      # project-local, use npx coffee

# Run and compile
coffee src/app.coffee                    # run directly through the require hook
coffee -c -o lib src                     # compile the whole tree into lib/
coffee -c -m -o lib src                  # same, with .js.map files and sourceMappingURL
coffee -w -c -m -o lib src               # watch and recompile
coffee -p src/app.coffee                 # print the generated JavaScript to stdout
coffee -b -c -o lib src                  # no top-level IIFE wrapper (libraries only)
coffee -e 'console.log n for n in [1..3]' # evaluate a snippet
coffee -i                                # interactive REPL

# Transpile the modern output for older runtimes
npm install --save-dev @babel/core @babel/preset-env
echo '{ "presets": ["@babel/env"] }' > .babelrc
coffee -c -t -M -o lib src

# Inspect the compiler itself when the output surprises you
coffee --tokens src/app.coffee            # lexer stream
coffee -n src/app.coffee                  # parse tree
coffee --ast src/app.coffee               # AST
```

```bash
# Test, lint, debug, profile
npx mocha --require coffeescript/register 'test/**/*.coffee'
npx coffeelint -f coffeelint.json src
npx coffeelint --makeconfig > coffeelint.json
npx eslint lib                            # lint the generated JS as well

coffee --nodejs --inspect-brk src/app.coffee     # break on first line, then open chrome://inspect
node --inspect-brk lib/app.js                    # same, with -m maps for source positions
node --cpu-prof lib/app.js                       # writes a .cpuprofile for Chrome DevTools
node --prof lib/app.js && node --prof-process isolate-*.log
```

```json
{
  "main": "lib/index.js",
  "scripts": {
    "build": "coffee -c -m -o lib src",
    "watch": "coffee -w -c -m -o lib src",
    "test": "mocha --require coffeescript/register 'test/**/*.coffee'",
    "lint": "coffeelint -f coffeelint.json src",
    "prepare": "npm run build"
  }
}
```

There is no type-check step, because there is no type system. The nearest substitute is to compile and then check the JavaScript: `coffee -c -o lib src && npx tsc --allowJs --checkJs --noEmit lib/*.js` will at least honour JSDoc annotations, and it is the only way to get a machine-checked signature in this stack.

## Idioms that matter

- Write `is` / `isnt`, never `==` / `!=`. They compile to `===` / `!==`; the symbolic forms compile to coercing comparison and will bite on `0`, `''` and `null`.
- Remember that `in` tests array membership and `of` iterates object keys. `x in list` compiles to an `indexOf` call, and `for k, v of obj` compiles to `for...in` — add `own` (`for own k, v of obj`) to get the `hasOwnProperty` guard.
- Expect an implicit return from every function. If the last statement is a comprehension you return an array; if it is `console.log` you return `undefined`. Write `return` explicitly wherever the value is part of the contract.
- Bind `this` deliberately: `=>` captures the outer `this`, `->` does not. A callback handed to a library is almost always `=>`.
- Use `do (x) ->` when a closure is created inside a loop. Without it every closure shares the final loop value, because the loop variable lives in the function scope.
- Prefer `?` and `?=` for null-or-undefined handling: `a ? b` falls back only for `null`/`undefined`, while `a || b` also falls back for `0`, `''` and `false`. Choose by intent, and know which one you chose.
- Keep object-literal braces explicit at the end of a call. `f a, b: 1` passes one object; `f a, {b: 1}` documents that you meant it, and the implicit form silently absorbs the next argument.
- `switch` does not fall through, and `when a, b` means "a or b". Porting a JavaScript `case` with a deliberate fallthrough changes behaviour without any error.
- Only double-quoted strings interpolate. `"#{name}"` works, `'#{name}'` is literal text — a bug that reads as a rendering problem.
- Destructure with defaults (`{name = 'anon', id} = user`) instead of three `?` guards. Defaults apply for `undefined` only, not for `null`.
- Reach for `class` and `super` rather than prototype surgery, but remember 2.x emits a real ES class: no `arguments` inside `=>`, and methods are non-enumerable.
- Treat `--bare` as a deliberate decision. Without the IIFE wrapper every top-level name becomes a global, which is fine for a script and wrong for a library.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Implicit return leaking internals | an API response contains a helper object, or a function returns `undefined` where a value was expected | explicit `return` in every function whose value is used |
| `->` where `=>` was needed | `this` is the global object or `undefined` inside the callback | `=>` for anything passed as a callback |
| Loop closure capturing one variable | every handler sees the last item | wrap the body in `do (item) ->` |
| Typo'd variable name in an assignment | no error; a new variable is created and the original stays `undefined` | `coffeelint` (`no_undefined_variables`) plus testing the compiled JS |
| `of` and `in` swapped | `for x of array` yields `"0"`, `"1"` instead of values | `for x in array` for values, `for k, v of object` for keys |
| `?` used as if it were `||` | `0` and `''` survive where a default was intended | `||` for falsy fallback, `?` for null-only fallback |
| Assignment inside a condition | `if x = getValue()` assigns and always passes | `if x is getValue()`; coffeelint's `no_implicit_braces`/`no_unnecessary_double_quotes` neighbours help, but check for `=` |
| Implicit object at the end of a call | the last two arguments collapse into one object | braces around the object literal |
| Mutating an array inside its own comprehension | skipped elements, wrong length | build a new array, or iterate a copy |
| `return` inside a comprehension used as a value | the compiler rejects it: "cannot use a pure statement in an expression" | assign inside the loop and return after it |
| `switch` written with JavaScript fallthrough in mind | the second `when` never runs | one `when` per case; combine with commas only when the branches are identical |
| Indentation that looks aligned but is not | "unexpected INDENT" or a block that belongs to the wrong statement | configure the editor to render whitespace; never mix tabs and spaces |
| Destructuring default applied where `null` was passed | the field stays `null`, not the default | `{name} = user; name ?= 'anon'` |
| Compiled output shipped without source maps | stack traces point at generated lines | `-m` in the build, and keep the `.js.map` next to the `.js` |
| `--bare` used for a library | top-level names leak into the global scope and collide | drop `-b` for libraries, keep it for scripts |
| `arguments` used inside a `=>` | ReferenceError or `undefined` — arrow functions have no `arguments` | use a splat parameter: `(args...) ->` |
| `.coffee` required without the register hook | `SyntaxError: Invalid or unexpected token` at require time | `require('coffeescript/register')` first, or compile before running |
| `in` membership test in a hot loop | O(n) `indexOf` per iteration | an object or `Set` keyed lookup |

## Debugging

You debug the JavaScript, so the first job is making the mapping honest. Compile with `-m` (or `-M` for an inline map) so the generated file carries a `sourceMappingURL`; without it every stack frame points at `lib/*.js` and the line numbers in a bug report are useless. Then run under the Node inspector — `coffee --nodejs --inspect-brk src/app.coffee` to break on the first line of the CoffeeScript, or `node --inspect-brk lib/app.js` if you ship compiled output — and open `chrome://inspect` to get breakpoints, stepping and scope inspection on the original source.

Read the compiled output whenever behaviour and source disagree. `coffee -p src/file.coffee` prints the JavaScript for one file; that is the program. Nine times out of ten the surprise is an implicit return, a `this` binding, or a variable hoisted further than the author expected, and all three are visible in the output in under a minute.

```bash
# 1. Compile with maps and read the generated JS for the suspect function
coffee -c -m -o lib src && coffee -p src/app.coffee | sed -n '1,80p'

# 2. Break on entry, then step the original source in DevTools
coffee --nodejs --inspect-brk src/app.coffee

# 3. Ask the parser what it actually built
coffee -n src/app.coffee

# 4. Reproduce a single expression without the app
coffee -e 'f = (x) -> x * 2; console.log f 3'

# 5. Diff the two compilation modes when globals behave oddly
coffee -p src/app.coffee | diff - <(coffee -b -p src/app.coffee)
```

The three tells: a stack trace pointing into `lib/` with line numbers that do not match the source means the maps are missing or stale; `TypeError: undefined is not a function` at a call site whose argument came from a function ending in a comprehension means an implicit return produced an array; a variable that "should be local" being shared between calls means it was assigned at the wrong scope level and hoisted, or captured by a closure created in a loop.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `SyntaxError: unexpected INDENT` | a block is indented where the grammar expects a continuation | check the line above; the block opener is missing or the indent is one space off |
| `SyntaxError: unexpected OUTDENT` | a block ended early — usually a blank line inside a block or mixed tabs | make indentation uniform and remove the stray blank line |
| `error: unexpected end of input` | an unclosed block, bracket or string | balance brackets; check that the last block actually has a body |
| `error: cannot use a pure statement in an expression` | `return`, `break` or `continue` used where a value is required (a comprehension used as an expression) | restructure: assign inside the loop, return after it |
| `error: reserved word 'function'` | JavaScript syntax in a CoffeeScript file | use `->`; `function` is not a CoffeeScript keyword |
| `SyntaxError: unmatched OUTDENT` | indentation is inconsistent across the file | convert tabs to spaces, then re-indent the block |
| `ReferenceError: x is not defined` | reading a name that was never assigned anywhere in scope | check the spelling against the assignment; a typo in the *assignment* creates a new variable silently, a typo in a *read* throws |
| `TypeError: Cannot read properties of undefined (reading 'x')` | the object is `undefined`, not the property | find the upstream producer — usually an implicit return or an unguarded `?` chain |
| `TypeError: x is not a function` | the name holds a value, not a function; often a missing `module.exports` or a bad import path | print the value; check `require` paths and exports |
| `Error: Cannot find module 'coffeescript/register'` | the register hook is missing, or the project is on CoffeeScript 1.x where the path is `coffee-script/register` | install `coffeescript` and match the path to the installed major version |
| `SyntaxError: Invalid or unexpected token` on a `.coffee` file | Node parsed CoffeeScript as JavaScript | register the hook, or run the compiled file |
| `SyntaxError: Cannot use import statement outside a module` | 2.x emitted ESM and the runtime is in CommonJS mode | set `"type": "module"`, or transpile with `--transpile` to the target |
| `error: Line exceeds maximum allowed length` (coffeelint) | lint rule, not a compiler error | fix the line, or set the rule's level in `coffeelint.json` |
| `Warning: ... is not defined` from coffeelint | an undefined variable was referenced | almost always a genuine typo — treat as an error |

## Performance

The cost is in the generated JavaScript, so profile that: `node --cpu-prof` (or `--prof` plus `--prof-process`) and read the flame graph against the compiled file. Three things dominate in CoffeeScript codebases: closures allocated per iteration, `indexOf`-based membership tests, and array copies created by splats and comprehensions — all of which look like syntax and behave like allocation.

Wins, in order:

1. Use plain loops in hot paths. `for i in [0...n]` compiles to an index loop; `forEach`/`map` allocate a closure per call, and a comprehension allocates a result array you may not need.
2. Replace `in` membership tests with an object or `Set` lookup. Every `x in list` is a linear `indexOf`.
3. Avoid splats in hot functions: `(args...) ->` compiles to a `slice` of `arguments` on every call.
4. Hoist property lookups out of loops (`len = list.length`, `handler = obj.handler`) instead of re-reading them per iteration.
5. Build large strings with an array and `join`, not with `+=` on an interpolated string, when the loop is long.
6. Avoid `do`-wrapped closures inside big loops; each one is an allocation and a scope.
7. If the code is CPU-bound, compile and hand the hot module to plain JavaScript or TypeScript — the CoffeeScript layer adds nothing at runtime, so there is no reason to keep fighting it.

The optimisation that is usually a waste of time: rewriting CoffeeScript syntax for speed. The compiler output is what V8 sees, most "syntax-level" tricks vanish after inlining, and time spent choosing `unless` over `if not` or reordering `is` comparisons buys nothing measurable. The other waste is transpiling with `--transpile` for a modern Node "for compatibility" — it only adds build time and moves the line numbers in your stack traces.

## Security

- Implicit returns leaking data: a function whose last expression is an internal object or a config structure returns it, and it lands in an API response or a log. Fix: explicit `return` in every handler that serialises its result, and shape responses explicitly.
- String interpolation into `eval`, `Function`, or `child_process.exec`. Interpolation is so convenient in CoffeeScript that shell commands get built from request data. Fix: `execFile` with an argument array, never `exec` with a template string, and no `eval` on anything derived from input.
- `--bare` builds exposing internals: without the IIFE, every top-level name is a global that any other script on the page can read or overwrite. Fix: compile libraries without `-b`, and never ship a bare build of code that holds state or secrets.
- Prototype pollution through `for k, v of userObject` without `own`: the loop walks inherited keys, so a payload with a `__proto__` or `constructor` key can write into shared prototypes when you copy fields. Fix: `for own k, v of obj`, and build the target with `Object.create(null)` when it is a lookup map.
- Regular expressions built by interpolating input into `///...///`: a crafted value becomes part of the pattern (unexpected matches) or triggers catastrophic backtracking (ReDoS). Fix: never interpolate into a pattern; validate the value first, or use `RegExp.escape`-style escaping.
- Secrets in the compiled output: `lib/*.js` is committed or shipped, and a key interpolated into a string at compile time ends up in the artefact. Fix: read secrets from the environment at runtime, and add `lib/` to `.gitignore`.
- Source maps published to production with `-m`: the `.js.map` reproduces your original source, comments and all, for anyone who opens DevTools. Fix: ship maps only to an error tracker, or use `-M` with a private upload step, not public files.
- `?.` masking a missing authorisation check: a safe-navigation chain silently skips the branch that was supposed to deny access. Fix: make the denial explicit (`throw` or `return forbidden`) rather than relying on a chain to short-circuit.

## Review checklist

1. Every function whose value is consumed has an explicit `return`.
2. `is`/`isnt` throughout; no `==`/`!=` in the diff.
3. Every callback is `=>` unless `this` is provably unused; no `arguments` inside a `=>`.
4. Closures created in loops are wrapped in `do (x) ->`.
5. `for...in`/`of` choices are correct: values vs keys, and `own` wherever an object comes from outside.
6. `?` and `||` are used deliberately; no default that silently drops `0` or `''`.
7. Assignment inside a condition (`if x = ...`) does not appear.
8. `lib/` is generated and gitignored; `package.json` `main` points at compiled output; the build script regenerates it.
9. Build produces source maps, and release does not publish them publicly.
10. No interpolation into `eval`, `Function`, `exec`, or a regex pattern.
11. `coffeelint` passes on the source, and ESLint passes on the compiled JavaScript.
12. No secrets, tokens or environment-specific hosts in the source or the compiled output.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://coffeescript.org/](https://coffeescript.org/)
