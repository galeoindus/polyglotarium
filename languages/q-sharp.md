# Q#

**एक नज़र में (हिंदी):** Microsoft की quantum भाषा — quantum circuits और algorithms लिखने के लिए।

| | |
|---|---|
| पहला रिलीज़ | 2017 — Microsoft Quantum (then Microsoft Research) |
| Paradigm | Quantum-oriented, functional with imperative constructs |
| Typing | Static, strong, with qubit types |
| File extension | `.qs` |

## 1. What it is

Q# describes quantum operations: allocate qubits, apply gates, measure. It runs on simulators or real quantum hardware and is used to teach and prototype quantum algorithms.

**Used for:** quantum algorithm research, teaching quantum computing, hybrid quantum-classical experiments, Azure Quantum jobs.

## 2. Syntax at a glance

```q#
operation ApplyGst(amount : Double) : Double {
    // classical helper for a hybrid workflow
    return amount * 1.18;
}
```

`operation` defines quantum-capable code; `function` is purely classical. Qubits are allocated with `use`. Measurement collapses state.

## 3. Token colours

| Token | Example in Q# | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `operation, function, use` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `ApplyGst` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Double` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amount` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Good language design for quantum concepts; integrates with Azure Quantum.

**Weak at:** No production use yet; quantum hardware is limited; small community.

## 5. Use it when

- **Use it when:** you research or teach quantum algorithms.
- **Avoid when:** classical computing tasks.

## 6. Ecosystem

Tools: Azure Quantum, QDK, Quantum Katas, simulators.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
