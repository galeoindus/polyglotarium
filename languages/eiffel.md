# Eiffel

**एक नज़र में (हिंदी):** Design by Contract की जन्मदाता — हर function में pre/post condition लिखो, compiler उन्हें check करे।

| | |
|---|---|
| पहला रिलीज़ | 1986 — Bertrand Meyer |
| Paradigm | Object-oriented, contract-based, static |
| Typing | Static, strong, with genericity and contracts |
| File extension | `.e` |

## 1. What it is

Eiffel introduced Design by Contract: `require` preconditions, `ensure` postconditions and class invariants, checked at run time and reasoned about statically. Its ideas live on in modern assertion and type systems.

**Used for:** safety-critical systems (rail, aerospace), teaching software engineering, banking systems in some regions.

## 2. Syntax at a glance

```eiffel
class BILLING
feature
  total (amounts: ARRAY [REAL]): REAL
    require
      not_empty: amounts.count > 0
    do
      Result := amounts.sum * 1.18
    ensure
      positive: Result > 0
    end
end
```

`require`/`ensure` are contracts. `Result` is the return value. `feature` blocks hold methods. Contracts can be compiled in for testing and out for speed.

## 3. Token colours

| Token | Example in Eiffel | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `class, feature, do` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `BILLING` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Contracts make intent executable; strong correctness culture.

**Weak at:** Tiny ecosystem; expensive tooling; almost no new development.

## 5. Use it when

- **Use it when:** you need contract-based design and can afford the tooling.
- **Avoid when:** new mainstream projects.

## 6. Ecosystem

Tools: EiffelStudio (open source and commercial).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
