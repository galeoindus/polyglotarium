# Prolog — A to Z (complete reference)

**एक नज़र में (हिंदी):** Prolog में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 37 |
| Operators and punctuation | 15 |
| Number / literal forms | 10 |
| Data types | 7 |
| Built-ins listed | 14 |
| Official reference | https://www.swi-prolog.org/pldoc/manual/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Prolog has no keyword list in the usual sense: the language is built from a handful of operators and built-in predicates. Variables start with a capital letter or underscore.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `append` | Built-in function | Concatenate lists | #DCDCAA yellow / #61AFEF blue |
| `assert` | Built-in function | Add a clause to the database | #DCDCAA yellow / #61AFEF blue |
| `assertz` | Built-in function | Add a clause at the end | #DCDCAA yellow / #61AFEF blue |
| `atom` | Built-in function | Test for an atom | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `bagof` | Built-in function | Collect solutions with grouping | #DCDCAA yellow / #61AFEF blue |
| `between` | Built-in function | Generate integers in a range | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `cut` | Control keyword | Commit to the current choice | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fail` | Control keyword | Force backtracking | #C586C0 mauve / #C678DD purple |
| `findall` | Built-in function | Collect all solutions | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ground` | Built-in function | Test for no variables | #DCDCAA yellow / #61AFEF blue |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `halt` | Control keyword | Exit the process | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `is` | Operator | Evaluate arithmetic and unify | #D4D4D4 grey / #56B6C2 cyan |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Length of a list | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `member` | Built-in function | Element of a list | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nl` | Built-in function | Newline | #DCDCAA yellow / #61AFEF blue |
| `not` | Control keyword | Negation as failure | #C586C0 mauve / #C678DD purple |
| `number` | Built-in function | Test for a number | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `read` | Built-in function | Read a term | #DCDCAA yellow / #61AFEF blue |
| `retract` | Built-in function | Remove a clause | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `setof` | Built-in function | Collect sorted unique solutions | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Always succeeds | #569CD6 blue / #D19A66 orange |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Built-in function | Test for an unbound variable | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `write` | Built-in function | Print a term | #DCDCAA yellow / #61AFEF blue |
| `writeln` | Built-in function | Print a term with a newline | #DCDCAA yellow / #61AFEF blue |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `=` | Operator | Unify two terms | #D4D4D4 grey / #56B6C2 cyan |
| `\=` | Operator | Not unifiable | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Structurally identical | #D4D4D4 grey / #56B6C2 cyan |
| `\==` | Operator | Not identical | #D4D4D4 grey / #56B6C2 cyan |
| `<` | Operator | Arithmetic less than | #D4D4D4 grey / #56B6C2 cyan |
| `>` | Operator | Arithmetic greater than | #D4D4D4 grey / #56B6C2 cyan |
| `:-` | Operator | Rule definition arrow | #D4D4D4 grey / #56B6C2 cyan |
| `?-` | Operator | Query prompt | #D4D4D4 grey / #56B6C2 cyan |
| `\+` | Operator | Negation as failure operator | #D4D4D4 grey / #56B6C2 cyan |
| `;` | Operator | Disjunction | #D4D4D4 grey / #56B6C2 cyan |
| `,` | Operator | Conjunction | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | If-then | #D4D4D4 grey / #56B6C2 cyan |
| `!` | Operator | The cut | #D4D4D4 grey / #56B6C2 cyan |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `:-` | Operator | Rule: head if body | #D4D4D4 grey / #56B6C2 cyan |
| `?-` | Operator | Query prompt | #D4D4D4 grey / #56B6C2 cyan |
| `,` | Operator | Conjunction, both must hold | #D4D4D4 grey / #56B6C2 cyan |
| `;` | Operator | Disjunction, either may hold | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | If-then | #D4D4D4 grey / #56B6C2 cyan |
| `\+` | Operator | Negation as failure | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Unification | #D4D4D4 grey / #56B6C2 cyan |
| `\=` | Operator | Not unifiable | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Structural identity | #D4D4D4 grey / #56B6C2 cyan |
| `=..` | Operator | Convert between term and list | #D4D4D4 grey / #56B6C2 cyan |
| `is` | Operator | Evaluate arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `< > =< >=` | Operator | Arithmetic comparison | #D4D4D4 grey / #56B6C2 cyan |
| `!` | Operator | Cut, commit to the current choice | #D4D4D4 grey / #56B6C2 cyan |
| `[ ]` | Operator | List syntax, sugar for cons cells | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Tail of a list | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal in some systems | #569CD6 blue / #D19A66 orange |
| `3.14` | Float | #569CD6 blue / #D19A66 orange |
| `1.0e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `0'a` | Character code in SWI-Prolog | #569CD6 blue / #D19A66 orange |
| `atom` | An atom, a symbolic constant | #569CD6 blue / #D19A66 orange |
| `'quoted atom'` | Atom with spaces or capitals | #569CD6 blue / #D19A66 orange |
| `Var` | A variable, capitalised | #569CD6 blue / #D19A66 orange |
| `_` | Anonymous variable | #569CD6 blue / #D19A66 orange |
| `[ ]` | Empty list, same as atom [] | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `atom` | Symbolic constant, lowercase | #4EC9B0 teal / #E5C07B yellow |
| `variable` | Placeholder, capitalised or _ | #4EC9B0 teal / #E5C07B yellow |
| `integer` | Whole number | #4EC9B0 teal / #E5C07B yellow |
| `float` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `compound` | Functor with arguments, f(X) | #4EC9B0 teal / #E5C07B yellow |
| `list` | Linked list, [H\|T] | #4EC9B0 teal / #E5C07B yellow |
| `string` | Double-quoted text in SWI | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `append` | Built-in function | Concatenate lists | #DCDCAA yellow / #61AFEF blue |
| `assert` | Built-in function | Add a clause to the database | #DCDCAA yellow / #61AFEF blue |
| `atom / number / var` | Built-in function | Type tests | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `bagof / setof` | Built-in function | Collect with grouping or sorting | #DCDCAA yellow / #61AFEF blue |
| `between` | Built-in function | Generate integers in a range | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `consult` | Built-in function | Load a source file | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `findall` | Built-in function | Collect every solution | #DCDCAA yellow / #61AFEF blue |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `halt` | Built-in function | Exit the process | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Length of a list | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `member` | Built-in function | Element of a list | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nth0 / nth1` | Built-in function | Index into a list, zero or one based | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `read` | Built-in function | Read a term | #DCDCAA yellow / #61AFEF blue |
| `retract` | Built-in function | Remove a clause | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `write / writeln` | Built-in function | Print a term | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.pl`, `.pro` |
| Encoding | UTF-8 in modern systems |
| Comment | `%` line, `/* */` block |
| Clause end | A full stop and whitespace |
| Entry point | A query, not a main function |

## Part 7 — What the machine actually runs

Prolog is interpreted or compiled to a Warren Abstract Machine (WAM) instruction set, then executed with a trail for backtracking. There are no machine integers in the usual sense: arithmetic is evaluated only inside `is`, `/2` or comparison, so `X = 1 + 2` binds the term rather than computing 3 — a distinction that confuses every beginner once.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `built-in predicates` | assert, retract, findall, bagof, setof, member |
| `List predicates` | append, length, reverse, nth0, nth1, last |
| `Arithmetic` | is, =:=, =\=, <, >, between, succ |
| `Type tests` | atom, number, var, nonvar, ground, is_list |
| `Term construction` | functor, arg, =.., copy_term, term_variables |
| `Input and output` | write, writeln, read, format, nl |
| `Atom and string` | atom_codes, atom_chars, atom_number, string_concat |
| `Database` | clause, assertz, retractall, dynamic, discontiguous |
| `Exceptions` | catch, throw, error |
| `Modules` | use_module, module, export |
| `Constraint libraries` | clpfd, clpr, clpb for constraint solving |
| `Definite clause grammars` | DCG notation for parsing |

## Reading tip

Atoms are lowercase, variables uppercase — the single most important visual rule. `_` is an anonymous variable; `_Name` is a named one that you promise not to use.
