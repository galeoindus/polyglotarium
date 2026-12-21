# Lua

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm: procedural, functional, OO through metatables; dynamic, eight types, no static checking |
| Runtime or VM | Register-based bytecode VM in `lua` (5.5.1 current); LuaJIT 2.1 as a faster Lua 5.1-compatible alternative; Luau is Roblox's divergent dialect |
| Package and build tool | LuaRocks (`luarocks make` for a local rockspec, `luarocks install` for the registry); pure Lua needs no build step |
| Test runner | busted (luaunit as an alternative) |
| Linter | luacheck |
| Formatter | StyLua |
| Debugger | `debug` library plus `mobdebug` remote debugging (ZeroBrane Studio); `luac -p` for a parse check |
| Profiler | `luajit -jp` (built-in `jit.p` sampler); `debug.sethook` samplers on PUC Lua |

## Snapshot

Lua is dynamically typed with exactly eight types — nil, boolean, number, string, function, userdata, thread, table — and tables are the only composite: array, map, record and object at once, indexed from 1. Since 5.3 numbers have integer and float subtypes with distinct arithmetic, and `math.type` tells them apart; tables are reference values, everything else is copied. Memory is managed by an incremental mark-and-sweep collector, with a generational mode available since 5.4 and major collections made incremental in 5.5, plus weak tables and `__gc` finalizers for the edges. Concurrency is coroutines: cooperative, non-preemptive, all inside one OS thread — real parallelism means one `lua_State` per thread over the C API, never shared tables. The reference implementation is portable C built with `make` and run as `lua file.lua`, or embedded through the C API (`luaL_newstate`, `luaL_openlibs`, `lua_pcallk`). Today it is game scripting (Roblox Luau, LÖVE, Defold), Neovim configuration and plugins, Redis server-side scripts, OpenResty/nginx, Wireshark dissectors, and firmware on devices with kilobytes of RAM.

## Project structure

```
myrock/
├── myrock-1.0-1.rockspec   # name-version-revision; source url, dependencies, build modules
├── src/
│   └── myrock/
│       ├── init.lua        # `require "myrock"` loads this file
│       └── util.lua        # `require "myrock.util"`
├── bin/
│   └── myrock              # CLI entry point that luarocks installs on PATH
├── spec/
│   ├── util_spec.lua       # busted: describe / it / assert
│   └── .busted             # optional per-project busted config
├── .luacheckrc             # std, allowed globals, line length
├── stylua.toml             # formatter config
└── Makefile                # optional: build the C module, run tests and luacheck
```

Module paths must mirror the `require` name — `require "myrock.util"` becomes `myrock/util.lua` found through `package.path`, so a file in the wrong directory is simply "not found". Beginners put `spec/` inside `src/` so tests ship inside the installed rock, and they mutate `package.path` at the top of a library file instead of declaring the module in the rockspec. A third trap is having both `foo.lua` and `foo/init.lua`: which one wins depends on `package.path` order.

## Toolchain

```bash
# create a project skeleton
luarocks init myrock                 # rockspec + src/ + bin/ layout
lua -e 'print(_VERSION)'

# dependencies
luarocks install busted
luarocks install luacheck
luarocks install luacov
luarocks show myrock                 # where it is installed, what it depends on
luarocks make                        # build and install the local rockspec
luarocks make --local                # into ~/.luarocks, no root needed

# run
lua main.lua
lua -l myrock -e 'print(myrock.version)'
lua -i main.lua                      # run, then drop into the REPL with globals visible
luajit main.lua                      # JIT, Lua 5.1 semantics

# test
busted
busted spec/util_spec.lua
busted --coverage                    # needs luacov installed
luacov                               # writes luacov.report.out

# lint and format
luacheck .
luacheck --std luajit --no-max-line-length src
stylua .
stylua --check .

# syntax check (there is no type checker; check parsing and bytecode)
luac -p main.lua                     # parse only, write no output file
luac -l -p main.lua                  # disassemble: constants, locals, upvalues
luajit -bl main.lua                  # LuaJIT bytecode listing

# package and publish
luarocks pack myrock-1.0-1.rockspec
luarocks upload myrock-1.0-1.rockspec --api-key="$LUAROCKS_KEY"

# debug and profile
lua -e 'local f = assert(loadfile("main.lua")); local ok, err = xpcall(f, debug.traceback); print(ok, err)'
luajit -jv main.lua                  # trace verbose: what the JIT compiled, and why it aborted
luajit -jp main.lua                  # built-in sampling profiler
luajit -jp=v main.lua                # verbose profile output
```

`luac -p` is the fastest sanity check in the language: it catches every syntax error without executing a line. `xpcall(f, debug.traceback)` is the only way to get a stack trace out of an error in stock Lua — a bare `pcall` throws the stack away.

## Idioms that matter

- Declare every variable `local`. Globals are hash lookups on the environment table, and a typo in an assignment silently creates a new global instead of failing.
- Cache hot globals into locals: `local insert, concat = table.insert, table.concat` at the top of a module removes an environment lookup from every iteration.
- Build strings with `table.concat`. `s = s .. chunk` in a loop allocates a new string per iteration and is quadratic.
- `#t` is only defined for a sequence — a table with keys 1..n and no holes. Track the count yourself for anything sparse; `nil` truncates the array part.
- Use numeric `for` or `ipairs` for arrays and `pairs` for maps, and never rely on `pairs` order — it is unspecified, so output and tests that depend on it are flaky.
- Return `nil, "message"` for an expected failure and `error()` for a programmer error; wrap with `pcall`/`xpcall` only where you can act on the failure, and always check the returned status.
- Forward varargs explicitly — `local function f(...) return g(...) end` — and use `table.pack`/`select('#', ...)` when nils in the middle must survive.
- Integers and floats are different types: `/` always yields a float, `//` floors, `%` follows the floor rule. Guard with `math.type(x)` and `math.tointeger(x)` when a value crosses a JSON or C boundary.
- OO is `setmetatable(instance, {__index = Class})` with the metatable created once per class in a local, not per instance; `__index` may be a table or a function, and recursion through it needs a base case that returns nil.
- Never mutate a table while iterating it with `pairs`/`next`; collect the keys, then act.
- Since 5.5 for-loop variables are read-only and globals can be declared; in 5.4-and-earlier code, reassigning a `for` variable compiles and is almost always a bug.
- `os.clock()` measures CPU time, `os.time()` wall-clock seconds, and `os.time{...}` interprets the table as *local* time — never use it for elapsed timing.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Missing `local` | A typo becomes a global, silently nil at read time; `attempt to index a nil value (global 'cfg')` | `local` everywhere; luacheck flags undefined globals |
| `nil` hole in a sequence | `#t` returns a smaller number than expected, `ipairs` stops early | No holes; `table.remove` to delete; a sentinel value if nil is meaningful |
| String concatenation in a loop | Runtime grows quadratically with input size | Accumulate into a table and `table.concat(t)` once |
| `pcall` result ignored | Failures disappear; the caller sees `nil` and a wrong-looking bug far away | Check the boolean, log the message, propagate as `nil, err` |
| 1-based indexing against 0-based data | Off-by-one in every loop over a C array or a JSON list | Convert once at the boundary and comment the index base |
| Numbers arriving as floats | `tostring` gives `5.0`, `%d` formatting errors, IDs compare unequal | `math.tointeger`, `//`, and an explicit conversion at the boundary |
| Mutating a table during `pairs`/`ipairs` | Skipped elements, or a repeated visit | Collect keys first, or build a new table |
| Metatable `__index` chain without a base case | `stack overflow` or `C stack overflow` on a missing field | Terminate the chain; return nil from the fallback function |
| Coroutine resumed after it died | `cannot resume dead coroutine` | Track status; create a fresh coroutine instead of reusing |
| `error()` with a non-string, non-table value | The message is lost or printed as a bare value | `error("msg", 2)` for position, or a table with a `__tostring` |
| `table.sort` with an inconsistent comparator | `invalid order function for sorting`, or a wrong order | Comparator must be a strict weak order: return `a < b`, never `a <= b` |
| Too many locals in one function | `too many local variables (limit is 200)` at load time | Split the function; move constants to module scope |
| Pattern syntax mistaken for regex | `string.find` returns nothing on `a.b` because `.` is a magic character | Escape magic characters with `%`; patterns are not PCRE |
| `require` name and file path disagree | `module 'x.y' not found` though the file exists | Path mirrors the dotted name; check `package.path` |
| `math.randomseed(os.time())` in a library | Two processes started in the same second produce identical sequences | Seed once at program start, or use a CSPRNG for anything security-relevant |
| Float accumulation in counters | Totals drift by small amounts; equality tests fail | Integers for counts, `math.floor(x + 0.5)` only for display |
| A table used as both array and set | `#` gives a meaningless number | Two tables, or a set with a separate count field |

## Debugging

Lua has no built-in debugger in the standalone interpreter, so the practical stack is: `print` to stderr, `debug.traceback`, and a real remote debugger when that stops scaling.

Attach one by installing `mobdebug` (`luarocks install mobdebug`) and adding `require("mobdebug").start()` at the point you want to break — it connects to ZeroBrane Studio, which then gives you breakpoints, stepping, watches and a stack view. For embedded hosts (Neovim, Redis, nginx) use the host's own tooling: `:lua print(vim.inspect(x))` and `:messages` in Neovim, `redis-cli --ldb` for Redis scripts, `content_by_lua` error logs in OpenResty.

A Lua error message names the *operation* and the *value's origin*, not the call site: `attempt to index a nil value (field 'config')` tells you the field, and the traceback gives the line. With `xpcall(f, debug.traceback)` you get file:line for every frame; with a bare `pcall` you get the message only, which is why the traceback version matters.

```bash
luac -p main.lua                          # syntax only — run this before anything else
lua -e 'print(package.path)'              # why a require fails
luacheck . --codes                        # undefined globals, unused locals, shadowing
lua -e 'local f=assert(loadfile("x.lua")); print(xpcall(f, debug.traceback))'
luajit -jv main.lua                       # "NYI: ..." lines show what defeated the JIT
luajit -jp main.lua                       # where the time actually goes
lua -e 'print(collectgarbage("count"))'   # live heap in KB, before and after a phase
```

Inside a function, `debug.getinfo(2, "Sl")` returns the caller's `short_src` and `currentline` — the cheapest way to build your own trace. `debug.sethook(f, "", 10000)` installs a count hook that samples the running line and gives you a poor man's profiler on PUC Lua.

Three tells identify the usual culprit. An error naming a *global* means a missing `local`. An error inside a deep field chain (`field 'x'` on a value that should be a table) usually means an earlier function returned `nil` because its own error was swallowed by an unchecked `pcall`. A loop that silently processes fewer items than expected, or a `#t` that disagrees with reality, means a nil hole or a table mutated during iteration.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `attempt to index a nil value (global 'cfg')` | A global was read before it was ever assigned | Missing `local` on the assignment, or the module was never required |
| `attempt to index a nil value (field 'items')` | A field you assumed was a table is nil | Trace the producer; often a `pcall` that returned nil and hid the error |
| `attempt to call a nil value (method 'close')` | The method does not exist on that object | Wrong name, wrong metatable, or a typo in the method table |
| `attempt to concatenate a nil value (local 'name')` | `..` with nil | Default it (`name or ""`) or fix the source of the nil |
| `attempt to compare number with nil` | `<`/`<=` between incompatible types | Convert or default the operand before comparing |
| `bad argument #1 to 'insert' (table expected, got nil)` | The container itself is nil | Check the variable, not the argument you were looking at |
| `module 'foo' not found: no field package.preload['foo']` | `require` searched `package.path`/`cpath` and failed | File path must mirror the dotted name; check `package.path` and `LUA_PATH` |
| `'<eof>' expected near 'end'` | Unbalanced block — one `end` too many, or a missing `then`/`do` | Count `function`/`if`/`for`/`while` against `end`; `luac -p` locates it |
| `stack overflow` or `C stack overflow` | Unbounded recursion, or a metatable `__index`/`__tostring` loop | Add a base case; check for a self-referencing `__index` |
| `cannot resume dead coroutine` | The coroutine already returned or errored | Track status; create a new coroutine per run |
| `invalid order function for sorting` | The comparator is not a strict weak order | Return `a < b` only; never `<=`, and never a non-transitive key |
| `number has no integer representation` | An integer operation on a float that is not integral (or is inf/nan) | `math.tointeger`, or keep the value a float and use float ops |
| `table index is nil` | Assigning `t[nil]` — usually a missing key in a loop | Fix the key computation; assert it before assigning |
| `too many local variables (limit is 200)` | One function declared more than 200 locals | Split it; move constants to module scope |

## Performance

The cost is where the garbage is. Lua is fast at everything except allocation: tables, closures, and intermediate strings dominate real profiles, followed by global lookups and metamethod dispatch on hot paths. In LuaJIT the picture changes — the cost becomes whatever defeats the trace compiler.

Measure before touching anything. On LuaJIT, `luajit -jp` gives a sampling profile and `luajit -jv` prints a `NYI:` line for every construct the JIT refused to compile, which is often the entire answer. On PUC Lua, use a count hook sampler or `os.clock()` around phases. Measure with the real workload size — Lua's constants are tiny and microbenchmarks mislead badly.

1. Make hot variables local. Locals are registers; globals are a hash lookup on the environment table.
2. Stop allocating in inner loops: hoist table literals, reuse buffers, avoid closures created per iteration.
3. Use `table.concat` for string building and `string.format` outside hot paths.
4. Cache library functions in locals (`local byte = string.byte`) when the call is inside a tight loop.
5. Reuse tables instead of creating them — clear with `for k in pairs(t) do t[k] = nil end`, or swap in a pooled table.
6. Pre-size where the runtime supports it: `table.create` on 5.5, `require("table.new")` on LuaJIT.
7. On LuaJIT, remove `NYI` constructs from hot loops — `pcall` in a tight loop is not compiled, and shows up as a trace abort, not as slow code.
8. Keep the collector in mind: `collectgarbage("count")` before and after a phase tells you whether you have a leak or just churn; 5.4+ has `collectgarbage("generational")` for allocation-heavy, short-lived workloads.

The optimisation that wastes time is micro-tuning PUC Lua — replacing `ipairs` with a manual counter, or `pairs` with `next` — when the same program under LuaJIT would be several times faster with no code change, or when the real cost is allocation you never measured. For anything CPU-bound, the first question is "why is this not running on LuaJIT?", not "how do I shave a lookup?".

## Security

- `load`/`loadstring` on untrusted input is arbitrary code execution. Every plugin system, config file and Redis `EVAL` path is this defect. Fix: do not evaluate untrusted source; if you must, load with `load(src, name, "t", sandbox_env)` and never with `"b"`.
- Sandbox escapes through the environment. Setting `_ENV` (or `setfenv` on 5.1) does not remove `debug`, `os`, `io`, `require` or `string.dump`, and `debug.getregistry` reaches everything. Fix: build a fresh environment containing only allowlisted functions, remove `debug` entirely, and remember `string.dump` plus `load` reconstitutes a function outside your environment.
- Loading bytecode from untrusted sources bypasses the compiler and can crash or corrupt the VM — the loader does not verify bytecode. Fix: `load(chunk, name, "t")` so only text is accepted, and never ship a `.luac` you did not produce.
- Shell injection through `os.execute` and `io.popen` with concatenated values. Fix: pass arguments as a list where the host allows it, or quote rigorously; on OpenResty prefer `ngx.pipe` with an argument vector.
- `package.path` containing `.` or a writable directory lets an attacker drop a file that shadows a real module. Fix: absolute, read-only module paths in production; check `package.path` in the same review as the dependency list.
- `math.random` is not a CSPRNG and is trivially predictable from a few outputs. Fix: never use it for tokens, session IDs or salts; use the host's CSPRNG (`luaossl`, `luasodium`, or the FFI to `getrandom`).
- Unbounded work from untrusted patterns and inputs: `string.find` with a `.-` pattern over a large string is quadratic, and a user-supplied regex in `ngx.re` is a ReDoS. Fix: bound input size, prefer literal `find(s, sub, 1, true)`, and set regex limits where the host provides them.

## Review checklist

1. Every variable is `local` unless a global is deliberate, and `luacheck` reports no undefined or unused globals.
2. No `nil` holes in any table used as a sequence; `#` is applied only to dense arrays.
3. No `..` accumulation inside a loop — `table.concat` or a buffer instead.
4. Every `pcall`/`xpcall` checks the status and logs or propagates the message.
5. `xpcall(..., debug.traceback)` at the top-level entry point, so real crashes produce a trace.
6. Index base is consistent and any conversion from 0-based data happens in one place.
7. No table is mutated while being iterated; keys are collected first.
8. Numbers that cross a boundary (JSON, C, database) are explicitly converted with `math.type`/`math.tointeger`.
9. `luac -p` passes, `luacheck` is clean, and `stylua --check` reports no diff.
10. Tests cover the error paths, not only the happy path, and `busted` passes from a clean checkout.
11. No `load`, `os.execute`, `io.popen` or `debug` usage on data that came from outside the process.
12. Any randomness used for a token, ID or salt comes from a CSPRNG, not `math.random`.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.lua.org/manual/](https://www.lua.org/manual/)
