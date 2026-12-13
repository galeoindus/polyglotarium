# Chapel

**एक नज़र में (हिंदी):** parallel computing की भाषा — supercomputer पर data parallelism को आसान बनाने के लिए (Cray/HPE)।

| | |
|---|---|
| पहला रिलीज़ | 2009 (1.0 in 2022) — Cray Inc. (now HPE), Brad Chamberlain and team |
| Paradigm | Parallel, imperative, with data-parallel constructs |
| Typing | Static, strong, with type inference |
| File extension | `.chpl` |

## 1. What it is

Chapel targets productive parallel programming at scale: `forall` loops, distributed arrays and locales let one program use many cores and many nodes without MPI boilerplate.

**Used for:** HPC prototypes, parallel algorithm teaching, supercomputing research, productivity comparisons against MPI.

## 2. Syntax at a glance

```chapel
config const gst = 0.18;
var amounts: [1..3] real = [1000.0, 500.0, 250.0];
var total = + reduce amounts;
writeln("Total: ", total * (1 + gst));
```

`forall` runs iterations in parallel; `+ reduce` aggregates; `[1..n]` declares a domain. `config const` values can be overridden at run time.

## 3. Token colours

| Token | Example in Chapel | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `config, const, var, proc` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `writeln` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `domain` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Genuinely easier parallelism than MPI plus C++; runs on laptops and clusters.

**Weak at:** Very small community; HPC-only relevance; few libraries.

## 5. Use it when

- **Use it when:** you teach or prototype parallel and distributed algorithms.
- **Avoid when:** mainstream application development.

## 6. Ecosystem

Tools: chpl compiler, Chapel package manager (mason), HPE support.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
