# Lua

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm: procedural, functional, OO through metatables; dynamic, exactly eight types, no static checking |
| Types | nil, boolean, number, string, function, userdata, thread, table — the table is the only composite, and it is array, map, record and object at once |
| Runtime or VM | Register-based bytecode VM inside `lua` (5.5.1 is the current release, 2026-08-03); LuaJIT 2.1 is a separate JIT for the 5.1 language; Luau is Roblox's divergent dialect |
| Package and build tool | LuaRocks (`luarocks make` for a local rockspec, `luarocks install` for the registry); pure Lua needs no build step, C modules build through the rockspec's `build` table |
| Test runner | busted (luaunit, and plain `assert` in a script, as alternatives) |
| Linter | luacheck; LuaLS adds a dynamic type checker on top of EmmyLua annotations |
| Formatter | StyLua (`stylua.toml`); LuaLS ships a second, weaker formatter |
| Language server | lua-language-server (`luals`), which supports 5.1 through 5.5 and LuaJIT and reads `.luarc.json` |
| Debugger | `debug` library plus `mobdebug` remote debugging (ZeroBrane Studio); `luac -p` for a parse check; `luajit -jv` for trace aborts |
| Profiler | `luajit -jp` (built-in `jit.p` sampler); `debug.sethook` count-hook samplers on PUC Lua; luacov for line coverage |
| Release cadence | Infrequent and deliberate: 5.4.0 in 2020, 5.5.0 on 2025-12-22, 5.5.1 on 2026-08-03, with 5.4.x still receiving bug fixes (5.4.9, 2026-08-25) |
| ABI stability | None across versions — precompiled chunks do not load in another version, and embedding C libraries must be recompiled |
| Licence | MIT |
| Where it is used | Roblox (Luau), Neovim configuration and plugins, Redis server-side scripts, OpenResty/nginx, Wireshark dissectors, LÖVE and Defold games, nmap NSE, pandoc filters, Adobe Lightroom, MediaWiki Scribunto, LuaTeX, firmware with kilobytes of RAM |

## Snapshot

Lua is dynamically typed with exactly eight types, and tables are the only composite: array, map, record and object at once, indexed from 1. Since 5.3 numbers have integer and float subtypes with distinct arithmetic, and `math.type` tells them apart; tables are reference values, everything else is copied on assignment. Memory is managed by an incremental mark-and-sweep collector, with a generational mode available since 5.4 and major collections made incremental in 5.5, plus weak tables and `__gc` finalizers for the edges. Concurrency is coroutines: cooperative, non-preemptive, all inside one OS thread — real parallelism means one `lua_State` per thread over the C API, never shared tables.

The reference implementation is portable C built with `make` and run as `lua file.lua`, or embedded through the C API (`luaL_newstate`, `luaL_openlibs`, `lua_pcallk`). That second mode is the one that matters: most Lua in the world never runs under the `lua` binary. Neovim, Redis, nginx, Wireshark, Roblox and Lightroom each ship their own interpreter, pin their own version, and expose their own libraries on top of it. "Lua 5.4" in a bug report is therefore a statement about a host application, not about a toolchain you control.

The 5.1 / 5.3+ split is the single most consequential fact after the table type. 5.1 is the language LuaJIT implements and the language most embedders still ship (Redis 7, older Neovim, countless game engines). 5.2 replaced `setfenv` with `_ENV`, added `goto` and yieldable `pcall`. 5.3 added the integer subtype, bitwise operators and `//`. 5.4 added `<const>`/`<close>` attributes, a generational collector and a corrected `math.random`. 5.5 (December 2025) added `global` declarations, made `for` control variables read-only, added `table.create`, and made major collections incremental. Code written against one of those is not code against the others, and `_VERSION` is the first thing to print when a snippet misbehaves.

## Language tour

A complete program, no host, no libraries:

```lua
-- wordfreq.lua: count words in a file, most frequent first
local M = {}

local function tokenize(line)
  local words = {}
  for w in line:gmatch("[%a'][%a'-]*") do
    words[#words + 1] = w:lower()
  end
  return words
end

function M.count(lines)
  local freq, order = {}, {}
  for _, line in ipairs(lines) do
    for _, w in ipairs(tokenize(line)) do
      if freq[w] == nil then
        freq[w] = 0
        order[#order + 1] = w        -- insertion order, for a stable tie-break
      end
      freq[w] = freq[w] + 1
    end
  end
  return freq, order
end

function M.top(freq, order, n)
  local ranked = {}
  for i = 1, #order do ranked[i] = order[i] end
  table.sort(ranked, function(a, b)
    if freq[a] ~= freq[b] then return freq[a] > freq[b] end
    return a < b                     -- strict weak order; never <=
  end)
  local out = {}
  local last = math.min(n or #ranked, #ranked)
  for i = 1, last do
    out[i] = { word = ranked[i], count = freq[ranked[i]] }
  end
  return out
end

return M
```

```lua
-- main.lua: lua main.lua corpus.txt
local wordfreq = require("wordfreq")

local path = assert(arg[1], "usage: lua main.lua <file>")
local lines = {}
for line in io.lines(path) do
  lines[#lines + 1] = line
end

local freq, order = wordfreq.count(lines)
for _, e in ipairs(wordfreq.top(freq, order, 10)) do
  print(string.format("%-20s %4d", e.word, e.count))
end
```

Two things in that program are idiomatic and worth naming: `require "wordfreq"` resolves through `package.path` to `wordfreq.lua` in the working directory, and `arg` is a table the standalone interpreter creates — inside Neovim or Redis there is no `arg`, and passing configuration through a global is how host-embedded Lua goes wrong.

### The 5.1 versus 5.3+ split, feature by feature

| Feature | 5.1 | 5.2 | 5.3 | 5.4 | 5.5 |
|---|---|---|---|---|---|
| Integer subtype, `math.type` | no | no | yes | yes | yes |
| Bitwise operators `& \| ~ << >>` | no (`bit` library) | no (`bit32`) | yes | yes | yes |
| Floor division `//` | no | no | yes | yes | yes |
| `goto` and labels | no | yes | yes | yes | yes |
| Environment | `setfenv`/`getfenv` | `_ENV` | `_ENV` | `_ENV` | `_ENV` |
| `unpack` | global `unpack` | `table.unpack` | `table.unpack` | `table.unpack` | `table.unpack` |
| `<const>` / `<close>` attributes | no | no | no | yes | yes |
| `global` declaration keyword | no | no | no | no | yes |
| Read-only `for` control variable | no | no | no | no | yes |
| `table.create` | no | no | no | no | yes |

Practical consequence: a library that must run under LuaJIT and Redis is a 5.1 library, so it cannot use `//`, bitwise operators, `goto` is available in LuaJIT but not in Redis's 5.1, and `table.unpack` does not exist. The standard workaround is a compat shim at the top of the module:

```lua
local unpack = table.unpack or unpack   -- 5.2+ or 5.1
local pack = table.pack or function(...) return { n = select("#", ...), ... } end
```

### Embedding rather than running standalone

The C API is the real interface. A minimal host:

```c
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>

int main(void) {
    lua_State *L = luaL_newstate();
    luaL_openlibs(L);

    if (luaL_loadfile(L, "main.lua") != LUA_OK ||
        lua_pcall(L, 0, 0, 0) != LUA_OK) {
        fprintf(stderr, "lua: %s\n", lua_tostring(L, -1));
        lua_close(L);
        return 1;
    }
    lua_close(L);
    return 0;
}
```

Build it against the library you actually ship: `cc host.c -I/usr/include/lua5.4 -llua5.4 -lm -o host`. Three rules that keep an embedding honest:

- The stack is the only channel. Every function you expose documents how many values it pops and pushes; a mismatch is not an error, it is silent stack corruption that surfaces later.
- `lua_pcall` is the only boundary that converts a Lua error into a status code. Anything called from a host callback must be protected.
- A `lua_State` is not thread-safe and must not be shared. One state per OS thread, or one state and a lock.

## Project structure

```text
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
├── .luarc.json             # LuaLS: runtime version, workspace libraries
├── stylua.toml             # formatter config
└── Makefile                # optional: build the C module, run tests and luacheck
```

Module paths must mirror the `require` name — `require "myrock.util"` becomes `myrock/util.lua` found through `package.path`, so a file in the wrong directory is simply "not found". Beginners put `spec/` inside `src/` so tests ship inside the installed rock, and they mutate `package.path` at the top of a library file instead of declaring the module in the rockspec. A third trap is having both `foo.lua` and `foo/init.lua`: which one wins depends on `package.path` order, and the answer differs between a source checkout and an installed rock.

A rockspec is a Lua file executed at build time: it declares `dependencies`, and a `build` table mapping module names to source files with `type = "builtin"` (or `"cmake"`/`"make"` for C sources). Because it runs at install time, it is also a supply-chain surface.

## Toolchain

```bash
# create a project skeleton
luarocks init myrock                 # rockspec + src/ + bin/ layout
lua -e 'print(_VERSION)'             # Lua 5.5 — always the first line of a bug report
luajit -v                            # LuaJIT 2.1.<commit timestamp>, not a semver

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

# lint and format
luacheck .
luacheck --std luajit --no-max-line-length src
stylua .
stylua --check .

# syntax check (there is no type checker; check parsing and bytecode)
luac -p main.lua                     # parse only, write no output file
luac -l -p main.lua                  # disassemble: constants, locals, upvalues

# package and publish
luarocks upload myrock-1.0-1.rockspec --api-key="$LUAROCKS_API_KEY"

# debug and profile
lua -e 'local f = assert(loadfile("main.lua")); local ok, err = xpcall(f, debug.traceback); print(ok, err)'
luajit -jv main.lua                  # trace verbose: what the JIT compiled, and why it aborted
luajit -jp main.lua                  # built-in sampling profiler
luajit -jp=v main.lua                # verbose profile output
```

`luac -p` is the fastest sanity check in the language: it catches every syntax error without executing a line. `xpcall(f, debug.traceback)` is the only way to get a stack trace out of an error in stock Lua — a bare `pcall` throws the stack away.

Two toolchain notes that save an afternoon. `luacheck --std luajit` (or `--std lua54`) is what stops a linter from flagging `goto`, `bit`, or 5.4 attributes as unknown syntax; put `std = "lua55"` in `.luacheckrc` instead of on the command line. And LuaLS is configured by `.luarc.json` with `"runtime.version"` set to the host's version, because a server configured for 5.4 will flag `global x = 1` and `table.create` as errors in 5.5 code.

## Common tasks, with code

### Documented types without a type system

Lua has no annotations the interpreter reads, but LuaLS and luacheck consume EmmyLua comments, which is the closest thing to a signature the ecosystem has: `---@param path string`, `---@return table<string,string>|nil config`, `---@return string|nil err`. That two-value return annotation is what makes a caller check the error; without it LuaLS reports a nil dereference on `config.foo` only when `diagnostics.strict` is on. Put them on every public function and let the editor carry the rest.

### Objects, once, without copying the metatable

```lua
-- before: a metatable per instance, and a method table per instance
local function Point(x, y)
  return setmetatable({ x = x, y = y }, {
    __index = { norm = function(self) return math.sqrt(self.x^2 + self.y^2) end },
  })
end

-- after: one metatable per class, held in a local
local Point = {}
Point.__index = Point

function Point.new(x, y)
  return setmetatable({ x = x, y = y }, Point)
end

function Point:norm()
  return math.sqrt(self.x * self.x + self.y * self.y)
end

function Point:__tostring()
  return string.format("Point(%g, %g)", self.x, self.y)
end
```

`Point.new` is a plain function; `Point:norm` is sugar for `Point.norm = function(self) ... end`. The `__tostring` definition in the second block belongs on the metatable, so it must be `Point.__tostring = ...` — writing `function Point:__tostring()` also works because `Point` *is* the metatable, which is why this pattern is so compact and why mixing up "class table" and "instance table" is the classic bug.

### A test

```lua
-- spec/util_spec.lua
local wf = require("wordfreq")

describe("wordfreq", function()
  it("counts case-insensitively", function()
    local freq = wf.count({ "The cat and the hat" })
    assert.equal(2, freq["the"])
    assert.equal(1, freq["cat"])
  end)

  it("breaks frequency ties alphabetically", function()
    local freq, order = wf.count({ "b a b a c" })
    local top = wf.top(freq, order, 2)
    assert.equal("a", top[1].word)
    assert.equal("b", top[2].word)
  end)

  it("returns an empty order for empty input", function()
    local _, order = wf.count({})
    assert.same({}, order)
  end)
end)
```

`assert.same` is deep equality; `assert.equal` is `==`. That distinction matters for tables, where `==` is identity.

### Calling into C without writing a C module

LuaJIT's FFI skips the binding layer entirely:

```lua
local ffi = require("ffi")

ffi.cdef[[
int snprintf(char *str, size_t size, const char *format, ...);
]]

local buf = ffi.new("char[64]")
ffi.C.snprintf(buf, 64, "%d/%s", 42, "ok")
print(ffi.string(buf))   --> 42/ok
```

Under PUC Lua the same call needs a compiled module or `package.loadlib`. This is the main reason performance-sensitive Lua targets LuaJIT.

## Coroutines, generators and schedulers

A coroutine is a function with its own stack that suspends at `coroutine.yield` and resumes where it stopped. There is no scheduler, no thread, no preemption: the coroutine runs until it yields or returns, and control goes back to whoever resumed it. Everything else — iterators, generators, streaming parsers, task systems — is built on six functions.

| Function | Returns | Note |
|---|---|---|
| `coroutine.create(f)` | thread | does not start it |
| `coroutine.resume(co, ...)` | `true, ...` or `false, err` | never raises; the error arrives as a value |
| `coroutine.yield(...)` | whatever the next `resume` passed | only inside the coroutine |
| `coroutine.status(co)` | `"suspended"`, `"running"`, `"normal"`, `"dead"` | `"normal"` means it resumed someone else |
| `coroutine.wrap(f)` | function | resumes for you and re-raises, without a traceback |
| `coroutine.close(co)` | `true` or `false, err` | 5.4+; runs pending `<close>` variables |

A generator, the smallest useful case:

```lua
local function range(n)
  return coroutine.wrap(function()
    for i = 1, n do coroutine.yield(i) end
  end)
end

for i in range(3) do io.write(i, " ") end   --> 1 2 3
```

`wrap` is the one to use in a `for` loop, because the loop protocol accepts only a function. `create`/`resume` is the one to use when you need the boolean, because `wrap` re-raises at the resume site and discards the stack: the message survives, the traceback does not.

The status names are what people get wrong. `"running"` is the coroutine that called `resume`; `"normal"` is a coroutine that resumed another and is therefore alive but not running; `"suspended"` has never started or is parked at a yield; `"dead"` returned or errored. A coroutine that died from an error looks exactly like one that finished, which is why the boolean must be checked on every resume:

```lua
local co = coroutine.create(function() error("boom") end)
print(coroutine.resume(co))     --> false   x.lua:1: boom
print(coroutine.status(co))     --> dead
print(coroutine.resume(co))     --> false   cannot resume dead coroutine
```

A producer that streams lines out of a file, which is the shape of most real generators:

```lua
local function lines(path)
  local f = assert(io.open(path, "r"))
  return coroutine.wrap(function()
    local buf = ""
    for chunk in f:lines(4096) do
      buf = buf .. chunk
      local last = 1
      for s, e in buf:gmatch("()\n()") do
        coroutine.yield(buf:sub(last, s - 1))
        last = e
      end
      buf = buf:sub(last)
    end
    if #buf > 0 then coroutine.yield(buf) end
    f:close()
  end)
end
```

Yielding across `pcall` works from 5.2 (where `pcall` became yieldable); on 5.1 it is `attempt to yield across metamethod/C-call boundary`. From 5.4 the C API has `lua_pcallk` and `lua_yieldk` with continuations, so a C function can yield and resume mid-call — the mechanism OpenResty uses to make blocking I/O look synchronous.

A cooperative scheduler in thirty lines, which is how you get concurrency without threads:

```lua
local Scheduler = {}
Scheduler.__index = Scheduler

function Scheduler.new() return setmetatable({ tasks = {} }, Scheduler) end

function Scheduler:spawn(fn, ...)
  local co = coroutine.create(fn)
  self.tasks[#self.tasks + 1] = { co = co, args = table.pack(...), first = true }
  return co
end

function Scheduler:step()
  local alive, failed = {}, 0
  for _, t in ipairs(self.tasks) do
    if coroutine.status(t.co) ~= "dead" then
      local ok, err
      if t.first then
        t.first = false
        ok, err = coroutine.resume(t.co, table.unpack(t.args, 1, t.args.n))
      else
        ok, err = coroutine.resume(t.co)
      end
      if ok then
        alive[#alive + 1] = t
      else
        failed = failed + 1
        io.stderr:write("task failed: ", tostring(err), "\n")
      end
    end
  end
  self.tasks = alive
  return #alive, failed
end

function Scheduler:run()
  while self:step() > 0 do end
end
```

Three rules keep a scheduler like that safe. A task must not call a blocking C function (`socket:receive`, `os.execute`, `io.read`) because that blocks the whole loop, not just the task. A task must not hold a lock across a yield unless you wrote the lock. And an error in one task must not kill the loop, so decide the policy explicitly — the `not ok` branch above is the whole of it: log and continue, or cancel the group.

The limits worth knowing: a coroutine's stack is a Lua stack, so deep recursion inside one hits `stack overflow` at roughly the same depth as ordinary recursion. You cannot resume a coroutine from inside itself — `attempt to resume a running coroutine` always means a callback resumed the wrong object, usually a global `co` shadowed by a nested call. And a coroutine is not a thread: two coroutines never run at the same time, so a long computation inside one blocks every other task, which is the difference between a scheduler and a runtime.

## Patterns, not regular expressions

`string.find`, `match`, `gmatch` and `gsub` implement Lua's own pattern language, and it is not PCRE: no alternation, no backreferences, no `{n,m}`, no lookaround, no flags. What it has fits in one table, and its captures are as capable as anything in `sed`.

| Class | Matches | Class | Matches |
|---|---|---|---|
| `%a` | letters | `%A` | not letters — any capital inverts a class |
| `%d` | digits | `%s` | whitespace |
| `%w` | alphanumeric | `%p` | punctuation |
| `%l` / `%u` | lower / upper | `%x` | hexadecimal digits |
| `%c` | control characters | `%g` | printable except space |
| `%.` | a literal dot | `%%` | a literal percent |

The magic characters are `^ $ ( ) % . [ ] * + - ?`. A dot in a pattern matches anything, so `string.find(s, "1.5")` matches `"125"`; the fix is `"1%.5"`. Anchors are `^` and `$`; repetition is `*` (greedy), `+`, `-` (lazy, the only lazy quantifier) and `?`; sets are `[abc]`, `[a-z]`, `[^0-9]`.

Four constructs do the work people reach for a regex engine for:

```lua
-- 1. captures: fields of a CSV line. ([^,]+) drops empty fields; see below.
local fields = {}
for field in ("a,b,,c"):gmatch("([^,]+)") do fields[#fields + 1] = field end
-- fields = {"a","b","c"}  -- the empty field is gone; use a position scan if it matters

-- 2. anchored captures: key and value of a config line
local k, v = ("timeout=30"):match("^([%w_]+)%s*=%s*(.-)%s*$")

-- 3. balanced match %bxy, for nested brackets
print(("a { b { c } d } e"):match("%b{}"))     --> { b { c } d }

-- 4. frontier pattern %f[set]: the boundary between "not in set" and "in set"
local n = 0
for _ in ("the cat sat"):gmatch("%f[%a]%a+") do n = n + 1 end   --> 3
```

`gsub` takes a replacement string, a table, or a function, and the function form is where it stops being a string function and becomes a transformer:

```lua
-- expand ${NAME} from a table, leaving unknown names untouched
local function expand(tmpl, env)
  return (tmpl:gsub("%${([%w_]+)}", function(name)
    local v = env[name]
    if v == nil then return nil end   -- nil or false leaves the match in place
    return tostring(v)
  end))
end
print(expand("hello ${who}, ${missing}", { who = "world" }))
--> hello world, ${missing}
```

Returning `nil` or `false` from a `gsub` replacement function leaves the match untouched — the only way to write a conditional substitution in one pass. The parentheses around the call matter too: `gsub` returns two values (the string and the count) and the parens truncate it to one, which bites the moment the result is used as an argument.

`string.format` is the other half of text work, and its verbs are C's: `%s %d %i %f %g %e %x %X %o %c %q %%`, with flags (`-`, `+`, `0`, space, `#`) and width/precision. `%q` is Lua-specific and emits a literal that can be read back by `load` — the correct way to quote a string into generated code, quotes and newlines included. `%s` calls `tostring`, so `%s` on a table gives `table: 0x...` and `%s` on a number uses the current float format.

The performance rule: `gmatch` over repeated `find` with a manual index, and `string.find(s, sub, 1, true)` — the fourth argument, `plain = true` — whenever you search for a literal. Plain find skips the pattern engine and is several times faster on long haystacks. Using a pattern for a literal substring is the most common accidental slowdown in Lua text code, and `find(s, "(")` without `plain` is not just slow — it fails with `unfinished capture`, because the parenthesis opened a capture group that never closed.

For real text the `utf8` library (5.3+) is the boundary: `utf8.len` counts code points, `utf8.codepoint`, `utf8.char`, `utf8.offset`, `utf8.codes` for iteration, `utf8.charpattern` for matching one character. Patterns work on bytes, so `%a` never matches `é` and a class applied to multi-byte input splits characters in half. On 5.1 there is no `utf8` library at all, which is one more reason a 5.1-targeted library should treat text as opaque bytes and push character semantics to the caller.

## Metatables in depth

A metatable is an ordinary table attached to a value that the VM consults when an operation is not directly defined. Every OO pattern, every proxy, every sandbox, and much of the standard library's ergonomics is one entry in it. The complete set, with the version each arrived in, belongs in one place:

| Metamethod | Fires on | Notes |
|---|---|---|
| `__index` | reading a missing key | table or function; recursion needs a base case |
| `__newindex` | writing a missing key | does not fire for keys that already exist |
| `__call` | `obj(...)` | receives the object as the first argument |
| `__len` | `#obj` | tables from 5.2; userdata in 5.1 |
| `__eq` | `a == b` | fires only when both operands share the same metamethod |
| `__lt`, `__le` | `<`, `<=` | `__le` may be derived as `not (b < a)` |
| `__concat` | `..` | |
| `__add`, `__sub`, `__mul`, `__div`, `__mod`, `__pow`, `__unm`, `__idiv` | arithmetic | any operand may carry it |
| `__band`, `__bor`, `__bxor`, `__bnot`, `__shl`, `__shr` | bitwise, 5.3+ | |
| `__tostring` | `tostring(obj)`, `print` | must return a string or it errors |
| `__name` | error messages | 5.4+; `attempt to index a MyThing value` |
| `__metatable` | `getmetatable` | returns this instead, hiding the real one |
| `__mode` | weak tables | `"k"`, `"v"`, `"kv"`; must be set at creation |
| `__gc` | collection | tables from 5.4, and only if set before reachability |
| `__close` | scope exit with `<close>` | 5.4+ |
| `__pairs`, `__ipairs` | `pairs`, `ipairs` | 5.2 and 5.3 only — removed in 5.4 |

The two that carry the weight are `__index` and `__newindex`, and the choice between the table and function form is a choice about what you can express:

```lua
-- table form: inheritance. one hash lookup per level, no closure per instance.
local Base = { greet = function(self) return "hi " .. self.name end }
local Derived = setmetatable({}, { __index = Base })

-- function form: a computed default, a lazy load, or a proxy
local settings = setmetatable({}, {
  __index = function(t, k)
    local v = DEFAULTS[k]
    rawset(t, k, v)      -- memoise: the next read is a plain table hit
    return v
  end,
})
```

`rawset` and `rawget` bypass the metamethods, and that is not a micro-optimisation. A `__newindex` function that assigns with `t[k] = v` instead of `rawset(t, k, v)` recurses until `C stack overflow`, because the assignment fires the same metamethod again. Every proxy and every read-only table has this bug once.

A read-only view, done properly:

```lua
local function readonly(t)
  return setmetatable({}, {
    __index = t,
    __newindex = function(_, k)
      error("attempt to modify a read-only table (key " .. tostring(k) .. ")", 2)
    end,
    __len = function() return #t end,
    __metatable = false,   -- getmetatable() returns false; nobody can swap it
  })
end
```

`error(..., 2)` puts the caller's line in the message instead of the metamethod's. Getting that level wrong is why so many Lua error messages point at the wrong file, and it is worth writing `error(msg, 2)` by reflex in anything library-shaped.

`__eq` has a rule that surprises people: it fires only if both operands have the same metamethod function, so a class instance compared against a plain table is never equal and never errors — it is just `false`. `__lt` and `__le` are the basis of `table.sort` on objects and must define a strict weak order for the same reason a comparator must: return `a.x < b.x`, never `<=`.

Weak tables are how a cache stops leaking:

```lua
local cache = setmetatable({}, { __mode = "k" })   -- keys are weak
cache[keyObj] = expensive_result
-- once nothing else references keyObj, the entry vanishes at the next collection
```

`__mode` must be in the metatable when it is created; setting it afterwards does not affect entries already stored. `"k"` is right for a side table keyed by objects, `"v"` for memoised results nobody else holds, `"kv"` when neither side should keep the other alive.

Two structural facts finish the picture. `__index` on userdata is how every C binding exposes methods, which is why the C API has `luaL_newmetatable` and `luaL_setmetatable`, and why `__gc` is reliable on userdata while on tables it needs 5.4 and a metatable set before the object became reachable. And the `__index` chain is a real chain: a table whose own metatable has `__index` is inheritance, each level costs one hash lookup, and a cycle in it produces `C stack overflow` rather than a hang — which is at least a fast failure.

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
- Since 5.5 `for` control variables are read-only and globals can be declared with `global`; in 5.4-and-earlier code, reassigning a `for` variable compiles and is almost always a bug.

## Style and conventions

There is no style authority, so pick one and pin it in the repository.

- Two-space indent, `snake_case` for variables and functions, `PascalCase` for "classes" (a table used as a metatable), `M` or the module name for the returned table.
- One module per file, `local M = {}` … `return M`. Never use the removed `module()` function; never set globals from a library.
- `stylua.toml` is the enforceable part:

```toml
column_width = 100
indent_type = "Spaces"
indent_width = 2
quote_style = "AutoPreferDouble"
call_parentheses = "Always"
```

- `.luacheckrc` is the other half:

```lua
std = "lua55"
max_line_length = 100
globals = { "vim" }          -- when the file runs inside Neovim
ignore = { "212" }           -- unused argument, common in callbacks
```

- Annotate public functions with `---@param` and `---@return`. It is the only type documentation a reader gets.

Two conventions the language will not enforce for you. A statement that begins with `(` on the next line is parsed as a continuation of the previous expression, so `local x = f` followed by `(g)()` calls `f` with `g()` — keep the semicolon for that one case and nowhere else. And `---` (three hyphens) is the doc-comment form LuaLS reads, while `--` is an ordinary comment: mixing them is why hover text shows a stray sentence, or shows nothing where a signature should be.

The naming rules that keep a codebase readable in a year: `is_`/`has_`/`can_` prefixes for booleans, `_or_default` for anything that returns a fallback, and a module table that lists public functions first with helpers below them. Semicolons, tabs and `then` on its own line are all legal and all absent from mature codebases for a reason.

## Testing and CI

busted is the de facto runner: `describe`/`it`/`before_each`, `assert.same` for deep equality, `spy` and `stub` for collaborators, `--coverage` for luacov. A GitHub Actions matrix that catches the version split:

```yaml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        lua: ["5.1", "5.4", "5.5", "luajit"]
    steps:
      - uses: actions/checkout@v4
      - uses: leafo/gh-actions-lua@v10
        with:
          luaVersion: ${{ matrix.lua }}
      - uses: leafo/gh-actions-luarocks@v4
      - run: luarocks install busted
      - run: luarocks install luacheck
      - run: luarocks make --local
      - run: luacheck .
      - run: busted --verbose
```

What to test that people forget: the error paths (`assert.has_error`), the `nil, err` returns, table identity where a caller might mutate, and the behaviour of `#t` on your own data structures rather than on a literal. Coverage from luacov is cheap to add and routinely finds dead branches in error handling.

Three habits keep a busted suite honest. Reset module state in `before_each` rather than `before`: a `require`d table mutated by one test leaks into the next, and the failure only appears when the order changes — which is what `busted --shuffle` is for, and it is worth a CI run of its own. Stub the clock and the filesystem rather than sleeping or writing into `/tmp`; `stub(os, "time")` returns a handle whose `:revert()` you call in teardown, and a suite that passes in 0.0 seconds is usually a suite that stubbed the thing it meant to test. And check the count: busted exits nonzero on a failed assertion *and* on an error while loading a spec, so a green run that reports four tests when you have eleven is a silent failure, not a fast one.

## Interop and FFI

Four boundaries, in decreasing order of how often you meet them:

1. **C from Lua (LuaJIT FFI).** `ffi.cdef` declares the prototype, `ffi.load("lib")` or `ffi.C` binds it, `ffi.new` allocates, `ffi.cast` reinterprets. Structs declared in `cdef` are laid out by LuaJIT to match the platform ABI, which is the whole trick. Callbacks need `ffi.cast("int (*)(int)", fn)` and the Lua function must be kept alive or it is collected mid-call.
2. **Lua from C (the C API).** `luaL_Reg` tables plus `luaL_setfuncs` register a module; userdata with a `__gc` metamethod holds a C pointer; `luaL_ref`/`luaL_unref` pin a value in the registry. On 5.4+ use `lua_pcallk` and `lua_yieldk` if anything can yield across the boundary.
3. **Lua from another managed language.** `mlua` (Rust) and `sol2` (C++) wrap the C API with ownership; `gopher-lua` (Go) is a reimplementation, not the reference VM, so it lags the language. All of them pin a Lua version — check which before assuming `//` works.
4. **Lua inside a host's own API.** Neovim's `vim.*`, OpenResty's `ngx.*`, Redis's `redis.*`, Roblox's `game`/`Instance` model. These are the real standard library for most Lua written today, and none of them is portable.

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
| `table.sort` with an inconsistent comparator | `invalid order function for sorting`, or a wrong order | Comparator must be a strict weak order: return `a < b`, never `a <= b` |
| Too many locals in one function | `too many local variables (limit is 200)` at load time | Split the function; move constants to module scope |
| Pattern syntax mistaken for regex | `string.find` returns nothing on `a.b` because `.` is a magic character | Escape magic characters with `%`; patterns are not PCRE |
| `require` name and file path disagree | `module 'x.y' not found` though the file exists | Path mirrors the dotted name; check `package.path` |
| `os.time{...}` used as a timer | Zero or negative elapsed time, or DST jumps of an hour | `os.clock()` for CPU, a host monotonic clock for wall time |
| Assuming a `for` variable is assignable | A silent no-op bug on 5.4, a load-time error on 5.5 | Declare a local copy inside the loop body |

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

Inside a function, `debug.getinfo(2, "Sl")` returns the caller's `short_src` and `currentline` — the cheapest way to build your own trace. `debug.sethook(f, "", 1000)` installs a count hook that fires every thousand VM instructions; tallying `debug.getinfo(2, "Sl")` at each hit and sorting the tally at exit gives you a usable profiler on PUC Lua in about a dozen lines.

Three tells identify the usual culprit. An error naming a *global* means a missing `local`. An error inside a deep field chain (`field 'x'` on a value that should be a table) usually means an earlier function returned `nil` because its own error was swallowed by an unchecked `pcall`. A loop that silently processes fewer items than expected, or a `#t` that disagrees with reality, means a nil hole or a table mutated during iteration.

### A debugging session, start to finish

The report is "the report generator prints the wrong totals, and only for some files". The sequence that finds it in about ten minutes:

```bash
$ lua -v                                  # Lua 5.5.1 — record it before anything else
$ luac -p report.lua                      # parses, so this is not a syntax problem
$ luacheck report.lua --codes
report.lua:41:11: (W111) setting non-standard global variable 'total'
```

That warning is usually the whole bug: `total = total + v` in a function that never declared `total`, so it writes a global that a second function also writes, and the answer depends on call order. Confirm the mechanism before fixing it:

```lua
-- temporary, deleted before commit
local function dump(label, t)
  local n, head = #t, {}
  for i = 1, math.min(n, 3) do head[i] = tostring(t[i]) end
  io.stderr:write(string.format("%s n=%d head=[%s]\n", label, n, table.concat(head, ",")))
end
```

If the failure is an error rather than a wrong number, one line gives file:line for every frame:

```bash
lua -e 'local f = assert(loadfile("report.lua")); print(xpcall(f, debug.traceback))'
```

If it is a wrong number, the question is which row, so instrument the boundary rather than the loop. Add assertions that carry the data:

```lua
assert(type(row.amount) == "number", string.format(
  "row %d: amount is %s (%s)", i, type(row.amount), tostring(row.amount)))
```

Three outcomes, three fixes. The assertion fires on a string: the parser is handing back text where a number was expected — `tonumber` at the boundary, and decide once what an unparseable value becomes. It fires on `nil`: this file's format is missing a field — validate the schema once after parsing instead of per row. It never fires and the total is still wrong: the accumulator is being reset or written twice, which is the global from the first step.

The lesson generalises. `luacheck --codes` before `print`, `xpcall(..., debug.traceback)` at the entry point, and assertions that name the offending value are worth more than a debugger in a language where the commonest defect is a typo that silently succeeds.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `attempt to index a nil value (global 'cfg')` | A global was read before it was ever assigned | Missing `local` on the assignment, or the module was never required |
| `attempt to index a nil value (field 'items')` | A field you assumed was a table is nil | Trace the producer; often a `pcall` that returned nil and hid the error |
| `attempt to call a nil value (method 'close')` | The method does not exist on that object | Wrong name, wrong metatable, or a typo in the method table |
| `attempt to concatenate a nil value (local 'name')` | `..` with nil | Default it (`name or ""`) or fix the source of the nil |
| `module 'foo' not found: no field package.preload['foo']` | `require` searched `package.path`/`cpath` and failed | File path must mirror the dotted name; check `package.path` and `LUA_PATH` |
| `'<eof>' expected near 'end'` | Unbalanced block — one `end` too many, or a missing `then`/`do` | Count `function`/`if`/`for`/`while` against `end`; `luac -p` locates it |
| `stack overflow` or `C stack overflow` | Unbounded recursion, or a metatable `__index`/`__tostring` loop; C calls nest at roughly 200 deep | Add a base case; check for a self-referencing `__index` |
| `cannot resume dead coroutine` | The coroutine already returned or errored | Track status; create a new coroutine per run |
| `invalid order function for sorting` | The comparator is not a strict weak order | Return `a < b` only; never `<=`, and never a non-transitive key |
| `number has no integer representation` | An integer operation on a float that is not integral (or is inf/nan) | `math.tointeger`, or keep the value a float and use float ops |
| `table index is nil` | Assigning `t[nil]` — usually a missing key in a loop | Fix the key computation; assert it before assigning |
| `too many local variables (limit is 200)` | One function declared more than 200 locals | Split it; move constants to module scope |
| `attempt to perform bitwise operation on a number value` | A float reached a bitwise operator (5.3+) | `math.tointeger` first; bitwise needs integers |

## Performance

The cost is where the garbage is. Lua is fast at everything except allocation: tables, closures, and intermediate strings dominate real profiles, followed by global lookups and metamethod dispatch on hot paths. In LuaJIT the picture changes — the cost becomes whatever defeats the trace compiler.

Measure before touching anything. On LuaJIT, `luajit -jp` gives a sampling profile and `luajit -jv` prints a `NYI:` line for every construct the JIT refused to compile, which is often the entire answer. On PUC Lua, use a count hook sampler or `os.clock()` around phases. Measure with the real workload size — Lua's constants are tiny and microbenchmarks mislead badly.

1. Make hot variables local. Locals are registers; globals are a hash lookup on the environment table.
2. Stop allocating in inner loops: hoist table literals, reuse buffers, avoid closures created per iteration.
3. Use `table.concat` for string building and `string.format` outside hot paths.
4. Cache library functions in locals (`local byte = string.byte`) when the call is inside a tight loop.
5. Reuse tables instead of creating them — clear with `for k in pairs(t) do t[k] = nil end`, or swap in a pooled table.
6. Pre-size where the runtime supports it: `table.create(nseq, nrec)` on 5.5, `require("table.new")(nseq, nrec)` on LuaJIT. Both reserve the array and hash parts so the table never rehashes.

A before/after that shows the shape of the wins:

```lua
-- before: ~quadratic, one global lookup and one allocation per iteration
local out = ""
for i = 1, n do
  out = out .. tostring(i) .. ","
end

-- after: linear, one allocation for the table plus one for the result
local buf = table.create and table.create(n) or {}
for i = 1, n do
  buf[i] = tostring(i)
end
local out = table.concat(buf, ",")
```

The optimisation that wastes time is micro-tuning PUC Lua — replacing `ipairs` with a manual counter, or `pairs` with `next` — when the same program under LuaJIT would be several times faster with no code change, or when the real cost is allocation you never measured. For anything CPU-bound, the first question is "why is this not running on LuaJIT?", not "how do I shave a lookup?". The second question is whether the host will let you change the interpreter at all.

## Where it hurts at scale

- **No types, no interfaces.** Above a few thousand lines the only contract between modules is convention plus EmmyLua comments. Renaming a field in a shared record is a grep, not a refactor, and LuaLS's inference is best-effort by design.
- **One thread.** A `lua_State` cannot be shared. Anything CPU-bound and parallel needs either a process per core, a host that gives you a worker pool (OpenResty's `ngx.thread`, luv's `uv.new_work`), or a C module doing the threading.
- **Version fragmentation.** The same library has to serve 5.1 (Redis, LuaJIT), 5.3, 5.4 and now 5.5 hosts. Every new language feature is a portability decision, and the CI matrix grows with each host you support.
- **Error handling by convention.** There is no `throws` clause, so a function's failure mode is documentation. Large codebases drift between `nil, err`, `error()`, and "returns false"; a wrapper that normalises the three is usually worth writing early.
- **GC pauses.** Incremental by default, but a program that allocates a few hundred MB of tables per second will still spend visible time in the collector. 5.5's incremental major collections reduce the worst-case pause; nothing removes it.

## Security

- `load`/`loadstring` on untrusted input is arbitrary code execution. Every plugin system, config file and Redis `EVAL` path is this defect. Fix: do not evaluate untrusted source; if you must, load with `load(src, name, "t", sandbox_env)` and never with `"b"`.
- Sandbox escapes through the environment. Setting `_ENV` (or `setfenv` on 5.1) does not remove `debug`, `os`, `io`, `require` or `string.dump`, and `debug.getregistry` reaches everything. Fix: build a fresh environment containing only allowlisted functions, remove `debug` entirely, and remember `string.dump` plus `load` reconstitutes a function outside your environment.
- Loading bytecode from untrusted sources bypasses the compiler and can crash or corrupt the VM — the loader does not verify bytecode. Fix: `load(chunk, name, "t")` so only text is accepted, and never ship a `.luac` you did not produce.
- `package.path` containing `.` or a writable directory lets an attacker drop a file that shadows a real module. Fix: absolute, read-only module paths in production; check `package.path` in the same review as the dependency list.
- `math.random` is not a CSPRNG and is trivially predictable from a few outputs. 5.4 changed the seeding algorithm and 5.5 prints floats differently, but neither makes it cryptographic. Fix: never use it for tokens, session IDs or salts; use the host's CSPRNG (`luaossl`, `luasodium`, or the FFI to `getrandom`).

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
13. The language level is stated (5.1, 5.3, 5.4, 5.5, LuaJIT, Luau) in the README, and the code compiles under every version the CI matrix claims.
14. Nothing depends on `pairs` order, on `#t` for a sparse table, or on `tostring` of a float for round-tripping; every public function carries `---@param`/`---@return` and LuaLS reports no new diagnostics.

## History and versions

| Version | Date | What it changed for working code |
|---|---|---|
| 5.1 | 2006 | Modules, `require` as we know it, the version embedded in LuaJIT and most hosts — still the widest deployment of any Lua |
| 5.2 | 2011 | `_ENV` replaces `setfenv`; `goto`; `bit32`; yieldable `pcall`; `table.pack`; `module()` deprecated |
| 5.3 | 2015 | Integer subtype; bitwise operators replace `bit32`; `//`; `utf8` library; `math.type` |
| 5.4 | 2020 | `<const>`/`<close>` attributes; generational GC; new `math.random` algorithm; `lua_resume` signature changed; `__gc` on tables |
| 5.5 | 2025-12-22 | `global` declarations (and `global` becomes a reserved word); read-only `for` control variables; `table.create`; named vararg tables; more compact arrays; incremental major collections; floats print with round-trip digits |
| 5.5.1 | 2026-08-03 | Bug-fix release, same manual and VM as 5.5.0 |
| 5.4.9 | 2026-08-25 | Last bug-fix release on the 5.4 line |
| LuaJIT 2.0 | 2012 | The version most distributions still package; compatibility only now |
| LuaJIT 2.1 | rolling | The recommended branch; version numbers are `major.minor.<commit timestamp>`, there are no release tarballs |
| Luau | rolling | Roblox's dialect: optional types, `continue`, string interpolation, generalized iteration, no `goto`, a different standard library |

Lua's versioning scheme is not semver and the distinction matters: different *releases* of the same version (5.4.8 → 5.4.9) are ABI-compatible and share a manual; different *versions* (5.4 → 5.5) are not ABI-compatible at all, do not load each other's precompiled chunks, and require recompiling every C library. LuaJIT's rolling-release policy means "latest 2.1" is a git pull, not a download, and distro packages are frequently months behind on fixes that matter.

The dialect question is now as important as the version: Luau (Roblox) has types and diverges deliberately, and a library targeting both Luau and 5.4 needs a compatibility layer for iteration order, `table` functions and error objects. Roblox alone is the largest single deployment of any Lua-family language.

## Primary sources and version checks

- [Lua 5.5 Reference Manual](https://www.lua.org/manual/5.5/manual.html)
- [Lua 5.4 Reference Manual](https://www.lua.org/manual/5.4/manual.html)
- [Lua version history and compatibility rules](https://www.lua.org/versions.html)
- [Lua release news and dates](https://www.lua.org/news.html)
- [Lua download page](https://www.lua.org/download.html)
- [LuaJIT branch and release policy](https://luajit.org/status.html)
- [LuaJIT FFI documentation](https://luajit.org/ext_ffi.html)
- [LuaJIT jit.* library and profiler](https://luajit.org/ext_jit.html)
- [LuaRocks package registry](https://luarocks.org/)
- [Lua Language Server documentation](https://luals.github.io/)
