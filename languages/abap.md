# ABAP

**एक नज़र में (हिंदी):** SAP की भाषा — दुनिया के सबसे बड़े ERP सिस्टम की रीढ़। बैंक, FMCG और मैन्युफैक्चरिंग के core processes इसी पर चलते हैं।

| | |
|---|---|
| पहला रिलीज़ | 1983 (SAP R/2); ABAP Objects 2000; ABAP Cloud/RAP current — SAP SE |
| Paradigm | Procedural historically, object-oriented since ABAP Objects; data-dictionary driven |
| Typing | Static, strong; types declared from the data dictionary |
| Memory | Managed by the SAP NetWeaver/ABAP runtime; internal tables in memory |
| File extension | `.abap, .prog.abap, .clas.abap` |
| Current version | ABAP Platform 2025 / ABAP Cloud with RAP |
| TIOBE, Dec 2026 | 25 (0.62%) |

## 1. What it is and where it is used

ABAP is SAP's application language for business processes: reports, interfaces, conversions, enhancements and forms. Modern ABAP (7.4+) is more concise, and ABAP Cloud with the RESTful ABAP Programming model targets clean-core extensions.

**Used for:** SAP ERP and S/4HANA customisation, reports (ALV), interfaces (IDoc, RFC, OData), user exits and BAdIs, workflows, CDS views with RAP.

## 2. Syntax foundations

```abap
CLASS zcl_billing DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    METHODS total IMPORTING it_orders TYPE STANDARD TABLE
                  RETURNING VALUE(rv_total) TYPE decfloat34.
ENDCLASS.

CLASS zcl_billing IMPLEMENTATION.
  METHOD total.
    CONSTANTS lc_gst TYPE decfloat34 VALUE '0.18'.
    DATA(lv_sum) = REDUCE decfloat34(
      INIT s = CONV decfloat34( 0 )
      FOR ls IN it_orders
      WHERE ( status <> 'CANCELLED' )
      NEXT s = s + ls-amount ).
    rv_total = lv_sum * ( 1 + lc_gst ).
  ENDMETHOD.
ENDCLASS.
```

Statements end with a full stop. Internal tables are the core data structure; `SELECT` reads database tables declared in the data dictionary. Modern syntax adds inline declarations (`DATA(...)`) and constructor expressions (`REDUCE`, `VALUE`).

## 3. Syntax highlighting — this language's tokens

How ABAP source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in ABAP | Colour |
|---|---|---|
| Keyword | `CLASS, METHOD, DATA, CONSTANTS` | #569CD6 blue / #C678DD purple |
| Control keyword | `IF, LOOP, RETURN, ENDMETHOD` | #C586C0 mauve / #C678DD purple |
| String | `'CANCELLED'` | #CE9178 orange / #98C379 green |
| Comment | `" note (full-line)` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `REDUCE` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `zcl_billing` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `lv_sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `->` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: ABAP is case-insensitive and keyword-heavy; full-line comments use a double quote. Modern ABAP's constructor expressions colour like functions and are the quickest sign of new-style code.

## 4. Strengths

- Direct access to business data and processes in SAP.
- Extremely stable — code written in the 1990s still runs.
- Strong tooling in Eclipse ADT and the SAP GUI.
- Well-paid, specialised market with steady demand.
- ABAP Cloud/RAP brings a modern, upgrade-safe model.

## 5. Weaknesses and traps

- Only useful inside SAP; almost no transferable skills.
- Verbose and old-fashioned compared with modern languages.
- Testing and version control culture is weak in many shops.
- Licensing and system access are expensive.
- Slow release cycles and heavy governance.

## 6. Common mistakes

- `SELECT *` inside a loop (the classic performance killer).
- Ignoring `sy-subrc` after a database or table read.
- Modifying standard SAP objects instead of using enhancements.
- Using obsolete statements banned in ABAP Cloud.
- Forgetting to release locks or commit work.

## 7. Best practices in 2026

- Use ABAP Cloud/RAP with CDS views for new extensions; keep the core clean.
- Select only the fields you need, and never query inside a loop.
- Use `TRY`/`CATCH`, `CL_ABAP_UNIT_ASSERT` and ABAP Unit tests.
- Run ABAP Test Cockpit (ATC) and the code inspector before transport.
- Put everything in transport requests with meaningful descriptions.
- Document business logic in the class header.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| IDE | Eclipse ADT, SAP GUI, VS Code (ABAP) |
| Framework | RAP, CAP (Node/Java) |
| Testing | ABAP Unit |
| Analysis | ATC, Code Inspector, SQL Monitor |
| Data | CDS views, AMDP, Open SQL |
| Transport | CTS, gCTS with git |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the ABAP idiom: internal tables, Open SQL and the data dictionary | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you work in an SAP landscape and need business logic, interfaces or reports.
- **Avoid when:** anything outside SAP, or greenfield apps where mainstream languages are cheaper.
- **Compared with:** far more verbose than modern languages; uniquely valuable inside SAP; CAP/RAP is where new SAP work is heading.
