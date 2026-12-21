# Mojo

## Snapshot
Python-superset syntax with a systems backend: static types where you want them, `fn` for strict functions, value semantics and ownership (borrow/`inout`/`owned`), SIMD and GPU offload. Aimed at numerical and AI workloads where Python is too slow but C++ is too painful.

## Commands
```bash
mojo run main.mojo
mojo build main.mojo -o app
mojo test
mojo format
mojo package mypkg
```

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `def` where `fn` was meant | loses static checking | use `fn` for new performance code |
| Ownership confusion | borrow error at compile time | annotate `borrowed`/`inout`/`owned` deliberately |
| Python-object in a hot loop | dynamic dispatch, slow | use typed values and SIMD |
| Uninitialised variable | compile error (good) | initialise at declaration |
| Index out of bounds | runtime error or UB | bounds-check, or use iterators |
| GPU kernel launched with the wrong size | partial results | compute the grid from the problem size and check |
| Assuming Python library compatibility | import fails | check what the Mojo ecosystem actually provides |

## Debugging
Compile errors are unusually informative — read the ownership note first. `mojo run` with `print` for values; there is no mature debugger yet, so structure the code so each step is observable. For performance, compare against a Python reference on the same input; a mismatch is a logic bug, not a speed issue.

## Review checklist
1. `fn` (not `def`) for anything performance-critical.
2. Ownership annotations deliberate, not guessed.
3. No Python-object in a hot loop.
4. GPU launch sizes derived, not hardcoded.
5. Results checked against a reference implementation.
