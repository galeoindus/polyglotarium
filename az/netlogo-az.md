# NetLogo — A to Z (complete reference)

**एक नज़र में (हिंदी):** NetLogo में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 25 |
| Operators and punctuation | 8 |
| Number / literal forms | 6 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://ccl.northwestern.edu/netlogo/docs/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

NetLogo models complex systems: you define agents and their local rules, then watch global behaviour emerge.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ask` | Control keyword | Run a block for agents | #C586C0 mauve / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `breed` | Keyword | Define a class of agents | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `count` | Built-in function | Number of agents | #DCDCAA yellow / #61AFEF blue |
| `create-links-with` | Built-in function | Connect agents | #DCDCAA yellow / #61AFEF blue |
| `create-turtles` | Built-in function | Create agents | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `end` | Control keyword | End a procedure | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `foreach` | Control keyword | Iterate a list | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `globals` | Keyword | Variables shared by all agents | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `ifelse` | Control keyword | Conditional with both branches | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Local variable | #569CD6 blue / #C678DD purple |
| `links-own` | Keyword | Variables each link has | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `n-of` | Built-in function | Random sample of agents | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `patches-own` | Keyword | Variables each patch has | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `random` | Built-in function | Random number | #DCDCAA yellow / #61AFEF blue |
| `repeat` | Control keyword | Repeat n times | #C586C0 mauve / #C678DD purple |
| `report` | Control keyword | Return a value | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Keyword | Assign a variable | #569CD6 blue / #C678DD purple |
| `show` | Built-in function | Print a value | #DCDCAA yellow / #61AFEF blue |
| `stop` | Control keyword | Leave the procedure | #C586C0 mauve / #C678DD purple |
| `sum` | Built-in function | Total of a list | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `to` | Keyword | Start a procedure | #569CD6 blue / #C678DD purple |
| `to-report` | Keyword | Start a reporter that returns a value | #569CD6 blue / #C678DD purple |
| `turtles-own` | Keyword | Variables each turtle has | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `mod` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `of` | Operator | Agent property, as in [color] of turtle 0 | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `0.18` | Floating point | #569CD6 blue / #D19A66 orange |
| `3.14` | Floating point | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `number` | Integer or floating point | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `list` | Ordered collection | #4EC9B0 teal / #E5C07B yellow |
| `agentset` | Collection of turtles or patches | #4EC9B0 teal / #E5C07B yellow |
| `patch` | A grid cell | #4EC9B0 teal / #E5C07B yellow |
| `turtle` | A moving agent | #4EC9B0 teal / #E5C07B yellow |
| `link` | A connection between agents | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `count` | Built-in function | Number of agents | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Apply a reporter to each item | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `n-of` | Built-in function | Random sample of agents | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write output | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `random / random-float` | Built-in function | Random values | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `show` | Built-in function | Print a value | #DCDCAA yellow / #61AFEF blue |
| `sort` | Built-in function | Order a list | #DCDCAA yellow / #61AFEF blue |
| `sum / mean` | Built-in function | Aggregate a list | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.nlogo`, `.nlogox` |
| Encoding | UTF-8 |
| Comment | `;` |
| Tooling | NetLogo desktop, NetLogo Web, BehaviourSpace |
| Model | Agent-based simulation |

## Part 7 — What the machine actually runs

NetLogo is interpreted on the JVM and advances in ticks: every agent runs its rules, then the world updates. Numbers are doubles, so counters drift if you accumulate many small increments — a real issue in long simulations. The value is in the model, not the speed; large populations need a compiled language.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Turtle commands` | forward, right, left, penup, pendown, stamp |
| `Patch commands` | ask patches, set pcolor |
| `Agent sets` | turtles, patches, links, breeds |
| `World settings` | resize-world, set-patch-size, tick |
| `Plotting` | plot, histogram, autoplot |
| `File I/O` | file-open, file-read, file-write, export-world |
| `Random` | random, random-float, random-normal, random-seed |
| `Lists` | map, filter, reduce, sort, n-of |
| `HubNet` | Participatory simulation networking |
| `BehaviourSpace` | Automated experiment runs |
