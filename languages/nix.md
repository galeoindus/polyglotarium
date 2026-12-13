# Nix

**एक नज़र में (हिंदी):** reproducible builds और system configuration की भाषा — पूरा OS एक expression से बने।

| | |
|---|---|
| पहला रिलीज़ | 2003 (Nix language); NixOS 2003 onward — Eelco Dolstra |
| Paradigm | Purely functional, lazy, declarative configuration |
| Typing | Dynamic with some type checks at evaluation |
| File extension | `.nix` |

## 1. What it is

Nix is a lazy, pure functional language used to describe packages and systems: every build is a function of its inputs, so results are reproducible and cached by hash. NixOS builds a whole Linux system from it.

**Used for:** reproducible development environments (devshells, flakes), NixOS system configuration, CI caching, packaging software deterministically.

## 2. Syntax at a glance

```nix
{ pkgs ? import <nixpkgs> {} }:

let
  gst = 0.18;
  amounts = [ 1000 500 ];
in {
  total = (builtins.foldl' (a: b: a + b) 0 amounts) * (1 + gst);
}
```

`let ... in` binds; attribute sets are `{ ... }`; functions are `x: body`. Everything is lazily evaluated, so unused parts cost nothing.

## 3. Token colours

| Token | Example in Nix | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `let, in, with, rec` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `builtins.foldl'` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `pkgs` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Genuinely reproducible builds; enormous package set; excellent for dev environments.

**Weak at:** Steep learning curve and confusing error messages; large store sizes; documentation gaps.

## 5. Use it when

- **Use it when:** you need bit-reproducible builds or one dev environment across machines.
- **Avoid when:** simple projects where Docker or a lockfile suffices.

## 6. Ecosystem

Tools: nix, nix-shell, flakes, home-manager, devenv.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
