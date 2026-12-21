# Solidity

## Snapshot
Statically typed, contract-oriented, compiled to EVM bytecode. Everything is public and adversarial: any function is callable by anyone unless guarded, gas is money, and a bug is usually irreversible. Reentrancy, integer handling and access control are the whole game.

## Commands
```bash
forge build
forge test -vvv
forge test --match-test test_Withdraw --fork-url $RPC
forge coverage
forge fmt
slither .                       # static analysis
echidna-test . --contract X     # property-based fuzzing
cast call / cast send           # chain interaction
anvil                           # local chain
```

## The defects that lose money
| Defect | Mechanism | Fix |
|---|---|---|
| **Reentrancy** | external call before state update; the callee re-enters | checks-effects-interactions, `nonReentrant`, update state first |
| Missing access control | any address calls an admin function | `onlyOwner`/role modifiers on every privileged function |
| Integer issues | pre-0.8 wrap; 0.8+ reverts on overflow | solidity ≥0.8, or SafeMath; watch `unchecked` blocks |
| Precision loss in division | integer maths | multiply before dividing; scale with fixed-point |
| `tx.origin` for auth | phishing via a proxy contract | `msg.sender` |
| Unchecked external call | call fails silently | check the return / use a safe transfer helper |
| Delegatecall to untrusted code | full storage takeover | allow-list targets, never user-supplied |
| Front-running | transaction ordering | commit-reveal, slippage limits, private mempool |
| Oracle manipulation | spot price from a manipulable pool | TWAP, multiple sources, sanity bounds |
| Unbounded loop | gas limit DoS | paginate, cap the array length |
| `selfdestruct`/`delegatecall` assumptions | behaviour changed across forks | avoid, or verify against the target EVM version |
| Upgrade storage collision | corrupted state | storage gaps, append-only layouts, OpenZeppelin upgrades |
| Randomness from block data | predictable | commit-reveal or an oracle (Chainlink VRF) |
| Missing slippage/deadline | value extracted by MEV | `minOut`, `deadline` parameters |

## Idioms that matter
- Checks-effects-interactions, in that order, always.
- `immutable`/`constant` for values fixed at deploy/compile time (cheaper gas, clearer intent).
- Custom errors (`error NotOwner();`) over string reverts (cheaper, typed).
- `external` over `public` when the function is not called internally; `calldata` over `memory` for read-only args.
- Events for every state change that off-chain code needs.
- OpenZeppelin for standard pieces (ERC20/721, `Ownable`, `ReentrancyGuard`, `SafeERC20`) instead of hand-rolling.
- Interfaces for external contracts; never call an address with a raw low-level call unless you must.
- Test with Foundry: unit tests, fuzz tests (`function testFuzz_...`), fork tests against mainnet state, and invariant tests for the economic properties.

## Debugging
`forge test -vvvv` prints the full call trace with gas — the fastest tool available. `console2.log` from `forge-std` for values inside a test. `cast run <txhash>` replays a real transaction with a trace. Slither for the classes a human misses; Echidna for invariants. A revert with no reason is usually a require in a library — trace it.

## Review checklist
1. State updated before every external call; `nonReentrant` where it applies.
2. Every privileged function has an explicit access check.
3. Arithmetic: multiply before divide, no `unchecked` without a proof.
4. External calls checked; `SafeERC20` for tokens.
5. No `tx.origin`, no user-supplied `delegatecall` target.
6. Loops bounded; storage writes minimised.
7. Fuzz and invariant tests for the economic properties; a fork test for integration.
8. Slither clean, or every finding explained in a comment.
