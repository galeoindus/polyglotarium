# Forth

## Snapshot
Stack-based, concatenative, minimal: words manipulate a data stack, definitions extend the dictionary. Used in firmware, boot loaders (Open Firmware), and instrument control. Reading it means tracking the stack, not the variables.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Stack imbalance | wrong results, silent corruption | comment every word with its stack effect `( n -- n n )` |
| `drop`/`dup` in the wrong place | subtle wrong values | write the stack effect first, then the code |
| Division by zero | exception or hardware fault | guard before `/` |
| Signed/unsigned mix | wrong comparison | use the right comparison word (`<` vs `u<`) |
| Return stack misuse | crash | never leave items on the return stack across a call |
| Redefinition shadowing | old word still used elsewhere | check with `words`/`see` before redefining |

## Debugging
The stack is the state: `.s` prints it without consuming, `.` prints and pops. `see word` decompiles a definition. `~~` (or the dialect's tracer) single-steps. Most bugs are a stack effect that differs from what the next word expects — write the effect comment and the bug usually appears.

## Review checklist
1. Stack-effect comment on every word.
2. Stack balanced on every exit path.
3. Division and array indexing guarded.
4. Signedness deliberate in comparisons.
5. No redefinition of an existing word without checking its users.
