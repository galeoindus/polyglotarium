# Elm

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Pure functional; Hindley-Milner inference with annotations optional; algebraic data types and exhaustive pattern matching. No typeclasses, no higher-kinded types, no `null`, no exceptions, no user-defined operators |
| Runtime or VM | JavaScript only. The compiler emits one JS file plus a small runtime, booted by `Elm.Main.init`. No server-side or native target |
| Package and build tool | The `elm` binary with `elm.json`; packages come from `package.elm-lang.org` and are immutable once published, so a version can never be republished with different code |
| Test runner | `elm-test` (Node CLI) running `elm-explorations/test`; property tests via `Fuzz`, reproducible with `--seed` |
| Linter | `elm-review` (community, separate `review/elm.json`); the compiler itself emits warnings for unused imports, shadowing and redundant patterns |
| Formatter | `elm-format`, no options and no configuration — one canonical style for every Elm project in existence |
| Debugger | The time-travel debugger in `--debug` builds (`elm reactor`, `elm-live --debug`); it replays every message against the model |
| Profiler | None in the toolchain. Use the browser performance panel on the `--optimize` build and read the generated JS |
| Release cadence | Elm 0.19.1 (June 2019) is the last release that changed the language; the tooling around it (elm-test, elm-review, elm-format, the language server) is community-maintained. Check elm-lang.org for anything newer before assuming a version |
| Where it is used | Internal dashboards, embedded widgets inside a larger page, long-lived front ends where the compiler's guarantees matter more than ecosystem breadth |
| Language / extension | Elm, `.elm`. Compiles to JavaScript; `elm make` produces one JS or HTML file |

## Snapshot

Elm is a pure functional language for the browser whose entire type system is inferred: annotations are optional, and the compiler rejects programs rather than let them fail at run time. There is no `null`, no `undefined`, no exceptions and no implicit effects — absence is `Maybe`, failure is `Result`, and an effect is a value (`Cmd msg`, `Sub msg`) that the runtime executes for you.

Values are immutable and persistent, with structural sharing in `Dict`, `Set` and `Array`, running on the JavaScript garbage collector. Nothing is shared mutably between the model and the DOM. Concurrency is a single-threaded event loop: `update` is a synchronous pure function, and every async source — HTTP, ports, timers, DOM events — arrives as a message on that loop, so there are no races and no locks.

`elm make` compiles to one JS file (or one self-contained HTML file), `--optimize` dead-code-eliminates and minifies for release, and the app boots through `Elm.Main.init`.

The honest framing: Elm is deliberately small, and that is both the product and the limit. What it does well is state machines, decoding untrusted JSON into typed values, and refactors that the compiler carries for you. What it does not do is a large ecosystem, generic abstraction, synchronous interop, or a fast release cadence. It is also not a way to incrementally adopt types inside a React app — an Elm app owns its DOM subtree and talks to the outside world through flags and ports only.

## Language tour

**Everything is a function value, and application is by juxtaposition.** `add 1 2` calls `add` with two arguments. Functions are curried, so `add 1` is a function waiting for the second argument — which is why partial application is free and why `|>` reads so well.

**Pipelines** pass a value into the last position: `x |> f a` is `f a x`. `<|` goes the other way and is mainly for avoiding parentheses around a large final argument.

```elm
init : Model
init =
    { name = ""
    , tags = []
    }
        |> withDefaultTags
        |> withTimestamp
```

**Custom types** are tagged unions with payloads, and they are the primary modelling tool.

```elm
type Status
    = Idle
    | Loading
    | Failed String
    | Loaded (List Repo)
```

**Records** are structural, with named fields. `{ model | count = 0 }` updates and copies. Extensible records (`{ a | name : String } -> String`) give you row polymorphism, which is the closest Elm gets to a typeclass constraint.

**`type alias` is not nominal.** Two aliases with the same shape are interchangeable, so `type alias Email = String` gives you no protection at all. The only real encapsulation is an opaque type: a module that exposes `Email` but not the `Email` constructor, with smart constructors in the same module returning `Result`.

**Pattern matching is total.** `case` over a custom type must list every variant; the compiler enforces it and tells you which ones are missing. Destructuring works in function arguments, `let` bindings and `case` arms. A `describe` over the status type above is a compile error until all four variants are handled.

**`let ... in`** is the only local binding form, and it is an expression.

**`Maybe` and `Result`** are ordinary custom types in `elm/core` with `map`, `andThen`, `withDefault` and `map2` through `map8`; `List.head : List a -> Maybe a` rather than an exception. **No loops, only recursion and folds** — self-recursion in tail position is optimised, mutual recursion is not.

**Modules** are files, with `exposing` controlling the public surface; an unused import is a compiler warning.

## Project structure

```text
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

Three misplacements that bite. Tests inside `src/` — `elm-test` only compiles `tests/`, so those files silently never run. A folder added to `source-directories` but not to the test discovery, or plain `.js` files dropped into `src/` (only `.elm` modules are compiled; JS belongs in `index.html` or a bundler). And a `review/` directory without its own `elm.json`, which makes `elm-review` fail with a manifest error rather than a rule error.

A fourth, less obvious: `elm.json` hand-edited. The `dependencies` block has `direct` and `indirect` sections that must agree; `elm install` maintains both, and editing by hand produces version errors that are hard to unpick.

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

Two toolchain notes. `elm make --output=/dev/null` is the fastest feedback loop in the language — the compiler is the type checker and the test suite you actually rely on, and a full check of a mid-size app takes seconds. And pin the `elm` binary version in `package.json`: the compiler downloads itself on first run and a version mismatch produces `elm.json` errors that read like project problems.

## Common tasks, with code

**A complete program.** `Browser.sandbox` is the simplest program shape: no effects, so `update` returns a bare model.

```elm
module Main exposing (main)

import Browser
import Html exposing (Html, button, div, text)
import Html.Attributes exposing (style)
import Html.Events exposing (onClick)

type alias Model =
    { count : Int }

type Msg
    = Increment
    | Decrement
    | Reset

init : Model
init =
    { count = 0 }

update : Msg -> Model -> Model
update msg model =
    case msg of
        Increment ->
            { model | count = model.count + 1 }

        Decrement ->
            { model | count = model.count - 1 }

        Reset ->
            { model | count = 0 }

view : Model -> Html Msg
view model =
    div [ style "font-family" "sans-serif" ]
        [ button [ onClick Decrement ] [ text "-" ]
        , text (String.fromInt model.count)
        , button [ onClick Increment ] [ text "+" ]
        , button [ onClick Reset ] [ text "reset" ]
        ]

main : Program () Model Msg
main =
    Browser.sandbox { init = init, update = update, view = view }
```

**A program with an effect.** `Browser.element` takes flags and returns `( Model, Cmd Msg )` from `init` and `update`. Note that the failure branch is a value in the model, not an exception.

```elm
module Main exposing (main)

import Browser
import Html exposing (Html, div, text)
import Http
import Json.Decode as Decode exposing (Decoder)

type alias Repo =
    { name : String
    , stars : Int
    }

type Status
    = Loading
    | Failed String
    | Loaded (List Repo)

type alias Model =
    { status : Status }

type Msg
    = GotRepos (Result Http.Error (List Repo))

init : () -> ( Model, Cmd Msg )
init _ =
    ( { status = Loading }, fetchRepos )

fetchRepos : Cmd Msg
fetchRepos =
    Http.get
        { url = "https://api.github.com/users/octocat/repos"
        , expect = Http.expectJson GotRepos (Decode.list repoDecoder)
        }

repoDecoder : Decoder Repo
repoDecoder =
    Decode.map2 Repo
        (Decode.field "name" Decode.string)
        (Decode.field "stargazers_count" Decode.int)

update : Msg -> Model -> ( Model, Cmd Msg )
update msg model =
    case msg of
        GotRepos (Ok repos) ->
            ( { model | status = Loaded repos }, Cmd.none )

        GotRepos (Err err) ->
            ( { model | status = Failed (explain err) }, Cmd.none )

explain : Http.Error -> String
explain err =
    case err of
        Http.BadUrl url ->
            "bad url: " ++ url

        Http.Timeout ->
            "timed out"

        Http.NetworkError ->
            "network error"

        Http.BadStatus code ->
            "http " ++ String.fromInt code

        Http.BadBody body ->
            "bad body: " ++ body

view : Model -> Html Msg
view model =
    case model.status of
        Loading ->
            text "loading"

        Failed reason ->
            text ("failed: " ++ reason)

        Loaded repos ->
            div [] (List.map (\repo -> div [] [ text repo.name ]) repos)

main : Program () Model Msg
main =
    Browser.element
        { init = init
        , update = update
        , subscriptions = \_ -> Sub.none
        , view = view
        }
```

**A fuzzed test.** The property is a round-trip; the fuzzer generates the inputs and shrinks failures to a minimal counterexample.

```elm
module CodecTest exposing (suite)

import Expect
import Fuzz
import Json.Decode as Decode
import Json.Encode as Encode
import Test exposing (Test, describe, fuzz, test)

type alias Point =
    { x : Int, y : Int }

encode : Point -> Encode.Value
encode point =
    Encode.object
        [ ( "x", Encode.int point.x )
        , ( "y", Encode.int point.y )
        ]

decode : Decode.Decoder Point
decode =
    Decode.map2 Point
        (Decode.field "x" Decode.int)
        (Decode.field "y" Decode.int)

suite : Test
suite =
    describe "Point codec"
        [ test "a missing field is an error" <|
            \_ ->
                Decode.decodeString decode "{\"x\":1}"
                    |> Expect.err
        , fuzz (Fuzz.map2 Point Fuzz.int Fuzz.int) "round-trips" <|
            \point ->
                Decode.decodeValue decode (encode point)
                    |> Expect.equal (Ok point)
        ]
```

**An idiom, before and after: a bag of booleans becomes a custom type.** The left version lets impossible states exist and forces defensive branches in `view`; the right one makes them unrepresentable.

```elm
-- before: four fields, sixteen states, twelve of them meaningless
type alias Model =
    { loading : Bool
    , repos : List Repo
    , error : Maybe String
    }

-- after: four states, and `case` forces every one to be handled
type alias Model =
    { status : Status }
```

**A CI job** that checks formatting, lint, tests and an optimised build, cheapest failure first: `elm-format --validate`, `elm-review`, `elm-test`, `elm make --optimize`. Pin `elm`, `elm-test`, `elm-format` and `elm-review` in `package.json` and install with `npm ci` — the compiler downloads itself at install time, so an unpinned version is a build that can change without a commit.

## Idioms that matter

- **Effects are values, not calls.** `update` returns `( Model, Cmd msg )`; nothing happens until the runtime runs the `Cmd`. This is what keeps `update` pure, testable, and free of "did the request fire?" bugs.
- **Model states as one custom type, not a bag of `Bool`s.** `type Status = Idle | Loading | Failed Http.Error | Loaded User` makes illegal states unrepresentable and removes the defensive branches in `view`.
- **Never write `_ ->` in a `case` on a type you own.** The compiler can only report missing variants while the branches are exhaustive; one wildcard converts every future variant into a silent default.
- **Keep `Maybe`/`Result` in the model.** `Maybe.withDefault ""` at render time erases the difference between "empty" and "not loaded yet", which is exactly the difference the user sees.
- **Decode at the boundary, exactly once.** JSON becomes a typed value in a decoders module and is never passed around as a raw `Value`; a `Value` in the model is an untyped hole the compiler cannot help with.
- **Opaque types are the only encapsulation.** `module Email exposing (Email)` plus `type Email = Email String` hides the constructor; expose it with `(..)` and the invariant is decoration.
- **Route in `update`, decide in pure helpers.** Keep `update` a thin `case` over `Msg` and put branching logic in `Model -> Model` functions, which unit-test without the runtime.
- **`Html.Lazy.lazy` needs arguments that compare equal.** It skips the subtree only when the argument is `==` to last time; building a fresh record on each render defeats it and adds overhead.
- **Subscriptions are a function of the model.** Return `Sub.none` when nothing is active; a subscription that stays alive after its widget closes leaks listeners and timers.
- **There are no typeclasses — pass a record of functions.** `type alias Codec a = { encode : a -> Value, decode : Decoder a }` gives you ad-hoc polymorphism the compiler can check.
- **`Task` composes, `Cmd` runs.** Keep `Task` values and `Task.andThen` inside a module, and `Task.attempt`/`Task.perform` only at the edge where a message is produced.

## Style and conventions

`elm-format` settles every layout question, and the language has no linter configuration to argue about, so the conventions left are about naming and shape.

- **Naming:** `UpperCamelCase` for modules, types and constructors; `lowerCamelCase` for functions and record fields. Module names match file paths (`Api.Decoders` in `src/Api/Decoders.elm`).
- **`Msg` constructors are verb phrases:** `ClickedSave`, `GotRepos`, `TypedSearch`. The past tense is the convention and it reads as an event log.
- **Type annotations on every top-level value.** Inference makes them optional; they are documentation, they catch a wrong-but-plausible implementation, and they are what the compiler prints in errors.
- **One `Msg` type per module**, not one per feature branch. When a module's `Msg` grows past a dozen constructors, that is a sign the module should be split.
- **No comments that restate the code.** Elm's types carry most of the intent; a comment earns its place by explaining a decision or a protocol quirk.
- **`exposing (..)` in `Main` only.** Everywhere else, list what you export — an explicit list is the module's API.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `Maybe.withDefault` / `Result.withDefault` where absence matters | Renders `0`, `""` or `[]` as if it were data; the empty state is indistinguishable from a real zero | Keep the `Maybe`/`Result` in the model and render an explicit empty or error branch |
| Wildcard `_ ->` in a `case` on a custom type | A new variant compiles clean and silently takes the default branch | List every variant; add the wildcard only when the compiler forces it |
| `Cmd` built but not returned from `update` | Click does nothing, no network request, no console error | Return `( model, cmd )`, and `Cmd.batch` when several effects must run |
| Flags not decoded, or decoded against the wrong shape | Blank page; console shows `Problem with the given value while decoding JSON` | Decode flags with an explicit `Decoder`; use `Decode.succeed` defaults only for genuinely optional flags |
| Decoder too strict on optional or renamed fields | The whole page fails because one field moved | `Decode.maybe`, `Decode.oneOf`, `Decode.andThen`; version the payload instead of tightening it |
| `Html.map` / `Cmd.map` / `Sub.map` mismatch in a child | The child's effect runs in the parent's context, or vanishes | Map `view` with `Html.map`, the child's `Cmd` with `Cmd.map`, its subscriptions with `Sub.map` |
| Subscriptions derived from stale state | A listener duplicates on every mount, or a timer keeps firing after the widget closes | Derive subscriptions from the current model each cycle; return `Sub.none` when inactive |
| Opaque type constructor exposed via `exposing (..)` | Invariants (`Email`, `NonEmpty`, `Positive`) bypassed everywhere with no compile error | Expose the type name only; provide smart constructors returning `Result` |
| `Dict`/`Set` keyed by a record or custom type | Compile error: the key must be `comparable` | Key on `String`/`Int`, or derive a canonical string key |
| `Task` created and never performed | Async work silently never runs; the model never updates | A `Task` is inert until `Task.perform` or wrapped in a `Cmd` returned from `update` |
| Model rebuilt by hand instead of a record update | Fields the view needs go stale or `Nothing` after one action | Record update syntax always; never construct the whole model literal in `update` |
| Derived data recomputed inside `view` | Janky typing on large tables; the diff runs slower than the change | Compute in `update`, store in the model, `Html.Lazy.lazy` the expensive subtrees |
| `List.length` or `List.filter` in a row's `view` | O(n) per row turns the render into O(n²) | Precompute counts in the model, or pass the length down |

## Debugging

The compiler is the first debugger and usually the last one you need: read the error top-down, fix the innermost annotation it names, and re-run rather than guessing at the call site. For runtime questions, `Debug.log` on the value before it is decoded, `elm repl` for pure expressions, and the time-travel debugger for anything that depends on message ordering.

```bash
# type-check without producing output — the fastest feedback loop
elm make src/Main.elm --output=/dev/null

# module browser plus the time-travel debugger
elm reactor

# live reload with the debugger attached
npx elm-live src/Main.elm -- --output=dist/elm.js --debug

# evaluate a pure expression against installed packages
elm repl

# reproduce a fuzz failure with the printed seed
npx elm-test --seed 336948560956134 --fuzz 500

# a corrupted package cache produces impossible errors; clear it first
rm -rf elm-stuff
```

An Elm stack trace is JavaScript, not Elm. The frames name mangled functions (`$author$project$Main$update`), and the useful information is which Elm function threw and what the JS-side value looked like. A frame ending in `_Json_wrap` or `_Json_unwrap` means a `Value` crossed a port boundary in the wrong shape.

Three tells:

1. **Blank page plus `Problem with the given value while decoding JSON` in the console** — the flags decoder disagrees with what `index.html` passes. Log the raw flag object in JS and compare field by field.
2. **A click produces no console error, no network request and no state change** — the `Msg` is constructed but the `Cmd` is not returned from `update`, or the child's `Cmd` was never `Cmd.map`ped.
3. **Correct on first paint, stale after one interaction** — the model was rebuilt by hand (dropping fields) or a subscription is still keyed to the old model, so the update never reaches `view`.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `-- TYPE MISMATCH` | Two types that must agree do not; the report names both and the region | Fix the innermost function it points at, not the caller; an annotation there usually resolves it |
| `-- NAMING ERROR` | An identifier or module member is unknown | Check spelling, the `exposing` list, and the `import`; a missing `exposing` is the usual cause |
| `-- MISSING PATTERNS` | A `case` does not cover every variant | Add the branches the compiler lists; resist adding `_ ->` |
| `-- MODULE NOT FOUND` | The module is outside `source-directories`, or the file path does not match the module name | Path must mirror the module (`Api/Http.elm` for `Api.Http`); add the folder to `source-directories` |
| `-- BAD JSON` | `elm.json` is malformed or in an old format | Regenerate with `elm init` and re-add dependencies rather than patching it |
| `-- PORT PROBLEM` | Ports used in a module that is not a `port module`, or in a package | Declare `port module Main exposing (..)`; libraries cannot use ports |
| `-- CORRUPT CACHE` | `elm-stuff/` holds artefacts from another compiler version | `rm -rf elm-stuff` and rebuild |
| `-- DEBUG REMNANTS` | `Debug.log` or `Debug.todo` is still present in an `--optimize` build | Remove them; `--optimize` refuses to ship a build that can log or crash |
| `-- UNFINISHED` | `Debug.todo` reached at runtime in a dev build | Implement the branch; the placeholder is a valid program until it is executed |
| `I cannot find a package named author/package` | The dependency is not in `elm.json`, or the name is wrong | `elm install author/package`; package names are always `author/name` |
| `Your elm.json says this application needs a different version of X` | Version constraints are unsatisfiable, or the direct/indirect entries disagree | Let `elm install` re-resolve; hand-editing `elm.json` is what breaks this |
| `Problem with the given value while decoding JSON` | The flags decoder rejected the value passed to `Elm.Main.init` | Log the flag object in JS; align the decoder or make the field optional |
| `TEST RUN INCOMPLETE` | A test threw instead of failing — `Debug.todo`, an infinite loop, a port | Run that file alone, then bisect with `--fuzz 1` to isolate the input |

## Testing and CI

Elm tests are unusually cheap to write because the things worth testing — `update` and decoders — are pure functions with no runtime to set up.

- **`update` transitions** are the highest-value tests: feed a model and a message, assert the new model and, where it matters, the `Cmd` (by comparing the `Cmd` you built against the one you expected, or by factoring the request builder so the test asserts on the request record instead).
- **Decoders** deserve a test per field you do not control. One malformed payload, one renamed field, one optional field absent. `Decode.decodeString` plus `Expect.err` is the whole pattern.
- **`Fuzz`** for anything with an invariant: round-trips, normalisers, sorting, parsers. A failing fuzz prints a seed, and `--seed` replays it exactly.
- **`elm-test --fuzz 500`** in CI raises the sample size; the default is 100, which is fine locally and thin for a money-related decoder.

The CI order that catches the most for the least: `elm-format --validate`, `elm-review`, `elm-test`, `elm make --optimize` — the slowest last, and it catches `Debug.*` plus dead code.

## Performance

The cost in an Elm app is almost never arithmetic — it is virtual-DOM diffing, allocation of `Html` values on every render, and decoding. Measure with the browser performance panel on the release build, and profile the message that feels slow, because a slow keystroke is usually a full re-render of a large tree rather than one expensive function.

Wins, in order:

1. Ship `--optimize`. Dead-code elimination plus minification changes both load time and steady-state cost, and it removes `Debug.*` entirely.
2. Stop recomputing derived data in `view`. Sort, filter and total in `update`, store the result in the model; a `List.filter` inside a row is O(n) per row.
3. `Html.Lazy.lazy` the expensive subtrees — big tables, charts, editors — with arguments that are stable across renders (the record you already have, not a rebuilt one).
4. Use `Keyed.node` for long or reordered lists so the diff matches nodes by key instead of position.
5. Render fewer nodes: paginate or virtualise. Ten thousand `Html` values cost more to build than to diff.
6. Decode once and cache the decoded value in the model; re-decoding the same payload on every message is pure waste.

The common waste of time: rewriting pure list functions or hand-optimising `foldl` versus `foldr`. The JS engine handles those; the diff, the allocation and the DOM write dominate by an order of magnitude.

## Where it hurts at scale

**No typeclasses means no generic abstraction.** There is no `Functor`, no `Monad`, no `toString` for everything, no `compare` for everything. The workaround is a record of functions passed explicitly, which is fine for one or two operations and becomes verbose when you want a generic pipeline over three different types.

**No higher-kinded types** rules out the abstractions the Haskell ecosystem is built on: no free monads, no generic transformers. Elm's answer is to keep effects at the edges and the middle pure, which works until you want a library that abstracts over an effect.

**Ports are the only FFI and they are asynchronous.** There is no way to call a JS function synchronously and get a value back. Reading `localStorage` at startup, for example, is a flag passed at init or a port round-trip that lands a message later — so "initialise from synchronous storage" becomes a state with a `Loading` variant.

**The compiler is one person's project.** Releases are rare, and the last language change was 0.19.1 in 2019. The tooling that makes Elm pleasant — `elm-test`, `elm-review`, `elm-format`, `elm-language-server` — is community-maintained, which means the ecosystem's health depends on a handful of people.

**Build times on large codebases.** `elm make` is single-threaded and does not do the cross-module incremental work a modern build system does. A hundred-thousand-line app re-checks in tens of seconds, which is usable and noticeably slower than a well-tuned TypeScript project.

**No server-side rendering story in the core.** Static pre-rendering exists through community tools; an Elm app is otherwise client-side. If SEO or first-paint HTML is a requirement, that is a decision made before choosing Elm.

**Ecosystem size.** `package.elm-lang.org` holds roughly 1500 packages, many unmaintained. There is no official WebSocket package, no official CSS-in-Elm (community `elm-css` and `elm-ui` cover it), and no charting library that is both maintained and good.

## Ecosystem and libraries

- **Core:** `elm/core` (basics, `Maybe`, `Result`, `List`, `Dict`, `Set`, `Array`, `String`), `elm/html`, `elm/virtual-dom`, `elm/browser` (`Browser.element`, `Browser.document`, `Browser.application`, `Browser.Navigation`), `elm/url` for parsing and building URLs.
- **Data:** `elm/json` for encode and decode, `elm/http` for requests, `elm/bytes` for binary, `elm/file` for downloads and file selects.
- **Time and randomness:** `elm/time`, `elm/random`, `elm/task`. Anything time-dependent is a subscription or a task, never a direct call.
- **Testing:** `elm-explorations/test` with `elm-test`. `elm-explorations/test` is the only blessed test package.
- **UI:** `mdgriffith/elm-ui` for a layout-DSL approach, `rtfeldman/elm-css` for typed CSS, `elm/svg` for SVG.
- **Quality:** `elm-review` with rule packages (`jfmengels/elm-review-common`, `NoUnused`, `NoDebug`), `elm-format`, `elm-language-server`.

Two facts about the package site: publishing is open, versions are immutable, and semantic versioning is enforced by `elm bump` against the actual public API diff — so an author cannot accidentally ship a breaking change in a patch. And an unmaintained package is not necessarily broken: because the language has not changed since 2019, a five-year-old package often still compiles, which is the one real benefit of a frozen language.

## Interop and FFI

Three mechanisms, all one-directional in some way.

**Flags** pass data in at startup. The `Program` declares a flags type, the JS side passes an object, and Elm decodes it — so an invalid flag shape is a decode failure at boot, not a silent `undefined`.

```elm
type alias Flags =
    { apiBase : String
    , token : Maybe String
    }

init : Flags -> ( Model, Cmd Msg )
init flags =
    ( { apiBase = flags.apiBase, token = flags.token }, Cmd.none )
```

```js
const app = Elm.Main.init({
  node: document.getElementById("root"),
  flags: { apiBase: "/api", token: null },
});
```

**Ports** are the ongoing channel. An outgoing port is a `Cmd`; an incoming port is a `Sub`. Both carry `Json.Encode.Value`, so both sides must agree on a shape that the compiler cannot check.

```elm
port module Main exposing (main)

port saveToken : String -> Cmd msg

port tokenReceived : (String -> msg) -> Sub msg
```

```js
app.ports.saveToken.subscribe((token) => {
  sessionStorage.setItem("token", token);
});

app.ports.tokenReceived.send(sessionStorage.getItem("token") ?? "");
```

**Custom elements** are the escape hatch for embedding a third-party widget: define a JS custom element, then use it from Elm through `Html.node` with attributes and properties. It keeps the DOM inside Elm's tree, which ports do not.

The rules that keep this safe: only the application may declare ports (a package cannot), each port carries one message type, and the JS side never writes to the DOM directly if Elm owns that subtree. A port that feeds `innerHTML` reintroduces every XSS the compiler was protecting you from.

## Security

- **`href` built from user data.** Elm escapes text, not URLs: `a [ href userValue ] []` with a `javascript:` URL runs script on click. Allowlist the scheme (`http`, `https`, `mailto`) before building the attribute.
- **Ports that hand data to unsafe DOM code.** Elm escapes what it renders; a port that feeds `innerHTML` or `document.write` on the JS side reintroduces XSS. Keep JS-side writes to `textContent` and sanitise anything that must be markup.
- **Authorization implemented only in the UI.** Hiding a button is not access control; every Elm `Cmd` is a plain HTTP request that anyone can replay. Enforce permissions on the server and treat the app as untrusted.
- **`Debug.log` of tokens or PII in a non-optimized build.** Values logged during development ship to production if the build is not `--optimize`. Enforce the `NoDebug` review rule and build release artefacts in CI only.
- **Session tokens in `localStorage`.** Any script on the page — including a third-party widget loaded next to the app — can read them. Prefer `HttpOnly` cookies for the session and keep access tokens in memory.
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
9. No `Debug.*`, no `Debug.todo`, no dead `import`.
10. `elm-format --validate` and `elm-review` are clean, and `elm make --optimize` builds.
11. Tests cover the new `update` transitions and at least one malformed payload per new decoder.
12. Nothing new renders user-controlled URLs or raw HTML.

## Primary sources and version checks

- [Elm official guide](https://guide.elm-lang.org/)
- [Elm package site](https://package.elm-lang.org/)
- [Elm compiler releases](https://github.com/elm/compiler/releases)
- [elm/core documentation](https://package.elm-lang.org/packages/elm/core/latest/)
- [elm/json documentation](https://package.elm-lang.org/packages/elm/json/latest/)
- [elm/browser documentation](https://package.elm-lang.org/packages/elm/browser/latest/)
- [elm-explorations/test](https://github.com/elm-explorations/test)
- [elm-review](https://github.com/jfmengels/elm-review)
- [elm-format](https://github.com/avh4/elm-format)
