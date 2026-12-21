# Elm

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Pure functional; Hindley-Milner inference; no typeclasses, no higher-kinded types, no `null` |
| Runtime or VM | JavaScript only; a small JS runtime emitted by the compiler (`_Platform_export`) |
| Package and build tool | `elm` binary with `elm.json`; packages from `package.elm-lang.org`, immutable once published |
| Test runner | `elm-test` CLI running `elm-explorations/test` |
| Linter | `elm-review` (community); the compiler has warnings only |
| Formatter | `elm-format` (no options; one canonical style) |
| Debugger | Elm Debugger, the time-travel debugger in `elm reactor` / `elm-live --debug` |
| Profiler | None in the toolchain; Chrome/Firefox performance panel on the compiled JS |

## Snapshot

Elm is a pure functional language for the browser whose entire type system is inferred: annotations are optional, and the compiler rejects programs rather than let them fail at run time. There is no `null`, no `undefined`, no exceptions and no implicit effects — absence is `Maybe`, failure is `Result`, and an effect is a value (`Cmd msg`, `Sub msg`) that the runtime executes for you. Values are immutable and persistent (structural sharing in `Dict`, `Set`, `Array`), running on the JavaScript garbage collector; nothing is shared mutably between the model and the DOM. Concurrency is a single-threaded event loop: `update` is a synchronous pure function, and every async source — HTTP, ports, timers, DOM events — arrives as a message on that loop, so there are no races and no locks. `elm make` compiles to one JS file (or one HTML file), `--optimize` dead-code-eliminates and minifies for release, and the app boots through `Elm.Main.init`. It is used today for internal dashboards, embedded widgets and long-lived front ends where the compiler's guarantees matter more than the ecosystem; the language has had no syntax change since 0.19.1 in 2019 — 0.19.2 and 0.19.3 were compiler speed and infrastructure releases, and 0.19.4 is in beta at the time of writing.

## Project structure

```
my-app/
├── elm.json                  # application manifest: elm-version, source-directories, deps
├── src/
│   ├── Main.elm              # entry point: main = Browser.element / Browser.application
│   ├── Model.elm             # the whole model, or one type alias per feature
│   ├── Msg.elm               # one custom type for every event the app accepts
│   ├── Update.elm            # Msg -> Model -> ( Model, Cmd Msg )
│   ├── View.elm              # Model -> Html Msg
│   └── Api/
│       ├── Http.elm          # request builders returning Cmd Msg
│       └── Decoders.elm      # all Json.Decode definitions live here, nowhere else
├── tests/
│   ├── Example.elm           # created by `elm-test init`
│   ├── UpdateTest.elm        # pure update transitions
│   └── DecoderTest.elm       # fuzzed decoders
├── review/
│   ├── elm.json              # elm-review needs its own manifest, separate from the app
│   └── src/ReviewConfig.elm  # the ruleset
├── dist/                     # elm make output (gitignored)
├── elm-stuff/                # compiler cache and downloaded packages (gitignored)
├── index.html                # loads dist/elm.js and calls Elm.Main.init
└── .gitignore                # elm-stuff/, dist/, node_modules/
```

Beginners most often put tests inside `src/` — `elm-test` only compiles `tests/`, so those files silently never run. The second usual mistake is adding a folder to `source-directories` without adding it to `tests` discovery, or dropping plain `.js` files into `src/` (only `.elm` modules are compiled; JS belongs in `index.html` or a bundler). The third is creating `review/` without its own `elm.json`, which makes `elm-review` fail with a manifest error rather than a rule error.

## Toolchain

```bash
# install per project so every contributor and CI uses the same versions
npm install --save-dev elm elm-test elm-format elm-review

# create a project: writes elm.json and src/, refuses if one already exists
elm init

# dependencies: direct ones go in "dependencies", test ones in "test-dependencies"
elm install elm/http
npx elm-test install elm-explorations/test

# type-check only, no output file
elm make src/Main.elm --output=/dev/null

# development build
elm make src/Main.elm --output=dist/elm.js

# release build: dead-code elimination + minification, and Debug.* is rejected
elm make src/Main.elm --output=dist/elm.js --optimize

# single self-contained HTML file, no separate JS to host
elm make src/Main.elm --output=dist/index.html

# dev server; the time-travel debugger is at http://localhost:8000
elm reactor

# live reload with the debugger attached (flags after -- go to elm make)
npx elm-live src/Main.elm --open -- --output=dist/elm.js --debug

# REPL; only packages already in elm.json are importable
elm repl

# tests
npx elm-test
npx elm-test tests/UpdateTest.elm
npx elm-test --watch
npx elm-test --fuzz 500 --seed 336948560956134
npx elm-test --report junit

# format, and verify formatting in CI
npx elm-format src/ tests/ --yes
npx elm-format src/ tests/ --validate

# lint (reads review/elm.json and review/src/ReviewConfig.elm)
npx elm-review
npx elm-review --fix-all

# publish a package: bump by the change in the public API, then publish
elm bump
elm publish
```

## Idioms that matter

- **Effects are values, not calls.** `update` returns `( Model, Cmd msg )`; nothing happens until the runtime runs the `Cmd`. This is what keeps `update` pure, testable, and free of "did the request fire?" bugs.
- **Model states as one custom type, not a bag of `Bool`s.** `type Status = Idle | Loading | Failed Http.Error | Loaded User` makes illegal states unrepresentable and removes the need for defensive branches in `view`.
- **Never write `_ ->` in a `case` on a type you own.** The compiler can only report missing variants while the branches are exhaustive; one wildcard converts every future variant into a silent default.
- **Keep `Maybe`/`Result` in the model.** `Maybe.withDefault ""` at render time erases the difference between "empty" and "not loaded yet", which is exactly the difference the user sees.
- **Decode at the boundary, exactly once.** JSON becomes a typed value in an `Api.Decoders` module and is never passed around as a raw `Value`; a `Value` in the model is an untyped hole the compiler cannot help with.
- **Opaque types are Elm's only encapsulation.** `module Email exposing (Email)` plus `type Email = Email String` hides the constructor; expose it with `(..)` and the invariant is decoration.
- **Route in `update`, decide in pure helpers.** Keep `update` a thin `case` over `Msg` and put branching logic in `Model -> Model` functions, which unit-test without the runtime.
- **`Html.Lazy.lazy` needs arguments that compare equal.** It skips the subtree only when the argument is `==` to last time; building a fresh record on each render defeats it and adds overhead.
- **Subscriptions are a function of the model.** Return `Sub.none` when nothing is active; a subscription that stays alive after its widget closes leaks listeners and timers.
- **There are no typeclasses — pass a record of functions.** `type alias Codec a = { encode : a -> Value, decode : Decoder a }` gives you ad-hoc polymorphism the compiler can check.
- **`Task` composes, `Cmd` runs.** Keep `Task` values and `Task.andThen` inside a module, and `Task.attempt`/`Task.perform` only at the edge where a message is produced.
- **Test `update` and decoders, not `view`.** The compiler already checks the view's shape; the defects live in state transitions and in payloads that changed shape.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `Maybe.withDefault` / `Result.withDefault` where absence matters | Renders `0`, `""` or `[]` as if it were data; the empty state is indistinguishable from a real zero | Keep the `Maybe`/`Result` in the model and render an explicit empty/error branch |
| Wildcard `_ ->` in a `case` on a custom type | A new variant compiles clean and silently takes the default branch | List every variant; add the wildcard only when the compiler forces it |
| `Cmd` built but not returned from `update` | Click does nothing, no network request, no console error | Return `( model, cmd )`, and `Cmd.batch` when several effects must run |
| Flags not decoded, or decoded against the wrong shape | Blank page; console shows `Problem with the given value while decoding JSON` | Decode flags with an explicit `Decoder`; use `Decode.succeed` defaults only for genuinely optional flags |
| Decoder too strict on optional or renamed fields | The whole page fails because one field moved | `Decode.maybe`, `Decode.oneOf`, `Decode.andThen`; version the payload instead of tightening it |
| `Html.map` / `Cmd.map` / `Sub.map` mismatch in a child | The child's effect runs in the parent's context, or vanishes | Map `view` with `Html.map`, the child's `Cmd` with `Cmd.map`, its subscriptions with `Sub.map` |
| Subscriptions derived from stale state | A listener duplicates on every mount, or a timer keeps firing after the widget closes | Derive subscriptions from the current model each cycle; return `Sub.none` when inactive |
| Opaque type constructor exposed via `exposing (..)` | Invariants (`Email`, `NonEmpty`, `Positive`) bypassed everywhere with no compile error | Expose the type name only; provide smart constructors returning `Result` |
| `Dict`/`Set` keyed by a record or custom type | Compile error: the key must be `comparable` | Key on `String`/`Int`, or derive a canonical string key and keep a lookup table |
| `Task` created and never performed | Async work silently never runs; the model never updates | A `Task` is inert until `Task.perform` or wrapped in a `Cmd` returned from `update` |
| Model rebuilt by hand instead of a record update | Fields the view needs go stale or `Nothing` after one action | `{ model | field = x }` always; never construct the whole model literal in `update` |
| `Debug.log` / `Debug.todo` left in | `--optimize` build fails outright; unoptimized builds leak values to the console | Remove them; add the `NoDebug` rule to `review/` so CI catches them |
| Derived data recomputed inside `view` | Janky typing on large tables; the diff runs slower than the change | Compute in `update`, store in the model, `Html.Lazy.lazy` the expensive subtrees |
| `==` on large records inside `update`/`view` | Every message costs a deep structural comparison | Compare ids or small keys; keep `lazy` arguments small and stable |
| `List.length` or `List.filter` in a row's `view` | O(n) per row turns the render into O(n²) | Precompute counts in the model, or pass the length down |
| Ports declared in a plain module, or used from a package | Compile error; packages cannot use ports at all | `port module` in the application only; libraries take flags and a JS shim |
| A `String`/`Int` field standing in for a state machine | Wildcards appear, impossible combinations reach `view` | Promote the field to a custom type and let exhaustiveness do the work |

## Debugging

The compiler is the first debugger and usually the last one you need: read the error top-down, fix the innermost annotation it names, and re-run rather than guessing at the call site. For runtime questions, `Debug.log` on the value *before* it is decoded, `elm repl` for pure expressions, and the time-travel debugger for anything that depends on message ordering.

```bash
# type-check without producing output — the fastest feedback loop
elm make src/Main.elm --output=/dev/null

# module browser plus the time-travel debugger
elm reactor

# live reload with the debugger attached
npx elm-live src/Main.elm -- --output=dist/elm.js --debug

# evaluate a pure expression against installed packages
elm repl

# run one test file, or one named test
npx elm-test tests/UpdateTest.elm
npx elm-test --report json | head -50

# reproduce a fuzz failure with the printed seed
npx elm-test --seed 336948560956134 --fuzz 500

# a corrupted package cache produces impossible errors; clear it first
rm -rf elm-stuff
```

What a stack trace tells you: an Elm stack trace is JavaScript, not Elm. The frames name mangled functions (`$author$project$Main$update`) and the useful information is *which* Elm function threw and what the JS-side value looked like. A frame ending in `_Json_wrap` or `_Json_unwrap` means a `Value` crossed the port boundary in the wrong shape; a frame in `_VirtualDom_` means a `Html` value was constructed outside the runtime, usually by a port or a custom element.

Three tells:

1. **Blank page plus `Problem with the given value while decoding JSON` in the console** — the flags decoder disagrees with what `index.html` passes. Log the raw flag value in JS and compare field by field.
2. **A click produces no console error, no network request and no state change** — the `Msg` is constructed but the `Cmd` is not returned from `update`, or the child's `Cmd` was never `Cmd.map`ped.
3. **Correct on first paint, stale after one interaction** — the model was rebuilt by hand (dropping fields) or a subscription is still keyed to the old model, so the update never reaches `view`.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `-- TYPE MISMATCH` | Two types that must agree do not; the report names both and the region | Fix the innermost function it points at, not the caller; an annotation there usually resolves it |
| `-- NAMING ERROR` | An identifier or module member is unknown | Check spelling, the `exposing` list, and the `import`; a missing `exposing` is the usual cause |
| `-- MISSING PATTERNS` | A `case` does not cover every variant | Add the branches the compiler lists; resist adding `_ ->` |
| `-- MODULE NOT FOUND` | The module is outside `source-directories`, or the file path does not match the module name | Path must mirror the module (`Api/Http.elm` for `Api.Http`); add the folder to `source-directories` |
| `I cannot find a package named author/package` | The dependency is not in `elm.json`, or the name is wrong | `elm install author/package`; package names are always `author/name` |
| `Your elm.json says this application needs a different version of X` | Version constraints are unsatisfiable, or the direct/indirect entries disagree | Let `elm install` re-resolve; hand-editing `elm.json` is what breaks this |
| `-- BAD JSON` | `elm.json` is malformed or in an old format | Regenerate with `elm init` and re-add dependencies rather than patching it |
| `-- PORT PROBLEM` | Ports used in a module that is not a `port module`, or in a package | Declare `port module Main exposing (..)`; libraries cannot use ports |
| `-- CORRUPT CACHE` | `elm-stuff/` holds artefacts from another compiler version | `rm -rf elm-stuff` and rebuild |
| `Problem with the given value while decoding JSON` | The flags decoder rejected the value passed to `Elm.Main.init` | Log the flag object in JS; align the decoder or make the field optional |
| `TEST RUN INCOMPLETE` | A test threw instead of failing — `Debug.todo`, an infinite loop, a port | Run that file alone, then bisect with `--fuzz 1` to isolate the input |
| `Cannot read property 'x' of undefined` in the console | A port handler or JS shim read a field Elm never sent | Log the outgoing value in the port subscription; Elm's `Cmd` payload shape is authoritative |

## Performance

The cost in an Elm app is almost never arithmetic — it is virtual-DOM diffing, allocation of `Html` values on every render, and decoding. Measure with the browser performance panel on the release build (`--optimize`), and profile the *message* that feels slow, because a slow keystroke is usually a full re-render of a large tree rather than one expensive function.

Wins, in order:

1. Ship `--optimize`. Dead-code elimination plus minification changes both load time and steady-state cost, and it removes `Debug.*` entirely.
2. Stop recomputing derived data in `view`. Sort, filter and total in `update`, store the result in the model; a `List.filter` inside a row is O(n) per row.
3. `Html.Lazy.lazy` the expensive subtrees — big tables, charts, editors — with arguments that are stable across renders (the record you already have, not a rebuilt one).
4. Use `Keyed.node` for long or reordered lists so the diff matches nodes by key instead of position.
5. Render fewer nodes: paginate or virtualise. Ten thousand `Html` values cost more to build than to diff.
6. Decode once and cache the decoded value in the model; re-decoding the same payload on every message is pure waste.
7. Prefer `Array` over `List` for indexed access in hot paths, and keep `Dict` lookups out of per-row `view` code.

The common waste of time: rewriting pure list functions or hand-optimising `foldl` versus `foldr`. The JS engine handles those; the diff, the allocation and the DOM write dominate by an order of magnitude.

## Security

- **`href` built from user data.** Elm escapes text, not URLs: `a [ href userValue ] []` with a `javascript:` URL runs script on click. Allowlist the scheme (`http`, `https`, `mailto`) before building the attribute.
- **Ports that hand data to unsafe DOM code.** Elm escapes what it renders; a port that feeds `innerHTML` or `document.write` on the JS side reintroduces XSS. Keep JS-side writes to `textContent` and sanitise anything that must be markup.
- **Authorization implemented only in the UI.** Hiding a button is not access control; every Elm `Cmd` is a plain HTTP request that anyone can replay. Enforce permissions on the server and treat the app as untrusted.
- **`Debug.log` of tokens or PII in a non-optimized build.** Values logged during development ship to production if the build is not `--optimize`. Enforce the `NoDebug` review rule and build release artefacts in CI only.
- **Session tokens in `localStorage`.** Any script on the page — including a third-party widget loaded next to the app — can read them. Prefer `HttpOnly` cookies for the session and keep access tokens in memory.
- **`target="_blank"` without `rel`.** The opened page gets `window.opener` and can navigate the app away. Always pair with `rel "noopener noreferrer"`.
- **Unbounded payloads decoded on the main thread.** A large array from an untrusted endpoint freezes the UI. Paginate server-side and cap the decoded size before it reaches the model.

## Review checklist

1. Every `Maybe`/`Result` in the diff is handled, not defaulted away where absence is meaningful.
2. No `_ ->` added to a `case` over a type the project owns.
3. Every new `Msg` variant is handled in `update`, and every `Cmd` it produces is returned.
4. New subscriptions are derived from the model and return `Sub.none` when inactive.
5. New decoders live in the decoders module and surface failures as `Result`/`Maybe`, never as a silent default.
6. Opaque types still hide their constructors; new smart constructors validate and return `Result`.
7. `update` stays a router; new branching logic sits in a pure helper that a test can call.
8. Model changes use record update syntax, so untouched fields cannot go stale.
9. No `Debug.*`, no `TODO`, no dead `import`.
10. `elm-format --validate` and `elm-review` are clean, and `elm make --optimize` builds.
11. Tests cover the new `update` transitions and at least one malformed payload per new decoder.
12. Nothing new renders user-controlled URLs or raw HTML.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://guide.elm-lang.org/](https://guide.elm-lang.org/)
