# Cairo

**एक नज़र में (हिंदी):** Starknet की smart-contract भाषा — zero-knowledge proofs के लिए बनी, Rust जैसी syntax।

| | |
|---|---|
| पहला रिलीज़ | 2021 (Cairo 1.0 in 2023) — StarkWare |
| Paradigm | Imperative, provable computation, smart contracts |
| Typing | Static, strong; field elements (felt252) |
| File extension | `.cairo` |

## 1. What it is

Cairo compiles to a provable instruction set: the program's execution can be verified with a STARK proof instead of re-executed. Cairo 1 resembles Rust and is used for Starknet contracts and provable off-chain computation.

**Used for:** Starknet smart contracts, zero-knowledge rollups, provable computation, on-chain games.

## 2. Syntax at a glance

```cairo
#[starknet::contract]
mod Billing {
    #[storage]
    struct Storage {}

    #[external(v0)]
    fn total(amounts: Array<u128>) -> u128 {
        let mut sum: u128 = 0;
        for a in amounts { sum += a; }
        sum * 118 / 100
    }
}
```

Field elements (`felt252`) are the base type. `#[starknet::contract]` marks a contract. Storage must be declared explicitly.

## 3. Token colours

| Token | Example in Cairo | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `mod, fn, let, struct` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `118` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Storage` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Proofs make verification cheaper than re-execution; Rust-like ergonomics.

**Weak at:** Very new, fast-moving; small ecosystem; specialised knowledge required.

## 5. Use it when

- **Use it when:** you build on Starknet or need provable computation.
- **Avoid when:** general smart contracts on EVM chains, or non-blockchain work.

## 6. Ecosystem

Tools: Scarb, Starknet Foundry, starknet.js.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
