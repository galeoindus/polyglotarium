# Pascal / Delphi / Free Pascal

## Snapshot
Statically typed, compiled, 1-based `array[1..n]`, records, objects/classes, managed strings (Delphi/FPC), `try..except` and `try..finally`. Delphi/Object Pascal still runs a lot of Windows business software; Free Pascal/Lazarus is the open-source path.

## Commands
```bash
fpc -Mobjfpc -O2 -gl -vw main.pas            # -gl = line info for gdb
fpc -Cr -Co -Ci -Ct main.pas                 # range/overflow/IO/truncation checks
lazbuild project.lpi
dcc32 -W main.dpr                            # Delphi
gdb ./main
```

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Off-by-one on 1-based arrays | `ERangeError` or wrong data | enable `-Cr`; size from the domain |
| Uninitialised local variable | garbage values | `FillChar`, or initialise at declaration |
| `try..except` swallowing | silent failure | log and re-raise; `raise;` bare re-raises |
| Missing `try..finally` | leak on the exception path | every `Create` inside `try..finally Free` |
| String vs shortstring | truncation at 255 | use `AnsiString`/`string` deliberately |
| `with` block hiding scope | wrong field updated | avoid `with`, qualify the record |
| Integer overflow | wraps | `-Co`, or use `Int64` |
| `FreeAndNil` missing | dangling object | `FreeAndNil(obj)` and check `Assigned` |
| Set-of-enum misuse | silent truncation (sets are 256 bits) | use a different structure |
| Unicode confusion (Delphi) | mojibake | explicit `UTF8Encode`/`UTF8Decode` at boundaries |

## Debugging
Build with `-gl` (FPC) or the Delphi debug option for line info, then `gdb`. Range and overflow checks (`-Cr -Co`) turn silent corruption into an exception at the exact line — the single highest-value flag. `try..except on E: Exception do` with a log of `E.ClassName` and `E.Message` beats a bare handler.

## Review checklist
1. Range/overflow checks on in development builds.
2. Every allocated object freed on every path (`try..finally`).
3. No bare `except` with an empty body.
4. Arrays sized and indexed consistently (1-based).
5. `Assigned` checked before use.
6. String encoding explicit at every boundary.
