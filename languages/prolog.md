# Prolog

**एक नज़र में (हिंदी):** लॉजिक प्रोग्रामिंग — नियम लिखो, उत्तर ढूँढना इंजन का काम। NLP, expert systems और constraint solving में अनोखी।

| | |
|---|---|
| पहला रिलीज़ | 1972 — Alain Colmerauer and Philippe Roussel, Marseille |
| Paradigm | Logic, declarative, rule-based with backtracking search |
| Typing | Dynamic, untyped (terms, atoms, variables) |
| Memory | Automatic (implementation-specific, with trail-based backtracking) |
| File extension | `.pl, .pro` |
| Current version | SWI-Prolog 9.x, SICStus, GNU Prolog |
| TIOBE, Dec 2026 | 31 (0.44%) |

## 1. What it is and where it is used

Prolog programs are facts and rules, not steps. You state what is true, ask a question, and the engine searches for a solution by unification and backtracking. It is uniquely good at problems that are really constraint or relationship problems.

**Used for:** natural-language processing, expert systems, rule engines, scheduling and constraint solving, verification tools, IBM Watson components, configuration systems.

## 2. Syntax foundations

```prolog
gst(0.18).

order(o1, 1000, paid).
order(o2, 500, cancelled).

live_amount(Amount) :-
    order(_, Amount, Status),
    Status \= cancelled.

total(Total) :-
    findall(A, live_amount(A), Amounts),
    sum_list(Amounts, Sum),
    gst(G),
    Total is Sum * (1 + G).
```

Facts end with a full stop. `:-` reads as 'if'. Variables start with a capital letter; atoms are lowercase. `\=` is 'not unifiable'. The engine backtracks automatically to find alternatives.

## 3. Syntax highlighting — this language's tokens

How Prolog source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Prolog | Colour |
|---|---|---|
| Keyword | `is, findall, assert` | #569CD6 blue / #C678DD purple |
| Control keyword | `not, fail, true` | #C586C0 mauve / #C678DD purple |
| String | `cancelled` | #CE9178 orange / #98C379 green |
| Comment | `% note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `gst` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `Amount` | #9CDCFE light blue / #E06C75 red |
| Operator | `:-` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Variables are capitalised and usually coloured distinctly — the fastest way to read Prolog is to spot which tokens are variables and which are atoms. `:-` is the rule arrow.

## 4. Strengths

- Declarative rules are far shorter than the equivalent imperative code.
- Backtracking search is built in — no manual recursion over choices.
- Excellent for parsing, grammars (DCGs) and constraint problems.
- Easy to explain to domain experts: rules read like sentences.
- Great for prototyping logic that would be error-prone in loops.

## 5. Weaknesses and traps

- Hard to debug: search order and cut semantics confuse beginners.
- Poor at general-purpose I/O, UI and performance work.
- Non-determinism makes behaviour hard to predict at scale.
- Very small ecosystem and job market.
- Notoriously easy to write a program that loops forever.

## 6. Common mistakes

- Using `is` where unification `=` is meant.
- Forgetting that `\=` is not negation as failure.
- Placing recursive clauses before base cases, causing infinite loops.
- Overusing the cut `!` and destroying backtracking.
- Ignoring mode declarations, so predicates work in only one direction.

## 7. Best practices in 2026

- Write the facts first, then rules bottom-up; test each predicate alone.
- Document modes (`+`, `-`, `?`) for every predicate.
- Use `findall`/`aggregate_all` rather than asserting results.
- Prefer CLP(FD) constraints to manual arithmetic search.
- Test with PLUnit; keep predicates small and pure.
- Add cuts only where you have measured a performance need.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Implementations | SWI-Prolog, SICStus, GNU Prolog, Tau Prolog |
| Libraries | CLP(FD), DCG, SGML/XML, HTTP |
| Testing | PLUnit |
| IDE | SWISH (web), VS Code extensions |
| Use with | Python via pyswip, Java via JPL |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Prolog idiom: facts, rules, unification and backtracking | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** the problem is rules, constraints, grammars or search — and the logic changes often.
- **Avoid when:** general application development, numeric computing, or UI work.
- **Compared with:** shorter than any imperative language for rule-heavy problems; unusable for everything else; Datalog is its restricted, database-friendly cousin.
