# CoffeeScript

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm (functional, prototype/class-based) over JavaScript; dynamically typed, and no type checker exists anywhere in the toolchain |
| Runtime or VM | None of its own. It compiles to JavaScript and runs on V8, SpiderMonkey, JavaScriptCore or any browser engine; the compiled JS *is* the program |
| Package and build tool | npm for packages; `coffee -c` for compilation, driven from npm scripts or a bundler (`coffee-loader` for webpack, `coffeeify` for browserify, Sprockets for the Rails asset pipeline) |
| Test runner | Mocha with `--require coffeescript/register`; anything else needs a register hook or a compile step first |
| Linter | `coffeelint` (CLI, `coffeelint.json`), plus ESLint run over the *compiled* JavaScript for the checks coffeelint cannot do |
| Formatter | None. No Prettier parser ships for `.coffee`; `coffeelint` rules plus a 2-space indentation convention stand in |
| Debugger | Node inspector with source maps: `coffee --nodejs --inspect-brk`, or `node --inspect-brk` on the compiled JS, then `chrome://inspect` |
| Profiler | Node's own: `node --cpu-prof`, or `--prof` plus `--prof-process`, run against the compiled output |
| Release cadence | Irregular and maintenance-only; 2.7.0 (2022) was the last release at the time of writing — check the current release before pinning |
| Where it is used | Legacy Node services, Ember/Backbone-era front ends, Rails asset pipelines from the Sprockets era, Cakefiles and build scripts, and the Atom editor codebase |
| First release | 2009 (Jeremy Ashkenas); 1.0 in December 2010; 2.0 in September 2017 |
| Null / absence model | `null` and `undefined` are both live, and `?` is the only operator that distinguishes them from other falsy values |
| File extensions | `.coffee` for source, `.litcoffee` or `.coffee.md` for Literate CoffeeScript, `.js` for output |

## Snapshot

CoffeeScript is a small language that compiles to JavaScript. Every claim about its behaviour is really a claim about the JavaScript it emits, so the two things worth keeping in your head are the emitted shape and the fact that nothing in the pipeline checks types.

The compiler checks syntax and nothing else. A misspelled name on the left of `=` silently creates a new variable; the mistake surfaces as `undefined` three functions later, or as a `ReferenceError` if the typo was on the right. Every assigned name is hoisted to the top of its enclosing function — CoffeeScript 2 still emits `var`, not `let`/`const` — so a name first assigned inside an `if` is visible outside it, and closures created in a loop share one binding. That last one is the most common CoffeeScript bug in code older than about 2016, and `do (x) ->` is the whole fix.

Memory and concurrency belong to the host. Objects are garbage collected by V8 or SpiderMonkey, closures keep their captured scope alive, and execution is a single-threaded event loop. CoffeeScript 2 emits `async`/`await` into the generated JavaScript, so concurrency is exactly what Node or the browser offers: promises, timers, I/O callbacks, and worker threads if you ask for them explicitly.

You run a `.coffee` file directly through the register hook (`coffee file.coffee`) or compile it to `.js` with `-c`. Production normally ships compiled output, optionally passed through Babel with `--transpile` for an older target. CoffeeScript 2 emits modern JavaScript — real `class`, arrow functions, destructuring, `async` — while 1.x emitted ES5 with `__indexOf` and `__extends` helpers at the top of every file. That difference is why the npm package was renamed from `coffee-script` to `coffeescript` at 2.0, and why the register path changed with it.

Treat the language as frozen. New work in this ecosystem goes to modern JavaScript or TypeScript; CoffeeScript's remaining value is reading and maintaining code that already exists, and migrating it out deliberately. The migration tool is `decaffeinate`, and it is good enough that a large CoffeeScript codebase is a solvable problem rather than a permanent tax.

Two more facts belong in the snapshot because they decide how you read everything else. First, CoffeeScript 2 still emits `var` for its own bindings even though it emits ES2015 for everything else — `class`, arrow functions, `async`, destructuring. The output is a hybrid, so "it targets modern JavaScript" is true of the constructs and false of the scoping. Second, there is no runtime: `coffeescript` is a compiler and a register hook, nothing else. Nothing ships to production except the `.js` your build produced, which means the dependency can be a devDependency and the compiled artefact is the only thing that needs auditing.

The practical consequence of both: your debugging model is "read the generated JavaScript", and your dependency model is "the compiler is a build tool". Everything in this reference follows from those two sentences.

## History and versions

- 2009: Jeremy Ashkenas publishes CoffeeScript as a Ruby-ish alternative to JavaScript's syntax. The initial pitch was "it's just JavaScript", and that has stayed true.
- December 2010: 1.0. Classes, comprehensions, `->`, the existential operator — the language people recognise.
- 1.6 (2013): source maps, which is what made the language debuggable at all.
- 1.12.7 (2017): the last 1.x release, and the last version published under the npm name `coffee-script`. That package is now deprecated on npm and prints a warning on install.
- September 2017: 2.0. New npm name `coffeescript`, ES2015+ output, `async`/`await`, real classes, destructuring, object spread. The compiler's own source moved to the new syntax.
- 2.5.0 (2020): support for `import`/`export` statements, so a `.coffee` file can be an ES module rather than only a CommonJS one.
- 2.7.0 (2022): the most recent release at the time of writing. Since then the repository has been quiet — check the release notes before assuming anything newer exists.

Two version boundaries cause most of the confusion in the wild: `coffee-script/register` versus `coffeescript/register` (1.x versus 2.x path), and ES5 output versus ES2015+ output (which decides whether `--transpile` is needed for your Node version). Record both in any migration plan.

## Language tour

Everything is an expression. `if`, `switch`, `try` and loops all produce values, which is why implicit return works and why `x = if a then 1 else 2` is idiomatic.

```coffee
# assignment and interpolation — double quotes only
name = 'world'
greeting = "hello #{name}"
literal = 'not #{interpolated}'

# functions: -> is a plain function, => binds this
double = (x) -> x * 2
add = (a, b = 0) -> a + b

# ranges: .. inclusive, ... exclusive
small = [1..5]        # [1, 2, 3, 4, 5]
count = [0...5]       # [0, 1, 2, 3, 4]

# comprehensions with a filter
evens = (n for n in small when n % 2 is 0)

# destructuring, with defaults that apply to undefined only
{title, body = '(empty)', tags = []} = post
[first, rest...] = list

# existential operator
port = config.port ? 8080          # null or undefined -> 8080
config.port ?= 8080                # assign only if null/undefined
user?.address?.city                # short-circuits the whole chain

# switch is an expression, does not fall through, and takes lists
label = switch status
  when 'ok', 'fine' then 'green'
  when 'warn' then 'amber'
  else 'red'

# classes
class Animal
  constructor: (@name) ->
  speak: -> "#{@name} makes a sound"
  @create: (name) -> new Animal name     # static

class Dog extends Animal
  speak: -> "#{@name} barks"             # super() available

# heregex: whitespace and #-comments are ignored inside ///
DATE = ///
  ^ \s*
  (\d{4}) - (\d{2})
  \s* $
///
```

Loops come in two spellings that are easy to confuse: `in` iterates values of an array, `of` iterates keys of an object.

```coffee
for item in list
  handle item

for item, index in list
  handle index, item

for key, value of config
  handle key, value

for own key, value of config       # adds the hasOwnProperty guard
  handle key, value

count = 0
count += 1 while count < 10        # postfix form; `until` is the negation

loop                               # while true
  break if done()
```

Comments are `#` to end of line and `###` for a block that survives into the output. Note the asymmetry: `#` comments are stripped from the compiled JavaScript, `###` comments are emitted as `/* */`.

## Project structure

```text
project/
  src/                        " .coffee sources; the only place you edit
    index.coffee              " package entry: module.exports = require './app'
    app.coffee                " wiring: build the object graph, start the server
    lib/                      " internal modules, imported with relative paths
      http-client.coffee
      parse-config.coffee
      errors.coffee
  lib/                        " compiled .js output — generated, gitignored, never edited
  test/
    app-test.coffee           " Mocha specs; run through coffeescript/register
    fixtures/
      config.json
  Cakefile                    " optional task file, run with `cake build`
  coffeelint.json             " lint rules; generate with `coffeelint --makeconfig`
  package.json                " "main": "lib/index.js", build and test scripts
  .babelrc                    " only if you use --transpile; preset-env config
  .gitignore                  " lib/ and node_modules/
```

Two misplacements cost real time. Editing a file in `lib/` — it is compiled output, and the next build overwrites it, while the source sits in `src/` unchanged. And committing compiled JavaScript next to the source so the two drift apart and the deployed code no longer matches the repository. Keep one rule: `src/` is hand-written, `lib/` is generated and gitignored, `package.json` points at `lib/`.

## Toolchain

```bash
# Install
npm install --global coffeescript        # provides the `coffee` command
npm install --save-dev coffeescript      # project-local, use npx coffee

# Run and compile
coffee src/app.coffee                    # run directly through the register hook
coffee -c -o lib src                     # compile the whole tree into lib/
coffee -c -m -o lib src                  # same, with .js.map files and sourceMappingURL
coffee -M -c -o lib src                  # inline map instead of a sidecar .js.map
coffee -w -c -m -o lib src               # watch and recompile
coffee -p src/app.coffee                 # print the generated JavaScript to stdout
coffee -b -c -o lib src                  # no top-level IIFE wrapper (scripts only)
coffee -e 'console.log n for n in [1..3]' # evaluate a snippet
coffee -i                                # interactive REPL
coffee -l doc.litcoffee                  # Literate CoffeeScript
```

```bash
# Transpile the modern output for an older runtime
npm install --save-dev @babel/core @babel/preset-env
echo '{ "presets": ["@babel/env"] }' > .babelrc
coffee -c -t -M -o lib src

# Inspect the compiler itself when the output surprises you
coffee --tokens src/app.coffee            # lexer stream
coffee -n src/app.coffee                  # parse tree
coffee --ast src/app.coffee               # AST
coffee --help                             # the authoritative flag list for your version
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
  },
  "devDependencies": {
    "coffeescript": "^2.7.0",
    "coffeelint": "^2.1.0",
    "mocha": "^10.0.0"
  }
}
```

There is no type-check step, because there is no type system. The nearest substitute is to compile and then check the JavaScript: `coffee -c -o lib src && npx tsc --allowJs --checkJs --noEmit lib/*.js` will honour JSDoc annotations, and it is the only way to get a machine-checked signature in this stack. It is imperfect — the compiler's variable renaming and IIFE wrapping can confuse inference — but it catches the misspelled-property class of bug that nothing else will.

A Cakefile is the in-repo task runner, and it is worth keeping in a legacy project because it is one file with no dependencies:

```coffee
# Cakefile
{exec} = require 'child_process'

task 'build', 'compile src into lib', ->
  exec 'coffee -c -m -o lib src', (err, stdout, stderr) ->
    throw err if err
    console.log stdout

task 'test', 'run the suite', ->
  exec "mocha --require coffeescript/register 'test/**/*.coffee'", (err, stdout) ->
    console.log stdout
    process.exit 1 if err
```

Run `cake build`, or `cake` alone to list the tasks.

### Compiler flags that change behaviour

Most flags affect where output lands. These change what the output *is*, and they are the ones worth knowing:

| Flag | Effect | When it bites |
|---|---|---|
| `-b`, `--bare` | drops the top-level `(function(){ ... }).call(this)` wrapper | a library built bare leaks every top-level name into the global object |
| `-t`, `--transpile` | pipes output through Babel using `.babelrc` | needs `@babel/core` installed; moves stack-trace line numbers |
| `-m`, `--map` | writes a sidecar `.js.map` and a `sourceMappingURL` comment | without it, stack traces point at generated lines |
| `-M`, `--inline-map` | embeds the map in the `.js` file | the map ships with the artefact, source included |
| `-l`, `--literate` | treats the input as Literate CoffeeScript | only needed for extensions other than `.litcoffee`/`.coffee.md` |
| `-e`, `--eval` | compiles and runs a string | the fastest way to check what one expression does |
| `-p`, `--print` | compiles to stdout, does not write | the debugging tool, not a build tool |
| `--nodejs` | forwards the rest of the argv to `node` | `coffee --nodejs --inspect-brk f.coffee` |
| `-n`, `--nodes` | prints the parse tree | when the grammar rejects something that looks legal |
| `--tokens` | prints the lexer stream | indentation bugs live here |

`coffee --help` is the authority for your installed version; the flag set has been stable since 2.x but the wording of each flag has not.

### Pinning the compiler

`coffeescript` is a devDependency, so pin it in `package.json` with a caret and commit the lockfile. Two things then need to agree with the installed major version:

1. The register path — `require 'coffeescript/register'` for 2.x, `require 'coffee-script/register'` for 1.x. A project that moved to 2.x but kept the old path in a Mocha config fails at startup with `Cannot find module 'coffee-script/register'`.
2. The `engines` field. CoffeeScript 2.7 requires Node 6 or newer, but if you build with `--transpile` the *output* is what the deployed runtime must support, so the Babel preset decides, not the compiler.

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

## Common tasks, with code

### Read, validate and default a config file

This is the shape most small CoffeeScript modules take: a pure function per concern, a thin wrapper that touches the filesystem, and errors thrown with a message that names the offending field.

```coffee
# src/lib/parse-config.coffee
fs = require 'fs'

DEFAULTS =
  host: '127.0.0.1'
  port: 8080
  workers: 1
  logLevel: 'info'

validate = (raw) ->
  throw new Error 'config must be an object' unless typeof raw is 'object' and raw isnt null

  config =
    host:     raw.host ? DEFAULTS.host
    port:     raw.port ? DEFAULTS.port
    workers:  raw.workers ? DEFAULTS.workers
    logLevel: raw.logLevel ? DEFAULTS.logLevel

  unless typeof config.port is 'number' and 1 <= config.port <= 65535
    throw new Error "port out of range: #{config.port}"
  unless config.workers >= 1
    throw new Error "workers must be >= 1, got #{config.workers}"
  unless config.logLevel in ['debug', 'info', 'warn', 'error']
    throw new Error "unknown logLevel: #{config.logLevel}"

  config

load = (path) ->
  text = fs.readFileSync path, 'utf8'
  try
    validate JSON.parse text
  catch err
    throw new Error "invalid config at #{path}: #{err.message}"

module.exports = {load, validate, DEFAULTS}
```

Note the chained comparison `1 <= config.port <= 65535`: CoffeeScript expands it to `1 <= port && port <= 65535` with the middle operand evaluated once. That is one of the few places where the syntax saves a real bug.

### Fan out over URLs with `await`

```coffee
# src/lib/http-client.coffee
https = require 'https'

getJson = (url) ->
  new Promise (resolve, reject) ->
    https.get url, (res) ->
      return reject new Error "HTTP #{res.statusCode} for #{url}" unless res.statusCode is 200
      chunks = []
      res.on 'data', (chunk) -> chunks.push chunk
      res.on 'end', ->
        try
          resolve JSON.parse Buffer.concat(chunks).toString 'utf8'
        catch err
          reject new Error "bad JSON from #{url}: #{err.message}"
    .on 'error', reject

fetchAll = (urls) ->
  results = []
  for url in urls
    results.push await getJson url
  results

module.exports = {getJson, fetchAll}
```

`fetchAll` written with `await` compiles to an `async` function in CoffeeScript 2; in a 1.x codebase the same shape needs `yield` inside a `coffee-script` generator wrapper, which is why 1.x async code is usually a pyramid of callbacks. The idiom to prefer in either version is one awaited call per loop iteration with a `try`/`catch` around the whole block, rather than a per-item catch that hides which item failed.

## Testing and CI

Mocha is the default because it needs only a register hook. `coffeescript/register` installs a `require` extension for `.coffee`, so the test files themselves can be CoffeeScript and `require '../src/lib/parse-config'` resolves the source directly — no build step before the tests.

```coffee
# test/parse-config-test.coffee
assert = require 'assert'
{validate} = require '../src/lib/parse-config'

describe 'validate', ->
  it 'applies defaults for missing keys', ->
    config = validate {}
    assert.equal config.host, '127.0.0.1'
    assert.equal config.port, 8080

  it 'keeps an explicit zero worker count from being defaulted', ->
    assert.throws (-> validate {workers: 0}), /workers must be >= 1/

  it 'rejects a port above the range', ->
    assert.throws (-> validate {port: 70000}), /port out of range: 70000/

  it 'rejects an unknown log level', ->
    assert.throws (-> validate {logLevel: 'verbose'}), /unknown logLevel/
```

The second test is the one that matters: `workers: 0` is falsy, so a `raw.workers || DEFAULTS.workers` implementation would silently turn it into `1` and pass a test that only checked the default. Writing the failing case first is how you catch a `||` that should have been `?`.

```yaml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        node: ['18', '20', '22']
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: ${{ matrix.node }}
          cache: npm
      - run: npm ci
      - run: npm run lint
      - run: npm run build
      - run: npm test
      - run: npx eslint lib
```

`npx eslint lib` is the closest thing to a type check the stack offers: ESLint's `no-undef`, `no-unused-vars` and `no-dupe-keys` run on real JavaScript with real scope analysis, and they catch the typo-in-an-assignment bug that coffeelint cannot see. Turn them on for the compiled output and treat failures as errors.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Implicit return leaking internals | an API response contains a helper object, or a function returns `undefined` where a value was expected | explicit `return` in every function whose value is used |
| `->` where `=>` was needed | `this` is the global object or `undefined` inside the callback | `=>` for anything passed as a callback |
| Loop closure capturing one variable | every handler sees the last item | wrap the body in `do (item) ->` |
| Typo'd variable name in an assignment | no error; a new variable is created and the original stays `undefined` | ESLint `no-undef` on the compiled JS; review the diff for new names |
| `of` and `in` swapped | `for x of array` yields `"0"`, `"1"` instead of values | `for x in array` for values, `for k, v of object` for keys |
| `?` used as if it were `\|\|` | `0` and `''` survive where a default was intended | `\|\|` for falsy fallback, `?` for null-only fallback |
| Assignment inside a condition | `if x = getValue()` assigns and always passes | `if x is getValue()`; scan the diff for `=` in a condition |
| Implicit object at the end of a call | the last two arguments collapse into one object | braces around the object literal |
| `return` inside a comprehension used as a value | the compiler rejects it: "cannot use a pure statement in an expression" | assign inside the loop and return after it |
| Indentation that looks aligned but is not | "unexpected INDENT" or a block that belongs to the wrong statement | configure the editor to render whitespace; never mix tabs and spaces |
| Destructuring default applied where `null` was passed | the field stays `null`, not the default | `{name} = user; name ?= 'anon'` |
| Compiled output shipped without source maps | stack traces point at generated lines | `-m` in the build, and keep the `.js.map` next to the `.js` |
| `--bare` used for a library | top-level names leak into the global scope and collide | drop `-b` for libraries, keep it for scripts |
| `arguments` used inside a `=>` | ReferenceError or `undefined` — arrow functions have no `arguments` | use a splat parameter: `(args...) ->` |
| `.coffee` required without the register hook | `SyntaxError: Invalid or unexpected token` at require time | `require('coffeescript/register')` first, or compile before running |
| `in` membership test in a hot loop | O(n) `indexOf` per iteration | an object or `Set` keyed lookup |
| `for` as the last statement of a function | the function returns an array of the loop body's values, and it ends up in a response | assign the loop result to a name, or add an explicit `return` |
| `--transpile` output run under a mismatched Babel target | modern syntax in the artefact, or helpers that are not there | align `.babelrc` `targets` with the deployed runtime, and test the compiled file |
| Two CoffeeScript majors in one dependency tree | a class from a 1.x module cannot be extended by a 2.x module; `instanceof` fails across the boundary | dedupe with `npm ls coffeescript`, pin one major, rebuild |
| `unless ... else` | legal, and reads backwards to every reviewer | rewrite as `if ... else` with the branches swapped |
| A `###` block comment left in a build | the comment is emitted into the `.js` and ships | use `#` for anything that should not reach the artefact |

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

### A worked session

The symptom: an HTTP handler returns `{}` for every request, and the tests pass.

```bash
$ npm test
  12 passing (41ms)

$ curl -s localhost:8080/config
{}
```

1. **Confirm what shipped.** The running code is `lib/`, not `src/`, so read the generated function before reading the source:

```bash
$ coffee -p src/app.coffee | sed -n '/getConfig/,/^  };/p'
```

```js
getConfig = function(req) {
  var config;
  config = load(process.env.CONFIG_PATH || 'config.json');
  config.host;          // <- last expression: returns the string, not the object
};
```

2. **Recognise the shape.** The trailing `config.host;` is an implicit return: the source ended with a bare property read, so the function returns that string. The handler then serialises a string where an object was expected, and `JSON.stringify` of a primitive in an object position yields `{}`.

3. **Check the source line**, which reads innocently:

```coffee
getConfig = (req) ->
  config = load process.env.CONFIG_PATH ? 'config.json'
  config.host         # meant as a sanity check, not a return value
```

4. **Fix it where the bug is** — make the return explicit, and put the sanity check inside an assertion so it cannot become the value:

```coffee
getConfig = (req) ->
  config = load process.env.CONFIG_PATH ? 'config.json'
  throw new Error 'config has no host' unless config.host
  return config
```

5. **Add the regression test that would have caught it**, asserting the type rather than a field:

```coffee
it 'returns the whole config object, not a field', ->
  result = getConfig {}
  assert.equal typeof result, 'object'
  assert.equal result.host, '127.0.0.1'
```

6. **Gate the class of bug in CI**, since no reviewer reliably spots a missing `return` in a 40-line function: ESLint over the compiled output catches the unused expression, and a `no-unused-expressions` rule on `lib/` fails the build.

The general lesson, and it is worth stating plainly: when a value is wrong and the source looks right, print the compiled function. The gap between what the source reads like and what the compiler emitted is where CoffeeScript bugs live, and it is always under a minute away.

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
| `error: unexpected then` | `then` used in a multi-line `if` that already has an indented body | drop the `then`, or keep the whole `if` on one line |
| `SyntaxError: unexpected literal` in a comprehension | a filter clause placed after the value expression instead of after the source | `(f(x) for x in xs when p(x))` — `when` follows the `for` |
| `TypeError: Cannot read properties of null (reading 'x')` | `?` guarded `undefined` and `null`, but a `||` fallback reintroduced `null` | trace which operator produced the value; `?` and `||` differ on `0`, `''` and `false` |
| `ReferenceError: exports is not defined` | 2.x emitted `export` while the runtime is CommonJS, or `--bare` was used in an ESM context | fix the module mode; drop `-b` |
| `Error: Cannot find module './lib/app'` after a clean checkout | `lib/` is gitignored and nothing ran the build | add a `prepare` or `pretest` script that compiles |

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

### Measuring rather than guessing

The honest workflow is four commands, and the first one is not optional:

```bash
# 1. compile the way production does, with symbols where possible
coffee -c -m -o lib src

# 2. find the hot function, not the hot file
node --cpu-prof --cpu-prof-dir=./prof lib/app.js
# open ./prof/*.cpuprofile in chrome://inspect -> Performance -> Load profile

# 3. check whether the cost is allocation rather than CPU
node --trace-gc lib/app.js | head -40

# 4. micro-benchmark one function in isolation, through the register hook
coffee -e '
  f = (n) -> (x for x in [1..n] when x % 2 is 0)
  t = Date.now()
  f 100000 for [1..50]
  console.log Date.now() - t, "ms"
'
```

Reading the profile against the **compiled** file is the point: the frame names in a CPU profile are JavaScript names, and matching them back to source lines needs the `.js.map` that `-m` produced. Without maps you will optimise the wrong function and never know.

The one measurement worth doing before any rewrite: count the allocations. `--trace-gc` printing a scavenge every few hundred milliseconds on a request path that should be allocation-free tells you the problem is object churn — closures, interpolated strings, intermediate arrays — and no amount of loop restructuring fixes that. Replace the allocation first; tune the loop only if the profile still points there afterwards.

## Security

- Implicit returns leaking data: a function whose last expression is an internal object or a config structure returns it, and it lands in an API response or a log. Fix: explicit `return` in every handler that serialises its result, and shape responses explicitly.
- String interpolation into `eval`, `Function`, or `child_process.exec`. Interpolation is so convenient in CoffeeScript that shell commands get built from request data. Fix: `execFile` with an argument array, never `exec` with a template string, and no `eval` on anything derived from input.
- `--bare` builds exposing internals: without the IIFE, every top-level name is a global that any other script on the page can read or overwrite. Fix: compile libraries without `-b`, and never ship a bare build of code that holds state or secrets.
- Prototype pollution through `for k, v of userObject` without `own`: the loop walks inherited keys, so a payload with a `__proto__` or `constructor` key can write into shared prototypes when you copy fields. Fix: `for own k, v of obj`, and build the target with `Object.create(null)` when it is a lookup map.
- Regular expressions built by interpolating input into `///...///`: a crafted value becomes part of the pattern (unexpected matches) or triggers catastrophic backtracking (ReDoS). Fix: never interpolate into a pattern; validate the value first, or escape it explicitly.
- Secrets in the compiled output: `lib/*.js` is committed or shipped, and a key interpolated into a string at compile time ends up in the artefact. Fix: read secrets from the environment at runtime, and add `lib/` to `.gitignore`.
- Source maps published to production with `-m`: the `.js.map` reproduces your original source, comments and all, for anyone who opens DevTools. Fix: ship maps only to an error tracker, or use `-M` with a private upload step, not public files.

## Ecosystem and libraries

The language never had a large standard library because it does not need one — `require 'fs'` gives you Node's. What exists around the compiler:

- `coffeescript` — the compiler itself, and the register hook. The only mandatory dependency.
- `coffeelint` — the linter. Rules live in `coffeelint.json`; `max_line_length`, `indentation`, `no_implicit_braces`, `no_trailing_whitespace` and `space_operators` are the ones worth keeping strict.
- `coffee-loader` (webpack) and `coffeeify` (browserify) — bundler integration, so a build pipeline can consume `.coffee` directly.
- `decaffeinate` — converts CoffeeScript 1.x/2.x source into modern JavaScript. It is the migration path, and it handles the `->`/`=>` and implicit-return rewrites mechanically.
- `bulk-decaffeinate` — runs `decaffeinate` over a tree with lint and test gates per file.
- Sprockets (Rails) shipped a CoffeeScript compiler for years; `sprockets-rails` projects still carry `.coffee` assets in `app/assets/javascripts`.

Editor support is the quiet reason legacy projects get migrated. VS Code and JetBrains both highlight CoffeeScript, but refactoring, go-to-definition across files and type information are weaker than for TypeScript, because there is no language server with a type model to back them.

## Style and conventions

The community style is small and consistent, and it is worth matching exactly in an existing codebase:

- Two spaces per indent, never tabs. No semicolons. No trailing whitespace — coffeelint's `no_trailing_whitespace` is on by default and catches the stray-space-after-a-block bug.
- `camelCase` for variables and functions, `PascalCase` for classes, `SCREAMING_SNAKE` for module-level constants. No leading underscore for privacy — use `@` instance variables and leave the rest to convention.
- One blank line between functions, two between top-level sections. No blank line as the first line of a block (it ends the block in some compiler versions and produces a confusing `unexpected OUTDENT`).
- Prefer early returns over nesting. `return cb err if err` at the top of a function is idiomatic CoffeeScript and reads better than an `if` wrapping the body.
- `unless` for a single negation, `if not` when the negation is long enough that `unless` would be unclear. Never `unless ... else`.
- Put `module.exports` at the bottom, and export a named object rather than reassigning `module.exports` repeatedly.

Two conventions are worth enforcing mechanically rather than by review, because both fail silently:

- **No `then` on a multi-line `if`.** `if x then y` on one line is fine; `if x then` followed by an indented block parses differently from what it looks like. Pick one form per file.
- **Braces on any object literal that is not the only argument.** `f a, b: 1` is one object; `f a, b: 1, c: 2` is one object with two keys; `f a, b: 1, d` is a parse error or a silently different call depending on the compiler version. When in doubt, `f a, {b: 1}`.

`coffeelint.json` that matches the convention above, and that is strict enough to be worth running:

```json
{
  "max_line_length": { "value": 100, "level": "error" },
  "indentation": { "value": 2, "level": "error" },
  "no_tabs": { "level": "error" },
  "no_trailing_whitespace": { "level": "error" },
  "no_implicit_braces": { "level": "warn" },
  "space_operators": { "level": "warn" },
  "no_unnecessary_double_quotes": { "level": "ignore" },
  "cyclomatic_complexity": { "value": 12, "level": "warn" }
}
```

`no_unnecessary_double_quotes` is deliberately off: a double-quoted string with no interpolation is harmless, and turning the rule on produces diffs that mix quote styles in one function for no benefit.

## Where it hurts at scale

The failure modes are structural, not stylistic, and they all trace back to the absence of a type model:

- **Refactoring is textual.** Renaming a method means grepping, because no tool can tell a method call from a property read on a different object. In a 100k-line codebase this is where the time goes.
- **The compiler is not a checker.** `coffee -c` succeeding means the file parses. Treat a green build as evidence of nothing.
- **Tooling decay.** `coffeelint`'s last meaningful release predates modern ESLint; Prettier has no parser, so formatting is manual or nothing; editor language servers are thin. Every year the ecosystem gap widens.
- **Hiring and onboarding.** New engineers read CoffeeScript as JavaScript with punctuation removed, and the two constructs that actually differ — implicit return and `this` binding — are exactly the ones that produce bugs. Budget review time for them.

The honest migration plan, in order: add ESLint over the compiled output and treat its findings as errors; add `decaffeinate` file by file with tests as the gate; convert the leaf modules first (no dependents) so each step is small; and only then move to TypeScript, because doing both at once turns one risky change into two.

## What the compiler emits

Every question about CoffeeScript behaviour is a question about the JavaScript it produces, and the output is small enough to read. `coffee -p file.coffee` prints it. Four shapes account for almost every surprise.

**A function becomes a `var`-declared assignment with an explicit `return`:**

```coffee
square = (x) -> x * x
```

```js
// Generated by CoffeeScript 2.7.0
var square;

square = function(x) {
  return x * x;
};
```

Note `var`, not `const`. The binding is hoisted to the top of the enclosing function, which is why a name first assigned inside an `if` is visible after it, and why a typo on the left of `=` creates a new variable instead of throwing.

**A loop that creates closures shares one binding**, because the loop variable is that same hoisted `var`:

```coffee
handlers = []
for name in ['a', 'b', 'c']
  handlers.push -> console.log name
handlers.forEach (h) -> h()          # prints c, c, c
```

The fix is `do`, which compiles to an immediately-invoked function that takes the current value as a parameter:

```coffee
handlers = []
for name in ['a', 'b', 'c']
  do (name) ->
    handlers.push -> console.log name
```

```js
var handlers, name, _i, _len, _ref;

handlers = [];
_ref = ['a', 'b', 'c'];
for (_i = 0, _len = _ref.length; _i < _len; _i++) {
  name = _ref[_i];
  (function(name) {
    return handlers.push(function() {
      return console.log(name);
    });
  })(name);
}
```

**A comprehension used as a value allocates a result array**, and used as a statement it does not:

```coffee
evens = (n for n in [1..10] when n % 2 is 0)   # allocates and returns an array
for n in [1..10] when n % 2 is 0               # no array, no return value
  console.log n
```

The first compiles to `results = []; ... results.push(n); return results;`. A `for` as the last statement of a function therefore returns an array — the most common accidental leak in the language.

**Existential operators compile to null checks, not truthiness checks:**

| Source | Emitted JavaScript (2.x) |
|---|---|
| `a ? b` | `typeof a !== "undefined" && a !== null ? a : b` |
| `a ?= b` | `if (a == null) { a = b; }` |
| `a?.b` | `a != null ? a.b : void 0` |
| `a or b` | `a \|\| b` |

The `typeof` guard appears only when the name is otherwise undeclared, because reading an undeclared name throws. That is the whole difference between `?` and `||`, visible in one line of output.

Between 1.x and 2.x the emission changed enough to matter when reading old generated files. 1.x emitted ES5 with `__extends`, `__indexOf`, `__hasProp` and `__slice` helpers pasted at the top of every file, `_this = this` for `=>`, and `slice.call(arguments)` for splats. 2.x emits real `class ... extends`, arrow functions, rest parameters and `Array.prototype.indexOf`. A generated file that opens with `// Generated by CoffeeScript 1.12.7` and a wall of `var __hasProp = {}.hasOwnProperty;` is not broken, just old — and the two must not be mixed in one module graph, because a class from one cannot be extended cleanly by the other.

## Migrating to JavaScript

`decaffeinate` is the migration path and it is mechanical enough to trust on leaf modules. It parses the CoffeeScript AST and prints modern JavaScript, preserving comments and adding a suggestion comment where a construct has no exact equivalent.

```coffee
# src/lib/retry.coffee
class Retry
  constructor: (@attempts = 3) ->

  run: (fn) ->
    try
      fn()
    catch err
      throw err if --@attempts is 0
      @run fn
```

```bash
npx decaffeinate --use-js-modules --use-optional-chaining src/lib/retry.coffee
```

```js
// src/lib/retry.js
class Retry {
  constructor(attempts = 3) {
    this.attempts = attempts;
  }

  run(fn) {
    try {
      return fn();
    } catch (err) {
      if (--this.attempts === 0) { throw err; }
      return this.run(fn);
    }
  }
}

export default Retry;
```

The rewrites it performs, and the ones you must check by eye:

| CoffeeScript | JavaScript | Check |
|---|---|---|
| implicit last expression | explicit `return` | a function whose value nobody used now returns something different |
| `a ? b` | `a != null ? a : b` | correct; `a \|\| b` would have been wrong |
| `@name` | `this.name` | fine unless `this` was rebound by a plain `function` |
| `(args...) ->` | `(...args) =>` | rest parameter, not `arguments` |
| `for k, v of obj` | `for (const k in obj)` | add `Object.hasOwn` if the original used `own` |
| `unless x` | `if (!x)` | fine |
| `a < b < c` | `a < b && b < c` | fine, but the middle operand was evaluated once in the original |
| `do (x) ->` | IIFE or a `let` binding | verify the closure captured what you meant |

The staged plan that survives a large codebase:

1. Add ESLint over the **compiled** output first, with `no-undef`, `no-unused-vars`, `no-dupe-keys`. Fix what it finds while the source is still CoffeeScript, so each later conversion starts from clean.
2. Convert leaves first — modules nothing else imports — one file per commit, with `npm test` as the gate. `bulk-decaffeinate` automates the loop: it runs `decaffeinate`, then lint, then the test suite, and reverts a file that fails.
3. Only once the tree is JavaScript, add TypeScript, starting with `allowJs` and `checkJs` so the existing JSDoc is honoured. Doing the syntax conversion and the type conversion in one step turns one risky change into two.
4. Keep `coffeescript` as a devDependency until the last `.coffee` file is gone, then delete it and the register hook from every config.

`npx decaffeinate --help` lists the flags for your installed version; the option set has changed across majors.

## Literate CoffeeScript

A `.litcoffee` (or `.coffee.md`) file is Markdown in which any indented block is code. Everything else is prose that never reaches the output, so the file is readable as documentation and compilable as a program.

```markdown
# Retry, explained

The class takes an attempt budget and re-runs a thunk until it throws
for the last time. The default is three attempts.

    class Retry
      constructor: (@attempts = 3) ->

      run: (fn) ->
        try
          fn()
        catch err
          throw err if --@attempts is 0
          @run fn

Calling `run` on a thunk that always throws raises on the third call.
```

Compile it with `coffee -c doc.litcoffee`, which writes `doc.js` and ignores the prose. The indentation rule is the whole format: four spaces or one tab starts a code block, and a line at column zero ends it — so a bulleted list in prose and an indented code block look similar to a reader and behave differently to the compiler.

It is worth knowing about and rarely worth choosing. The prose and the code drift because nothing type-checks the prose; the editor support is thin; and `decaffeinate` will not help you, since it expects `.coffee`. Use it for a documented algorithm you want to keep in one file, not for a module other code imports.

## Interop with the JavaScript ecosystem

CoffeeScript consumes JavaScript without ceremony and produces it without a wrapper, so the boundary is mostly about module systems and `this`.

**Calling JavaScript from CoffeeScript** is a plain `require`, and the extension can be omitted:

```coffee
# ESM package consumed from a 2.x file with import
import { createServer } from 'node:http'
import pkg from './package.json' with { type: 'json' }

# CommonJS package consumed with require
{ EventEmitter } = require 'node:events'
```

`import`/`export` statements arrived in CoffeeScript 2.5.0. They only work when the runtime or bundler treats the file as an ES module — `"type": "module"` in `package.json`, or a bundler that handles it. Without that you get `SyntaxError: Cannot use import statement outside a module`, which is a package-configuration error, not a CoffeeScript one.

**Being called from JavaScript** requires compiled output. A `.js` file cannot `require` a `.coffee` file unless the register hook is loaded in that process first:

```js
// works in tests and scripts, not in a browser bundle
require('coffeescript/register');
const { load } = require('./src/lib/parse-config.coffee');
```

**`this` across the boundary** is the trap. A JavaScript library that calls your callback with `.call(someObject, ...)` will see whatever it passes, so a CoffeeScript `->` callback receives the library's `this`, while `=>` keeps the one from where you wrote it. That is the whole reason `=>` exists, and it is invisible until a method reads `@something` and gets `undefined`.

**Types across the boundary** come from JSDoc plus `tsc`, which is the only machine-checked signature available:

```coffee
# src/lib/parse-config.coffee
###
@typedef {Object} Config
@property {string} host
@property {number} port
@property {number} workers
@param {Object} raw
@returns {Config}
###
validate = (raw) ->
  # ...
```

```bash
coffee -c -o lib src && npx tsc --allowJs --checkJs --noEmit lib/*.js
```

The compiler's variable renaming and IIFE wrapping confuse inference in places, so treat a `tsc` error as a question rather than a verdict — but it does catch the misspelled property that nothing else in this stack will.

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
11. `coffeelint` passes on the source, and ESLint (`no-undef`, `no-unused-vars`) passes on the compiled JavaScript.
12. No secrets, tokens or environment-specific hosts in the source or the compiled output.
13. The register path matches the installed major version (`coffeescript/register` for 2.x).
14. No `###` comment carries internal reasoning that should not ship.
15. No function ends on a bare property read, a `console.log`, or a comprehension that was meant as a side effect.
16. New sections of code are covered by a test that asserts a type or shape, not only a field value.
17. Any new `###` comment is deliberate — it will appear in the compiled artefact.
18. The diff contains no `.js` file under `lib/`; the build regenerates them.

## Primary sources and version checks

- [CoffeeScript language reference and annotated compiler source](https://coffeescript.org/)
- [CoffeeScript repository — source, issues and changelog](https://github.com/jashkenas/coffeescript)
- [CoffeeScript release notes on GitHub Releases](https://github.com/jashkenas/coffeescript/releases)
- [coffeescript on the npm registry — published versions and deprecation notices](https://www.npmjs.com/package/coffeescript)
- [Node.js command-line API — `--inspect-brk`, `--cpu-prof`, `--prof`](https://nodejs.org/api/cli.html)
- [CoffeeScript 2 documentation — the compiled-output examples and operator table](https://coffeescript.org/#language)
- [decaffeinate — the CoffeeScript-to-JavaScript converter and its option list](https://github.com/decaffeinate/decaffeinate)
- [coffeelint — rule reference and configuration format](https://github.com/clutchski/coffeelint)
