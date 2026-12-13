# Motoko

**एक नज़र में (हिंदी):** Internet Computer की भाषा — canister smart contracts, actor model के साथ।

| | |
|---|---|
| पहला रिलीज़ | 2020 — DFINITY Foundation |
| Paradigm | Actor-based, functional, with orthogonal persistence |
| Typing | Static, strong, with structural types |
| File extension | `.mo` |

## 1. What it is

Motoko runs on the Internet Computer: every contract is an actor with persistent state that survives upgrades, and the language handles serialisation automatically. Async messaging between canisters is built in.

**Used for:** Internet Computer dapps, on-chain services, tokens and governance, web-serving canisters.

## 2. Syntax at a glance

```motoko
import Float "mo:base/Float";

actor Billing {
  let gst : Float = 0.18;

  public func total(amounts : [Float]) : async Float {
    var sum = 0.0;
    for (a in amounts.vals()) { sum += a };
    sum * (1.0 + gst)
  }
}
```

`actor` defines a canister. State is persistent by default — no database needed. `async` marks inter-canister calls.

## 3. Token colours

| Token | Example in Motoko | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `actor, public, func, let` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Float` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** State persistence and async messaging without a backend.

**Weak at:** Locked to one blockchain; small ecosystem; unusual persistence model.

## 5. Use it when

- **Use it when:** you build on the Internet Computer.
- **Avoid when:** other chains or normal web backends.

## 6. Ecosystem

Tools: dfx CLI, Motoko playground, Internet Identity.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
