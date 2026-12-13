# Nix — A to Z (complete reference)

**एक नज़र में (हिंदी):** Nix में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 18 |
| Operators and punctuation | 12 |
| Number / literal forms | 9 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://nixos.org/manual/nix/stable/language/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Variable / register | #9CDCFE light blue / #E06C75 red |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Nix is a lazy, pure functional language used to describe packages and systems, so builds are reproducible and cached by hash.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `assert` | Keyword | Fail unless a condition holds | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `builtins` | Variable / register | Built-in functions namespace | #9CDCFE light blue / #E06C75 red |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `callPackage` | Built-in function | Call a package with dependencies | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `derivation` | Built-in function | Describe a build | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fetchurl` | Built-in function | Download a fixed-input file | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Built-in function | Evaluate another file | #DCDCAA yellow / #61AFEF blue |
| `in` | Keyword | Start the body | #569CD6 blue / #C678DD purple |
| `inherit` | Keyword | Copy attributes from scope | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Bind values | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mkDerivation` | Built-in function | Stdenv package builder | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `rec` | Modifier / annotation | Recursive attribute set | #569CD6 blue / #E06C75 red |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `with` | Keyword | Bring attributes into scope | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `++` | Operator | List concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Attribute set update, right biased | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Implication | #D4D4D4 grey / #56B6C2 cyan |
| `?` | Operator | Attribute exists | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Pattern binding | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Lambda parameter separator | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Attribute access | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `3.14` | Float | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `''text''` | Indented string | #569CD6 blue / #D19A66 orange |
| `${x}` | String interpolation | #569CD6 blue / #D19A66 orange |
| `{a = 1;}` | Attribute set | #569CD6 blue / #D19A66 orange |
| `[1 2]` | List | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | Integer | #4EC9B0 teal / #E5C07B yellow |
| `float` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text with ${} interpolation | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `null` | No value | #4EC9B0 teal / #E5C07B yellow |
| `list` | Ordered values | #4EC9B0 teal / #E5C07B yellow |
| `attribute set` | Named values | #4EC9B0 teal / #E5C07B yellow |
| `function` | Lambda | #4EC9B0 teal / #E5C07B yellow |
| `path` | Filesystem path | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `attrNames` | Built-in function | Names of an attribute set | #DCDCAA yellow / #61AFEF blue |
| `attrValues` | Built-in function | Values of an attribute set | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep matching items | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `import` | Built-in function | Evaluate another file | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of items | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Apply a function to each item | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `readFile` | Built-in function | Read a file | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `toString` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.nix` |
| Encoding | UTF-8 |
| Comment | `#`, `/* */` |
| Tooling | nix, nix-shell, flakes, home-manager |
| Output | A store path, hashed from all inputs |

## Part 7 — What the machine actually runs

Nix evaluates expressions to a derivation: a build recipe whose output path is a hash of every input. That is why builds are reproducible and cacheable. Numbers are integers or doubles, and there is no arithmetic overflow check — but the language is not where the risk lies; the risk is in a floating input, which the hash prevents.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `builtins` | Core functions: map, filter, attrNames, readFile |
| `lib` | Large helper library: strings, lists, attrsets, types |
| `lib.strings` | concatStringsSep, splitString, hasPrefix |
| `lib.lists` | map, filter, foldl', imap0, flatten |
| `lib.attrsets` | mapAttrs, filterAttrs, genAttrs, attrByPath |
| `lib.types` | Type definitions for options |
| `lib.options` | mkOption, mkEnableOption, mkIf |
| `lib.trivial` | id, const, flip, warn, versionOlder |
| `lib.fileset` | Declarative filesystem selection |
| `pkgs` | The nixpkgs package set |
| `stdenv` | Standard build environment: mkDerivation |
| `callPackage` | Call a package with dependencies injected |
| `fetchurl / fetchgit / fetchTarball` | Fixed-output fetchers |
