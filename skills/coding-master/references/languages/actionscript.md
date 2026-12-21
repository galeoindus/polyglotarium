# ActionScript (2/3)

## Snapshot
Flash/AIR's ECMAScript dialect. ActionScript 3 is class-based and statically typed; AS2 is prototype-based and loose. Both are effectively legacy — Flash Player is end-of-life — but a lot of enterprise UI and e-learning content still exists and sometimes must be maintained or ported.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Weak typing (`*`, untyped vars) | runtime `TypeError` | type every variable and parameter |
| Event listener not removed | memory leak, handler fires twice | `removeEventListener` in teardown |
| Display object leak | memory growth | remove from stage and null the reference |
| `==` vs `===` | coercion surprises | `===` |
| Async load not handled | empty UI, no error | handle `IOErrorEvent`/`SecurityErrorEvent` |
| Cross-domain policy | silent 2048 error | load a crossdomain.xml, or proxy the request |
| Timer not stopped | work continues after the view closes | clear the timer in teardown |
| Mutable shared state on the stage | order-dependent bugs | keep state in a model, not on display objects |

## Debugging
Flash Builder/FDT debugger with breakpoints; `trace()` for values (use a log panel, not the console, in AIR). The `UncaughtErrorEvent` catches what would otherwise vanish. `System.gc()` and the profiler for leaks; the display list inspector for orphaned objects.

## Review checklist
1. Every `addEventListener` has a matching removal.
2. Timers and loaders stopped and disposed.
3. Strict equality everywhere.
4. Every async load handles both success and failure.
5. Migration path noted if the codebase is being ported off Flash.
