# ABAP — A to Z (complete reference)

**एक नज़र में (हिंदी):** ABAP में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 32 |
| Operators and punctuation | 8 |
| Number / literal forms | 7 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://help.sap.com/docs/abap-cloud |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |

ABAP is case-insensitive. Classic statements end with a full stop; modern ABAP adds inline declarations and constructor expressions.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `APPEND` | Keyword | Add a row to an internal table | #569CD6 blue / #C678DD purple |
| `ASSIGN` | Keyword | Point a field symbol at data | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CALL` | Keyword | Call a function or method | #569CD6 blue / #C678DD purple |
| `CASE` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `CATCH` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |
| `CLASS` | Keyword | Define a class | #569CD6 blue / #C678DD purple |
| `CLEAR` | Keyword | Reset a variable | #569CD6 blue / #C678DD purple |
| `CONSTANTS` | Keyword | Declare a constant | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DATA` | Keyword | Declare a variable | #569CD6 blue / #C678DD purple |
| `DELETE` | Keyword | Remove a table row | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ELSE` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `ENDCASE` | Control keyword | Close a case | #C586C0 mauve / #C678DD purple |
| `ENDCLASS` | Control keyword | Close a class definition | #C586C0 mauve / #C678DD purple |
| `ENDIF` | Control keyword | Close an if | #C586C0 mauve / #C678DD purple |
| `ENDLOOP` | Control keyword | Close a loop | #C586C0 mauve / #C678DD purple |
| `ENDMETHOD` | Control keyword | Close a method | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `FIELD-SYMBOLS` | Keyword | Declare a field symbol, like a pointer | #569CD6 blue / #C678DD purple |
| `FROM` | Keyword | Source table | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IF` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `INTO` | Keyword | Target of a select | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LOOP` | Control keyword | Iterate an internal table | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `METHOD` | Keyword | Define a method | #569CD6 blue / #C678DD purple |
| `MODIFY` | Keyword | Change a table row | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `PARAMETERS` | Keyword | Declare a selection-screen field | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RAISE` | Control keyword | Raise an exception | #C586C0 mauve / #C678DD purple |
| `READ` | Keyword | Read a table row | #569CD6 blue / #C678DD purple |
| `RETURN` | Control keyword | Leave the method | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SELECT` | Keyword | Read from the database | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `TRY` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |
| `TYPES` | Keyword | Declare a type | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WHEN` | Control keyword | Case branch | #C586C0 mauve / #C678DD purple |
| `WHERE` | Control keyword | Filter condition | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `EQ NE LT GT` | Operator | Comparison, word forms | #D4D4D4 grey / #56B6C2 cyan |
| `AND OR NOT` | Operator | Logical operators | #D4D4D4 grey / #56B6C2 cyan |
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `DIV MOD` | Operator | Integer division and remainder | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Instance member access | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Static member access | #D4D4D4 grey / #56B6C2 cyan |
| `( )` | Operator | Method call or constructor expression | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, type i | #569CD6 blue / #D19A66 orange |
| `'text'` | Character literal | #569CD6 blue / #D19A66 orange |
| ``text`` | String literal, type string | #569CD6 blue / #D19A66 orange |
| `'20261213'` | Date literal in classic ABAP | #569CD6 blue / #D19A66 orange |
| `0.18` | Packed decimal, type p | #569CD6 blue / #D19A66 orange |
| `abap_true` | Boolean true, a character constant | #569CD6 blue / #D19A66 orange |
| `abap_false` | Boolean false | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `i` | Integer | #4EC9B0 teal / #E5C07B yellow |
| `p` | Packed decimal, exact | #4EC9B0 teal / #E5C07B yellow |
| `f` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `c` | Character | #4EC9B0 teal / #E5C07B yellow |
| `string` | Variable-length text | #4EC9B0 teal / #E5C07B yellow |
| `d` | Date | #4EC9B0 teal / #E5C07B yellow |
| `t` | Time | #4EC9B0 teal / #E5C07B yellow |
| `x` | Raw bytes | #4EC9B0 teal / #E5C07B yellow |
| `STANDARD TABLE` | Internal table, the core structure | #4EC9B0 teal / #E5C07B yellow |
| `STRUCTURE` | Grouped fields | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `condense` | Built-in function | Collapse repeated spaces | #DCDCAA yellow / #61AFEF blue |
| `CONV` | Built-in function | Convert between compatible types | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lines` | Built-in function | Number of rows in a table | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `REDUCE` | Built-in function | Fold an internal table into a value | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `strlen` | Built-in function | Length of a character field | #DCDCAA yellow / #61AFEF blue |
| `sy-subrc` | Built-in function | Return code of the last statement | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `to_upper` | Built-in function | Uppercase a string | #DCDCAA yellow / #61AFEF blue |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `VALUE` | Built-in function | Build a structure or table inline | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.abap`, `.clas.abap`, `.prog.abap` |
| Encoding | UTF-8 in modern systems |
| Comment | " at line start for a full-line comment |
| Entry point | A report, class, or RAP behaviour implementation |
| Tooling | Eclipse ADT, SAP GUI, abapGit |

## Part 7 — What the machine actually runs

ABAP compiles to bytecode for the SAP NetWeaver application server and runs inside the database-adjacent application layer. Numbers of type `p` are packed decimal — exact, never floating — which is why SAP financials reconcile to the paisa. `i` is a 32-bit integer and overflows silently, so totals use `p` or `decfloat34`.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `cl_abap_*` | Runtime utilities: type checks, conversions, RTTI |
| `cl_abap_unit_assert` | Assertions for ABAP Unit tests |
| `cl_abap_char_utilities` | Special characters and line feeds |
| `cl_abap_matcher / cl_abap_regex` | Regular expressions |
| `cl_abap_typedescr` | Runtime type information |
| `cl_gui_*` | Classic GUI controls: ALV grid, containers |
| `cl_salv_*` | ALV output tables |
| `cl_http_client / cl_http_server` | HTTP client and server |
| `cl_rest_http_client` | REST calls |
| `cl_json / /ui2/cl_json` | JSON serialisation |
| `cl_xml_document / cl_xml_*` | XML parsing |
| `cl_web_*` | Web and HTML utilities |
| `cl_os_*` | File and directory access on the application server |
| `cl_db_* / Open SQL` | Database access through Open SQL and CDS |
| `cl_time / cl_date` | Date and time helpers |
| `cl_currency / cl_unit` | Currency and unit conversion |
| `cl_message_helper` | Message text handling |
| `cl_binary_relation` | Binary search on sorted tables |
| `cl_ixml` | XML document object model |
| `cl_ui2_json` | JSON with ABAP-to-JSON mapping |
