# Move

**एक नज़र में (हिंदी):** Diem/Aptos/Sui की smart-contract भाषा — resources को physically move किया जाता है, copy नहीं।

| | |
|---|---|
| पहला रिलीज़ | 2019 (Diem/Libra); Aptos and Sui variants since 2022 — Meta's Diem team (Sam Blackshear and others) |
| Paradigm | Imperative, resource-oriented, with linear types |
| Typing | Static, strong, with abilities (copy, drop, store, key) |
| File extension | `.move` |

## 1. What it is

Move was designed for digital assets: a resource can be moved but not duplicated, so tokens cannot be double-spent by accident. Variants now power Aptos and Sui contracts.

**Used for:** Aptos and Sui smart contracts, token and NFT standards, on-chain governance, DeFi modules.

## 2. Syntax at a glance

```move
module billing::total {
    const GST: u64 = 18;

    public fun total(amounts: vector<u64>): u64 {
        let mut sum = 0;
        let mut i = 0;
        while (i < vector::length(&amounts)) {
            sum = sum + *vector::borrow(&amounts, i);
            i = i + 1;
        };
        (sum * (100 + GST)) / 100
    }
}
```

`module` groups code; `public fun` exposes functions. Resources cannot be copied unless they have the `copy` ability — that is the safety core.

## 3. Token colours

| Token | Example in Move | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `module, public, fun, const` | #569CD6 blue / #C678DD purple |
| String | `b"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `vector` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Asset safety enforced by the type system; formal verification tooling (Move Prover).

**Weak at:** Chain-specific; two divergent variants; small ecosystem.

## 5. Use it when

- **Use it when:** you build on Aptos or Sui and handle assets.
- **Avoid when:** EVM chains or non-blockchain work.

## 6. Ecosystem

Tools: Aptos CLI, Sui Move, Move Prover.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
