# APL

**एक नज़र में (हिंदी):** 1962 की array भाषा — एक लाइन में पूरा data transformation। अपने अजीब चिह्नों के लिए मशहूर।

| | |
|---|---|
| पहला रिलीज़ | 1962 (published 1962, from Iverson's 1957 notation) — Kenneth E. Iverson, IBM |
| Paradigm | Array-oriented, functional, tacit (point-free) |
| Typing | Dynamic, untyped; everything is an array |
| File extension | `.apl, .dyalog, .aplf` |

## 1. What it is

APL works on whole arrays with a compact symbol set, so a page of loops becomes one line. Its descendants (J, K, q) run high-frequency trading and analytics where the whole dataset fits in memory.

**Used for:** financial analytics, actuarial modelling, prototyping array algorithms, teaching array thinking.

## 2. Syntax at a glance

```apl
gst ← 0.18
amounts ← 1000 500
total ← +/amounts
total × 1 + gst
```

Operators bind right to left, no precedence. `/` is reduce, `\` is scan, `⍳` generates indices. The symbols need a special keyboard or input method.

## 3. Token colours

| Token | Example in APL | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `⍴, ⍳, ∘` | #569CD6 blue / #C678DD purple |
| String | `'text'` | #CE9178 orange / #98C379 green |
| Comment | `⍝ note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `+/` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `⎕NS` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Unmatched density for array mathematics; extremely fast with modern interpreters.

**Weak at:** Symbol-heavy and hard to read; tiny talent pool; niche tooling.

## 5. Use it when

- **Use it when:** the work is whole-array transformations and the team already knows it.
- **Avoid when:** general software, web, or teams new to array languages.

## 6. Ecosystem

Implementations: Dyalog APL (commercial), GNU APL, April (Common Lisp).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
