# CoffeeScript

## Snapshot
Compiles to JavaScript with significant whitespace, implicit returns, and a terser syntax. Legacy in most codebases but still present; the compiled JS is what runs, so a confusing bug is usually visible there.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Implicit return | a function returns an unexpected last expression | explicit `return` where the value matters |
| `is`/`==` confusion | coercion in the compiled JS | use `is` (compiles to `===`) |
| Variable hoisting in the compiled output | `undefined` where you expected a value | declare with `=` at the top of the scope |
| Comprehension over a mutated array | skipped elements | iterate a copy |
| Fat arrow vs thin arrow | `this` bound differently | `=>` when you need the outer `this` |
| Silent compile of a typo | a new variable, no error | lint the compiled JS too |

## Debugging
Compile with `--map` and debug the JS in the browser using source maps. `coffee -c -p file.coffee` prints the generated JS — read it when the behaviour surprises you, because that is what the runtime executes. Lint the output with ESLint, not just the source.

## Review checklist
1. Explicit `return` where the value matters.
2. `is`/`isnt` (strict) rather than `==`/`!=`.
3. `=>` used deliberately for `this`.
4. Source maps generated for production debugging.
5. Compiled JS linted.
