# Solidity

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Contract-oriented, statically typed, ABI-defined boundaries; 256-bit unsigned/signed ints, `bytes32`, no floats, no `null`, no exceptions in the host sense |
| Runtime or VM | EVM — a 256-bit stack machine, 1024-deep stack, one persistent key-value store of 32-byte slots; L2s run the same bytecode on their own VM |
| Package and build tool | Foundry (`forge`, git submodules, `foundry.toml`) or Hardhat (npm + solc-js); `solc` alone for a single file |
| Test runner | `forge test` (unit, fuzz, invariant, fork); `npx hardhat test` |
| Linter | Slither (security and dataflow), solhint (style), `forge lint` in recent Foundry |
| Formatter | `forge fmt`; `prettier-plugin-solidity` |
| Debugger | `forge test --debug` step debugger; Remix; `cast run` to replay a real transaction |
| Profiler | `forge test --gas-report`, `forge snapshot`, `hardhat-gas-reporter` |
| Release cadence | 0.8.x has been the line since December 2020, with several patch releases a year; check the current release before pinning a compiler |
| Where it is used | DeFi (AMMs, lending, perps), tokens and ERC-20/721/1155, DAOs and governance, bridges, rollups and L2 system contracts, NFT marketplaces, on-chain identity |
| First appeared | Designed by Gavin Wood in 2014, first implemented by Christian Reitwiessner; 0.1 in 2015, 0.8 (checked arithmetic by default) in December 2020 |
| Deployment target | Any EVM chain: Ethereum mainnet, Arbitrum, Optimism, Base, Polygon, BNB Chain, plus private and app-chain deployments |

## Snapshot

Solidity compiles to EVM bytecode: a 256-bit stack machine with a single persistent key-value store of 32-byte slots and no garbage collector, so every storage write is a priced, permanent act. Types are static and there are no floats, no `null`, and no exceptions in the host sense — failure is a revert that unwinds the whole call frame and refunds unused gas.

Code is deployed once and then immutable unless you put a proxy in front of it, which is why upgradeability is a design decision made before the first deploy, not a refactor. There is no concurrency inside a transaction; the concurrency is between transactions, and the block builder chooses the order, so "someone runs your function in the middle of yours" is a normal operating condition, not an exotic attack.

Today it is the language of DeFi, tokens, DAOs, bridges and rollups, and the deployed base is adversarial: every function is a public API callable by anyone with a wallet, with real money behind it and no rollback. That single fact sets the priorities — correctness before elegance, gas after correctness, and an audit trail for every assumption you cannot enforce in code.

## Language tour

The unit of code is a contract: a type with state, functions, events and optionally a constructor and a `receive`/`fallback`. Interfaces declare a surface; libraries hold `internal`/`pure` helpers; `abstract` contracts leave functions unimplemented. Multiple inheritance is C3-linearised, so `contract V is A, B` resolves by searching right to left — a detail that matters when two parents define the same function.

```solidity
// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

interface IPriceFeed { function latestPrice() external view returns (uint256); }

abstract contract Pausable {
    bool private _paused;
    modifier whenNotPaused() { require(!_paused, "paused"); _; }
    function _pause() internal { _paused = true; }
}

contract Oracle is Pausable, IPriceFeed {
    error Stale(uint256 updatedAt);
    error Unauthorized(address caller);

    address public immutable admin;
    uint256 public price;
    uint256 public updatedAt;

    event PriceSet(uint256 price, uint256 at);

    constructor(address admin_) { admin = admin_; }

    modifier onlyAdmin() {
        if (msg.sender != admin) revert Unauthorized(msg.sender);
        _;
    }

    function setPrice(uint256 p) external onlyAdmin whenNotPaused {
        price = p;
        updatedAt = block.timestamp;
        emit PriceSet(p, block.timestamp);
    }

    function latestPrice() external view returns (uint256) {
        if (block.timestamp - updatedAt > 1 hours) revert Stale(updatedAt);
        return price;
    }
}
```

Type facts you will keep re-learning: `uint` is `uint256`; sized ints run `uint8..uint256` in steps of 8; `bytes32` is a value type but `bytes` and `string` are dynamic; `address payable` adds `transfer`/`send`; a `mapping` has no length and no iteration; a `storage` array of structs is a linked structure of slots, not contiguous memory. `msg.sender`, `block.timestamp`, `block.number` and `tx.origin` are the only block context you get, and none of them is a source of randomness.

Data locations matter: `storage` (persistent, expensive), `memory` (per-call, copied), `calldata` (read-only view of the call data, cheapest for external arguments). Reference types need an explicit location for parameters; a struct returned from an external call is `memory`.

Function mutability: `pure` (no state read), `view` (reads state), `payable` (accepts ETH), default (writes). Visibility: `external`, `public`, `internal`, `private` — note `private` means "not inherited", not "hidden from the chain"; everything is readable in the state trie.

Errors: `require(cond, "msg")` reverts with `Error(string)`, `revert CustomError(args)` reverts with a 4-byte selector plus ABI-encoded arguments and is cheaper on both deploy and revert. Since 0.8.4 custom errors are the default choice.

## Project structure

```text
foundry.toml                 solc version, optimizer, evm_version, fuzz/invariant runs, remappings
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

`foundry.toml` is the build contract; pin it in review like you would a lockfile:

```toml
[profile.default]
src = "src"
out = "out"
libs = ["lib"]
solc = "0.8.26"
evm_version = "cancun"
optimizer = true
optimizer_runs = 200
via_ir = false
fuzz = { runs = 1024 }
invariant = { runs = 256, depth = 64 }
```

Two structural rules survive audits. Production code lives under `src/` and nothing else does — an auditor's scope is the deployed bytecode, so every file in `src/` that is not deployed is a line they must read and you must justify. And interfaces live in their own files (`src/interfaces/IVault.sol`) rather than at the top of the implementation, because the interface is the ABI you publish and the implementation is the thing you replace; an upgrade should not touch the interface file at all. The `test/` tree mirrors `src/` one-for-one (`src/Vault.sol` → `test/Vault.t.sol`), so a reviewer can see at a glance which contract has no test. Keep `script/` idempotent and per-environment: one file per chain, addresses read from the environment, so a re-run on a fresh chain reproduces the same layout.

Beginners put mocks and helpers under `src/` so they get audited, counted against the 24 KB limit and deployed; put them in `test/` or `src/mocks/` with an explicit exclusion. The second common slip is writing a test file named `VaultTest.sol` — forge only runs files matching `*.t.sol`, so the test silently never executes. Third: hand-rolling `require`-based access control and token transfers instead of importing OpenZeppelin, which is both a correctness and an audit-cost problem.

## Toolchain

```bash
# create a project
forge init vault --no-git
cd vault

# install dependencies (forge-std arrives with init; pin everything else)
forge install OpenZeppelin/openzeppelin-contracts@v5.1.0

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
```

```bash
# the npm track, if the team is on Hardhat
npm init -y && npm install --save-dev hardhat @nomicfoundation/hardhat-toolbox
npx hardhat init && npx hardhat compile && npx hardhat test
npx hardhat node                      # local chain
```

The toolchain decision is worth making once, deliberately. Foundry if your tests are about the EVM — fuzz, invariants, forked state, cheatcodes — because tests are Solidity and can call internal functions through a harness and assert on storage directly. Hardhat if they are about your JavaScript/TypeScript client, because the plugin ecosystem (TypeChain bindings, `hardhat-deploy` for named deployments, `hardhat-verify` for multi-explorer verification) is where the integration value is. Running both is normal at scale: Foundry for the security suite, Hardhat for deployment scripting and client integration. What is not negotiable either way is a pinned `solc` and a committed lockfile, because the artefact hash is the only link between the audit and the chain.

Foundry compiles with native `solc` and runs tests in Solidity, so tests can `vm.prank`, `vm.deal`, `vm.warp` and read storage directly; Hardhat compiles with `solc-js` and runs tests in JavaScript, which wins when the thing under test is your SDK. Many teams run both — Foundry for fuzz and invariants, Hardhat for deployment scripting and bindings.

## The EVM and gas

Understanding the machine explains both the bugs and the bills. The stack is 1024 slots deep and only the top 16 are addressable by `DUP`/`SWAP`, which is exactly what "stack too deep" means.

- **Memory** is a flat byte array, zero-initialised, expanded in 32-byte words. Expansion cost grows quadratically, so a large `bytes` buffer in memory is cheap at 1 KB and expensive at 1 MB.
- **Storage** is a key-value map of 32-byte slots, each keyed by 32 bytes. Every state variable is assigned a slot by the compiler; a mapping or dynamic array's elements live at `keccak256(key . slot)` (mappings) or `keccak256(slot) + index` (arrays). That is why you cannot enumerate a mapping and why storage layout matters so much for proxies.
- **The world state** is accounts (nonce, balance, code hash, storage root). An `external` call is a message to another account; a `delegatecall` executes the callee's code in the caller's storage, sender and balance context.

Gas, the numbers worth knowing cold (post-London/EIP-2929 pricing, and they change across forks — check against the target `evm_version`):

| Operation | Gas |
|---|---|
| Transaction base | 21,000 |
| `SSTORE` new non-zero slot | 20,000 |
| `SSTORE` update of a warm slot | 2,900 |
| `SLOAD` cold / warm | 2,100 / 100 |
| Account access, cold (call to a fresh address) | 2,600 |
| Calldata byte, zero / non-zero | 4 / 16 |
| `LOG` base + per data byte | 375 + 8 |
| `MSTORE`/memory word, first words | 3 plus quadratic expansion |
| Refund for clearing a slot | 4,800 (capped at 1/5 of the transaction) |

Consequences that shape code: reads are cheap and writes are not, so cache storage in memory inside a loop; calldata is priced per byte, so do not pass 200-byte arrays you use once; a `delegatecall` to a cold address costs 2,600 before a single opcode of the callee runs; and gas is charged up front and refunded only for what is unused, so an out-of-gas revert consumes everything the frame was given.

## Idioms that matter

- **Checks-effects-interactions, in that order, in every function.** State is written before any external call, because the callee can call back in and will see whatever state you left behind.
- **`external` + `calldata` for anything not called internally, `immutable`/`constant` for fixed values.** `calldata` avoids a memory copy of the argument; `immutable` values live in code, not storage, so reads cost nothing.
- **`unchecked { ++i; }` only with a written proof of the bound.** The default checked arithmetic in 0.8 is what stops the wrap bugs; remove it deliberately, not habitually.
- **Emit an event for every state change off-chain code must see, and index at most three fields.** Events are ~8 gas per data byte versus 20,000 for a new storage slot — history belongs in logs, not in state.
- **Test properties, not examples.** A fuzz test (`testFuzz_`) and an `invariant_` test with a `targetContract` find the arithmetic and accounting bugs that hand-written cases never reach; fork tests catch integration drift.
- **Pin the compiler exactly and commit the lockfile.** `solc = "0.8.26"` in `foundry.toml`; an unpinned compiler means the bytecode you audited is not the bytecode you deployed.
- **Reach for `via_ir = true` only when you hit "stack too deep".** It compiles far slower and changes the gas profile, so it is a fix for a specific error, not a default.

Before and after, the same withdrawal written wrong and then right:

```solidity
// before: interaction first, state after — the classic drain
function withdraw(uint256 amount) external {
    require(balances[msg.sender] >= amount, "insufficient");
    (bool ok, ) = msg.sender.call{value: amount}("");
    require(ok, "send failed");
    balances[msg.sender] -= amount;   // attacker re-enters before this line
}

// after: checks, effects, interaction; custom errors; explicit reentrancy guard
error Insufficient(uint256 requested, uint256 available);

function withdraw(uint256 amount) external nonReentrant {
    uint256 bal = balances[msg.sender];
    if (bal < amount) revert Insufficient(amount, bal);
    balances[msg.sender] = bal - amount;              // effect
    emit Withdrawn(msg.sender, amount);
    (bool ok, ) = msg.sender.call{value: amount}(""); // interaction
    if (!ok) revert TransferFailed();
}
```

## Common tasks, with code

A complete, auditable-by-inspection share vault, then the test that pins its accounting.

```solidity
// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import {ReentrancyGuard} from "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

contract Vault is ReentrancyGuard {
    using SafeERC20 for IERC20;

    error ZeroAmount();
    error InsufficientShares(uint256 requested, uint256 available);
    error TransferFailed();

    IERC20 public immutable asset;
    uint256 public totalShares;
    mapping(address => uint256) public sharesOf;

    event Deposited(address indexed user, uint256 assets, uint256 shares);
    event Withdrawn(address indexed user, uint256 assets, uint256 shares);

    constructor(IERC20 asset_) {
        asset = asset_;
    }

    function totalAssets() public view returns (uint256) {
        return asset.balanceOf(address(this));
    }

    function deposit(uint256 assets) external nonReentrant returns (uint256 shares) {
        if (assets == 0) revert ZeroAmount();
        uint256 supply = totalShares;
        uint256 free = totalAssets();
        // first deposit is 1:1; afterwards pro-rata. Production code uses mulDiv.
        shares = supply == 0 ? assets : assets * supply / free;
        if (shares == 0) revert ZeroAmount();

        totalShares = supply + shares;         // effects before the transfer
        sharesOf[msg.sender] += shares;
        emit Deposited(msg.sender, assets, shares);

        asset.safeTransferFrom(msg.sender, address(this), assets);
    }

    function withdraw(uint256 shares) external nonReentrant returns (uint256 assets) {
        uint256 held = sharesOf[msg.sender];
        if (shares == 0 || shares > held) revert InsufficientShares(shares, held);

        uint256 supply = totalShares;
        assets = shares * totalAssets() / supply;

        sharesOf[msg.sender] = held - shares;
        totalShares = supply - shares;
        emit Withdrawn(msg.sender, assets, shares);

        asset.safeTransfer(msg.sender, assets);
        if (assets == 0) revert TransferFailed();
    }
}
```

The Foundry test that makes the accounting falsifiable:

```solidity
// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import {Vault} from "../src/Vault.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract VaultTest is Test {
    Vault vault;
    ERC20 token;
    address alice = address(0xA11CE);
    address bob = address(0xB0B);

    function setUp() public {
        token = new ERC20("Mock", "MCK");
        vault = new Vault(IERC20(address(token)));
        token.mint(alice, 1_000e18);
        token.mint(bob, 1_000e18);
        vm.prank(alice);
        token.approve(address(vault), type(uint256).max);
        vm.prank(bob);
        token.approve(address(vault), type(uint256).max);
    }

    function testDepositMintsSharesOneToOne() public {
        vm.prank(alice);
        uint256 shares = vault.deposit(100e18);
        assertEq(shares, 100e18);
        assertEq(vault.totalShares(), 100e18);
    }

    function testFuzz_RoundTripNeverProfits(uint96 amount) public {
        amount = uint96(bound(amount, 1, 1_000e18));
        vm.startPrank(alice);
        uint256 shares = vault.deposit(amount);
        uint256 out = vault.withdraw(shares);
        vm.stopPrank();
        assertLe(out, amount, "round trip must not profit");
    }
}
```

Recurring tasks, with the shortest correct form:

| Task | Shortest correct form |
|---|---|
| Read an ERC-20 balance safely | `IERC20(t).balanceOf(who)` — never `t.balanceOf(who)` on an untyped address |
| Send ETH and know it worked | `(bool ok,) = to.call{value: v}(""); if (!ok) revert TransferFailed();` |
| Move tokens in | `SafeERC20.safeTransferFrom(t, from, address(this), amount)`, then check the balance delta |
| Round a share price down | `assets * totalSupply() / totalAssets()` with `mulDiv` to avoid the intermediate overflow |
| Reject a stale oracle | `if (block.timestamp - updatedAt > MAX_STALENESS) revert Stale(updatedAt);` |
| Bound a loop over caller data | `if (n > MAX_BATCH) revert TooMany();` before the `for` |
| Read a storage struct cheaply | `Item storage it = items[id];` then `it.qty` — a `memory` copy costs a full slot read per field |
| Emit an audit trail | `emit X(a, b, c);` with at most three `indexed` fields |
| Compare two strings | `keccak256(bytes(a)) == keccak256(bytes(b))` — `==` on `string` is not defined |
| Hash a struct for signing | `keccak256(abi.encode(TYPEHASH, f1, f2))`, then wrap in the EIP-712 digest |
| Get the caller's ETH value | `msg.value`, and remember it is per call frame, not per function |
| Make a value immutable | `uint256 public immutable fee;` set in the constructor |
| Prevent re-entry on a view | read the guard from storage in the view too, or price from a source that cannot be mid-update |

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Reentrancy | Funds drain in one tx; the attacker's contract calls back before your balance update lands | Checks-effects-interactions; `nonReentrant`; update balances before the transfer |
| Read-only reentrancy | A view function returns a stale price mid-callback and a third-party protocol is drained | Compute prices from a source that cannot be mid-update, or add a guard the views also check |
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
| `tx.origin` authorisation | A phishing contract relays the victim's call | `msg.sender` always |
| Stale assumptions about opcodes | `selfdestruct` no longer deletes code (EIP-6780); gas costs changed across forks | Re-check against the target EVM version; avoid `selfdestruct` entirely |

## Debugging

There is no stack trace in the C sense. A revert unwinds and returns either a 4-byte custom-error selector, a `Error(string)` payload, or nothing at all, and the trace is what you reconstruct.

- `forge test -vvvv` — prints the full call tree: every internal and external frame, the gas at each step, decoded custom errors and the exact source line that reverted. This answers most questions.
- `forge test --debug test_Withdraw` — opens an interactive step debugger with source, stack, memory and storage panes.
- `cast run $TX_HASH --rpc-url $RPC_URL` — replays a real transaction locally and prints the same trace, so a mainnet failure is debuggable without forking by hand.
- `forge test --fork-url $RPC_URL --fork-block-number N` — pins state so a failure is reproducible; without a block number the fork moves under you.
- `forge inspect Vault storage-layout` — the only reliable way to see what a proxy upgrade will actually do to slots.
- `slither .` and an Echidna/`forge` invariant suite for the classes a human eye skips.

The three tells that identify the usual culprit: a state read appearing after an external call in the same function (reentrancy); a revert with no reason string, which is almost always a `require` inside a library or an arithmetic panic rather than your own check; and a transaction whose gas is far lower than expected, which usually means the function returned early through a branch you thought was unreachable.

Read a trace bottom-up: the last frame is where it exploded, but the frame that matters is the first where your assumptions stopped holding — usually the external call that handed control away, or the arithmetic that wrapped three levels down. Panic codes are worth memorising: `0x11` arithmetic overflow, `0x12` divide by zero, `0x32` array out of bounds, `0x01` failed `assert`.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `CompilerError: Stack too deep` | More than 16 local stack slots live at once | Split the function, use a struct in memory, or enable `via_ir` |
| `Warning: Contract code size exceeds 24576 bytes` | Over the EIP-170 deploy limit | Move logic to libraries, split the contract, or use a proxy with a smaller surface |
| `reverted without a reason string` | A bare `require`, a panic (overflow, div-by-zero, array bound), or an out-of-gas | Re-run with `-vvvv`; look for arithmetic and array indexing first |
| `reverted with custom error 'InsufficientBalance()'` | Your own error fired; the trace names the exact frame | Read the argument values in the trace; the check is doing its job |
| `TypeError: Data location must be "memory" or "calldata" for parameter` | A reference type needs an explicit location | Add `calldata` (external, read-only) or `memory` |
| `ProviderError: execution reverted` | The node simulated the tx and it failed; no reason given by the RPC | Reproduce locally with `cast call` against the same block |
| `nonce too low` | Another tx from the same key already landed | Re-read the nonce; never hand-manage it in a script that retries |
| `replacement transaction underpriced` | A retry reused a nonce without raising the fee enough | Bump both `maxFeePerGas` and `maxPriorityFeePerGas` (typically 10%+) |
| `out of gas` / `EvmError: OutOfGas` | Gas limit below the real cost, often a loop over an array you assumed was small | Measure with `--gas-report`; bound the loop |
| `InvalidAccountNonce` / `ERC20InsufficientAllowance` (OZ v5 errors) | OpenZeppelin 5 custom errors replacing string reverts | Decode by selector; the name is the message |
| `Panic(0x11)` / `Panic(0x32)` | Checked arithmetic overflow / array index out of bounds | Guard the arithmetic; check the index against `length` |

## Gas and performance

Cost is dominated by state, then by data. A new storage slot is 20,000 gas and an overwrite of a warm slot ~2,900, against 100 for a warm `SLOAD` and 16 per non-zero calldata byte; memory expansion is quadratic, and an external call to a cold account costs 2,600 before the callee runs a single opcode. Measure with `forge test --match-contract X --gas-report` (per-function table, min/avg/median/max) and lock the numbers with `forge snapshot`, then diff snapshots in CI so a regression shows up as a diff rather than a surprise on mainnet.

Wins, in order of payoff:

1. **Pack storage.** Reorder declarations and struct fields so small types share a slot; a struct with three `uint128`s should be two slots, not three.
2. **Cache storage in memory.** Read state once into a local, write once at the end; a loop that touches a state variable per iteration can cost 20x more than it needs to.
3. **Prefer `calldata` over `memory` for external arguments** and avoid copying arrays you only read.
4. **`immutable` and `constant`** instead of storage for anything fixed — reads become free and deployment code is smaller.
5. **Custom errors and short revert data**, and do not build revert strings from concatenation.

The classic waste of time is shrinking loop counters and small values to `uint8`/`uint16` to "save gas": on the stack each of those requires masking to 8 or 16 bits on every operation, so it usually costs more than the `uint256`. Small types only pay when they are packed into storage.

Two more traps worth naming. Optimizer `runs` is a knob, not a quality setting: `runs = 200` balances deployment size against repeated-call cost, `runs = 1000000` optimises runtime gas for bigger bytecode — pick per contract, and remember that changing it changes the deployed bytecode, so re-verify. And a `forge snapshot` diff is only meaningful with the fuzz seed and `evm_version` fixed; one caused by a compiler bump is noise that hides a real regression.

## Security

Solidity is the only mainstream language where a single missing line is routinely worth eight figures, so the checklist below is ordered by historical loss, not by elegance.

- **Reentrancy, including the read-only variant.** Any external call hands control to code you do not own. Fix: checks-effects-interactions, `ReentrancyGuard` (or `ReentrancyGuardTransient` on EIP-1153 chains) on every state-changing entry point, and treat view functions that price assets as part of the guarded surface.
- **Broken access control and uninitialised proxies.** The largest single category of total losses. Fix: a modifier on every privileged function, `_disableInitializers()` in the implementation constructor, and an owned-role model (`Ownable2Step`, `AccessControl`) rather than a single EOA.
- **Signature handling.** Replay across chains or calls, missing nonces, `ecrecover` returning `address(0)` on malformed input, and high-`s` malleability. Fix: EIP-712 typed data with the domain separator bound to `chainid` and the verifying contract, per-signer nonces, `s`-range and `v` checks, and explicit rejection of the zero address.
- **Upgrade and `delegatecall` hazards.** Storage collisions corrupt state silently; a user-controlled implementation address is a full takeover. Fix: append-only layouts with gaps, an automated storage-layout diff in CI, and an allow-list for call targets.
- **Arithmetic and rounding direction.** Truncation in share or fee maths lets an attacker extract value a wei at a time, and donation attacks on the first depositor are a rounding bug. Fix: multiply before divide, round in the protocol's favour, and use the ERC-4626 virtual offset.
- **Non-standard and adversarial tokens.** Fee-on-transfer, rebasing and non-returning ERC-20s break balance accounting and can lock funds. Fix: `SafeERC20`, measure balance deltas, and never assume `balanceOf` is stable across a call.

## Testing and CI

The test pyramid is inverted here: unit tests are cheap and find almost nothing, while fuzz, invariant and fork tests find the bugs that matter. Budget accordingly.

- **Unit** (`test_`) for ABI shape, revert selectors and access control — fast, deterministic, and the only layer a reviewer reads. **Fuzz** (`testFuzz_`) for arithmetic: fuzz every parameter that reaches a division, a cast or an `unchecked` block, and use `bound()` rather than `vm.assume`, which discards runs. **Invariant** (`invariant_`) for accounting: state the properties that must always hold and let Foundry call random functions in random order against `targetContract`s. **Fork** for integration: pin `--fork-block-number` and keep fork tests out of the fast loop.

```solidity
// test/invariant/Vault.invariants.t.sol
contract VaultInvariantTest is Test {
    Vault vault;
    ERC20 token;
    address[] users;

    function setUp() public {
        token = new ERC20("Mock", "MCK");
        vault = new Vault(IERC20(address(token)));
        for (uint256 i; i < 3; ++i) {
            address u = address(uint160(1000 + i));
            users.push(u);
            token.mint(u, 1_000e18);
            vm.prank(u);
            token.approve(address(vault), type(uint256).max);
        }
        targetContract(address(vault));
    }

    function invariant_SharesBackedByAssets() public view {
        assertLe(vault.totalShares(), vault.totalAssets() + 1e3);
    }
}
```

CI, in the order that catches the most per minute:

```bash
forge fmt --check
forge build --sizes            # fails the job if you cross EIP-170
forge test --fuzz-runs 5000 -vv
slither . --exclude-dependencies --fail-pedantic
forge snapshot --check         # gas regressions show up as a diff
forge inspect Vault storage-layout > /tmp/new-layout.txt   # diff against the deployed one
```

Coverage is a weak signal here: `forge coverage` counts lines, and the lines that get exploited usually ran fine. A contract at 100% line coverage can still lose everything to a missing modifier. Treat coverage as a floor for untested paths, and a Slither-clean run plus invariant properties as the real gate.

## Upgradeability and proxies

Deployed bytecode cannot be patched, so upgradeability is a design you adopt on day one or not at all.

- **Transparent proxy** (EIP-1967 storage slots): the proxy holds state and `delegatecall`s the implementation; admin calls are routed to the proxy's own admin functions, so the admin cannot call implementation functions. Simple, but every user pays a small gas overhead and the admin model is coarse.
- **UUPS** (EIP-1822): the upgrade logic lives in the implementation, so the proxy is minimal and cheaper per call, at the cost that an implementation without `_authorizeUpgrade` bricks upgrades permanently.
- **Beacon**: one beacon holds the implementation address for many proxies — the pattern behind factory-deployed clones and many L2 system contracts.
- **Minimal proxy clones** (EIP-1167): 45-byte proxies for cheap per-user deployment; no per-clone upgrade unless you use the beacon variant.

The rules that keep upgrades safe: storage is append-only and never reordered or retyped; gaps (`uint256[45] private __gap;`) are sized for future fields and shrunk as you consume them; `initialize` is guarded by `initializer` and the implementation constructor calls `_disableInitializers()`; and the storage layout is diffed against the deployed version in CI, not eyeballed. `forge inspect Vault storage-layout` exists precisely because a human cannot hold 40 slots in their head.

Immutability is still the better default. A proxy adds an admin key, a storage discipline, an initialisation window and a class of bugs that has drained more value than any other pattern in the ecosystem. Upgrade only where the product genuinely needs it, and put the upgrade behind a timelock and a multisig when you do.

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

## History and versions

Solidity was announced by Gavin Wood in 2014 as Ethereum's contract language, with Christian Reitwiessner writing the first compiler; 0.1 shipped in 2015 and the language changed constantly from there. 0.4 (2016) added the `constructor` keyword and `view`/`pure`; 0.5 (2018) enforced explicit data locations and address `payable`; 0.6 (2019) added `receive`, `try`/`catch` and made `virtual`/`override` explicit; 0.7 removed most remaining implicit conversions; 0.8 in December 2020 made arithmetic checked by default — the line where "an overflow reverts" became true, and the line everything current assumes.

After 0.8, the release notes that actually change code you write:

- **0.8.4** — custom errors, cheaper and ABI-decodable.
- **0.8.8** — `override` no longer needed when implementing an interface function.
- **0.8.13** — `using ... for` on user-defined value types and global functions.
- **0.8.17** — `memory-safe` assembly annotation. **0.8.20** — default EVM target becomes Shanghai, so `PUSH0` appears in bytecode and chains without it reject the contract. **0.8.22** — file-level `using`. **0.8.24** — transient storage via `tstore`/`tload` (EIP-1153) on Cancun, and `require(cond, CustomError())`. Later 0.8.x releases are mostly codegen, `mcopy` usage and optimizer work; check the current release for the exact patch.

EVM-version coupling is the trap: a compiler that targets Cancun emits opcodes Shanghai-only chains (and every pre-Cancun L2) cannot execute, and the deploy fails or the contract reverts at runtime. Set `evm_version` to the oldest chain you deploy to, not to the newest one you can compile for.

## ABI, encoding and calldata

The ABI is the contract's real interface, and most integration bugs are encoding bugs rather than logic bugs. Every external call is: a 4-byte selector (the first four bytes of `keccak256` of the canonical signature) followed by 32-byte words of arguments. Static types occupy one word each; dynamic types (`bytes`, `string`, arrays) occupy one word holding a byte offset to a length-prefixed payload.

```solidity
// selector: 0xa9059cbb, from keccak256("transfer(address,uint256)")[0:4]
bytes4 sel = bytes4(keccak256("transfer(address,uint256)"));
```

Four encoders, and using the wrong one is how signatures get forged:

| Encoder | Padding | Use it for |
|---|---|---|
| `abi.encode(a, b)` | 32-byte words, offsets for dynamic types | hashing structs, `call` payloads, anything decoded later |
| `abi.encodePacked(a, b)` | none — arguments are packed tight | hashing *fixed-width* values only, e.g. `keccak256(abi.encodePacked(a, b))` for two addresses |
| `abi.encodeWithSelector(sel, args)` | as `encode` | building a low-level call without a typed interface |
| `abi.encodeCall(IFoo.f, (args))` | as `encode`, selector checked at compile time | the safe default for low-level calls |

`encodePacked` with two dynamic types is ambiguous: `encodePacked("a", "bc")` and `encodePacked("ab", "c")` produce the same bytes, so a signature over that hash can be replayed with different inputs. Hash each dynamic value separately first, or use `encode`.

Decoding is where untyped calls go wrong:

```solidity
error BadReturnData();
error CallFailed(bytes reason);

function callAndDecode(address target, bytes memory data) internal returns (uint256) {
    (bool ok, bytes memory ret) = target.call(data);
    if (!ok) {
        // bubble the callee's revert data up unchanged, so the outer trace is readable
        assembly ("memory-safe") { revert(add(ret, 0x20), mload(ret)) }
    }
    if (ret.length < 32) revert BadReturnData();
    return abi.decode(ret, (uint256));
}
```

Two habits worth having. Check `ret.length` before `abi.decode`, because a contract that returns nothing (USDT-style) or returns a `bool` where you expect a `uint256` will otherwise decode garbage or revert with a bare panic. And when the target is a typed interface, `staticcall` plus `abi.decode` is still fine, but `IFoo(target).f()` gives you the type check for free and is what a reviewer prefers.

EIP-712 typed data is the same encoding with a domain prefix, and getting the domain wrong is the classic cross-chain replay:

```solidity
bytes32 constant DOMAIN_TYPEHASH =
    keccak256("EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)");
bytes32 constant ORDER_TYPEHASH =
    keccak256("Order(address maker,uint256 amount,uint256 nonce,uint256 deadline)");

struct Order { address maker; uint256 amount; uint256 nonce; uint256 deadline; }

function domainSeparator() public view returns (bytes32) {
    return keccak256(abi.encode(
        DOMAIN_TYPEHASH, keccak256("Vault"), keccak256("1"), block.chainid, address(this)
    ));
}

function hashOrder(Order memory o) internal pure returns (bytes32) {
    return keccak256(abi.encode(ORDER_TYPEHASH, o.maker, o.amount, o.nonce, o.deadline));
}

function digest(Order memory o) internal view returns (bytes32) {
    return keccak256(abi.encodePacked("\x19\x01", domainSeparator(), hashOrder(o)));
}
```

The struct field order in `ORDER_TYPEHASH` must match the struct declaration exactly, and the type name must match the struct name; a mismatch produces a digest the off-chain signer never signed, and the failure looks like "signature invalid" on every request. `cast hash-zero`, `cast wallet sign` and `forge test --debug` are how you check a digest against a viem or ethers signer before shipping.

Finally, `msg.data` is the whole calldata and `msg.sig` its first four bytes — the two things a proxy `fallback` needs to forward a call without knowing its shape.

## Working with token standards

Most Solidity is token plumbing, and the standards are looser than their names suggest.

**ERC-20.** `decimals()` is not part of the original standard and varies: 18 for most, 6 for USDC and USDT, 8 for WBTC. Never hard-code `1e18`; read `decimals()` once and cache it in an `immutable`. Four behaviours break naive integrations: a `transfer` that returns nothing instead of `true` (USDT on mainnet), a fee taken on transfer so the recipient receives less than the amount, a rebasing balance that changes without a transfer, and a `transfer` that returns `false` rather than reverting. `SafeERC20` handles the first and fourth; only a balance-delta measurement handles the second and third.

```solidity
error FeeOnTransferUnsupported(uint256 sent, uint256 received);

function pullExact(IERC20 token, address from, uint256 amount) internal {
    uint256 before = token.balanceOf(address(this));
    token.safeTransferFrom(from, address(this), amount);
    uint256 received = token.balanceOf(address(this)) - before;
    if (received != amount) revert FeeOnTransferUnsupported(amount, received);
}
```

**ERC-721.** `safeTransferFrom` calls `onERC721Received` on the recipient if it is a contract, which is a reentrancy vector into anything that mints or transfers in the hook. `ownerOf` reverts for a nonexistent token, `balanceOf` does not; use `ownerOf` when the token may not exist and handle the revert. `tokenURI` may be unbounded in size and may revert — never call it on-chain from a hot path.

**ERC-1155.** Batch transfers move several ids in one call, and the receiver hook is `onERC1155Received`/`onERC1155BatchReceived`. A contract that accepts 1155s without implementing the hook reverts the transfer, so a marketplace that uses `safeTransferFrom` will fail on a wallet contract that only handles 721.

**ERC-4626.** The share maths is where value leaks. Two rules: round in the vault's favour at every step (`previewDeposit` down, `previewRedeem` down, `previewMint` up, `previewWithdraw` up), and offset the first-depositor inflation attack with virtual shares and assets rather than a minimum deposit.

```solidity
// the OZ 5 virtual-offset pattern, abbreviated
function _convertToShares(uint256 assets, Math.Rounding rounding) internal view returns (uint256) {
    return assets.mulDiv(totalSupply() + 10 ** _decimalsOffset(), totalAssets() + 1, rounding);
}
```

Without the offset, an attacker deposits 1 wei, donates a large amount directly to the vault, and the next depositor's shares round to zero while their assets stay in the pool.

**EIP-2612 permit and Permit2.** A `permit` signature sets an allowance in one transaction, which is convenient and dangerous: the signature is valid until its `deadline` and its `nonce` is used, so a permit sitting in a mempool is a claim ticket. Always check `deadline`, always use the token's own `nonces(owner)`, and never accept a permit whose `spender` is not `address(this)`.

**WETH.** Sending ETH to a contract triggers `receive()` with a 2,300-gas stipend, which is not enough to write storage. If your `receive()` writes state, use `selfdestruct`-free patterns and prefer WETH (`deposit`/`withdraw`) so the accounting is one code path instead of two.

## Deployment and release engineering

A deploy is a sequence with a checkpoint at every step, and the failure modes are all "half deployed".

```bash
# 1. build and size check — EIP-170 is a hard wall at 24,576 bytes
forge build --sizes

# 2. dry run: simulates and prints the trace, sends nothing
forge script script/Deploy.s.sol:Deploy --rpc-url $RPC_URL

# 3. broadcast, then verify in the same command
forge script script/Deploy.s.sol:Deploy \
  --rpc-url $RPC_URL --broadcast --verify --account deployer --slow

# 4. verification failed or the script died mid-way: resume, do not redeploy
forge script script/Deploy.s.sol:Deploy --rpc-url $RPC_URL --broadcast --resume

# 5. post-deploy assertions
cast code $VAULT --rpc-url $RPC_URL | head -c 40          # must not be 0x
cast call $VAULT "totalAssets()(uint256)" --rpc-url $RPC_URL
cast call $VAULT "asset()(address)" --rpc-url $RPC_URL
cast storage $VAULT 0 --rpc-url $RPC_URL                  # confirm slot 0 is what you think
```

The script itself should take its sender from the CLI, not from an environment variable:

```solidity
// script/Deploy.s.sol
import {Script, console} from "forge-std/Script.sol";
import {Vault} from "../src/Vault.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract Deploy is Script {
    function run() external returns (Vault vault) {
        address asset = vm.envAddress("ASSET");
        vm.startBroadcast();                 // sender comes from --account or --ledger
        vault = new Vault(IERC20(asset));
        vm.stopBroadcast();
        console.log("Vault deployed at", address(vault));
    }
}
```

`--slow` waits for each transaction to be mined before sending the next, which costs a minute and saves you from a nonce race on a congested chain. `--resume` is the important one: a script that broadcast three of five transactions and then failed on verification must not be re-run from the top, or you deploy a second copy of everything.

Deterministic addresses come from CREATE2, and they are how you get a contract at the same address on every chain:

```bash
forge create src/Vault.sol:Vault --rpc-url $RPC_URL --account deployer \
  --constructor-args $ASSET --salt $(cast keccak "vault-v1")
cast compute-address --nonce 0 $DEPLOYER     # predict a CREATE address
```

The salt must be identical across chains and the deployer must be the same address, which means a fresh EOA per environment breaks determinism — use the same deployer key (a multisig or a deterministic smart account) or accept different addresses per chain.

Key handling, in order of preference: a hardware wallet (`--ledger`, `--trezor`), an encrypted keystore (`cast wallet import deployer --interactive`, then `--account deployer`), a KMS-backed signer for CI, and never a plaintext private key in an environment variable in a CI system whose logs are readable by the team. If a key has ever been in an env var, treat it as compromised and rotate.

The release checklist that matters after the bytecode lands:

1. Ownership transferred to a multisig, or `renounceOwnership` called deliberately, in a transaction that is visible in the deploy log.
2. Any proxy admin is a timelock, and the implementation constructor called `_disableInitializers()`.
3. `forge inspect <Contract> storage-layout` saved next to the release tag, so the next upgrade has something to diff.
4. Source verified on the explorer the users actually read, with the exact compiler and optimizer settings from `foundry.toml`.
5. The deployed bytecode's `keccak256` matches the local artefact (`cast code` piped through `cast keccak`), which is the only proof the audited commit is the deployed one.

## A debugging session

An invariant test fails in CI and nobody touched the vault logic. The session, in order.

```text
$ forge test --match-contract VaultInvariantTest -vv
[FAIL: invariant_SharesBackedByAssets()] (runs: 256, calls: 6144)
    [Sequence] (original: 4, shrunk: 1)
        sender=0x00000000000000000000000000000000000003C4
        addr=[src/mocks/FeeToken.sol:FeeToken]0x2e2347... 
        calldata=deposit(uint256) args=[1000000000000000000]
```

One call breaks the property, which is the whole point of shrinking: `totalShares() <= totalAssets()` fails after a single deposit, on the fee-charging token the invariant suite deploys as one of its targets. The token takes 1% on every transfer.

```bash
forge test --match-test invariant_SharesBackedByAssets -vvvv 2>&1 | head -40
```

```text
  [7251] Vault::deposit(1000000000000000000)
    ├─ emit Deposited(user: 0x...03C4, assets: 1000000000000000000, shares: 1000000000000000000)
    ├─ [2523] FeeToken::transferFrom(0x...03C4, Vault: [0x2e23...], 1000000000000000000)
    │   ├─ emit Transfer(from: 0x...03C4, to: Vault: [0x2e23...], value: 990000000000000000)
    │   └─ ← [Return] true
    └─ ← [Return] 1000000000000000000
```

Read the two event payloads against each other: the vault credited `1000e18` shares and logged `1000e18` of assets, while the token moved `990e18`. `totalAssets()` is `asset.balanceOf(address(this))`, so it now reports `990e18` against `1000e18` shares and the invariant is right to fail. The trace did not need the step debugger — it needed the two numbers side by side, which is why `-vvvv` (decoded events and arguments) beats `-vv` (pass/fail) for anything involving amounts.

The cause is an assumption in `deposit`: that the amount requested equals the amount received. This is not a rounding bug, and no `mulDiv` or virtual offset fixes it.

```solidity
// before: shares priced off the requested amount
function deposit(uint256 assets) external nonReentrant returns (uint256 shares) {
    if (assets == 0) revert ZeroAmount();
    uint256 supply = totalShares;
    uint256 free = totalAssets();
    shares = supply == 0 ? assets : assets * supply / free;
    totalShares = supply + shares;
    sharesOf[msg.sender] += shares;
    emit Deposited(msg.sender, assets, shares);
    asset.safeTransferFrom(msg.sender, address(this), assets);
}

// after: price off what actually arrived, and record that number
function deposit(uint256 assets) external nonReentrant returns (uint256 shares) {
    if (assets == 0) revert ZeroAmount();
    uint256 supply = totalShares;
    uint256 free = totalAssets();

    asset.safeTransferFrom(msg.sender, address(this), assets);   // interaction first
    uint256 received = totalAssets() - free;                     // what actually landed
    if (received == 0) revert ZeroAmount();

    shares = supply == 0 ? received : received * supply / free;
    if (shares == 0) revert ZeroAmount();

    totalShares = supply + shares;                               // effects after
    sharesOf[msg.sender] += shares;
    emit Deposited(msg.sender, received, shares);
}
```

Note what the fix costs: the transfer now precedes the effects, which is the ordering this file otherwise tells you to avoid. That is why `nonReentrant` on the entry point is not optional here, and why the honest alternative is a `_pullExact` helper that returns the delta so the effects can still be written before any external call the caller can observe. Pick one and write down why.

Then re-run the suite with the counterexample pinned as a unit test, and keep the fee token in the invariant target list:

```bash
forge test --match-contract VaultInvariantTest --invariant-runs 512 --invariant-depth 128
forge test --match-test testFuzz_RoundTripNeverProfits --fuzz-runs 20000
```

The transferable lesson: this class of bug is found by adversarial doubles, never by a well-behaved mock. Fee-on-transfer, rebasing, non-returning and 6-decimal tokens belong in the invariant suite from day one, because production will hand you all four and the unit tests will stay green through every one of them.

## Primary sources and version checks

- [Solidity documentation](https://docs.soliditylang.org/)
- [Solidity 0.8 breaking changes](https://docs.soliditylang.org/en/latest/080-breaking-changes.html)
- [Solidity compiler releases](https://github.com/ethereum/solidity/releases)
- [EIP-170: contract code size limit](https://eips.ethereum.org/EIPS/eip-170)
- [EIP-1153: transient storage](https://eips.ethereum.org/EIPS/eip-1153)
- [Foundry Book](https://book.getfoundry.sh/)
- [OpenZeppelin Contracts documentation](https://docs.openzeppelin.com/contracts/5.x/)
