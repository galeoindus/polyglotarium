# COBOL

## Snapshot
Compiled, English-like, fixed-format (columns matter in legacy code) or free-format, decimal arithmetic by default (which is why banks still run it), `PIC` clauses define storage exactly, `PERFORM` for loops, paragraphs as the unit of control flow. Almost always mainframe (z/OS, GnuCOBOL for local work).

## Commands
```bash
cobc -x -free prog.cob -o prog      # GnuCOBOL, free format
cobc -x prog.cob                    # fixed format (columns 8-72)
cobc -x -Wall -Wextra prog.cob
cobc -x -g prog.cob && gdb ./prog
cobc -x --debug prog.cob            # runtime checks
```

## Layout rules that break builds
- **Fixed format:** columns 1–6 sequence, column 7 indicator (`*` comment, `-` continuation), 8–11 Area A (divisions, sections, paragraph names), 12–72 Area B (statements). Code in the wrong column is a syntax error.
- **Free format:** `>>SOURCE FORMAT FREE` or `-free`; no column rules.
- 72-column truncation is a classic silent bug: a long literal is cut off, not rejected.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Numeric field overflow | truncation or `ON SIZE ERROR` | size the `PIC` from the domain; handle `ON SIZE ERROR` |
| `PIC 9(5)V99` vs `PIC 9(3)V99` mismatch on `MOVE` | silent truncation of high-order digits | match the definitions, or use `COMPUTE` with explicit rounding |
| `COMP-3` vs display numeric | data from an external file misread | confirm the copybook matches the file layout |
| Missing `INITIALIZE` / stale working storage | values persist between calls | `INITIALIZE` at the start of each run |
| `PERFORM ... THRU` falling into the next paragraph | unintended code runs | use `PERFORM ... END-PERFORM`, avoid `THRU` |
| `GO TO` into a paragraph | unpredictable flow | restructure with `PERFORM` |
| Missing `FILE STATUS` check | silent I/O failure | declare and check `FILE STATUS`, test `'00'` |
| Decimal point assumed wrong (`V` implicit) | numbers off by 100 | `V` is an implied decimal — no storage |
| `STRING` without `ON OVERFLOW` | silent truncation | handle overflow |
| Compare numeric to alphanumeric | unexpected ordering | matching usage and `PIC` |
| `ROUNDED` omitted on `COMPUTE` | truncation instead of rounding | `ROUNDED` where required |
| Subscript range (1-based) | `S0C4` abend | bounds-check the index |

## Debugging
GnuCOBOL: `cobc -x -g` then `gdb`; `DISPLAY` statements are the traditional and effective instrument (write to `SYSOUT`). On z/OS: `DISPLAY`, `EXHIBIT`, `READY TRACE`, and the `SYSUDUMP`/`CEEDUMP` for an abend — the `S0C7` (data exception, usually bad numeric data) and `S0C4` (protection exception, bad subscript) codes name the class. Always check `FILE STATUS` and `RETURN-CODE`.

## Error decoder
`S0C7` → invalid numeric data (a non-digit in a numeric field). `S0C4` → bad address/subscript. `IGZ0035S` → a file was not opened before use. `JCL ERROR` → the job card or DD statement, not the program. `LIBRARY MEMBER NOT FOUND` → wrong load library or member name. Full table: `../core/error-message-decoder.md`.

## Review checklist
1. Every numeric `PIC` sized for the domain, with `ON SIZE ERROR` handled.
2. `COMPUTE ... ROUNDED` where rounding is required by the business rule.
3. Working storage initialised per run; no reliance on persistence.
4. `FILE STATUS` declared and checked after every I/O.
5. No `GO TO` in new code; `PERFORM` with explicit scope terminators.
6. Copybooks match the actual file/record layout (verified against a real file).
7. Fixed-format code within columns 8–72; nothing truncated.
8. Test with realistic data volumes, including the maximum record length.
