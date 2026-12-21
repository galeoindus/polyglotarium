# Crystal

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Object-oriented with modules and mixins; statically typed by whole-program inference, with union types instead of null and macros for compile-time code generation |
| Runtime or VM | Native code through LLVM; no VM; Boehm-Demers-Weiser conservative garbage collector |
| Package and build tool | `shards` with `shard.yml` (dependencies land in `lib/`); the compiler itself is the build tool |
| Test runner | `crystal spec` — the built-in `Spec` module, RSpec-style `describe` / `it` / `should` |
| Linter | Ameba (`ameba`), configured by `.ameba.yml` |
| Formatter | `crystal tool format`, with `--check` for CI; no configuration options |
| Debugger | None built in — `crystal build --debug`, then gdb or lldb |
| Profiler | None bundled — `perf record`, Valgrind Callgrind or Instruments against a `--release --debug` binary |
| Release cadence | Minor releases roughly every two to three months on the 1.x line; 1.0 shipped in March 2021 — check the current release |
| Where it is used | CLI tools, small HTTP services (Kemal, Lucky, Marten), scrapers, data munging, and internal services where Ruby ergonomics plus a single binary is the point |
| First release | 2014 (Ary Borenszweig and Juan Wajnerman, Manas Technology Solutions); 1.0 in March 2021 |
| Absence model | `Nil` is an ordinary type in a union; a method that can return nothing returns `T?`, and the compiler refuses calls on it until narrowed |
| Platforms | Linux and macOS are the supported targets; Windows support is incomplete, and `--static` needs a musl toolchain (Alpine) |

## Snapshot

Crystal is a compiled, statically typed language with Ruby's syntax and semantics where they can be made static. Types are almost entirely inferred, and inference is whole-program: the compiler walks every call path from `main`, instantiates each method for the concrete types it sees, and reports an error only when it has a full picture. That is why the compiler is slow and why the error messages sometimes arrive far from the mistake — and also why there is no `Nil` by accident. `Nil` is a member of a union, and calling a method on a value that might be `Nil` is a compile error, not a runtime surprise.

Memory is managed by a conservative garbage collector (Boehm). Value types (`struct`, `Tuple`, `StaticArray`, `Slice`) are copied on assignment and never reach the GC heap; reference types (`class`, `Pointer`, `String`) are heap objects. There is no manual `free` and no ownership discipline to learn, which is the largest single reason people pick Crystal over C++ or Rust for a small service.

Concurrency is fibers: cheap green threads the scheduler runs on one thread by default, so fibers interleave at yield points but never run in parallel. Parallelism is opt-in — resize the default execution context (`Fiber::ExecutionContext.default.resize(maximum: N)`) or spawn a parallel one; the older `-Dpreview_mt` flag is the deprecated route to the same thing. Communication goes through `Channel`, and shared mutable state needs a `Mutex` or `Atomic` once more than one thread is running.

The build is `crystal build`, or `shards build` for the targets declared in `shard.yml`, and it produces one dynamically linked native executable. `--release` is required before any benchmark: it enables `-O3` and `--single-module`, and the difference against a debug build is routinely 5-20x on allocation-heavy code. The niche Crystal occupies is "Ruby ergonomics, C-like deployment", and the price of that niche is a small ecosystem, compile times that grow with every generic instantiation, and a debugger story that stops at gdb.

## History and versions

- 2011-2013: private development at Manas; the language is a self-hosted compiler written in Crystal from early on.
- June 2014: first public release (0.1). Ruby-like syntax, LLVM backend, union types, fibers from the start.
- 2015-2024: the 0.x series, then 1.1 through 1.1x — `shards` and the standard library filling out, `BigDecimal` and `Log` moving into the standard library, and `Fiber::ExecutionContext` replacing `-Dpreview_mt`.
- March 2021: 1.0. Stability commitment, `Log` and `BigDecimal` official, macOS ARM support.
- Today: the 1.x line, with releases every couple of months. Check the current release before pinning a version; the compiler's `crystal --version` and the release notes are the authority, not this page.

Version boundaries that matter when reading old code: `-Dpreview_mt` versus `Fiber::ExecutionContext` (the flag is deprecated), the pre-1.0 `Log`/`BigDecimal` shards versus the standard-library versions, and pre-0.35 `HTTP::Server` handler signatures. Anything from before 1.0 may need small edits to compile.

## Language tour

```crystal
# Everything is an object; `puts` and `p` are Kernel methods.
name = "world"
greeting = "hello #{name}"          # interpolation in double quotes only
single = 'no #{interpolation} here'

# Methods are defined with `def`, last expression is the return value.
def double(x : Int32) : Int32
  x * 2
end

# Type restrictions are overloads, not annotations for the checker.
def describe(x : Int32 | Int64)
  "integer #{x}"
end

def describe(x : String)
  "string of #{x.size}"
end

# Unions carry absence; you must narrow before calling.
def find_user(id : Int32) : String?
  return nil if id < 0
  "user-#{id}"
end

if user = find_user(7)          # assignment in a condition narrows the type
  puts user.upcase
end

puts find_user(-1).try(&.upcase) || "anonymous"

# Blocks, and the shorthand that goes with them
[1, 2, 3].each { |n| puts n }
puts [1, 2, 3].map(&.to_s).join(", ")

# Named arguments and default values
def connect(host : String, port : Int32 = 5432, *, timeout : Time::Span = 5.seconds)
  "#{host}:#{port} (#{timeout})"
end
connect("db", timeout: 2.seconds)

# Classes, structs, properties
class Account
  property balance : Int64 = 0_i64

  def initialize(@owner : String)
  end

  def deposit(amount : Int64) : Nil
    raise ArgumentError.new("negative amount") if amount < 0
    @balance += amount
  end
end

struct Point
  getter x : Float64
  getter y : Float64

  def initialize(@x, @y)
  end

  def +(other : Point) : Point
    Point.new(x + other.x, y + other.y)
  end
end

# Modules mix in behaviour; `include` for instance methods, `extend` for class ones
module Greeter
  def greet : String
    "hi, #{name}"
  end
end

# Exhaustive dispatch over a union or enum
enum Status
  Ok
  Warn
  Fail
end

label = case Status::Warn
        in Status::Ok   then "green"
        in Status::Warn then "amber"
        in Status::Fail then "red"
        end
```

Two language features do most of the work in real code. `record Money, cents : Int64, currency : String` generates a value object with `initialize`, getters, `==`, `hash` and `to_s` from one line. And a `macro` sees the AST of its arguments rather than their values, so `{{name.id}}` emits a bare identifier and `{% if flag?(:release) %}` branches at compile time; `JSON::Serializable` is itself a macro, which is how a field declaration becomes a parser.

## Project structure

```
myapp/
├── shard.yml               # name, version, authors, targets, dependencies, crystal version
├── shard.lock              # exact resolved versions — commit for apps, ignore for libs
├── src/
│   ├── myapp.cr            # entry file: requires the rest of the tree
│   └── myapp/
│       ├── cli.cr
│       └── version.cr
├── spec/
│   ├── spec_helper.cr      # require "spec" plus require "../src/myapp"
│   └── myapp_spec.cr       # must end in _spec.cr or `crystal spec` ignores it
├── lib/                    # shards installs dependencies here — never commit
├── bin/                    # `shards build` writes the declared targets here
├── docs/                   # `crystal docs` output
└── .ameba.yml              # linter configuration
```

The three layout mistakes that cost an afternoon each. Dropping `.cr` files at the repository root instead of `src/`, which breaks `require "../src/myapp"` in the spec helper and leaves `shards build` with no target. Naming a spec file `mytest.cr` rather than `mytest_spec.cr`, because `crystal spec` only collects files matching `*_spec.cr` and the test then silently never runs. And committing `lib/` (shards owns it) while forgetting `shard.lock` in an application, which is the file that actually makes builds reproducible.

## Toolchain

```bash
# create a project
crystal init app myapp            # src/, spec/, shard.yml, .editorconfig, git init
crystal init lib mylib            # library layout, shard.lock ignored
cd myapp

# dependencies
shards install                    # resolve into lib/, write shard.lock
shards update                     # ignore locks and re-resolve
shards check                      # exit 1 if anything is missing
shards list
shards prune                      # drop unused shards from lib/

# build and run
shards build                      # builds the `targets:` entries into bin/
shards build --release
crystal build src/myapp.cr        # -> ./myapp
crystal build src/myapp.cr --release            # = -O3 --single-module
crystal build src/myapp.cr --release --no-debug # smaller binary, no symbols
crystal build src/myapp.cr --static             # fully static (musl / Alpine only)
crystal run src/myapp.cr
crystal run src/myapp.cr -- arg1 arg2           # program args after --
crystal eval 'puts 1 + 1'

# test
crystal spec
crystal spec spec/myapp_spec.cr
crystal spec spec/myapp_spec.cr:42              # one example, or one describe block
crystal spec --tag '~slow'                      # exclude a tag
crystal spec --no-color

# format, lint, docs
crystal tool format
crystal tool format --check .
ameba
ameba --gen-config                              # write a starter .ameba.yml
crystal docs

# type-check and inspect (compile only, do not run)
crystal build --no-codegen src/myapp.cr         # fast type check
crystal build --error-trace src/myapp.cr        # full inference trace on failure
crystal tool expand -c src/myapp.cr:12:5 src/myapp.cr
crystal tool context -c src/myapp.cr:12:5 src/myapp.cr
crystal tool implementations -c src/myapp.cr:12:5 src/myapp.cr
crystal tool hierarchy src/myapp.cr
crystal tool dependencies src/myapp.cr
crystal tool types src/myapp.cr
crystal tool unreachable --check src/myapp.cr
crystal tool flags

# debug and profile
crystal build --debug src/myapp.cr && gdb ./myapp
crystal build --release --debug src/myapp.cr && perf record -g ./myapp
crystal env
crystal clear_cache                             # after a compiler upgrade misbehaves
```

The recipe that makes `shards build` produce a binary:

```yaml
# shard.yml
name: myapp
version: 0.1.0
authors:
  - Your Name <you@example.com>
crystal: ">= 1.10.0"
license: MIT
targets:
  myapp:                    # `shards build` writes bin/myapp from this
    main: src/myapp.cr
dependencies:
  kemal:
    github: kemalcr/kemal
    version: ~> 1.4
```

Two flags earn their place in a Makefile. `--no-codegen` turns the compiler into a type checker and is the fastest feedback loop available — seconds instead of a full LLVM run. `--error-trace` prints the whole instantiation chain instead of the leaf error, and without it a type error inside a generic macro expansion is unreadable.

## Idioms that matter

- Let unions carry absence: return `String?` and narrow with `if value = maybe_value` — no sentinel strings, no exceptions for a missing row, and the compiler refuses the call until you have narrowed.
- Annotate the boundary, not the middle. Inference is whole-program, so one untyped public method can turn a type error three files away into an incomprehensible message; a return-type annotation localises it.
- Reach for `struct` for small, hot, immutable values. Structs are copied, cost no allocation, and never enter the GC's heap — but a method that mutates a struct mutates a copy.
- Use `case ... in` for exhaustive dispatch on a union or enum. The compiler rejects a missing branch, which is the cheapest way to survive adding a new variant.
- Build strings with `String.build { |io| ... }` or `String::Builder` in any loop; `+=` inside a loop allocates a new string per iteration.
- Define `#to_s(io : IO)` rather than only `#to_s` on types that get printed a lot; the IO form avoids an intermediate string allocation.
- Use `Slice` and `StaticArray` for numeric buffers — a view over existing memory instead of a copy of it.
- Keep macros for boilerplate and DSLs. A macro is expanded at compile time and its errors point at the expansion, so anything expressible with generics or a method should not be a macro.
- Pass ownership between fibers through a `Channel` instead of sharing mutable state; that is the model the scheduler is built for.
- Use `Hash#[]?` and `Array#[]?` when a key or index may be absent; `[]` raises, `[]?` returns `Nil`, and the difference is a runtime crash versus a union.
- Type money as `BigDecimal` or as integer minor units, and time as `Time.utc` with an explicit `Time::Location`; `Float64` and `Time.local` both look right until the first reconciliation.
- Rescue narrowly and re-raise or log: `rescue e : SpecificError` documents what can fail, while a bare `rescue` hides every bug in the block.
- Implement `each` and `include Enumerable` rather than writing `map`/`select`/`sum` by hand on a custom collection; you get forty methods and correct laziness for one method of work.
- Define `<=>` and `include Comparable` for value types that get sorted; the comparison operators and `between?` follow for free.

## Common tasks, with code

### A small HTTP service, standard library only

No framework, no dependencies, one file plus a module. This is the shape most Crystal services start as, and Kemal or Lucky only earns its place once routing or templating gets real.

```crystal
# src/readings/store.cr
require "json"

module Readings
  struct Reading
    include JSON::Serializable

    getter device : String
    getter celsius : Float64
  end

  # Thread-safe by construction: every read and write takes the mutex.
  class Store
    def initialize
      @by_device = Hash(String, Array(Float64)).new
      @lock = Mutex.new
    end

    def add(reading : Reading) : Nil
      @lock.synchronize do
        (@by_device[reading.device] ||= [] of Float64) << reading.celsius
      end
    end

    def mean(device : String) : Float64?
      values = @lock.synchronize { @by_device[device]? }
      return nil if values.nil? || values.empty?
      values.sum / values.size
    end

    def devices : Array(String)
      @lock.synchronize { @by_device.keys }
    end
  end
end
```

```crystal
# src/app.cr
require "http/server"
require "json"
require "./readings/store"

store = Readings::Store.new

server = HTTP::Server.new do |context|
  request = context.request
  response = context.response

  case {request.method, request.path}
  when {"POST", "/readings"}
    body = request.body.try(&.gets_to_end) || ""
    begin
      store.add Readings::Reading.from_json(body)
      response.status_code = 201
      response.print %({"ok":true})
    rescue JSON::ParseException
      response.status_code = 400
      response.print %({"error":"bad json"})
    end
  when {"GET", "/mean"}
    device = request.query_params["device"]?
    mean = device.try { |d| store.mean(d) }
    if mean
      response.print %({"device":#{device.to_json},"mean":#{mean}})
    else
      response.status_code = 404
      response.print %({"error":"no readings"})
    end
  when {"GET", "/devices"}
    response.content_type = "application/json"
    response.print store.devices.to_json
  else
    response.status_code = 404
    response.print %({"error":"not found"})
  end
end

address = server.bind_tcp "0.0.0.0", 8080
Log.info { "listening on http://#{address}" }
server.listen
```

The details worth copying: `request.query_params["device"]?` returns `String?` rather than raising, `device.try { |d| ... }` narrows inside the block, and `if mean` narrows `Float64?` to `Float64` so the interpolation cannot print a nil. `Log` is in the standard library and writes to stderr by default.

### A spec for it

```crystal
# spec/readings/store_spec.cr
require "spec"
require "../../src/readings/store"

describe Readings::Store do
  it "averages the readings for one device" do
    store = Readings::Store.new
    store.add Readings::Reading.from_json(%({"device":"a","celsius":20.0}))
    store.add Readings::Reading.from_json(%({"device":"a","celsius":22.0}))
    store.mean("a").should eq 21.0
  end

  it "returns nil for an unknown device" do
    Readings::Store.new.mean("nope").should be_nil
  end

  it "keeps devices separate" do
    store = Readings::Store.new
    store.add Readings::Reading.from_json(%({"device":"a","celsius":1.0}))
    store.add Readings::Reading.from_json(%({"device":"b","celsius":9.0}))
    store.mean("b").should eq 9.0
    store.devices.sort.should eq ["a", "b"]
  end

  it "raises on a payload missing a field" do
    expect_raises(JSON::SerializableError) do
      Readings::Reading.from_json(%({"device":"a"}))
    end
  end
end
```

### A fiber pool over a channel

```crystal
require "http/client"

def fetch_all(urls : Array(String), workers : Int32 = 8) : Array(String)
  jobs = Channel(String).new(urls.size)
  results = Channel(String).new(urls.size)

  urls.each { |url| jobs.send(url) }
  jobs.close                       # closing is the end-of-stream signal

  done = Channel(Nil).new(workers)
  workers.times do
    spawn do
      while url = jobs.receive?
        body = begin
          HTTP::Client.get(url).body
        rescue ex : Exception
          "error: #{ex.message}"
        end
        results.send(body)
      end
      done.send(nil)
    end
  end

  workers.times { done.receive }
  results.close
  results.to_a
end
```

`receive?` returns `Nil` when the channel is closed, which is what ends each worker — that is the whole shutdown protocol, and it is why `jobs.close` must happen before the workers are awaited. A `spawn` whose body raises does not report the failure to the spawning fiber; it goes to the event loop's exception handler and the work simply stops, so every worker body needs its own `rescue`.

## Testing and CI

`crystal spec` compiles and runs the specs, and the whole suite runs in one process — which makes it fast and means class variables, constants and memoised singletons leak between examples. That is the usual cause of a spec that passes alone and fails in the suite.

- `crystal spec spec/foo_spec.cr:42` runs the example at that line. This is the fastest way to iterate on one failure.
- `--tag slow` / `--tag ~slow` selects or excludes examples tagged `it "does a thing", tags: "slow" do`.
- `Spec.before_each` / `Spec.after_each` for per-example setup; `before_all` for expensive fixtures that are safe to share.
- `expect_raises(ErrorType) { ... }` for failure paths; `should be_nil`, `should be_true`, `should contain`, `should be_close(21.0, 0.001)` for floats.
- `pending "not implemented yet"` keeps a known gap visible without failing the build.

A CI job is short because the toolchain does everything:

```yaml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    container: crystallang/crystal:latest
    steps:
      - uses: actions/checkout@v4
      - run: shards install
      - run: crystal tool format --check src spec
      - run: bin/ameba
      - run: crystal spec --no-color
      - run: crystal build src/app.cr --release
```

`crystal tool format --check` exits non-zero when a file is not formatted, which is the only enforcement the language gives you. `bin/ameba` assumes Ameba is a development dependency in `shard.yml`; without that line the step fails on a missing binary.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Calling a method on a `Nil`-including union | compile error `undefined method 'foo' for Nil` | narrow first: `if x`, `x.try(&.foo)`, `x \|\| default` |
| `not_nil!` on a value that can be nil | `NilAssertionError` at runtime, only on the bad path | handle the nil branch; keep `not_nil!` for proven invariants |
| Empty collection literal | `Array(NoReturn)` or `Hash(NoReturn, NoReturn)`, then bizarre method errors | annotate: `[] of Int32`, `{} of String => Int32` |
| Instance variable whose type cannot be inferred | `can't infer the type of instance variable '@x' of Foo` | declare it: `@x : Int32` |
| Struct passed to a method and mutated inside | the caller's value is unchanged | return the new value, or use a `class` for shared mutable state |
| `Hash#[]` on a possibly-missing key | `KeyError` at runtime | `h[key]?` plus a branch, or `h.fetch(key, default)` |
| Broad `rescue` around a block | real bugs swallowed, the program limps on with bad state | rescue a named exception class, log, and re-raise what you cannot handle |
| Unbounded `spawn` | memory growth and scheduler thrash under load | a bounded worker pool fed by a `Channel` |
| Unbuffered channel with no receiver | the program hangs with no error and no CPU use | give the channel a capacity, or guarantee a receiver before sending |
| Send or receive on a closed channel | `Channel::ClosedError` | check `closed?`, or treat close as the end-of-stream signal |
| Shared mutable object across fibers | wrong results only under parallelism, never in tests | `Mutex`/`Atomic`, or move ownership through a channel |
| Exception raised inside a `spawn`ed fiber | the failure never reaches the spawning fiber; the work just stops | wrap the body in `begin`/`rescue` and report through a channel |
| `Float64` for money | cent-level drift accumulating in totals | integer minor units or `BigDecimal` |
| Macro-heavy DSL | errors point into expanded code and compile time explodes | move logic into methods and generics |

## Debugging

There is no Crystal debugger, so the workflow is: build with symbols, then drive gdb or lldb. `crystal build --debug src/myapp.cr` keeps DWARF information and disables the aggressive inlining that makes stack frames vanish; attach with `gdb ./myapp` (or `lldb ./myapp`), `break` on a function or a `file:line`, and `bt` for the backtrace. Crystal's methods survive into the debug info in mangled form, so `break src/myapp/foo.cr:42` is the reliable way in, with tab-completion on the mangled symbol if you need a specific overload, though local variables in optimised builds may be shown as `<optimized out>`.

A runtime stack trace from `raise` or an unhandled exception lists frames as `from src/myapp/foo.cr:12:7 in 'Foo#bar'`. Read the top three frames: those are your code, and everything below is the standard library and the prelude. For a compile-time failure the trace is different — the compiler prints a chain like `instantiating 'Foo#bar()'` and only the last line names the real type problem, which is why `--error-trace` matters.

```bash
crystal build --error-trace src/myapp.cr        # the whole inference chain, not just the leaf error
crystal build --no-codegen src/myapp.cr         # type-check only; seconds instead of a full build
crystal tool expand -c src/app.cr:10:5 src/app.cr   # what did this macro actually generate?
crystal tool context -c src/app.cr:10:5 src/app.cr  # what type does the compiler think this is?
crystal tool implementations -c src/app.cr:10:5 src/app.cr  # which overloads can this call reach?
crystal tool hierarchy src/app.cr               # class/struct tree with sizes
crystal tool unreachable --check src/app.cr     # dead code, and a CI gate for it
crystal spec spec/foo_spec.cr:42                # rerun the single failing example
```

`crystal tool expand` is the one to reach for first when a macro is involved. It prints the code the macro generated, at the call site, which turns "why is this method missing" into a two-line answer.

Three tells that identify the usual culprit: `undefined method 'x' for Nil` always means a union you never narrowed, not a missing method — look for the `[]?`/`find`/`try` that produced it; a spec that passes alone and fails in the suite means leaked class-level or constant state, since the whole suite runs in one process; and a program that finishes its work but never exits means a fiber waiting on a channel that nobody will send to.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `undefined method 'foo' for Nil` | the receiver's type includes `Nil` | narrow the union: `if x = maybe`, `x.try`, `x \|\| default` |
| `Nil assertion failed (NilAssertionError)` | a `not_nil!` on a nil value | replace with a real branch; the assertion was the bug, not the fix |
| `can't infer the type of instance variable '@x' of Foo` | the ivar is only assigned inside a branch | declare `@x : Int32`, or initialise it in `initialize` |
| `can't infer the type of instance variable '@x'` on an empty literal | `@x = []` gives no element type | `@x = [] of Int32` |
| `no overload matches 'Array(Int32)#[]' with type String` | the argument type is wrong for every overload | read the listed overloads; usually a string where an index was expected |
| `method Foo#bar must return String but it is returning (String \| Nil)` | a branch returns nil from a typed method | handle the nil path, or widen the return type to `String?` |
| `undefined constant Foo` | the file defining it was never required | add the `require "./foo"` on the path that needs it |
| `can't find file 'foo'` | wrong require path, or a shard that was never installed | fix the relative path, run `shards install` |
| `instantiating 'Foo#bar()':` followed by a type error | the compiler is showing the call chain to the failure | rerun with `--error-trace` and fix the innermost line |
| `Index out of bounds (IndexError)` | array or string index past the end | `arr[i]?`, or guard with `size` |
| `Missing hash key: "k" (KeyError)` | `Hash#[]` on an absent key | `h["k"]?`, `fetch` with a default, or `has_key?` |
| `Channel::ClosedError` | send or receive after close | check `closed?`; a closed channel is an end-of-stream signal, not an error |
| `undefined local variable or method 'x'` | a name the compiler cannot resolve in scope | check spelling, or the block parameter shadowing it |

## Performance

Cost concentrates in allocation and dispatch: every `class` instance, closure, string interpolation and array growth is a GC-visible allocation, and every call on a wide union may check several types. Compile-time inference is free at runtime, but large unions and heavy generics make the binary and the compile slow, which is a different problem people often confuse with runtime speed.

Measure in this order: rebuild with `--release` before believing any number (an unoptimized build can be an order of magnitude slower and will send you after the wrong function), then `perf record -g ./myapp` and `perf report` for a profile, or `valgrind --tool=callgrind` for call counts; add `--debug` to the release build so the profile has symbols. Use `GC.stats` to check heap growth if you suspect allocation pressure.

Wins, in the order they usually pay: build with `--release`; remove allocation from hot loops (string interpolation, temporary arrays, block-created closures); use `String::Builder` or `String.build` instead of `+=`; switch numeric buffers to `Slice`/`StaticArray`/`Pointer`; make small hot values `struct`s so they never reach the heap; replace `Array` scans with a `Hash`/`Set` index; and buffer IO (`IO::Buffered`, larger read buffers) instead of many small reads.

A common waste of time is sprinkling `@[AlwaysInline]` on methods. LLVM already inlines what is worth inlining at `-O3`; the annotation mostly increases compile time and makes profiles harder to read. If a function is not being inlined, the reason is usually that it is large or virtual, and neither is fixed by the annotation.

## Security

- **Shell injection through `Process.run` or backticks.** Interpolating a user string into a command runs it through a shell. Pass an argv array (`Process.run("git", ["log", path])`) so no shell parses the value.
- **SQL built by string interpolation.** `db.query("... WHERE id = #{id}")` is injection by construction; use the driver's placeholder form `db.query("... WHERE id = ?", id)`.
- **TLS verification disabled.** Crystal's `HTTP::Client` verifies by default, and the recurring defect is copying a snippet that passes an insecure `OpenSSL::SSL::Context::Client`. Leave verification on and add the CA instead.
- **Predictable tokens from `Random`.** `Random.rand` and `Random::Secure` are different things: use `Random::Secure.hex(32)` for anything security-relevant, never the default PRNG.
- **Token comparison with `==`.** String equality exits early and leaks timing; use a constant-time comparison for secrets and MACs.
- **Path traversal in file handling.** `File.read(File.join(dir, user_input))` escapes the directory on `../`. Expand and verify the resolved path still starts with the intended prefix.
- **Unbounded deserialisation.** `JSON.parse`/`YAML.parse` on attacker-controlled input can allocate enormous structures; prefer `JSON::Serializable` into typed fields and cap request body sizes at the server.
- **Secrets captured at compile time.** A macro that reads an environment variable and interpolates it bakes the value into the binary, where it is readable with `strings`.

## Ecosystem and libraries

Small, and honest about it. The standard library covers HTTP client and server, JSON, YAML, XML, crypto and TLS, compression, `BigDecimal`, logging, `OptionParser`, `URI`, `Socket`, `Process` and the spec framework — enough that a service can ship with zero dependencies.

- **Kemal** — Sinatra-style routing. The default choice for a small JSON API.
- **Lucky** — full framework with typed routes, ORM (Avram) and HTML templates. The largest opinionated stack in the ecosystem.
- **Athena** — a newer framework with an emphasis on typed handlers and no magic.
- **`crystal-db` + `crystal-pg` / `crystal-mysql` / `crystal-sqlite3`** — the DB layer, with a common `DB` API across drivers.
- **`ameba`** — the linter; the only one.
- **`crystal-lang/crystal` shards index** — the community catalogue on GitHub; it is the de facto search.

The realistic constraint: for any given problem there are one or two shards, not twenty, and some are maintained by a single person. Check the last commit date and the number of open issues before adopting one, and prefer the standard library even when a shard is more convenient — a shard that stops compiling on the next Crystal release is a migration you own.

## Interop and FFI

Crystal binds to C directly, with no generator and no header parsing. You declare the ABI and the compiler trusts you:

```crystal
@[Link("sqlite3")]
lib LibSQLite3
  type DB = Void*
  type Stmt = Void*

  fun open(filename : UInt8*, db : DB*) : Int32
  fun close(db : DB) : Int32
  fun errmsg(db : DB) : UInt8*
  fun libversion : UInt8*
end

db = Pointer(Void).null
if LibSQLite3.open(":memory:", pointerof(db)) != 0
  raise "sqlite open failed: #{String.new(LibSQLite3.errmsg(db))}"
end
puts String.new(LibSQLite3.libversion)
LibSQLite3.close(db)
```

The pieces: `@[Link("sqlite3")]` passes `-lsqlite3` to the linker, `lib` declares the external functions and types, `fun` declares one function, and `type X = Y` is an alias inside the binding. `pointerof(db)` gives the address of a local, `Pointer(Void).null` is the null pointer, and `String.new(ptr)` copies a C string — which is the part people forget, because the returned buffer belongs to the library and is freed by the next call.

Callbacks go the other way through `Proc`:

```crystal
alias CompareFn = (Int32, Int32 -> Int32)

lib LibC
  fun qsort(base : Void*, nmemb : LibC::SizeT, size : LibC::SizeT, compar : CompareFn) : Void
end

values = [3, 1, 2]
cmp = ->(a : Int32, b : Int32) { a <=> b }
LibC.qsort(values.to_unsafe, values.size, sizeof(Int32), cmp)
```

Rules that keep FFI safe: a `fun` declared with the wrong signature is undefined behaviour, not a link error; pass `Slice` and convert with `to_unsafe` at the boundary; wrap every pointer in a Crystal class that frees it in `finalize` or an explicit `close`; and never let an exception cross into C. `unsafe { }` is only a marker that you are doing pointer arithmetic deliberately — it disables no checks.

## Where it hurts at scale

- **Compile time.** Every generic instantiation and macro expansion costs, and a mid-sized service takes tens of seconds cold and several seconds incrementally. Splitting binaries, `--no-codegen` for type checks, and pruning unions are the levers.
- **Single-threaded by default.** Throughput comes from I/O concurrency, not cores. If a workload is CPU-bound you must move to execution contexts, and then every piece of shared mutable state becomes a correctness question the compiler cannot answer.
- **No debugger and no LSP maturity.** gdb works but is a step down from a native debugger; editor support via the Crystal language server is usable but slower than what Go or TypeScript developers expect.
- **Ecosystem depth.** The one-shard-per-problem situation means you will write more yourself, and every dependency is a single-maintainer risk. Budget for vendoring the important ones.

## Review checklist

1. Every `not_nil!` is justified by an invariant stated nearby, and unions are narrowed rather than asserted.
2. Empty collection literals carry an element type (`[] of Int32`, `{} of String => Int32`).
3. Instance variables that are only conditionally assigned have explicit type annotations.
4. `rescue` names a specific exception class, logs, and re-raises what it cannot handle.
5. Fibers are bounded by a pool; shared mutable state is behind a `Mutex`/`Atomic` or replaced by channel ownership.
6. Channels have a defined close protocol; sends and receives handle `closed?`.
7. Money is integer minor units or `BigDecimal`; time is UTC with an explicit location.
8. Hot loops do not build strings with `+=` or allocate closures per iteration.
9. `crystal tool format --check` and `ameba` are clean on the changed files.
10. `crystal spec` covers the nil, empty and error paths of the new code, not just the happy one.
11. The change has been built and exercised with `--release`, not only in a debug build.
12. Any new shard is in `shard.yml` with a version constraint, and `shard.lock` is updated.
13. Every `lib` binding's `fun` signature matches the C header, and every returned pointer has a documented owner.
14. Public methods have return-type annotations at the module boundary, so inference errors stay local.

## Primary sources and version checks

- [Crystal language reference](https://crystal-lang.org/reference/)
- [Crystal API documentation — standard library](https://crystal-lang.org/api/)
- [Crystal installation and platform support](https://crystal-lang.org/install/)
- [Crystal compiler release notes](https://github.com/crystal-lang/crystal/releases)
- [Shards — the dependency manager](https://github.com/crystal-lang/shards)
- [Ameba — the linter and its rules](https://github.com/crystal-ameba/ameba)
