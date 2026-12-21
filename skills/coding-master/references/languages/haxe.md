# Haxe

## Snapshot
Statically typed, compiled to many targets (JS, C++, C#, Java, Python, PHP, Lua, HashLink, Flash). Null safety, pattern matching, macros, and a type system that adapts per target — which means "it compiles for JS" does not mean it behaves the same on C++.

## Commands
```bash
haxe -main Main -cp src -js out/main.js
haxe -main Main -cp src -cpp out/cpp
haxelib install <lib>
haxe --interp -main Main        # run on the eval target
```

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Target-specific null behaviour | works on JS, crashes on C++ | `Null<T>` explicitly, check before use |
| Int overflow | differs per target (JS has no int) | use `Float` deliberately, or bound the values |
| String encoding differences | mojibake on some targets | explicit UTF-8 handling at boundaries |
| Cast that only works on one target | runtime error elsewhere | `Std.isOfType` + pattern match |
| Blocking call on JS | frozen page | async on JS, threads elsewhere |
| Macro surprise | code that does not exist where you expect | `-D dump=pretty` to see the generated output |
| Missing `-D` defines per target | conditional code not compiled | declare defines in the build file |

## Debugging
`haxe --interp` runs on the eval target with a real stack trace — the fastest way to debug logic before dealing with a target. For JS, source maps plus the browser debugger; for C++, `gdb` with `-debug`. `-D dump=pretty` writes the generated source so you can see exactly what the macro produced.

## Review checklist
1. `Null<T>` used wherever a value can be absent.
2. Numeric types chosen for the weakest target (JS has no int).
3. No target-specific cast without a guard.
4. Build defines declared per target.
5. Tested on the target that ships, not only on eval/JS.
