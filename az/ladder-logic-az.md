# Ladder Logic — A to Z (complete reference)

**एक नज़र में (हिंदी):** Ladder Logic में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 24 |
| Operators and punctuation | 6 |
| Number / literal forms | 5 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://www.plcopen.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Variable / register | #9CDCFE light blue / #E06C75 red |

Ladder logic draws relay circuits: rungs with contacts and coils, scanned top to bottom thousands of times a second. It is defined in IEC 61131-3.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ADD` | Built-in function | Add values | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CMP` | Built-in function | Compare values | #DCDCAA yellow / #61AFEF blue |
| `Coil` | Keyword | An output to set | #569CD6 blue / #C678DD purple |
| `Contact` | Keyword | A condition, normally open or closed | #569CD6 blue / #C678DD purple |
| `CTD` | Built-in function | Count down | #DCDCAA yellow / #61AFEF blue |
| `CTU` | Built-in function | Count up | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DIV` | Built-in function | Divide values | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `EQU` | Built-in function | Equal | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `GRT` | Built-in function | Greater than | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `I/O` | Variable / register | Physical inputs and outputs | #9CDCFE light blue / #E06C75 red |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `JSR` | Built-in function | Jump to a subroutine | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Latch` | Built-in function | Set and hold an output | #DCDCAA yellow / #61AFEF blue |
| `LES` | Built-in function | Less than | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `MCR` | Built-in function | Master control relay, a zone | #DCDCAA yellow / #61AFEF blue |
| `MOV` | Built-in function | Move a value | #DCDCAA yellow / #61AFEF blue |
| `MUL` | Built-in function | Multiply values | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RES` | Built-in function | Reset a counter or timer | #DCDCAA yellow / #61AFEF blue |
| `RTO` | Built-in function | Retentive timer | #DCDCAA yellow / #61AFEF blue |
| `Rung` | Keyword | One line of logic | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SUB` | Built-in function | Subtract values | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Tag` | Variable / register | Named variable in the PLC | #9CDCFE light blue / #E06C75 red |
| `TOF` | Built-in function | Timer off delay | #DCDCAA yellow / #61AFEF blue |
| `TON` | Built-in function | Timer on delay | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Unlatch` | Built-in function | Clear a latched output | #DCDCAA yellow / #61AFEF blue |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `\| \|` | Operator | Normally open contact | #D4D4D4 grey / #56B6C2 cyan |
| `\|/\|` | Operator | Normally closed contact | #D4D4D4 grey / #56B6C2 cyan |
| `( )` | Operator | Output coil | #D4D4D4 grey / #56B6C2 cyan |
| `-( )-` | Operator | Rung connection | #D4D4D4 grey / #56B6C2 cyan |
| `+ - * /` | Operator | Arithmetic in function blocks | #D4D4D4 grey / #56B6C2 cyan |
| `= < >` | Operator | Comparison in function blocks | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `0.18` | REAL, 32-bit float on most PLCs | #569CD6 blue / #D19A66 orange |
| `42` | INT, 16-bit on many PLCs | #569CD6 blue / #D19A66 orange |
| `1000` | Preset value for a timer | #569CD6 blue / #D19A66 orange |
| `0 / 1` | Boolean FALSE and TRUE | #569CD6 blue / #D19A66 orange |
| `32767` | Maximum INT on a 16-bit PLC | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `BOOL` | Bit, true or false | #4EC9B0 teal / #E5C07B yellow |
| `INT` | 16-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `DINT` | 32-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `REAL` | 32-bit floating point | #4EC9B0 teal / #E5C07B yellow |
| `STRING` | Text | #4EC9B0 teal / #E5C07B yellow |
| `TIMER` | Timer structure | #4EC9B0 teal / #E5C07B yellow |
| `COUNTER` | Counter structure | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Indexed collection of a type | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ADD / SUB / MUL / DIV` | Built-in function | Arithmetic instructions | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CTU / CTD` | Built-in function | Count up and count down | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `GRT / LES / EQU` | Built-in function | Comparison instructions | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `JSR` | Built-in function | Jump to a subroutine | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `MOV` | Built-in function | Move a value | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RES` | Built-in function | Reset a timer or counter | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `TOF` | Built-in function | Timer off delay | #DCDCAA yellow / #61AFEF blue |
| `TON` | Built-in function | Timer on delay | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.lad`, `.rss`, `.acd`, vendor specific |
| Encoding | Vendor binary formats |
| Comment | Rung comments and tag descriptions |
| Platforms | Allen-Bradley, Siemens TIA, Codesys, OpenPLC |
| Scan cycle | Read inputs, solve logic, write outputs |

## Part 7 — What the machine actually runs

A PLC compiles the ladder to its own instruction list and runs a fixed scan cycle: read inputs, solve every rung left to right, write outputs, repeat — typically every 1 to 20 milliseconds. Integers are often 16-bit and wrap silently at 32767, which is why counters in old machines fail at large totals; REAL is 32-bit IEEE-754 and is a poor choice for money.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Contacts` | Normally open and normally closed |
| `Coils` | Output, latch, unlatch |
| `Timers` | TON, TOF, RTO, RES |
| `Counters` | CTU, CTD, RES |
| `Math instructions` | ADD, SUB, MUL, DIV, SQR, NEG |
| `Comparison` | EQU, NEQ, GRT, LES, GEQ, LEQ, LIM |
| `Move and copy` | MOV, COP, FLL, CLR |
| `Program control` | JSR, JMP, LBL, MCR, END, AFI |
| `Data handling` | File arithmetic, sequencers, shift registers |
| `Communication` | MSG for CIP messages between controllers |
