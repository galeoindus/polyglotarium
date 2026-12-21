# Smalltalk

## Snapshot
Pure object-oriented: everything is an object, everything happens by sending messages. Live image-based development — the program and its state are the same thing, which makes debugging exceptional and version control awkward. Squeak, Pharo, VisualWorks.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `doesNotUnderstand:` | runtime error naming the message | check the selector spelling and the receiver's class |
| `nil` receiver | silently returns nil in some dialects, or an error | guard with `ifNil:`/`ifNotNil:` |
| Modifying a collection while iterating | skipped elements | `copy` before mutating |
| Class variable shared state | unexpected coupling | instance variables, or an explicit registry |
| Image-only changes | code lost when the image dies | commit to a Monticello/Iceberg repository |
| Block capturing `self` in a long-lived object | memory retention | weak references, or restructure |
| `=` vs `==` | identity instead of equality | `=` for value equality, `hash` consistent with it |

## Debugging
The debugger *is* the workflow: an error opens a debugger on the live stack, where you can inspect and even fix and resume. `Transcript showln:`, `Object>>halt`, `self haltIf:`, and the Finder for senders/implementors. "Browse senders" answers most "why is this called" questions in one click.

## Review checklist
1. Every override of `=` also overrides `hash`.
2. `nil` handled with `ifNil:`/`ifNotNil:` rather than relying on tolerance.
3. No mutation during iteration.
4. Code committed to a repository, not only living in the image.
5. Class variables justified; instance state preferred.
