# Ada

## Snapshot
Statically typed, compiled, strongly typed to the point of annoyance (which is the point), contracts (`Pre`/`Post`), tasking built into the language, no implicit conversions, `range` subtypes checked at runtime. Used in aerospace, rail, defence — anywhere a defect costs lives.

## Commands
```bash
gnatmake -gnata -gnatwa -gnatVa main.adb     # -gnata = assertions on
gnatcheck -rules -P prj.gpr                   # style/rule checker
gnatprove -P prj.gpr                          # formal proof of contracts
gdb ./main
```
Layout: `prj.gpr` (project file), `src/*.ads` (specs), `src/*.adb` (bodies).

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Constraint error at runtime | `CONSTRAINT_ERROR` | check the subtype range before assigning; use a wider type |
| Numeric overflow | `NUMERIC_ERROR` on a subtype | size the range from the domain, handle the exception |
| Unchecked conversion | wrong bits, silent corruption | `Unchecked_Conversion` only with matching sizes and a comment |
| Tasking race | nondeterministic data | protected objects (`protected type`) rather than shared variables |
| Missing `else` in a `case` | compile error (good) or runtime `PROGRAM_ERROR` | exhaustive `case`, no `when others` unless deliberate |
| Access type dangling | freed object still referenced | controlled types / `Ada.Containers` instead of raw access types |
| `use` clause collision | ambiguous name | qualify, avoid `use` on wide packages |
| Suppressed checks | `pragma Suppress` hides real errors | never suppress in new code; document any legacy suppression |

## Debugging
`-gnata` turns on all assertions and contracts — run with them on. `-gnatwa` gives every warning; `-gnatVa` validity checks. GNAT's exceptions name the unit and line. For tasking, `gnatbind -v` and the GNAT debugger show task state. gnatprove proves the contracts, which is the real answer for safety-critical logic.

## Review checklist
1. Subtypes sized from the domain, with range checks kept on.
2. No `pragma Suppress` in new code.
3. Protected objects for shared state; no unprotected tasking writes.
4. `case` statements exhaustive.
5. Contracts (`Pre`, `Post`, `Type_Invariant`) on public subprograms.
6. No `Unchecked_Conversion` without a size/alignment comment.
