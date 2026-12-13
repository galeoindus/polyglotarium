# Ada

**एक नज़र में (हिंदी):** सुरक्षा के लिए बनी भाषा — रक्षा, विमानन और रेल सिस्टम में इस्तेमाल। compiler ही बहुत सारी गलतियाँ पकड़ लेता है।

| | |
|---|---|
| पहला रिलीज़ | 1980 (Ada 83); Ada 2022 current — Jean Ichbiah (CII Honeywell Bull) for the US DoD |
| Paradigm | Imperative, object-oriented, concurrent (tasks); safety-oriented |
| Typing | Static, strong, with subtypes, ranges and contracts |
| Memory | Manual with strong typing; storage pools; no GC in the classic profile |
| File extension | `.adb, .ads, .gpr` |
| Current version | Ada 2022; GNAT compilers actively maintained |
| TIOBE, Dec 2026 | 24 (0.68%) |

## 1. What it is and where it is used

Ada was designed for reliability in embedded and safety-critical systems: strong typing with range constraints, built-in concurrency (tasks and protected objects), contracts and compile-time checks that catch errors other languages leave to run time.

**Used for:** avionics, railway signalling, defence systems, satellites, medical devices, air traffic control, high-integrity embedded software.

## 2. Syntax foundations

```ada
with Ada.Text_IO; use Ada.Text_IO;

procedure Billing is
   Gst : constant Float := 0.18;
   type Amount is digits 8 range 0.0 .. 1.0E9;
   Amounts : constant array (1 .. 2) of Amount := (1000.0, 500.0);
   Total : Amount := 0.0;
begin
   for A of Amounts loop
      Total := Total + A;
   end loop;
   Put_Line ("Total: " & Float'Image (Total * (1.0 + Gst)));
end Billing;
```

Types can carry ranges, so assigning out-of-range values raises a constraint error instead of silently corrupting data. `procedure`/`function` with `is ... begin ... end`. `with` imports a package.

## 3. Syntax highlighting — this language's tokens

How Ada source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Ada | Colour |
|---|---|---|
| Keyword | `procedure, type, constant, with` | #569CD6 blue / #C678DD purple |
| Control keyword | `begin, end, loop, return` | #C586C0 mauve / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `Put_Line` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Amount` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `Total` | #9CDCFE light blue / #E06C75 red |
| Operator | `:=` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Ada is case-insensitive and very keyword-dense; the `:=` assignment and `=>` association tokens are the ones to watch.

## 4. Strengths

- Compile-time and run-time checks catch errors early.
- Built-in tasking for real-time concurrency.
- Excellent for long-lived, safety-critical systems.
- Readable, English-like syntax designed for review.
- Strong certification story for avionics and rail.

## 5. Weaknesses and traps

- Verbose and slower to write.
- Small ecosystem and talent pool.
- Tooling is expensive or niche compared with mainstream languages.
- Not used for web or consumer software.
- Learning resources are limited.

## 6. Common mistakes

- Disabling checks (`pragma Suppress`) to gain speed and losing safety.
- Using `Float` for money instead of fixed-point types.
- Ignoring tasking rendezvous and blocking issues.
- Not using subtypes for constrained values.
- Treating it like C with different keywords.

## 7. Best practices in 2026

- Define constrained subtypes for every domain value.
- Keep checks on; optimise with profiling, not pragmas.
- Use `SPARK` for formal proof on the most critical units.
- Write tests with AUnit; review against the relevant safety standard (DO-178C, EN 50128).
- Use `gnatprove` and `gnatcheck` in CI.
- Document concurrency design explicitly.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Compilers | GNAT, GNAT Pro, Green Hills |
| Build | GPRbuild, Alire |
| Verification | SPARK, gnatprove |
| Testing | AUnit |
| Standards | DO-178C, EN 50128, IEC 62304 |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Ada idiom: constrained types, packages and tasking | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you build safety-critical or long-lived embedded systems where a defect is unacceptable.
- **Avoid when:** web apps, quick tools, or teams without certification requirements.
- **Compared with:** safer and more verbose than C; less flexible than C++; Rust now competes on memory safety but Ada's certification heritage is unique.
