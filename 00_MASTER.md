# Coding Knowledge Base — Master File

**Version:** 1.0
**Date:** 13 December 2026
**Scope:** History of coding, how it changed, how coding should be done today, every major programming language (A–Z), and syntax-highlighting colour conventions.

---

## इस फ़ाइल को कैसे पढ़ें (हिंदी में एक नज़र)

- यह **मास्टर फ़ाइल** है: कोडिंग का पूरा इतिहास, भाषाओं का नक्शा, और आज के हिसाब से कोडिंग के नियम।
- हर भाषा की **अपनी अलग फ़ाइल** `languages/` फ़ोल्डर में है — एक भाषा, एक फ़ाइल।
- किसी भी भाषा को सीखना हो तो सीधे उसकी फ़ाइल खोलें: उसमें परिचय, syntax, उदाहरण कोड, token-रंग, कमियाँ, गलतियाँ और 7-दिन का रास्ता है।
- रोज़ के काम के लिए धारा 5 (आज की कोडिंग कैसी होनी चाहिए) और धारा 7 (कौन सी भाषा किस काम के लिए) सबसे ज़्यादा काम आएँगी।
- हर भाषा के शब्द A से Z तक `az/` फ़ोल्डर में हैं — keyword, operator, संख्या का format, data type, built-in और रंग।
- भाषाओं की सूची और रैंकिंग 13 दिसंबर 2026 की स्थिति के अनुसार है।

---

## 1. Coding kya hai — ek saaf mental model

Coding is writing instructions in a form a machine can execute, and a form humans can maintain. Those two demands pull against each other, and every language design decision is a trade-off between them.

**The five layers of every program**

| Layer | What it is | Example |
|---|---|---|
| Hardware | CPU instruction set, registers, memory | x86-64, ARM64, RISC-V |
| OS interface | System calls, files, sockets, processes | Linux syscalls, Win32 |
| Runtime | What runs your code | CPython, JVM, CLR, V8, Go runtime |
| Language + standard library | Syntax, types, collections, I/O | Python 3.13, Java 21, C++23 |
| Libraries and frameworks | Domain code written by others | NumPy, React, Spring, Django |

Every language sits somewhere on an **abstraction ladder**. Assembly is one step above the CPU; Python is ten steps above it. Higher means faster to write, lower means more control and less overhead.

**Three things every program has**

1. **Data** — values, structures, the shape of the information.
2. **Control** — sequence, conditions, loops, function calls, concurrency.
3. **State** — what changes over time. Most bugs are state bugs.

**Two ways source code becomes execution**

- **Compiled:** source → machine code ahead of time (C, C++, Rust, Go, Swift). Fast start, caught errors early, needs a build step per platform.
- **Interpreted:** source → executed by a runtime (Python, Ruby, PHP, JavaScript). Flexible and portable, slower, errors appear at run time.
- **Hybrid:** bytecode compiled then JIT-compiled (Java, C#, Kotlin, Dart, Julia, and modern JavaScript engines).

**The core skill is not syntax.** Syntax is a week. The durable skills are: decomposing a problem, naming things well, understanding data flow, knowing what the machine actually does, and reading other people's code.

---

## 2. Poora itihaas — 1804 se 2026 tak

### 2.1 Timeline

| Year | Milestone | Why it mattered |
|---|---|---|
| 1804 | Jacquard loom punch cards | First stored, reusable instruction sequence — the idea of a program |
| 1843 | Ada Lovelace's notes on Babbage's Analytical Engine | First published algorithm; the idea that a machine could manipulate symbols, not just numbers |
| 1936 | Alan Turing's Turing machine | Defined what is computable; gave programming a theoretical floor |
| 1943–45 | ENIAC, plugboard and switch programming | Programming was rewiring hardware |
| 1948–49 | Assembly language, EDSAC | Mnemonics replaced raw binary; first assemblers |
| 1952 | Grace Hopper's A-0 system | First compiler — a program that translates programs |
| 1957 | **FORTRAN** (John Backus, IBM) | First widely used high-level language; proved compiled code could be fast |
| 1958 | **LISP** (John McCarthy) | Recursion, symbolic lists, garbage collection, functions as values — AI's first language |
| 1958–60 | **ALGOL 58/60** | Block structure, `begin/end`, BNF grammar; ancestor of C, Pascal, Java, and most modern syntax |
| 1959 | **COBOL** (Hopper, CODASYL) | Business data processing; English-like; still runs bank and insurance cores in 2026 |
| 1962–67 | **Simula** (Dahl, Nygaard) | Classes, objects, inheritance — object orientation begins |
| 1964 | **BASIC** (Kemeny, Kurtz) | Programming for students; the first mass-market language |
| 1968 | NATO "software crisis" conference | Software engineering becomes a discipline — projects were failing at scale |
| 1970 | **Pascal** (Wirth) | Structured programming taught for two decades |
| 1972 | **C** (Ritchie, Bell Labs) | Portable systems programming; Unix was rewritten in it; still the substrate of everything |
| 1972 | **Smalltalk**, **Prolog** | Pure message-passing OOP; logic programming |
| 1973 | **ML** (Milner) | Type inference and pattern matching — the seed of modern type systems |
| 1978 | **SQL** (Chamberlin, Boyce) | Declarative data: say *what*, not *how* |
| 1983 | **C++** (Stroustrup) | OOP with C's performance; zero-cost abstraction |
| 1986 | **Erlang** (Ericsson) | Actor model, hot code reloading, fault tolerance for telecom |
| 1987 | **Perl** (Larry Wall) | Text, regex and glue — the first internet-era language |
| 1990 | **Haskell** | Lazy, pure functional; the research source of most modern features |
| 1991 | **Python** (Guido van Rossum), **Visual Basic** | Readability as a design goal; programming for office desktops |
| 1993 | **R** (Ihaka, Gentleman) | Statistics becomes code |
| 1995 | **Java**, **JavaScript**, **PHP**, **Ruby** | The web and the enterprise explode at once |
| 1999–2002 | **C#** and .NET | Managed, typed, Windows-first; later cross-platform |
| 2003 | **Scala** | Functional and object-oriented on the JVM |
| 2007 | **Clojure** | Lisp on the JVM with immutable data |
| 2009 | **Go** (Pike, Thompson, Griesemer) | Simplicity, fast builds, goroutines — built for cloud services |
| 2010 | **Rust** (Mozilla) | Memory safety without a garbage collector — ownership and borrowing |
| 2011 | **Kotlin**, **Dart** | Modern Android and Flutter |
| 2012 | **TypeScript**, **Julia** | Static types over JavaScript; scientific computing with speed |
| 2014 | **Swift** | Apple's modern replacement for Objective-C |
| 2016–2019 | **Zig**, **WebAssembly** matures | Explicit allocators; a portable binary target for the web |
| 2020–2022 | Rust enters the Linux kernel; Python becomes the AI language | Memory safety at the OS level; Python dominates machine learning |
| 2023 | **Mojo** | Python-like syntax with systems-level performance for AI |
| 2024–2026 | AI pair programming → agentic coding | Copilot, Claude Code, Cursor, Codex; code generation, refactoring and tests done by agents |

### 2.2 Twelve shifts that changed how coding is done

1. **Binary → assembly.** Mnemonics and labels replaced switch-flipping.
2. **Assembly → high-level languages.** FORTRAN showed a compiler can beat hand-written code.
3. **Unstructured → structured.** `goto` gave way to blocks, loops, and single-entry/single-exit functions (Dijkstra, 1968).
4. **Functions → modules and abstract data types.** Modula-2, Ada, and later packages and namespaces hid implementation behind interfaces.
5. **Procedures → objects.** Simula, Smalltalk, C++, Java made state-and-behaviour bundles the default mental model for thirty years.
6. **Static → dynamic, then back again.** Scripting languages traded types for speed of writing; TypeScript, Python type hints and Kotlin pulled types back in. The 2020s answer is *gradual typing*.
7. **Manual memory → garbage collection → ownership.** C gave you `malloc/free`; Java and Python collected garbage for you; Rust made the compiler prove your memory use is safe.
8. **Single machine → distributed.** Concurrency moved from threads and locks to goroutines, `async/await`, actors, and channels.
9. **Program → package → container → serverless.** Deployment shape changed what "a program" even is.
10. **Desktop → web → mobile → API.** JavaScript became the most-deployed runtime in the world, then APIs became the product.
11. **Declarative everywhere.** SQL, CSS, Terraform, React, and Kubernetes YAML all say *what*, not *how*.
12. **Human-written → AI-assisted → agentic.** In 2026, 83% of developers use at least one AI tool and 66% use a coding assistant or coding agent (Stack Overflow Developer Survey 2026, 30,000+ responses). Writing lines is no longer the bottleneck; specifying, reviewing and verifying is.

---

## 3. Language families — the paradigm map

| Paradigm | Core idea | Representative languages |
|---|---|---|
| Imperative / procedural | Step-by-step commands that change state | C, Pascal, Fortran, BASIC, Go, Shell |
| Object-oriented (class-based) | State + behaviour bundled in classes | Java, C#, C++, Kotlin, Swift, Ruby, PHP, Python |
| Object-oriented (prototype) | Objects cloned and extended, no classes | JavaScript, Lua |
| Functional | Pure functions, immutability, composition | Haskell, Elm, Clojure, F#, OCaml, Elixir, Scheme |
| Logic / declarative | State facts and rules, let the engine search | Prolog, Datalog, SQL |
| Data-oriented / array | Whole-array operations, no scalar loops | APL, J, K, R, MATLAB, Julia, NumPy-style Python |
| Systems / low-level | Manual or precise memory and layout control | C, C++, Rust, Zig, Assembly, Ada |
| Concurrent / actor | Isolated processes exchanging messages | Erlang, Elixir, Go (CSP), Akka/Scala |
| Markup / style (not general-purpose) | Describe structure and presentation | HTML, CSS, Markdown, XML, YAML |
| Query languages | Ask questions of stored data | SQL, Cypher, GraphQL, SPARQL, XQuery |
| Hardware description | Describe circuits, not instructions | Verilog, VHDL, SystemVerilog |
| Smart-contract / blockchain | Deterministic code on a chain | Solidity, Vyper, Move, Cairo, Motoko |
| Educational / visual | Blocks, turtle graphics | Scratch, Blockly, Logo, LabVIEW |
| Proof / specification | Types as theorems | Coq, Agda, Idris, Lean, TLA+ |
| Scientific / statistical | Numeric, matrix, dataframe work | R, MATLAB, Julia, SAS, Stata, Fortran |
| Domain-specific (DSL) | One industry, one job | ABAP (SAP), Apex (Salesforce), PL/SQL, T-SQL, HCL (Terraform), GDScript (Godot) |

---

## 4. Popularity — December 2026

TIOBE Index, December 2026 (share of search-result mentions; it measures *attention*, not quality):

| Rank | Language | Rating | Rank | Language | Rating |
|---|---|---|---|---|---|
| 1 | Python | 22.49% | 11 | Visual Basic | 1.57% |
| 2 | C | 12.13% | 12 | Scratch | 1.45% |
| 3 | Java | 9.39% | 13 | Go | 1.40% |
| 4 | C++ | 8.04% | 14 | MATLAB | 1.37% |
| 5 | C# | 2.99% | 15 | Perl | 1.14% |
| 6 | JavaScript | 2.72% | 16 | Swift | 0.97% |
| 7 | R | 2.08% | 17 | Fortran | 0.95% |
| 8 | SQL | 1.77% | 18 | Dart | 0.94% |
| 9 | Rust | 1.69% | 19 | Assembly | 0.89% |
| 10 | PHP | 1.65% | 20 | Delphi/Object Pascal | 0.88% |

Below the top 20: SAS, Classic Visual Basic, Lua, Ada, ABAP, Julia, VBScript, PL/SQL, Objective-C, COBOL, Prolog, Ladder Logic, Ruby, Lisp, Kotlin, ML, Scala, Wolfram, D, OCaml, Haskell, TypeScript, LabVIEW, XSLT, batch, FoxPro, T-SQL, Solidity, SystemVerilog.

Two readings that matter more than the ranking itself:

- The top four (Python, C, Java, C++) hold 52% of the whole index between them.
- Rust reached its highest position ever (No. 9) and PHP returned to the top 10 — both in December 2026. C# fell below 3% for only the third time in twenty years.

---

## 5. Aaj ke hisaab se coding kaisi honi chahiye — the 2026 playbook

### 5.1 Design before you type

- Write the problem in one sentence, the inputs, the outputs, and what "wrong" looks like.
- For anything larger than a day's work, write a one-page design note: options considered, decision, consequences. Keep it in the repo as an ADR (`docs/adr/0007-use-postgres.md`).
- Build the smallest thing that proves the idea. Ship a walking skeleton, then thicken it.
- If you cannot explain the data model, you do not yet understand the problem.

### 5.2 Rules that survive every language and framework

1. **Names carry the design.** `retry_with_backoff`, not `doRetry2`. If a name needs a comment, rename it.
2. **Functions do one thing.** If you need "and" to describe it, split it.
3. **Keep functions short** — roughly a screen, under ~30 lines. Deep nesting is a smell; use early returns.
4. **No magic numbers.** Name the constant and say where the number came from.
5. **Fail fast and loudly.** Validate at the boundary, then trust the inside.
6. **Handle errors explicitly.** No silent `catch {}`. Distinguish expected failures from bugs.
7. **Prefer immutability.** Every mutable global is a future incident.
8. **Pure functions where possible.** Input in, output out, no side effects — easy to test, easy to reason about.
9. **Delete dead code.** Commented-out code is what version control is for.
10. **Comments explain why, not what.** The code already says what.
11. **No premature abstraction.** Duplicate twice before you generalise; the third case shows the real shape.
12. **Explicit over clever.** Clever code costs the next reader ten minutes.
13. **Keep dependencies few.** Every package is code you did not read and must keep patched.
14. **Optimise only after measuring.** Profile first; the bottleneck is rarely where you guessed.
15. **Write the test that would have caught the bug** before you fix the bug.
16. **Consistent formatting, automated.** A formatter ends the style debate permanently.
17. **One language of intent per layer.** Do not mix business rules into templates, SQL into controllers.
18. **Log with structure** (JSON, request id, level). Logs are for machines first.
19. **Document the runbook** — how to deploy, roll back, and what to check when it breaks at 2 a.m.
20. **Leave it better than you found it, in small pieces.** Big rewrites fail; steady refactors compound.

### 5.3 Version control and collaboration

- Git for everything, including documents and infrastructure.
- Small commits that each build and pass tests; a commit message says *why*.
- Conventional Commits (`feat:`, `fix:`, `chore:`) so changelogs and versions can be generated.
- Trunk-based development with short-lived branches beats long-lived feature branches.
- Pull requests under ~400 changed lines get real reviews; bigger ones get rubber stamps.
- Review the design, the tests and the failure paths — not the semicolons (the formatter owns those).
- Never commit secrets. Use environment variables or a secret manager, and enable push protection.

### 5.4 Testing

- **Test pyramid:** many fast unit tests, fewer integration tests, a thin layer of end-to-end tests.
- Test behaviour, not implementation. A test that breaks on every refactor is a liability.
- Every bug fix starts with a failing test.
- Coverage is a smoke detector, not a goal. 80% coverage of trivial code proves nothing.
- Add property-based tests for parsers, money, dates and anything with invariants.
- Test the boundaries: empty, null, zero, maximum, unicode, timezone, concurrency, and a slow network.
- Keep tests deterministic: no real clock, no real network, no ordering assumptions.

### 5.5 Build, ship, run

- One command to build, one to test, one to run locally. If onboarding takes more than an hour, fix it.
- CI on every push: lint, type-check, test, build, scan. A red pipeline blocks merge.
- Infrastructure as code (Terraform, Pulumi, CloudFormation) — no hand-clicked servers.
- Containers for reproducible environments; pin base image versions.
- Twelve-factor habits: config in the environment, stateless processes, logs as event streams.
- Feature flags to decouple deploy from release; every flag has an owner and an expiry date.
- Deploy small and often; every deploy is reversible. Practise the rollback before you need it.
- Monitor the four golden signals: latency, traffic, errors, saturation. Alert on symptoms users feel, not on CPU.

### 5.6 Security, as a habit rather than a phase

- Validate and encode at every boundary: input validation, output encoding, parameterised queries.
- The OWASP Top 10 is the minimum reading list: broken access control, injection, misconfiguration, vulnerable dependencies, auth failures, SSRF.
- Least privilege for tokens, database users and cloud roles.
- Scan dependencies and lock files; pin versions; know what a supply-chain attack looks like (typosquats, malicious postinstall scripts).
- Secrets: never in code, never in logs, rotate them, use short-lived credentials.
- Threat-model the new feature in ten minutes: what can go wrong, who benefits from breaking it.
- Encrypt in transit and at rest; minimise personal data; know your retention obligations under India's DPDP Act, 2023.

### 5.7 Performance, honestly

- Measure first. A profile, a trace, or a query plan — never a guess.
- Know the complexity of your loops and your queries; an accidental O(n²) hides easily in ORMs.
- Watch for N+1 queries, missing indexes, unbounded result sets, and payloads nobody reads.
- Cache last, and only what you measured. Every cache is a consistency bug waiting for a deadline.
- Optimise the human path too: build times and test times are developer performance.

### 5.8 Documentation that earns its keep

- `README`: what it is, how to run it, how to deploy it, who owns it.
- Docstrings on public functions; types are documentation that cannot rot.
- ADRs for decisions; runbooks for operations; a `CONTRIBUTING.md` for how to work here.
- Keep a changelog users can read.
- Diagrams for anything with more than three moving parts.

### 5.9 Architecture, without ceremony

- Start with a **modular monolith**. Extract services when a boundary hurts, not because a diagram looks modern.
- Draw boundaries by business capability, not by framework layer.
- Hexagonal / ports-and-adapters keeps business rules free of HTTP and SQL.
- Make the dependency direction one-way and explicit.
- Prefer boring technology; spend innovation tokens on the one thing that is actually your product.
- Design for failure: timeouts, retries with backoff, circuit breakers, idempotency keys, dead-letter queues.
- Version your APIs; never break a client silently.

### 5.10 Data discipline

- The schema is the contract. Migrations are code, reviewed and reversible.
- Back up, and restore the backup on a schedule you have actually tested.
- Know your grain: one row of what? Duplicates and fan-out are the root of most wrong numbers.
- Money in integers or decimals, never floats. Time in UTC, with timezone at the edge.
- Personal data: collect less, encrypt it, restrict it, delete it on request.

### 5.11 Accessibility and Indian languages

- Semantic HTML, labels on inputs, keyboard reachability, contrast of at least 4.5:1, alt text on informative images.
- For Indian-language products: use UTF-8 everywhere, test rendering with real Devanagari, Tamil, Bengali and Telugu strings, and check conjuncts and matras in your chosen font.
- Do not build logic on byte length or `substring` for Indic text — use grapheme-aware handling.
- Localise numbers, dates (dd/mm/yyyy) and currency (₹, lakh, crore) rather than hard-coding them.

### 5.12 Coding with AI, in 2026

The tools are mainstream: 83% of developers use at least one AI tool, 66% use a coding assistant or agent, and 73% of those users use it daily (Stack Overflow Developer Survey 2026). What separates good teams from bad ones is not adoption, it is verification.

- **Use AI for:** boilerplate, tests, refactors, unfamiliar APIs, log analysis, first drafts, and explaining legacy code.
- **Do not trust it for:** security boundaries, money arithmetic, migrations, concurrency, or anything you cannot test.
- Read every line that goes into the main branch. "The model wrote it" is not a review.
- Keep tests and type checks as the guardrail — they are what makes generated code safe to accept.
- Never paste secrets, customer data or proprietary code into a tool you have not cleared.
- Check licences of generated snippets and of the model's training assumptions.
- Agentic coding (tools that run commands and edit files) needs a sandbox, a diff review step, and a human gate before merge.
- The skill that appreciates: specifying precisely, reviewing sharply, and knowing the domain well enough to spot a confident wrong answer.

### 5.13 Team and process

- A written definition of done: tests pass, reviewed, documented, monitored, feature-flagged.
- Small teams with clear ownership; a codebase nobody owns rots fastest.
- Blameless postmortems after incidents, with actions that have owners and dates.
- On-call rotation with runbooks, and an error budget everyone respects.
- Measure flow, not activity: cycle time and change-failure rate say more than lines of code.

### 5.14 The part nobody advertises

Most professional coding is reading and changing existing code, often bad code, under time pressure, in a language you did not choose. Optimise for that reality: legibility, tests, small steps, and the humility to leave a comment for the person who arrives next.

---

## 6. Syntax highlighting — kaun sa token kaun se rang mein

### 6.1 How it works

Editors do not colour by language; they colour by **token type** produced by a grammar (TextMate grammars, or the more accurate LSP *semantic tokens*). The same token gets the same colour across languages in a given theme, and a different colour when you switch theme. **There is no universal colour standard.** The conventions below are what the popular themes actually use.

### 6.2 Token types every language has

| Token | What it is | Python example | JS example |
|---|---|---|---|
| Keyword | Reserved word of the language | `def`, `class`, `if` | `const`, `function`, `await` |
| Control keyword | Flow statements, often a second colour | `return`, `yield` | `return`, `throw` |
| String | Text literal | `"hello"` | `` `hello` `` |
| Comment | Ignored by the compiler | `# note` | `// note` |
| Number | Numeric literal | `42`, `3.14` | `42n` |
| Boolean / constant | `True`, `null`, `None` | `None` | `null`, `undefined` |
| Function name | Declared or called function | `print` | `fetch` |
| Class / type | Class, interface, type name | `MyClass` | `HTMLElement` |
| Variable / parameter | Identifier in scope | `count` | `items` |
| Property / attribute | Member access | `obj.name` | `obj.name` |
| Operator | `+`, `==`, `->` | `+` | `===` |
| Punctuation / bracket | `()`, `{}`, `;`, `,` | `(` | `{` |
| Decorator / annotation | Metadata | `@dataclass` | `@Component` |
| Error / invalid | Unparseable text | red squiggle | red squiggle |
| Diff added / removed | Version control | green / red line | green / red line |

### 6.3 Actual colours in the four most-used themes

| Token | VS Code Dark+ | One Dark | GitHub Light | Monokai |
|---|---|---|---|---|
| Keyword | `#569CD6` blue | `#C678DD` purple | `#CF222E` red | `#F92672` pink |
| Control keyword | `#C586C0` mauve | `#C678DD` purple | `#CF222E` red | `#F92672` pink |
| String | `#CE9178` orange | `#98C379` green | `#0A3069` navy | `#E6DB74` yellow |
| Comment | `#6A9955` green | `#5C6370` grey | `#6E7781` grey | `#75715E` grey |
| Number | `#B5CEA8` pale green | `#D19A66` orange | `#0550AE` blue | `#AE81FF` purple |
| Function | `#DCDCAA` yellow | `#61AFEF` blue | `#8250DF` purple | `#A6E22E` green |
| Class / type | `#4EC9B0` teal | `#E5C07B` yellow | `#953800` brown | `#66D9EF` cyan |
| Variable | `#9CDCFE` light blue | `#E06C75` red | `#24292F` black | `#FD971F` orange |
| Operator | `#D4D4D4` light grey | `#56B6C2` cyan | `#24292F` black | `#F92672` pink |
| Error | `#F44747` red | `#E06C75` red | `#CF222E` red | `#F92672` pink |

### 6.4 Things worth knowing

- **Comments are almost always green or grey** — that is the single most consistent convention across themes and editors.
- **Strings are a warm colour** (orange, yellow, green) in nearly every popular dark theme.
- **Semantic tokens beat regex.** An LSP-aware editor colours a variable that happens to be named `list` differently from the built-in `list`.
- **Rainbow brackets** colour nesting depth, not token type — useful in Lisp, JSON and deeply nested code.
- **Contrast matters more than taste.** For a projector or a bright room, a light theme with ≥4.5:1 contrast beats a stylish dark theme.
- Each language file in `languages/` carries a table mapping *that language's own* tokens to these colours, so you can read unfamiliar code at a glance.

---

## 7. Kaun si language kis kaam ke liye

| Task | First choice | Also good | Avoid |
|---|---|---|---|
| Web front end | TypeScript + React/Vue | JavaScript, Svelte | C++, Java applets |
| Web back end / APIs | Python (FastAPI/Django), Go, TypeScript (Node) | Java, C#, PHP, Ruby, Rust | — |
| Data science / ML | Python | R, Julia | Java for research speed |
| Statistics / reporting | R, Python | Stata, SAS, Julia | — |
| Mobile — Android | Kotlin | Java, Flutter (Dart) | — |
| Mobile — iOS | Swift | Objective-C (legacy), Flutter | — |
| Cross-platform mobile | Dart (Flutter) | Kotlin Multiplatform, React Native | — |
| Systems / OS / embedded | C, Rust | C++, Zig, Ada | Python, JS |
| Firmware / microcontrollers | C, C++ | Rust, MicroPython | — |
| Cloud services / DevOps | Go | Python, Rust, TypeScript | — |
| Scripting / automation | Bash, Python | PowerShell (Windows), Go | — |
| Data engineering / ETL | Python, SQL | Scala + Spark, Java | — |
| Databases | SQL | PL/pgSQL, T-SQL | — |
| Game development | C# (Unity), C++ (Unreal) | GDScript (Godot), Rust | — |
| Desktop apps | C# (.NET), TypeScript (Electron/Tauri) | Java (JavaFX), Python (Qt), Rust (Tauri) | — |
| High-performance computing | C++, Fortran, Rust | Julia, CUDA | Python (except as glue) |
| AI agents / LLM apps | Python, TypeScript | Go | — |
| Blockchain / smart contracts | Solidity, Rust | Move, Vyper, Cairo | — |
| Enterprise ERP (SAP) | ABAP | — | — |
| Salesforce | Apex | — | — |
| Hardware design | Verilog, VHDL | SystemVerilog, Chisel | — |
| Teaching beginners | Scratch, Python | Blockly, Logo | C pointers on day one |
| Formal verification | Lean, Coq, TLA+ | Agda, Idris, Dafny | — |

---

## 8. Nayi language 7 din mein kaise seekhein

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain, run "hello world", learn the build/run command | A running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, packages, the standard library tour | A 100-line utility |
| 4 | The language's *own* idiom: how it does OOP, or functions, or errors | Same utility rewritten idiomatically |
| 5 | Testing framework, formatter, linter | Tests green, code formatted |
| 6 | Concurrency model + I/O: files, HTTP, database | A small CLI or API that talks to the network |
| 7 | Read 500 lines of a real open-source project in that language | A written summary of its structure |

Then keep one rule: **read more of that language than you write** for the first month. Idioms come from reading.

---

## 9. Language files — index

Every language has its own file in `languages/`. Deep profiles (full template: history, syntax, token colours, traps, ecosystem, 7-day path) are marked ★; concise profiles are marked ·. The full machine-readable list is in `INDEX.md`.

**Tier A — deep profiles:** Python ★, JavaScript ★, TypeScript ★, Java ★, C ★, C++ ★, C# ★, Go ★, Rust ★, Swift ★, Kotlin ★, PHP ★, Ruby ★, SQL ★, R ★, Julia ★, Scala ★, Haskell ★, Clojure ★, Elixir ★, Erlang ★, Dart ★, Perl ★, Lua ★, Bash ★, PowerShell ★, Assembly ★, Fortran ★, COBOL ★, Lisp ★, Prolog ★, Solidity ★, MATLAB ★, Objective-C ★, Visual Basic (.NET) ★, F# ★, OCaml ★, Zig ★, Groovy ★, Ada ★, Pascal/Delphi ★, Scratch ★, HTML ★, CSS ★, Apex ★, ABAP ★, PL/SQL ★, T-SQL ★, HCL (Terraform) ★, GDScript ★, Verilog ★.

**Tier B — concise profiles:** ActionScript, Agda, ALGOL, APL, AppleScript, AutoHotkey, AWK, Ballerina, BASIC, Batch, Befunge, Bicep, Brainfuck, Cairo, Carbon, Chapel, CIL/MSIL, ClojureScript, CoffeeScript, Common Lisp, Coq, Crystal, D, Datalog, Dhall, Eiffel, Elm, Emacs Lisp, Euphoria, Factor, Fish, Forth, Gleam, GLSL, Hack, Haxe, HLSL, Idris, Io, J, Janet, K, Koka, LabVIEW, Ladder Logic, Lean, Liquid, Logo, Mercury, Modula-2, Mojo, MoonScript, Motoko, Move, Nemerle, NetLogo, Nim, Nix, Oberon, Odin, OpenCL, Oz, PL/I, PostScript, Processing, PureScript, Q, Q#, Racket, Raku, REBOL, Rexx, Ring, Roc, RPG, SAS, Scheme, Self, Simula, Smalltalk, SNOBOL, Standard ML, Starlark, Stata, SystemVerilog, Tcl, Unison, V, Vala, VBScript, Vimscript, WebAssembly (WAT), Wolfram Language, XQuery, XSLT, Zsh.

---

## 10. A to Z keyword dictionaries — the `az/` folder

Every language in `languages/` also has a companion file in `az/` that takes it apart word by word, A to Z. This is the part you use while actually writing code.

| Part | What it lists |
|---|---|
| **Part 1 — Keywords A to Z** | Every keyword, with its category (keyword, control, literal, type, modifier), what it does, and the colour it gets in the editor. Grouped under A, B, C … Z so you can find a word by its first letter. |
| **Part 2 — Operators and punctuation** | Every operator and bracket the language uses, what it does, and its colour. |
| **Part 3 — Numbers, literals and escapes** | How numbers are written: binary `0b`, octal, hexadecimal, digit separators, floats, exact decimals, big integers, strings, escape sequences, and the null value. |
| **Part 4 — Data types** | Every primitive and common composite type, with what it holds and how wide it is. |
| **Part 5 — Built-ins A to Z** | The standard functions you use daily, also alphabetically. |
| **Part 6 — Source, comments and encoding** | File extensions, source encoding, comment syntax, entry point, build tooling. |
| **Part 7 — What the machine actually runs** | How that language becomes bytecode or machine code, what its integers and floats really are, whether overflow wraps or traps, and where money arithmetic goes wrong. |

**Why Part 3 and Part 7 matter more than they look.** Every language eventually stores a number in binary, and the differences decide whether your totals are right:

| Question | Why it matters | Where to look |
|---|---|---|
| Does integer overflow wrap or raise? | A wrapped total is a silent wrong answer | Part 7 of each file |
| Are decimals exact or IEEE-754 floats? | Money in a float drifts; ₹1,180.00 becomes ₹1,179.9999 | Part 3 |
| Is a string counted in bytes or characters? | "नमस्ते" is 3 characters and 18 bytes in UTF-8 | Part 6 and Part 7 |
| Is the type checked at compile time or run time? | Decides whether a bad value reaches production | Part 4 |

**How to use it.** Open `az/INDEX.md`, find the language, read Part 1 for the word you are unsure about, and Part 7 before you write anything that touches money, dates or large numbers.

## 11. Glossary

| Term | Meaning |
|---|---|
| Abstraction | Hiding detail behind a simpler interface |
| ADR | Architecture Decision Record — one page per decision |
| API | Application Programming Interface — the contract between software pieces |
| Bytecode | Intermediate instructions for a virtual machine |
| CI/CD | Continuous integration / continuous delivery — automated build, test, deploy |
| Closure | A function that remembers variables from where it was defined |
| Compiler | Translates source code to another form before running |
| Concurrency | Doing several things in overlapping time |
| Dependency injection | Passing collaborators in instead of constructing them inside |
| DSL | Domain-specific language, built for one narrow job |
| GC | Garbage collection — automatic memory reclamation |
| Idempotent | Running it twice has the same effect as once |
| Immutable | Cannot be changed after creation |
| Interpreter | Executes source code directly |
| JIT | Just-in-time compilation at run time |
| Monad | A composable wrapper for effects in functional languages |
| ORM | Object-relational mapper — classes that map to database tables |
| Paradigm | The style of thinking a language encourages |
| Pure function | Same input always gives same output, no side effects |
| Race condition | Two operations whose order changes the result |
| REPL | Read-eval-print loop — interactive prompt |
| Runtime | The environment that executes your code |
| Static typing | Types checked before the program runs |
| TDD | Test-driven development — test first, then code |
| Transpiler | Compiler whose target is another high-level language |
| Type inference | The compiler deduces types without you writing them |
| Undefined behaviour | C/C++ code with no guaranteed meaning; anything may happen |
| VM | Virtual machine — software that executes bytecode |
| WASM | WebAssembly — portable binary target |

---

*End of master file. Language profiles follow in `languages/`. Sources for dated figures: TIOBE Index (December 2026) and the Stack Overflow Developer Survey 2026.*
