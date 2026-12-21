# Language Index

Pick by what the code in front of you actually is — read the file, not the folder name. If a project mixes languages (a Python API with a TypeScript frontend and SQL migrations), open each file that is in play.

Every language file has the same six sections: **Snapshot · Layout and commands · Idioms · Top defects · Debugging · Review checklist.**

## Mainstream

| Language | File | Reach for it when |
|---|---|---|
| Python | `python.md` | scripts, data, APIs (FastAPI/Django/Flask), ML, automation |
| Rust | `rust.md` | systems, CLIs, services, WASM, anything where ownership matters |
| JavaScript / TypeScript | `javascript-typescript.md` | web frontend, Node services, tooling, anything with `package.json` |
| Java | `java.md` | Spring services, Android (older), enterprise backends, big data |
| C | `c.md` | kernels, embedded, firmware, libraries, legacy systems |
| C++ | `cpp.md` | games, HFT, CAD, embedded, performance-critical native code |
| C# / .NET | `csharp-dotnet.md` | Windows apps, ASP.NET services, Unity, enterprise |
| Go | `go.md` | network services, CLIs, infrastructure, Kubernetes tooling |
| SQL | `sql.md` | any query, schema, migration, or "the report is wrong" |
| Kotlin | `kotlin.md` | Android, JVM backends (Ktor/Spring) |
| Swift | `swift.md` | iOS, macOS, server-side Swift |
| Ruby | `ruby.md` | Rails apps, scripts, DevOps tooling |
| PHP | `php.md` | Laravel/Symfony apps, WordPress, legacy web |
| Scala | `scala.md` | Spark, Akka, functional JVM services |
| Bash / Shell | `bash-shell.md` | automation, CI steps, glue scripts, deployment |
| PowerShell | `powershell.md` | Windows automation, Azure, Exchange/M365 admin |
| R | `r.md` | statistics, bioinformatics, reporting |
| MATLAB / Octave | `matlab-octave.md` | engineering, signal processing, academic code |
| Dart / Flutter | `dart-flutter.md` | cross-platform mobile and desktop UI |
| Elixir | `elixir.md` | Phoenix apps, real-time, high-concurrency backends |
| Erlang | `erlang.md` | telecom, distributed fault-tolerant systems |
| Haskell | `haskell.md` | strongly typed functional code, compilers, finance |
| Lua | `lua.md` | game scripting (Roblox, LÖVE), embedded config, Neovim |
| Perl | `perl.md` | legacy text processing, bioinformatics pipelines |
| Objective-C | `objective-c.md` | older iOS/macOS codebases and Cocoa interop |
| Assembly (x86-64) | `assembly-x86-64.md` | reverse engineering, performance kernels, embedded |
| Julia | `julia.md` | numerical and scientific computing |
| Zig | `zig.md` | modern systems code, C interop, build tooling |
| Nim | `nim.md` | compiled, Python-like syntax, small binaries |
| Crystal | `crystal.md` | Ruby-like syntax with compiled performance |
| F# | `fsharp.md` | .NET functional, data scripting, domain modelling |
| Clojure | `clojure.md` | JVM Lisp, data pipelines, REPL-driven work |
| Groovy / Gradle | `groovy-gradle.md` | build scripts, Jenkins pipelines, legacy JVM |
| Solidity | `solidity.md` | Ethereum smart contracts |
| HTML / CSS | `html-css.md` | layout, responsive bugs, accessibility, rendering |
| VB.NET | `vbnet.md` | legacy .NET business apps |
| Fortran | `fortran.md` | scientific and numerical legacy code |
| COBOL | `cobol.md` | mainframe business logic, banking, migration |
| OCaml | `ocaml.md` | compilers, formal tools, typed functional code |
| Lisp / Scheme / Racket | `lisp-scheme-racket.md` | macros, DSLs, teaching, Emacs config |
| Elm | `elm.md` | frontend with a hard guarantee of no runtime errors |
| Tcl / AWK / sed | `tcl-awk-sed.md` | one-liners, log munging, EDA tooling, legacy glue |
| Verilog / VHDL | `verilog-vhdl.md` | digital design, FPGA, simulation |
| CUDA / OpenCL | `cuda-opencl.md` | GPU kernels, numerical acceleration |

## Choosing between close neighbours

| Choice | Rule of thumb |
|---|---|
| Python vs Julia vs R | R for statistics and reporting, Julia for numerical performance with Python-like code, Python for everything with a library |
| Rust vs C++ vs Zig | Rust for new systems code with safety, C++ where the ecosystem or the team requires it, Zig for C interop and small builds |
| TypeScript vs JavaScript | TypeScript for anything that will be maintained; plain JS only for a quick script or a legacy file |
| Go vs Rust vs Java | Go for services where simplicity and fast builds win, Rust for control and safety, Java where the ecosystem and the team are Java |
| Bash vs Python | Bash under ~50 lines of glue with no data structures; Python the moment you need JSON, error handling or logic |
| Kotlin vs Java | Kotlin for new Android and modern JVM services; Java where the codebase and tooling are Java |

## If the language is not here

The core playbooks are language-independent: `../core/defect-taxonomy.md`, `../core/debugging-playbook.md`, `../core/error-message-decoder.md`, `../core/porting-between-languages.md`. Apply the method, and use the language's own toolchain commands from its docs — never invent a command from memory. Confirm with `--help` before putting it in a script.
