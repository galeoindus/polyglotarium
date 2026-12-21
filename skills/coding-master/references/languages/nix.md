# Nix

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Purely functional, lazy, expression language; dynamic types with attrsets, lists, strings, paths, functions; evaluation is deterministic and side-effect free |
| Runtime or VM | The Nix evaluator (a term-rewriting interpreter) plus the store at `/nix/store`; builds run in a sandbox, on Linux with namespaces, on macOS with a sandbox profile |
| Package and build tool | `nix build`, `nix develop`, `nix shell`, `nix flake check`; flakes (`flake.nix` + `flake.lock`) are the current interface; `nixpkgs` is the package set |
| Test runner | `nix flake check` (evaluates all outputs), `checks.<system>` attributes, `nix build .#checks.x86_64-linux.unit`; `pytest`/`cargo test` inside `nix develop` |
| Linter | `nix flake check`, `nix-instantiate --parse`, `statix`, `deadnix`, `nixpkgs-hammering` for packaging |
| Formatter | `nixfmt` (RFC 166 style, now the official default), `alejandra`, `nixpkgs-fmt` (legacy) |
| Debugger | `nix repl` with `:lf .`, `builtins.trace`, `--show-trace`, `nix log <drv>`, `nix derivation show` |
| Profiler | `--profile`/`--trace-function-calls` on evaluation, build timings from `nix build --json`, `nix-top`/`nix-tree` for closure size |

## Snapshot

Nix is two things that are easy to confuse: a lazy functional language, and a build system whose only rule is that a derivation's output path is a hash of everything that produced it. The language has no statements, no loops and no side effects — an expression either evaluates to a value or fails. Laziness means an attribute you never touch is never evaluated, which is what lets `nixpkgs` hold tens of thousands of packages that each mention everything without building anything. The build system takes a derivation — inputs, a builder script, a system — and produces `/nix/store/<hash>-<name>`, where `<hash>` covers the source, the dependencies and the builder. That single property gives reproducible builds, atomic upgrades and rollbacks for free: an upgrade does not modify the old closure, it adds a new one, and switching back is a symlink flip. The costs are equally structural. The language is unfamiliar (no mutation, no `for` loops, `rec` and `with` can surprise you), the error messages are notoriously poor, evaluation can be slow and memory-hungry, and the store grows without bound until you garbage-collect. Today Nix is used three ways: as a package manager alongside another OS, as a build tool for reproducible development environments (`nix develop` replaces "install these twelve things"), and as the whole operating system (NixOS, where the system configuration is a Nix expression and every generation is bootable). The mental model to hold: **you are writing a function from inputs to a store path, and the store path is the contract**.

## Project structure

```
project/
  flake.nix                inputs (nixpkgs, flake-utils) + outputs: packages, devShells, checks, formatter
  flake.lock               pinned input revisions — always committed
  default.nix              optional non-flake entry: import ./flake.nix
  shell.nix                legacy `nix-shell` entry; keep only if something still needs it
  nix/
    package.nix            the derivation: stdenv.mkDerivation or buildGoModule/buildRustPackage
    module.nix             NixOS or home-manager module, if the repo ships one
    overlays.nix           additive changes to nixpkgs
  src/                     application source, unchanged by Nix
  checks/                  test derivations wired into `checks.<system>`
  .envrc                   `use flake` for direnv; never commit secrets it loads
```

Rules that keep a flake sane: `flake.lock` is committed and updated only by `nix flake update`; the derivation lives in `nix/package.nix` and is `callPackage`d, so it takes dependencies as arguments instead of referencing `pkgs` globally; `devShells` and `packages` share the same dependency list so "works in my shell" and "works in CI" are the same closure; and `nix/` never contains a channel reference or an `import <nixpkgs>` — that is the impurity flakes exist to remove.

## Toolchain

```bash
# flakes: the current interface
nix flake init -t templates#rust
nix flake show
nix flake check                       # evaluate every output, run checks
nix flake update                      # bump flake.lock
nix flake metadata

nix build .#app                       # result symlink in ./result
nix build .#app --print-build-logs --no-link
nix run .#app -- --version
nix develop .#dev                     # interactive shell with the dev deps
nix shell nixpkgs#jq nixpkgs#ripgrep  # one-off tools, no install

# inspect and debug
nix repl                              # then: :lf .   and :b packages.x86_64-linux.app
nix log .#app                         # build log of the last attempt
nix derivation show .#app | jq '.[] | .env | keys'
nix why-depends .#app nixpkgs#openssl  # what drags a dependency in
nix path-info -rSh .#app              # closure size, human-readable
nix-tree .#app

# store hygiene
nix store gc --dry-run
nix-collect-garbage -d                # drop old generations
nix profile list

# NixOS
sudo nixos-rebuild switch --flake .#host
sudo nixos-rebuild switch --rollback
```

Pin the Nix version in CI (`DeterminateSystems/nix-installer-action` or the official installer with a fixed version) and always commit `flake.lock`: an unpinned flake is a different build every day.

## Idioms that matter

- **A derivation is a pure function.** `stdenv.mkDerivation { pname; version; src; buildInputs; }` — everything it needs must be an input, including the compiler and the CA certificates.
- **`callPackage` supplies dependencies.** Write `{ lib, stdenv, openssl }: stdenv.mkDerivation { ... }` and let `pkgs.callPackage ./package.nix { }` fill the arguments; hard-coding `pkgs.openssl` inside the file defeats overriding.
- **`rec` only when a value refers to a sibling.** `rec { version = "1.2"; src = fetchurl { url = "...${version}.tar.gz"; }; }` — `rec` makes every attribute visible to every other, which also makes a typo an infinite recursion.
- **`with pkgs;` is convenience, not clarity.** It hides where a name comes from; in a package definition prefer explicit `pkgs.foo`, in a `nix repl` session `with` is fine.
- **Overlays extend, they do not edit.** `final: prev: { mytool = prev.mytool.overrideAttrs (o: { patches = [ ./fix.patch ]; }); }` — changing `nixpkgs` in place is not possible, and that is the point.
- **`overrideAttrs` for a package, `override` for arguments.** `pkg.override { openssl = openssl_3; }` changes inputs; `.overrideAttrs` changes the derivation. Using the wrong one silently does nothing.
- **`fetchurl`/`fetchFromGitHub` need a real hash.** `nix-prefetch-url` or `nix flake prefetch`; the placeholder `lib.fakeHash` must never be committed.
- **`buildInputs` vs `nativeBuildInputs`.** Build-time tools (cmake, pkg-config, a compiler wrapper) go in `nativeBuildInputs`; libraries linked into the output go in `buildInputs`. Cross-compilation exposes the mistake immediately.
- **Fixed-output derivations are the escape hatch for the network.** A `fetchurl` with a hash may reach the network; ordinary builds may not, and a build that curls the internet will fail in the sandbox.
- **`symlinkJoin` to combine, `runCommand` to script.** Both are cheap and declarative; a `postInstall` shell snippet is fine, a `curl` in `postInstall` is not.
- **`devShells` should mirror `buildInputs`.** A shell that has tools CI lacks produces "works on my machine"; derive both from one list.
- **`checks` are the test suite.** `checks.x86_64-linux.default = ...` runs under `nix flake check` and in CI; a flake without checks has no tests.
- **`lib.mkIf`/`mkMerge` for modules.** NixOS modules are functions of `config`; conditional configuration is `mkIf`, not an `if` around an attribute set.
- **`builtins.trace` for debugging, then remove it.** Evaluation is lazy, so a trace fires only when the value is forced — placement matters.
- **`--show-trace` is not optional when reading an error.** Without it you get "an error occurred"; with it you get the expression chain.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Unpinned `nixpkgs` (channel or `master`) | The same commit builds differently tomorrow | Flake with a committed `flake.lock`; update via a reviewed PR |
| Committed `lib.fakeHash` / placeholder | `hash mismatch` in CI, or an unfetchable build | Compute the real hash with `nix-prefetch-url`/`nix flake prefetch` |
| Build reaches the network | `error: cannot fetch ... in sandboxed build` on a machine, works locally | Vendor the source, use `fetchurl` with a hash, or `--impure` never |
| `rec` typo | `infinite recursion encountered` | Use `let ... in` for locals; reserve `rec` for genuine sibling references |
| `override` used where `overrideAttrs` was meant | The change silently does not apply | `override` changes function arguments, `overrideAttrs` changes the derivation |
| Missing `nativeBuildInputs` for `pkg-config`/`cmake` | `command not found` inside the builder only | Move build tools to `nativeBuildInputs`; libraries stay in `buildInputs` |
| `devShell` diverges from the build | Tests pass locally, fail in CI | Derive both from one dependency list |
| Store never garbage-collected | Disk fills to 100 %, `/nix` at 200 GB | `nix-collect-garbage -d`, a `nix.gc` timer on NixOS, `auto-optimise-store` |
| `nix-env -i` imperative installs | State invisible to the flake, unreproducible | Declare in a flake or a NixOS/home-manager module |
| Hard-coded `/nix/store/...` path | Breaks on the next rebuild | Reference the derivation, or `${pkg}/bin/tool` |
| Unpatched glibc/openssl in a vendored binary | A CVE that never gets fixed | Package from source or use `autoPatchelfHook` plus a real dependency |
| `with pkgs;` shadowing a local | "undefined variable" or the wrong package | Explicit `pkgs.` prefixes in package files |
| String interpolation of a path | `a string that refers to a store path cannot be appended` | Use `${./relative}` or `toString`, and avoid concatenating store paths |
| `--impure` used to make it work | Reproducibility gone; CI and laptop differ | Replace `builtins.getEnv`/`currentSystem` with flake inputs |
| NixOS module ordering assumption | `The option X is used but not defined` or a value overridden unexpectedly | Use `mkDefault`/`mkForce` deliberately and read the option's type |
| Build depends on `/usr/bin/env` or host tools | Fails in the sandbox, passes on the developer's machine | Add the tool as an input; patch shebangs with `patchShebangs` |

## Debugging

Nix errors are terse by design and useful only with traces. The working loop: reproduce with `--show-trace`, drop into `nix repl` and evaluate the failing attribute by hand, then inspect the derivation's environment and the build log.

```bash
nix build .#app --show-trace 2>&1 | tail -40
nix repl
#   :lf .
#   packages.x86_64-linux.app.drvPath
#   :b packages.x86_64-linux.app      (build and print the log)
nix log .#app | tail -60
nix derivation show .#app | jq '.[] | {env: (.env|keys), inputs: (.inputDrvs|keys)}'
nix why-depends .#app nixpkgs#glibc
nix path-info -rSh .#app
nix develop .#dev --command bash -c 'which cmake; echo $PATH'
```

Three tells:

1. **`error: infinite recursion encountered`** — a `rec` attribute referencing itself, or an overlay depending on its own result. Cut `rec`, use `let`.
2. **`hash mismatch in fixed-output derivation`** — the source changed or the hash belongs to a different fetch mode (`fetchzip` vs `fetchurl`). Recompute with the same fetcher.
3. **A build that only fails in CI** — an impurity: a missing input, a host tool, a network call, or `--impure` locally. `nix build --pure-eval` and a clean `nix develop` reproduce it.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `error: infinite recursion encountered` | A definition depends on itself (`rec`, overlay, module cycle) | Replace `rec` with `let`; break the overlay cycle |
| `hash mismatch in fixed-output derivation` | Source differs from the pinned hash | Recompute with the same fetcher; verify you pinned the right revision |
| `error: cannot fetch 'https://...' in sandboxed build` | A build step needs the network | Fetch with a hashed FOD in the derivation; never `curl` in `buildPhase` |
| `error: attribute 'x' missing` | Wrong attribute path, or an output not exported | `nix flake show`, check the `outputs` shape |
| `error: undefined variable 'pkgs'` | Missing function argument or `with` scope | Add the argument (`{ pkgs, ... }`) or the `let` binding |
| `command not found: pkg-config` in build | Missing `nativeBuildInputs` | Add the tool to `nativeBuildInputs` |
| `error: collision between '/nix/store/...' and ...` | Two packages install the same file | `symlinkJoin`/`buildEnv` with `ignoreCollisions`, or fix the packaging |
| `error: path '/nix/store/...' does not exist` | A referenced output was garbage-collected | Rebuild the dependency; pin with `nix build .#app^out` or keep a root |
| `error: experimental Nix feature 'flakes' is disabled` | Flakes not enabled in `nix.conf` | `experimental-features = nix-command flakes` |
| `error: opening lock file ... Permission denied` | Multi-user store permissions | Use the daemon, or `sudo chown -R` the store as documented |
| `The option 'x' does not exist` | NixOS module option renamed or from an unimported module | Check the option in the matching `nixpkgs` release; add the module |
| `error: value is a string while a set was expected` | A path or string where an attrset belongs (often `import ./x` vs `import ./x.nix`) | Use the right import form and `{}` to call the function |
| `error: a string that refers to a store path cannot be appended` | Concatenating a store path with a string | Use `"${path}/sub"` carefully, or `lib.removePrefix`, or `toString` |
| `evaluation aborted with the following error message` | A `throw`/`assert` in nixpkgs, usually an unsupported platform | Read the message; set `meta.platforms` or the right `system` |

## Performance

Two different costs: **evaluation** (the interpreter) and **build/closure size**.

1. **Evaluation**: keep `nixpkgs` overlays small, avoid `import <nixpkgs> {}` in hot paths, prefer one `pkgs` instance, and use `nix eval --raw` to time an attribute. A 30-second `nix flake check` is usually hundreds of packages being evaluated, not built.
2. **Closure size**: `nix path-info -rSh` and `nix why-depends` find what drags a compiler or Python into a runtime closure; `strip`, `removeReferencesTo`, and splitting outputs (`outputs = [ "out" "dev" "man" ]`) cut it.
3. **Caching**: push to a binary cache (`nix copy --to s3://...`) so CI and colleagues do not rebuild; `nix.settings.substituters` and `trusted-public-keys` make it useful.
4. **Rebuild scope**: changing one line in `src` rebuilds only that derivation; changing the `nixpkgs` input rebuilds everything downstream. Keep the two in separate commits.
5. **Disk**: `auto-optimise-store` deduplicates; `nix.gc.automatic` on a timer; `nix-store --optimise` occasionally.
6. **Sandbox vs. speed**: `sandbox = relaxed` speeds up odd builds and costs reproducibility — a local trade, never a CI one.

## Security

Nix is a strong supply-chain tool and a weak secret store.

- **Reproducibility is the security property.** A hash-pinned input cannot change under you; that is why `flake.lock` is committed and reviewed like a lockfile.
- **Review lock updates.** `nix flake update` can pull arbitrary upstream commits; diff `flake.lock` in the PR.
- **Never put secrets in the store.** Anything in a derivation is world-readable at `/nix/store` and ends up in the closure. Inject secrets at run time (environment, systemd `LoadCredential`, sops-nix, agenix).
- **Sandbox on for builds.** `sandbox = true` means a compromised build script cannot touch `$HOME` or the network.
- **Trust boundaries in multi-user Nix**: only `trusted-users` may pass `--option` flags that relax the sandbox; keep that list short.
- **Binary caches are code delivery.** Every substituter you trust can supply any store path; use signed caches with pinned keys, and prefer your own for production artefacts.
- **Pin `nixpkgs` per project, not per machine.** A floating channel means two machines run different OpenSSL versions from the same commit.
- **Vendored binaries need patching**: `autoPatchelfHook` plus explicit libraries, or you ship an unpatched libc.

## Review checklist

- `flake.nix` and `flake.lock` committed; inputs pinned to a revision or tag.
- `nix flake check` green in CI on the platforms you claim.
- Derivation is `callPackage`d with explicit arguments; no hard-coded `pkgs.` inside `nix/package.nix`.
- No placeholder hashes; every fetch has a real `hash`/`sha256`.
- Build is sandbox-clean: no network, no host tools, no `--impure`.
- `devShells` and `packages` share one dependency list.
- `checks` cover at least build plus a smoke test.
- Closure size checked, with a budget for container images.
- Binary cache configured for CI artefacts.
- Secrets injected at run time, never in the store or the closure.
- `nix.gc`/garbage-collection policy documented for developer machines and servers.
- NixOS modules use `mkDefault`/`mkIf` deliberately and the option names match the pinned release.

## Primary sources and version checks

- [Nix reference manual](https://nixos.org/manual/nix/stable/)
- [Nix language basics](https://nixos.org/manual/nix/stable/language/)
- [Nixpkgs manual](https://nixos.org/manual/nixpkgs/stable/)
- [NixOS manual](https://nixos.org/manual/nixos/stable/)
- [Nix flake specification (RFC 49)](https://github.com/NixOS/rfcs/pull/49)
- [nixfmt, the official formatter](https://github.com/NixOS/nixfmt)
- [Nix releases](https://github.com/NixOS/nix/releases)

Version-sensitive: flakes are still marked experimental and require `experimental-features = nix-command flakes`; `nixfmt` replaced `nixpkgs-fmt` as the official formatter; and `nix profile` changed between 2.18 and later releases. NixOS option names change between releases, so check the manual for the exact `nixpkgs` revision in `flake.lock` rather than the latest docs.
