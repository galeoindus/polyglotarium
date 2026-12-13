# Solidity

**एक नज़र में (हिंदी):** स्मार्ट कॉन्ट्रैक्ट की भाषा — Ethereum पर कोड जो पैसा संभालता है। एक bug की कीमत करोड़ों हो सकती है।

| | |
|---|---|
| पहला रिलीज़ | 2014 (0.8 line from 2021) — Gavin Wood, Christian Reitwiessner and the Ethereum team |
| Paradigm | Object-oriented, contract-based, statically typed for the EVM |
| Typing | Static, strong; fixed-size types (uint256, address, bytes32) |
| Memory | Explicit data locations (storage, memory, calldata) plus gas metering |
| File extension | `.sol` |
| Current version | 0.8.x (2025–26) |
| TIOBE, Dec 2026 | 49 (0.20%) |

## 1. What it is and where it is used

Solidity compiles to EVM bytecode that runs on a blockchain. Contracts are immutable once deployed, every operation costs gas, and the state is public — three properties that make security discipline non-negotiable.

**Used for:** tokens and DeFi protocols, NFTs, DAOs, bridges, on-chain governance, smart-contract audits.

## 2. Syntax foundations

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract Billing {
    uint256 public constant GST_BPS = 1800; // 18% in basis points

    error NoOrders();

    function total(uint256[] calldata amounts) external pure returns (uint256) {
        if (amounts.length == 0) revert NoOrders();
        uint256 sum;
        for (uint256 i = 0; i < amounts.length; i++) {
            sum += amounts[i];
        }
        return (sum * (10_000 + GST_BPS)) / 10_000;
    }
}
```

`uint256` is the default integer; there are no floats. `storage`, `memory` and `calldata` declare where data lives. `revert` with a custom error is the modern failure mechanism. `view`/`pure` mark functions that do not write state.

## 3. Syntax highlighting — this language's tokens

How Solidity source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Solidity | Colour |
|---|---|---|
| Keyword | `contract, function, pragma, constant` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, revert, for` | #C586C0 mauve / #C678DD purple |
| String | `"string"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `10_000` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Billing` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `=>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Types like `uint256` and `address` colour as types; visibility keywords (`external`, `pure`) as keywords. Addresses and hashes as long hex literals are easy to spot.

## 4. Strengths

- Programmable money and trustless execution on Ethereum.
- Mature tooling: Foundry, Hardhat, OpenZeppelin libraries.
- Strong audit and testing culture compared with most niches.
- Composability: contracts call each other like APIs.
- Huge financial ecosystem and developer community.

## 5. Weaknesses and traps

- Bugs are permanent and often financially catastrophic.
- Gas costs constrain every design decision.
- Everything is public; privacy requires off-chain design.
- Fast-changing tooling and best practices.
- Limited standard library — you build most things yourself.

## 6. Common mistakes

- Reentrancy: external call before state update (the DAO hack pattern).
- Unchecked arithmetic in old code (0.8+ reverts by default).
- Trusting `tx.origin` for authorisation instead of `msg.sender`.
- Unbounded loops over storage arrays, running out of gas.
- Missing access control on privileged functions.

## 7. Best practices in 2026

- Follow checks-effects-interactions and use `ReentrancyGuard`.
- Use OpenZeppelin for tokens, access control and upgrades.
- Write Foundry tests with fuzzing and invariants; aim for near-total coverage.
- Get an independent audit before mainnet; deploy to a testnet first.
- Add a pause/upgrade path where the protocol needs one.
- Keep functions small; every storage write costs real money.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Frameworks | Foundry, Hardhat, Truffle |
| Libraries | OpenZeppelin, Solady |
| Testing | forge test, fuzzing, Echidna |
| Nodes / RPC | Alchemy, Infura, Anvil |
| Security | Slither, Mythril, audit firms |
| Wallets / tooling | viem, ethers.js, Remix |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Solidity idiom: storage layout, gas costs and reentrancy safety | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you build on-chain logic that must be verifiable and trustless.
- **Avoid when:** anything that does not need a blockchain, or teams without an audit budget.
- **Compared with:** like TypeScript syntactically but with permanent consequences; Rust-based chains use Rust; Vyper is the simpler alternative.
