# COBOL

**एक नज़र में (हिंदी):** 1959 की भाषा — बैंक, बीमा और सरकारी सिस्टम आज भी इसी पर चलते हैं। रिटायरमेंट की लहर के कारण माँग फिर बढ़ी है।

| | |
|---|---|
| पहला रिलीज़ | 1959 — CODASYL committee, with Grace Hopper's influence |
| Paradigm | Procedural, business-data oriented, English-like |
| Typing | Static, fixed-format records with PICTURE clauses |
| Memory | Manual/static allocation; no dynamic memory in classic COBOL |
| File extension | `.cob, .cbl, .cpy` |
| Current version | COBOL 2002/2014 standards; IBM Enterprise COBOL 6.x |
| TIOBE, Dec 2026 | 30 (0.48%) |

## 1. What it is and where it is used

COBOL was designed so business people could read programs: divisions, sections, paragraphs and sentences in English-like syntax, with fixed-length records describing exact data layouts. Hundreds of billions of lines still process card payments, insurance claims and tax returns.

**Used for:** banking core systems, insurance policy administration, government benefits and tax processing, airline reservations, payroll and batch processing on mainframes.

## 2. Syntax foundations

```cobol
       IDENTIFICATION DIVISION.
       PROGRAM-ID. BILLING.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-GST        PIC 9V99 VALUE 0.18.
       01  WS-AMOUNT     PIC 9(7)V99 VALUE 1500.00.
       01  WS-TOTAL      PIC 9(9)V99.
       PROCEDURE DIVISION.
           COMPUTE WS-TOTAL = WS-AMOUNT * (1 + WS-GST)
           DISPLAY "TOTAL: " WS-TOTAL
           STOP RUN.
```

Four divisions: IDENTIFICATION, ENVIRONMENT, DATA, PROCEDURE. `PIC` defines exact storage — `9(7)V99` is seven digits, implied decimal, two decimals. Column positions matter in classic fixed-format source.

## 3. Syntax highlighting — this language's tokens

How COBOL source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in COBOL | Colour |
|---|---|---|
| Keyword | `DIVISION, SECTION, PIC, VALUE` | #569CD6 blue / #C678DD purple |
| Control keyword | `PERFORM, IF, STOP RUN, GO TO` | #C586C0 mauve / #C678DD purple |
| String | `"TOTAL: "` | #CE9178 orange / #98C379 green |
| Comment | `* note in column 7` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `COMPUTE` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `01` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `WS-AMOUNT` | #9CDCFE light blue / #E06C75 red |
| Operator | `*` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: COBOL highlighting is dominated by uppercase keywords and numeric level numbers (`01`, `05`), which is why it looks unlike any modern language.

## 4. Strengths

- Extremely reliable batch processing at enormous scale.
- Precise fixed-point arithmetic — no floating-point money errors.
- Decades of tested business rules embedded in working code.
- Runs on mainframes with exceptional availability.
- A shrinking but well-paid specialist market.

## 5. Weaknesses and traps

- Verbose and rigid; a simple change touches many lines.
- Almost no modern tooling, testing or version-control culture.
- Very few new developers learn it.
- Poor fit for anything interactive or networked.
- Mainframe licensing costs are high.

## 6. Common mistakes

- Ignoring column rules and breaking fixed-format source.
- Overflowing a `PIC` field and truncating silently.
- Using `GO TO` where `PERFORM` would keep structure.
- Forgetting to initialise working-storage variables.
- Editing production JCL without a rollback plan.

## 7. Best practices in 2026

- Keep copybooks (`.cpy`) for shared record layouts, versioned properly.
- Use `EVALUATE` instead of nested `IF`s.
- Test with a copy of production data in a sandbox LPAR.
- Document business rules next to the paragraph that implements them.
- Modernise incrementally: expose COBOL logic through APIs rather than rewriting at once.
- Keep batch windows and file layouts under change control.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Platforms | IBM z/OS, GnuCOBOL, Micro Focus |
| Tooling | IBM Developer for z/OS, VS Code extensions |
| Testing | zUnit, GnuCOBOL test harnesses |
| Interop | CICS, DB2, MQ, REST enablement layers |
| Data | VSAM, DB2, IMS |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the COBOL idiom: fixed records, PIC clauses and paragraph structure | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you maintain or integrate mainframe business systems, or work in banking, insurance or government batch processing.
- **Avoid when:** new products, web services, mobile apps, or anything a modern language does better.
- **Compared with:** far more verbose than anything modern; uniquely reliable for high-volume money processing; the cost of replacing it is why it survives.
