# Logo

**एक नज़र में (हिंदी):** कछुए (turtle) से कोडिंग सिखाने वाली भाषा — 1967 से आज तक स्कूलों में।

| | |
|---|---|
| पहला रिलीज़ | 1967 — Wally Feurzeig, Seymour Papert, Cynthia Solomon |
| Paradigm | Procedural, educational, turtle graphics |
| Typing | Dynamic |
| File extension | `.logo, .lgo` |

## 1. What it is

Logo introduced turtle graphics: commands move a turtle on screen, so children see geometry immediately. `repeat` and procedures teach loops and decomposition, and Papert's constructionist ideas shaped modern computing education.

**Used for:** primary school computing, geometry teaching, introductory programming, robotics with turtle bots.

## 2. Syntax at a glance

```logo
to total :a :b
  output (:a + :b) * 1.18
end

repeat 4 [forward 50 right 90]
print total 1000 500
```

`to ... end` defines a procedure; `:` marks a variable; commands take inputs in order. Turtle commands (`forward`, `right`) are the classic entry point.

## 3. Token colours

| Token | Example in Logo | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `to, end, repeat` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `; note` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `procedure` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `:a` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Immediate visual feedback; superb for teaching geometry and procedures.

**Weak at:** Almost no real-world use; fragmented implementations.

## 5. Use it when

- **Use it when:** you teach children programming basics.
- **Avoid when:** production software.

## 6. Ecosystem

Tools: FMSLogo, Berkeley Logo (UCBLogo), NetLogo (agent-based variant).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
