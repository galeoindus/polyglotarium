# Rust — A to Z (complete reference)

**एक नज़र में (हिंदी):** Rust में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 60 |
| Operators and punctuation | 16 |
| Number / literal forms | 15 |
| Data types | 14 |
| Built-ins listed | 18 |
| Official reference | https://doc.rust-lang.org/reference/keywords.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Rust has **38 strict keywords**, **14 reserved for the future**, and 5 weak keywords that are only special in context. `r#keyword` lets you use any of them as an identifier.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abstract` | Keyword | Reserved for future use | #569CD6 blue / #C678DD purple |
| `as` | Operator | Cast or import alias | #D4D4D4 grey / #56B6C2 cyan |
| `async` | Keyword | Returns a Future | #569CD6 blue / #C678DD purple |
| `await` | Control keyword | Suspend until the future is ready | #C586C0 mauve / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `become` | Keyword | Reserved for future use | #569CD6 blue / #C678DD purple |
| `box` | Keyword | Reserved for future use | #569CD6 blue / #C678DD purple |
| `break` | Control keyword | Exit a loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `const` | Keyword | Compile-time constant | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |
| `crate` | Keyword | Root of the current crate | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Keyword | Reserved for future use | #569CD6 blue / #C678DD purple |
| `dyn` | Type / class | Dynamic trait object | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Type / class | Sum type with variants | #4EC9B0 teal / #E5C07B yellow |
| `extern` | Modifier / annotation | Link to foreign code | #569CD6 blue / #E06C75 red |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `final` | Keyword | Reserved for future use | #569CD6 blue / #C678DD purple |
| `fn` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |
| `for` | Control keyword | Iterate, or higher-ranked lifetime | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `gen` | Keyword | Reserved since 2024 edition | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `impl` | Keyword | Inherent or trait implementation | #569CD6 blue / #C678DD purple |
| `in` | Operator | Part of for syntax | #D4D4D4 grey / #56B6C2 cyan |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Bind a value | #569CD6 blue / #C678DD purple |
| `loop` | Control keyword | Infinite loop | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `macro` | Keyword | Reserved for future use | #569CD6 blue / #C678DD purple |
| `macro_rules` | Keyword | Weak: declare a macro | #569CD6 blue / #C678DD purple |
| `match` | Control keyword | Exhaustive pattern match | #C586C0 mauve / #C678DD purple |
| `mod` | Keyword | Declare a module | #569CD6 blue / #C678DD purple |
| `move` | Modifier / annotation | Closure takes ownership | #569CD6 blue / #E06C75 red |
| `mut` | Modifier / annotation | Allow mutation | #569CD6 blue / #E06C75 red |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Option` | Type / class | Some or None | #4EC9B0 teal / #E5C07B yellow |
| `override` | Keyword | Reserved for future use | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `priv` | Keyword | Reserved for future use | #569CD6 blue / #C678DD purple |
| `pub` | Modifier / annotation | Public visibility | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raw` | Keyword | Weak: raw borrow operator | #569CD6 blue / #C678DD purple |
| `ref` | Modifier / annotation | Bind by reference | #569CD6 blue / #E06C75 red |
| `Result` | Type / class | Ok or Err, the standard error type | #4EC9B0 teal / #E5C07B yellow |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `safe` | Keyword | Weak: safe function in extern block | #569CD6 blue / #C678DD purple |
| `self` | Keyword | Current value or module | #569CD6 blue / #C678DD purple |
| `Self` | Type / class | The type being implemented | #4EC9B0 teal / #E5C07B yellow |
| `static` | Modifier / annotation | Global with a lifetime | #569CD6 blue / #E06C75 red |
| `String` | Type / class | Owned UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Type / class | Named-field product type | #4EC9B0 teal / #E5C07B yellow |
| `super` | Keyword | Parent module | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `trait` | Keyword | Shared behaviour contract | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Keyword | Reserved since 2018 edition | #569CD6 blue / #C678DD purple |
| `type` | Keyword | Type alias | #569CD6 blue / #C678DD purple |
| `typeof` | Keyword | Reserved for future use | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `union` | Type / class | Weak: union declaration | #4EC9B0 teal / #E5C07B yellow |
| `unsafe` | Modifier / annotation | Code the compiler cannot check | #569CD6 blue / #E06C75 red |
| `unsized` | Keyword | Reserved for future use | #569CD6 blue / #C678DD purple |
| `use` | Keyword | Bring names into scope | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Vec` | Type / class | Growable array | #4EC9B0 teal / #E5C07B yellow |
| `virtual` | Keyword | Reserved for future use | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `where` | Keyword | Trait bounds clause | #569CD6 blue / #C678DD purple |
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Keyword | Reserved for future use | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic; overflow panics in debug, wraps in release | #D4D4D4 grey / #56B6C2 cyan |
| `== != < >` | Operator | Comparison via PartialOrd | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ !` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Borrow, immutable reference | #D4D4D4 grey / #56B6C2 cyan |
| `&mut` | Operator | Mutable borrow | #D4D4D4 grey / #56B6C2 cyan |
| `*` | Operator | Dereference | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Return type | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Match arm arrow | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Path separator | #D4D4D4 grey / #56B6C2 cyan |
| `?` | Operator | Propagate a Result or Option | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Method call | #D4D4D4 grey / #56B6C2 cyan |
| `'a` | Operator | Lifetime annotation | #D4D4D4 grey / #56B6C2 cyan |
| `#[ ]` | Operator | Attribute | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | Range, or struct update | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | i32 by default | #569CD6 blue / #D19A66 orange |
| `42u8 / 42i64 / 42usize` | Explicitly sized integers | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0o755` | Octal literal | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Digit separator | #569CD6 blue / #D19A66 orange |
| `3.14` | f64 by default | #569CD6 blue / #D19A66 orange |
| `3.14f32` | f32 | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `b'A'` | Byte literal | #569CD6 blue / #D19A66 orange |
| `'A'` | char, a Unicode scalar value | #569CD6 blue / #D19A66 orange |
| `"text"` | &str, borrowed UTF-8 | #569CD6 blue / #D19A66 orange |
| `r"raw"` | Raw string | #569CD6 blue / #D19A66 orange |
| `\n \t \u{1F600}` | Escapes | #569CD6 blue / #D19A66 orange |
| `None / Some(x)` | Option constructors | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `i8..i128, isize` | Signed integers | #4EC9B0 teal / #E5C07B yellow |
| `u8..u128, usize` | Unsigned integers | #4EC9B0 teal / #E5C07B yellow |
| `f32 / f64` | IEEE-754 floats | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `char` | One Unicode scalar value, 4 bytes | #4EC9B0 teal / #E5C07B yellow |
| `&str` | Borrowed UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `String` | Owned, growable UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `Vec<T>` | Growable array | #4EC9B0 teal / #E5C07B yellow |
| `HashMap<K,V>` | Hash map | #4EC9B0 teal / #E5C07B yellow |
| `Option<T>` | Some value or None | #4EC9B0 teal / #E5C07B yellow |
| `Result<T,E>` | Ok or Err | #4EC9B0 teal / #E5C07B yellow |
| `Box<T>` | Heap allocation | #4EC9B0 teal / #E5C07B yellow |
| `Rc<T> / Arc<T>` | Shared ownership | #4EC9B0 teal / #E5C07B yellow |
| `&T / &mut T` | Borrowed references | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `assert_eq!` | Built-in function | Compare and panic on mismatch | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `clone` | Built-in function | Explicit deep copy | #DCDCAA yellow / #61AFEF blue |
| `collect` | Built-in function | Gather into a collection | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `drop` | Built-in function | Release a value early | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `expect` | Built-in function | Unwrap with a message | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep matching items | #DCDCAA yellow / #61AFEF blue |
| `format!` | Built-in function | Build a String | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `into_iter` | Built-in function | Consuming iterator | #DCDCAA yellow / #61AFEF blue |
| `iter` | Built-in function | Borrowing iterator | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Transform each item | #DCDCAA yellow / #61AFEF blue |
| `matches!` | Built-in function | Pattern test as a boolean | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `panic!` | Built-in function | Abort the current thread | #DCDCAA yellow / #61AFEF blue |
| `parse` | Built-in function | Text to a typed value | #DCDCAA yellow / #61AFEF blue |
| `println!` | Built-in function | Print with a newline | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `std::mem::swap` | Built-in function | Swap two values | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `to_string` | Built-in function | Convert to an owned String | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unwrap_or` | Built-in function | Fallback for Option or Result | #DCDCAA yellow / #61AFEF blue |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `vec!` | Built-in function | Create a Vec | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.rs`; crate roots `main.rs` or `lib.rs` |
| Source encoding | UTF-8, required |
| Comment | `//`, `/* */`, `///` doc comments |
| Build | `cargo build`, `cargo run`, `cargo test` |
| Entry point | `fn main()` |
| Editions | 2015, 2018, 2021, 2024 — set in Cargo.toml |

## Part 7 — What the machine actually runs

`rustc` compiles through LLVM to machine code with no runtime and no garbage collector: ownership is enforced at compile time and then disappears from the binary. Integer overflow **panics in debug builds** and wraps in release, which is a deliberate safety choice. `usize` is pointer-sized and is what you use to index. Strings are UTF-8 bytes, so `s.len()` is bytes, not characters.

## Reading tip

Macros (`println!`, `vec!`) colour like functions with a `!` marker. Lifetimes (`'a`) and attributes (`#[derive]`) get their own tokens. `->`, `::`, `=>` and `?` are operators worth watching.
