# ALGOL

**एक नज़र में (हिंदी):** 1958-60 की भाषा — आज की लगभग हर भाषा की syntax इसी से आई (begin/end, if/then, BNF grammar)।

| | |
|---|---|
| पहला रिलीज़ | 1958 (ALGOL 58); ALGOL 60 defined the standard — International committee (Backus, Naur, Bauer and others) |
| Paradigm | Imperative, block-structured, algorithmic |
| Typing | Static, strong for its era |
| File extension | `.alg, .algol` |

## 1. What it is

ALGOL introduced block structure, `begin`/`end`, recursive procedures, and the BNF grammar notation used to define every language since. It was never a commercial success but it is the ancestor of Pascal, C, Ada and most modern syntax.

**Used for:** historical research, language design teaching, compiler courses, preserved scientific code.

## 2. Syntax at a glance

```algol
begin
  real gst, sum, total;
  gst := 0.18;
  sum := 1000 + 500;
  total := sum * (1 + gst);
  print(total)
end
```

Assignment is `:=`; blocks are `begin ... end`; declarations come first. `if ... then ... else` and `for ... step ... until` are ALGOL's gifts to syntax.

## 3. Token colours

| Token | Example in ALGOL | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `begin, real, procedure` | #569CD6 blue / #C678DD purple |
| String | `'text'` | #CE9178 orange / #98C379 green |
| Comment | `comment ... ;` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `print` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `real` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** The cleanest expression of structured programming; the source of modern grammar notation.

**Weak at:** No real ecosystem; no modern compilers; unsafe by today's standards.

## 5. Use it when

- **Use it when:** you study language history or compiler design.
- **Avoid when:** any production work.

## 6. Ecosystem

Historical: MARST, GNU Algol68 (different language), academic simulators.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
