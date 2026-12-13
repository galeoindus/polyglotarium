# J

**एक नज़र में (हिंदी):** APL का ASCII अवतार — array programming बिना अजीब चिह्नों के, एक-लाइनर में data analysis।

| | |
|---|---|
| पहला रिलीज़ | 1990 — Kenneth E. Iverson and Roger Hui |
| Paradigm | Array-oriented, tacit (point-free), functional |
| Typing | Dynamic; arrays of numbers, characters, boxes |
| File extension | `.ijs` |

## 1. What it is

J keeps APL's array power but uses ASCII characters, so it needs no special keyboard. A whole analysis can be a few characters, and its terseness is unmatched for mathematical data work.

**Used for:** financial analysis, statistical prototyping, teaching array thinking, code golf.

## 2. Syntax at a glance

```j
gst =. 0.18
amounts =. 1000 500
total =. (+/amounts) * 1 + gst
total
```

Right-to-left evaluation, no precedence. `+/` sums a list. `=.` is local assignment, `=:` global. Tacit definitions compose verbs without naming arguments.

## 3. Token colours

| Token | Example in J | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `=. =:` | #569CD6 blue / #C678DD purple |
| String | `'text'` | #CE9178 orange / #98C379 green |
| Comment | `NB. note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `+/` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `box` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Extremely concise for array mathematics; very fast.

**Weak at:** Unreadable to newcomers; tiny community; niche tooling.

## 5. Use it when

- **Use it when:** you do heavy array maths and value terseness.
- **Avoid when:** team software where readability matters.

## 6. Ecosystem

Tools: J interpreter (free), JQt IDE, J labs.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
