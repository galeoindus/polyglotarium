# Datalog

**एक नज़र में (हिंदी):** Prolog का सरल, हमेशा खत्म होने वाला रूप — rules से data query करो। नेटवर्क और security analysis में।

| | |
|---|---|
| पहला रिलीज़ | 1977 (from Prolog research) — Hervé Gallaire and Jack Minker (concept); many implementations since |
| Paradigm | Declarative logic, fixed-point rules over relations |
| Typing | Typed in modern implementations (Soufflé, Flix) |
| File extension | `.dl, .souffle` |

## 1. What it is

Datalog is a restricted logic language: rules over relations, evaluated to a fixed point, always terminating. It is the query engine behind program analysis, network policy and some databases.

**Used for:** static analysis, network and security policy, access control, graph queries, incremental computation.

## 2. Syntax at a glance

```datalog
gst(0.18).
order("A1", 1000, "paid").
order("A2", 500, "cancelled").

live(Amount) :- order(_, Amount, Status), Status != "cancelled".
total(Total) :- Total = sum(Amount : live(Amount)).
```

Facts and rules; `:-` means 'if'. Evaluation repeats until no new facts appear, so it always terminates. Aggregations are extension-specific.

## 3. Token colours

| Token | Example in Datalog | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `true, false` | #569CD6 blue / #C678DD purple |
| String | `"paid"` | #CE9178 orange / #98C379 green |
| Comment | `% note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `sum` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `Amount` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Guaranteed termination; ideal for recursive graph and policy queries.

**Weak at:** No I/O or general computation; dialects differ; niche.

## 5. Use it when

- **Use it when:** you query graphs or encode policies that change often.
- **Avoid when:** general application logic.

## 6. Ecosystem

Implementations: Soufflé, Flix, differential-datalog, LogicBlox lineage.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
