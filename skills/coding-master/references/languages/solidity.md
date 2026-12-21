# Solidity

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Contract-oriented, statically typed, ABI-defined boundaries; 256-bit unsigned/signed ints, `bytes32`, no floats, no `null` |
| Runtime or VM | EVM — a 256-bit stack machine with 1024-deep stack; L2s run the same bytecode on their own VM |
| Package and build tool | Foundry (`forge`, git submodules) or Hardhat (npm + solc-js) |
| Test runner | `forge test` (unit, fuzz, invariant, fork); `npx hardhat test` |
| Linter | Slither (security/dataflow), solhint (style) |
| Formatter | `forge fmt`; `prettier-plugin-solidity` |
| Debugger | `forge test --debug` step debugger; Remix; `cast run` to replay a real tx |
| Profiler | `forge test --gas-report`, `forge snapshot`, `hardhat-gas-reporter` |

## Snapshot

Solidity compiles to EVM bytecode: a 256-bit stack machine with a single persistent key-value store of 32-byte slots and no garbage collector, so every storage write is a priced, permanent act. Types are static and there are no floats, no `null`, and no exceptions in the host sense — failure is a revert that unwinds the whole call frame and refunds unused gas. Code is deployed once and then immutable unless you put a proxy in front of it, which is why upgradeability is a design decision made before the first deploy, not a refactor. There is no concurrency inside a transaction; the concurrency is between transactions, and the block builder chooses the order, so "someone runs your function in the middle of yours" is a normal operating condition, not an exotic attack. Today it is the language of DeFi, tokens, DAOs, bridges and rollups, and the deployed base is adversarial: every function is a public API callable by anyone with a wallet.

## Project structure

```
foundry.toml                 solc version, optimizer, fuzz/invariant runs, remappings
remappings.txt              import aliases, e.g. forge-std/=lib/forge-std/src/
src/
  Vault.sol                 production contracts only — this is what gets audited
  interfaces/IVault.sol     one interface per external surface
  libraries/MathLib.sol     pure/internal helpers, no storage
  mocks/MockERC20.sol       test doubles — excluded from deploy and coverage targets
test/
  Vault.t.sol               the .t.sol suffix is what forge discovers
  invariant/Vault.invariants.t.sol
script/
  Deploy.s.sol              broadcastable deployment, one file per environment
lib/forge-std/              vendored cheatcode + test library (git submodule)
out/  cache/                build artefacts — gitignore both
.env                        RPC URLs and keys — never commit
```

Beginners put mocks and helpers under `src/` so they get audited, counted against the 24 KB limit and deployed; put them in `test/` or `src/mocks/` with an explicit exclusion. The second common slip is writing a test file named `VaultTest.sol` — forge only runs files matching `*.t.sol`, so the test silently never executes. Third: hand-rolling `require`-based access control and token transfers instead of importing OpenZeppelin, which is both a correctness and an audit-cost problem.

## Toolchain

```bash
# create a project
forge init vault --no-git
cd vault

# install dependencies (forge-std arrives with init; pin everything else)
forge install OpenZeppelin/openzeppelin-contracts@v5.1.0
forge remappings                      # print the import aliases forge resolves

# build and type-check (solc is the type checker; there is no separate step)
forge build
forge build --sizes                   # bytecode vs the 24,576-byte EIP-170 limit

# test
forge test -vvv                       # -vvvv prints the full call trace with gas
forge test --match-test testFuzz_Deposit --fuzz-runs 10000
forge test --match-contract VaultTest --gas-report
forge test --fork-url $RPC_URL --match-test test_ForkWithdraw
forge coverage --report summary --ir-minimum

# lint
slither . --exclude-dependencies
npx solhint "src/**/*.sol"

# format
forge fmt --check
forge fmt

# run: local chain, then a broadcast deployment
anvil --fork-url $RPC_URL             # :8545, leave it running
cast wallet import deployer --interactive
forge script script/Deploy.s.sol:Deploy \
  --rpc-url http://localhost:8545 --broadcast --account deployer

# package: artefacts plus verified source on the explorer
forge verify-contract $ADDRESS src/Vault.sol:Vault --chain mainnet --etherscan-api-key $KEY

# debug
forge test --debug test_Withdraw      # step debugger over the failing test
cast run $TX_HASH --rpc-url $RPC_URL  # replay a mainnet tx with a trace
cast 4byte $SELECTOR                  # identify an unknown function selector
forge inspect Vault storage-layout    # slot-by-slot map — check before upgrading
forge inspect Vault abi
```

```bash
# the npm track, if the team is on Hardhat
npm init -y
npm install --save-dev hardhat @nomicfoundation/hardhat-toolbox
npx hardhat init
npx hardhat compile
npx hardhat test
npx hardhat node                      # local chain
npx hardhat console --network localhost
```

## Idioms that matter

- **Checks-effects-interactions, in that order, in every function.** State is written before any external call, because the callee can call back in and will see whatever state you left behind.
- **`external` + `calldata` for anything not called internally, `immutable`/`constant` for fixed values.** `calldata` avoids a memory copy of the argument; `immutable` values live in code, not storage, so reads cost nothing.
- **Custom errors (`error NotOwner();`) instead of string reverts.** Since 0.8.4 they are cheaper to deploy and to revert with, and the ABI carries the selector so tooling decodes them.
- **Pull payments, not push.** Looping over recipients and calling `transfer` lets one reverting recipient block the whole payout and makes gas unbounded.
- **Order storage variables and struct fields to pack into 32-byte slots.** `uint128 a; uint128 b;` costs one slot; `uint128 a; address c; uint128 b;` costs three. Dynamic types (`string`, `bytes`, arrays) always go last.
- **Cache storage reads in memory inside a loop.** Each `SLOAD` is 2,100 gas cold / 100 warm; reading a state variable in a loop body is the single most common avoidable gas sink.
- **`unchecked { ++i; }` only with a written proof of the bound.** The default checked arithmetic in 0.8 is what stops the wrap bugs; remove it deliberately, not habitually.
- **Bound every loop and array you iterate in a state-changing function.** An array a user can grow is a gas-based denial of service against everyone else.
- **Emit an event for every state change off-chain code must see, and index at most three fields.** Events are ~8 gas per data byte versus 20,000 for a new storage slot — history belongs in logs, not in state.
- **Test properties, not examples.** A fuzz test (`testFuzz_`) and an `invariant_` test with a `targetContract` find the arithmetic and accounting bugs that hand-written cases never reach; fork tests catch integration drift.
- **Pin the compiler exactly and commit the lockfile.** `solc = "0.8.26"` in `foundry.toml`; an unpinned compiler means the bytecode you audited is not the bytecode you deployed.
- **Reach for `via_ir = true` only when you hit "stack too deep".** It compiles far slower and changes the gas profile, so it is a fix for a specific error, not a default.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Reentrancy | Funds drain in one tx; the attacker's contract calls back before your balance update lands | Checks-effects-interactions; `nonReentrant`; update balances before the transfer |
| Read-only reentrancy | A view function returns a stale price mid-callback and a third-party protocol is drained | Compute prices from a source that cannot be mid-update, or add a reentrancy guard that views also check |
| Missing access control | Anyone calls `setOwner`, `withdraw`, `initialize` | Modifier on every privileged function; `_disableInitializers()` on the implementation |
| Uninitialised proxy | Implementation contract taken over, then upgraded through | Constructor calls `_disableInitializers()`; initialise in the same tx as the deploy |
| Integer wrap in `unchecked` | Balance goes to `2**256-1` or a huge number | Keep 0.8 checked arithmetic; audit every `unchecked` block by hand |
| Division before multiplication | Fee or share rounds to zero; dust accumulates in the contract | Multiply first, divide last; round in the protocol's favour and document the direction |
| Precision loss in share maths | First depositor steals from the next via donation and rounding | Virtual shares/assets offset (ERC-4626 pattern), or minimum initial deposit |
| Unchecked low-level `call` | Transfer silently fails and state moves anyway | `(bool ok, ) = to.call{value: v}(""); require(ok)`; `SafeERC20` for tokens |
| Non-standard ERC-20s | `transfer` returns nothing (USDT) or takes a fee, so accounting drifts | `SafeERC20`; measure the balance delta, not the requested amount |
| `delegatecall` to a user-supplied target | Attacker runs arbitrary code in your storage context and takes everything | Allow-list targets; never let a parameter choose the implementation |
| Storage layout collision in upgrades | Upgraded contract reads garbage into a critical slot | Append-only layout, storage gaps, `forge inspect storage-layout` diff in CI |
| Oracle manipulation | A spot price read from a thin pool is moved in one tx | TWAP over a window, multiple sources, sanity bounds and staleness checks |
| Signature replay and malleability | The same signed approval is reused, on another chain or twice | EIP-712 domain with `chainid` + verifying contract, per-signer nonce, reject high-`s`, never trust `ecrecover` returning zero |
| Front-running / missing slippage | Sandwich extracts value from every swap | `minOut` and `deadline` parameters; commit-reveal for anything order-sensitive |
| `tx.origin` authorisation | A phishing contract relays the victim's call | `msg.sender` always |
| Unbounded loop / push payout | One reverting or expensive recipient bricks the function | Paginate, cap array length, pull payments |
| ETH forced in via `selfdestruct` | `address(this).balance` accounting breaks and shares mis-price | Track internal accounting, never derive owed amounts from the raw balance |
| Stale assumptions about opcodes | `selfdestruct` no longer deletes code (EIP-6780); gas costs changed across forks | Re-check against the target EVM version; avoid `selfdestruct` entirely |

## Debugging

There is no stack trace in the C sense. A revert unwinds and returns either a 4-byte custom-error selector, a `Error(string)` payload, or nothing at all, and the trace is what you reconstruct.

- `forge test -vvvv` — prints the full call tree: every internal and external frame, the gas at each step, decoded custom errors and the exact source line that reverted. This answers most questions.
- `forge test --debug test_Withdraw` — opens an interactive step debugger with source, stack, memory and storage panes.
- `cast run $TX_HASH --rpc-url $RPC_URL` — replays a real transaction locally and prints the same trace, so a mainnet failure is debuggable without forking by hand.
- `forge test --fork-url $RPC_URL --fork-block-number N` — pins state so a failure is reproducible; without a block number the fork moves under you.
- `console2.log("x", x)` from forge-std inside a test, or `console.log` with `hardhat/console.sol`; both are no-ops in production builds but print during tests.
- `forge inspect Vault storage-layout` — the only reliable way to see what a proxy upgrade will actually do to slots.
- `cast 4byte $SELECTOR` — turns an unknown 4-byte revert payload into a function name.
- `slither .` and an Echidna/`forge` invariant suite for the classes a human eye skips.

The three tells that identify the usual culprit: a state read appearing after an external call in the same function (reentrancy); a revert with no reason string, which is almost always a `require` inside a library or an arithmetic panic rather than your own check; and a transaction whose gas is far lower than expected, which usually means the function returned early through a branch you thought was unreachable.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `CompilerError: Stack too deep` | More than 16 local stack slots live at once | Split the function, use a struct in memory, or enable `via_ir` |
| `Warning: Contract code size exceeds 24576 bytes` | Over the EIP-170 deploy limit | Move logic to libraries, split the contract, or use a proxy with a smaller surface |
| `reverted without a reason string` | A bare `require`, a panic (overflow, div-by-zero, array bound), or an out-of-gas | Re-run with `-vvvv`; look for arithmetic and array indexing first |
| `reverted with custom error 'InsufficientBalance()'` | Your own error fired; the trace names the exact frame | Read the argument values in the trace; the check is doing its job |
| `TypeError: Data location must be "memory" or "calldata" for parameter` | A reference type needs an explicit location | Add `calldata` (external, read-only) or `memory` |
| `Warning: Function state mutability can be restricted to view` | The function does not write state | Mark it `view`/`pure` — it changes the ABI and the gas of callers |
| `Warning: SPDX license identifier not provided` | Missing `// SPDX-License-Identifier:` header | Add it; some toolchains refuse to publish without one |
| `ProviderError: execution reverted` | The node simulated the tx and it failed; no reason given by the RPC | Reproduce locally with `cast call` against the same block |
| `cannot estimate gas; transaction may fail` | `eth_estimateGas` reverted | Same as above — estimate is a simulation, not a network error |
| `nonce too low` | Another tx from the same key already landed | Re-read the nonce; never hand-manage it in a script that retries |
| `replacement transaction underpriced` | A retry reused a nonce without raising the fee enough | Bump both `maxFeePerGas` and `maxPriorityFeePerGas` (typically 10%+) |
| `Error HH700: Artifact for contract "X" not found` | Hardhat compiled a different source path or name | Check the contract name and that the file is inside `contracts/` |
| `out of gas` / `EvmError: OutOfGas` | Gas limit below the real cost, often a loop over an array you assumed was small | Measure with `--gas-report`; bound the loop |
| `InvalidAccountNonce` / `ERC20InsufficientAllowance` (OZ v5 errors) | OpenZeppelin 5 custom errors replacing string reverts | Decode by selector; the name is the message |

## Performance

Cost is dominated by state, then by data. A new storage slot is 20,000 gas and an overwrite of a warm slot ~2,900, against 100 for a warm `SLOAD` and 16 per non-zero calldata byte; memory expansion is quadratic, and an external call to a cold account costs 2,600 before the callee runs a single opcode. Measure with `forge test --match-contract X --gas-report` (per-function table, min/avg/median/max) and lock the numbers with `forge snapshot`, then diff snapshots in CI so a regression shows up as a diff rather than a surprise on mainnet.

Wins, in order of payoff:

1. **Pack storage.** Reorder declarations and struct fields so small types share a slot; a struct with three `uint128`s should be two slots, not three.
2. **Cache storage in memory.** Read state once into a local, write once at the end; a loop that touches a state variable per iteration can cost 20× more than it needs to.
3. **Prefer `calldata` over `memory` for external arguments** and avoid copying arrays you only read.
4. **`immutable` and `constant`** instead of storage for anything fixed — reads become free and deployment code is smaller.
5. **Custom errors and short revert data**, and do not build revert strings from concatenation.
6. **Events for history, not storage.** Anything off-chain tooling can reconstruct from logs should not be a slot.
7. **Batch in one transaction** (multicall, or a loop inside a single entry point) rather than N transactions paying 21,000 base gas each.
8. **`unchecked` increments and cached array length** in loops you have proven bounded.

The classic waste of time is shrinking loop counters and small values to `uint8`/`uint16` to "save gas": on the stack each of those requires masking to 8 or 16 bits on every operation, so it usually costs more than the `uint256`. Small types only pay when they are packed into storage.

## Security

- **Reentrancy, including the read-only variant.** Any external call hands control to code you do not own. Fix: checks-effects-interactions, `ReentrancyGuard` on state-changing entry points, and treat view functions that price assets as part of the guarded surface.
- **Broken access control and uninitialised proxies.** The largest single category of total losses. Fix: a modifier on every privileged function, `_disableInitializers()` in the implementation constructor, and an owned-role model (`Ownable2Step`, `AccessControl`) rather than a single EOA.
- **Oracle and price manipulation.** Reading a spot price from a pool the attacker can trade against in the same transaction. Fix: time-weighted averages over a meaningful window, at least two independent sources, staleness and deviation bounds, and a circuit breaker.
- **Signature handling.** Replay across chains or calls, missing nonces, `ecrecover` returning `address(0)` on malformed input, and high-`s` malleability. Fix: EIP-712 typed data with the domain separator bound to `chainid` and the verifying contract, per-signer nonces, `s`-range and `v` checks, and explicit rejection of the zero address.
- **Upgrade and `delegatecall` hazards.** Storage collisions corrupt state silently; a user-controlled implementation address is a full takeover. Fix: append-only layouts with gaps, an automated storage-layout diff in CI, and an allow-list for call targets.
- **Arithmetic and rounding direction.** Truncation in share or fee maths lets an attacker extract value a wei at a time, and donation attacks on the first depositor are a rounding bug. Fix: multiply before divide, round in the protocol's favour, and use the ERC-4626 virtual offset.
- **MEV exposure.** Missing `minOut`/`deadline`, or a reveal that can be reordered. Fix: slippage and deadline parameters on every swap, commit-reveal for auctions and randomness, private submission where it matters.
- **Non-standard and adversarial tokens.** Fee-on-transfer, rebasing and non-returning ERC-20s break balance accounting and can lock funds. Fix: `SafeERC20`, measure balance deltas, and never assume `balanceOf` is stable across a call.

## Review checklist

1. Every external call is preceded by all the state writes it depends on; a `nonReentrant` guard is present where state is shared.
2. Every state-changing function reachable from outside has an explicit access check, or a written reason why it does not need one.
3. Arithmetic: multiplication before division, rounding direction documented, and every `unchecked` block has a stated bound.
4. Low-level calls and token transfers check the return value; `SafeERC20` is used instead of raw `transfer`/`transferFrom`.
5. No `tx.origin`, no user-supplied `delegatecall` target, no `selfdestruct`.
6. Every loop over caller-controlled data is bounded, and payouts are pull-based.
7. Storage layout: new variables appended, gaps sized, and the layout diffed against the deployed version.
8. External inputs validated: zero addresses, `chainid`, deadlines, slippage, oracle staleness.
9. Compiler version pinned, optimizer settings fixed, contract sizes under the limit, and the deployed bytecode matches the audited commit.
10. Events emitted for every state change an indexer or UI needs, with the right fields indexed.
11. Fuzz and invariant tests cover the accounting invariants (sum of shares equals total assets, no user can withdraw more than deposited plus yield); a fork test covers the live integration.
12. Slither and solhint are clean, or every remaining finding has a comment explaining why it is accepted.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://docs.soliditylang.org/](https://docs.soliditylang.org/)
