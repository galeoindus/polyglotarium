# Fortran

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, array-oriented, procedural; modules and limited OO since F2003. Static typing, nominal, with explicit numeric `kind` parameters |
| Runtime or VM | None — native code (gfortran, ifx, nvfortran, nagfor). Coarrays need a runtime library or MPI |
| Package and build tool | `fpm` + `fpm.toml` (fortran-lang). CMake or plain Make for legacy trees |
| Test runner | `fpm test` — one program per file in `test/`; `test-drive` (fortran-lang) for assertions |
| Linter | `gfortran -Wall -Wextra -Wimplicit-interface`; `fortitude` for style rules |
| Formatter | `fprettify` or `findent` |
| Debugger | `gdb` (with `-g`); DDT or Linacle for HPC |
| Profiler | `gprof` (`-pg`), `perf`, Intel VTune or Nsight for HPC |

## Snapshot

Fortran is statically typed but freely converts: `real(real32)` and `real(real64)` are distinct types, yet an expression mixing them promotes to the wider one without a word, and assigning a `real` to an `integer` is legal and truncates. Nothing warns unless you ask (`-Wconversion-extra`), which is why silent precision loss is the language's characteristic numerical bug. Arrays are first-class, column-major, and 1-based; whole-array expressions (`a = b + c`, `sum(a, mask=a>0)`) are the language's normal mode, and the compiler is expected to fuse them. There is no manual memory management: `allocatable` arrays deallocate on scope exit, and `pointer` exists but should be reserved for genuinely aliased or recursive structures. Concurrency is either coarrays (`x[*]`, `sync all`) inside the language or OpenMP directives (`!$omp`) over independent loop iterations; both are opt-in and neither is checked for correctness. It is built by a compiler into native code — `fpm build` or `gfortran file.f90 -o prog` — with module interface files (`.mod`) that must be found at compile time. Today it is used for numerical simulation, climate and weather models, computational chemistry, finite elements, and as the kernel language behind large parts of BLAS, LAPACK, SciPy and NetCDF.

## Project structure

```text
heat-solver/
├── fpm.toml              # crate name, version, dependencies, build flags
├── app/
│   └── main.f90          # program units only; one `program` per file
├── src/
│   ├── heat_kinds.f90    # module heat_kinds — kind parameters, shared constants
│   ├── heat_grid.f90     # module heat_grid — types and their procedures
│   └── heat_solve.f90    # module heat_solve
├── test/
│   └── check_grid.f90    # one program per test; `fpm test` runs each
├── example/
│   └── demo.f90          # optional; `fpm run --example`
├── doc/                  # optional; FORD reads this for generated docs
└── build/                # generated: .o, .mod, executables. Never committed
```

The commonest misplacement is a module sitting in `app/` or defined in the same file as the `program` — nothing else can `use` it, so every consumer re-declares the interface by hand. Second is a file named `heat_kinds.f90` containing `module kinds`: `fpm` requires the file name to equal the module name, and mismatches produce confusing "cannot find module" errors. Third is committing `build/` and the `.mod` files, which then go stale and shadow freshly compiled interfaces.

## Toolchain

```bash
# create a project
fpm new heat-solver --lib        # library crate: src/, test/, fpm.toml
fpm new heat-run --app           # executable crate: app/main.f90

# dependencies: edit fpm.toml, then
fpm build                        # resolves and builds [dependencies]

# build, run, test
fpm build
fpm run --profile release -- --nx 128      # args after -- go to the program
fpm test                                   # builds and runs every program in test/
fpm install --prefix ~/.local              # install executables on PATH

# same thing by hand, no fpm
gfortran -std=f2018 -J build/mod -I build/mod -c src/heat_kinds.f90 -o build/kinds.o
gfortran -std=f2018 -J build/mod -I build/mod -c src/heat_grid.f90  -o build/grid.o
gfortran -std=f2018 -I build/mod build/kinds.o build/grid.o app/main.f90 -o build/app

# development build: every check on, no optimisation
gfortran -std=f2018 -J build/mod -I build/mod -g -O0 \
  -fcheck=all -ffpe-trap=invalid,zero,overflow -fbacktrace -finit-real=snan \
  -Wall -Wextra -Wimplicit-interface -Wconversion-extra -Wsurprising \
  src/*.f90 app/main.f90 -o build/app

# type-check / lint without producing objects
gfortran -std=f2018 -fsyntax-only -Wall -Wextra -Wimplicit-interface src/*.f90

# format
fprettify -i 3 --strict-indent -r src/ app/ test/
findent -i3 -w3 < src/heat_grid.f90 > /tmp/heat_grid.f90

# package / release build
gfortran -std=f2018 -O3 -march=native -J build/mod -I build/mod \
  src/*.f90 app/main.f90 -o build/app -lblas -llapack

# debug
gdb ./build/app

# profile
gfortran -O2 -pg src/*.f90 app/main.f90 -o build/app && ./build/app && gprof ./build/app gmon.out
perf record -g ./build/app && perf report
```

## Idioms that matter

- **`implicit none` in every program unit** — preferably `implicit none (type, external)`. Without it, a mistyped name is not an error: it becomes a new `real` variable initialised to zero, and the wrong answer is silent.
- **Declare kinds once, in a module, from `iso_fortran_env`** — `use iso_fortran_env, only: real64, int32`. `real*8` is a nonstandard extension that some compilers reject, and `selected_real_kind(15, 307)` belongs in one place, not scattered.
- **Put every procedure in a module, never `external`** — a module gives the compiler an explicit interface, which is mandatory for assumed-shape arrays, optional arguments and keyword calls, and which is what makes argument mismatches a compile error.
- **Take arrays as assumed-shape `a(:)`, derive the size from the array** — `size(a)`, `lbound(a,1)`, `ubound(a,1)` instead of a separate `n` dummy that can disagree with reality.
- **First index innermost in every loop** — `a(i,j)` is contiguous in `i`. Reversing the order turns a streaming access into one cache line per element and costs 5–20x on large arrays.
- **Prefer `allocatable` to `pointer`** — allocatable arrays deallocate automatically, cannot alias, and keep the compiler free to vectorise; `pointer` blocks optimisation and can dangle.
- **Declare `intent(in|out|inout)` on every dummy argument** — it documents the contract, turns accidental writes to inputs into compile errors, and lets the compiler pass by reference safely.
- **Check `iostat=` and `stat=` everywhere** — Fortran has no exceptions. An unchecked `open` or `read` either aborts the program or leaves the target variable holding its previous value.
- **Use `newunit=` for file units** — a hard-coded unit 10 collides with the library that also chose 10. `open(newunit=u, file=name, status='old', action='read', iostat=ios)` is collision-free.
- **Never initialise a local in its declaration unless you want it `save`d** — `integer :: count = 0` gives the variable static storage and it keeps its value between calls. That is the single most common source of order-dependent test failures.
- **Compare reals with a tolerance, and never under `-ffast-math`** — `abs(a-b) <= tol*max(abs(a),abs(b))`. Fast-math lets the compiler assume no NaNs and no reassociation, so both the comparison and your NaN sentinels stop working.
- **Use `pure` and `elemental` liberally** — purity forbids side effects, which is what lets the compiler parallelise, vectorise and reorder calls to your function.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Loop nest in the wrong order | correct but 5–20x too slow; flat scaling with problem size | innermost loop over the first array index |
| No `implicit none` | a typo silently becomes a zero-valued `real`; result subtly wrong | `implicit none (type, external)` in every unit |
| Local variable initialised in its declaration | value persists between calls; tests pass alone, fail in a suite | assign at the top of the executable part, or use `parameter` |
| Uninitialised local | garbage that changes between runs and between `-O0` and `-O3` | `-finit-real=snan -finit-integer=-999999` in development builds |
| Integer division / mixed-mode expression | `1/2` is 0; a rate truncates to zero at small counts | convert to real before dividing; `real(n, real64)` |
| Default-kind `real` where 8 bytes was meant | precision loss that only shows after many iterations | `use iso_fortran_env, only: real64` and declare the kind |
| Explicit-shape dummy `a(n)` with a wrong `n` | reads/writes past the caller's array; no check in a release build | assumed-shape `a(:)` plus `size(a)`; `-fcheck=bounds` in development |
| Array temporary from a strided or non-contiguous section | hidden copy per call, memory traffic doubles | `-Warray-temporaries`, then make the dummy `contiguous` or copy once outside the loop |
| Growing an array inside a loop (`a = [a, x]`) | quadratic time; allocator churn | preallocate, or `move_alloc` with doubling |
| Missing `iostat=` on `open`/`read`/`write` | run aborts on a missing file, or reads a stale value and continues | test `ios` and branch; `iomsg=` for the text |
| `pointer` used for ordinary arrays | no vectorisation, and a dangling pointer after the target is deallocated | `allocatable`; keep `pointer` for recursive or aliased structures |
| OpenMP loop sharing a scratch variable | results differ run to run with thread count | `private(...)` on every per-iteration temporary; `reduction` for accumulators |
| Format or list-directed read mismatch | `Bad value during integer read`, or a read that stops at the first separator | read into a character buffer, then parse with `iostat`; check the `format` |
| `stop` called inside a library routine | kills the host program, no cleanup, no return code to the caller | return a status argument; `error stop` only in the top-level program |
| Real equality in a convergence test | never converges, or exits on the first iteration | compare against a tolerance, or test the residual norm |
| Assumed-size `a(*)` in a new interface | no extent information, silently reads past the end | assumed-shape `a(:)` |
| Modifying the `do` variable or bound inside the loop | undefined trip count; differs between compilers | compute the bound once into a local before the loop |

## Debugging

Attach with `gdb ./build/app` after compiling with `-g -O0`; `-O2` reorders and inlines, so variables read as `optimized out`. For an MPI job, `mpirun -n 4 xterm -e gdb ./app` or `gdb -p` with the rank process id on the rank that hangs.

A Fortran stack trace from `-fbacktrace` gives you the call chain, the source line, and — for array errors — the offending index and the declared bounds. Read it bottom-up: the innermost frame is where the check fired, but the bug is usually the frame that supplied the argument. An `undefined reference to 'foo_'` is a link problem, not a runtime one: the trailing underscore is the compiler's name mangling.

- `-fcheck=all -ffpe-trap=invalid,zero,overflow -fbacktrace` on every development build. This converts silent out-of-bounds and NaN propagation into a line number.
- `gdb`: `break heat_grid.f90:57`, `run`, `print a(1:5)`, `print size(a)`, `info locals`, `bt full`. gfortran emits array descriptors, so slices and `size()` work in the debugger.
- `-finit-real=snan` then check `ieee_is_nan(x)` or grep the output for `NaN`: an uninitialised value announces itself instead of hiding as 0.0.
- `-Warray-temporaries` prints one line per hidden copy; if a hot loop has one, that is your performance bug.
- `-fcheck=do` catches a `do` variable modified inside its own loop, which otherwise gives a compiler-dependent trip count.
- For a wrong number, print the intermediate at the suspect line and compare against a NumPy or MATLAB reference of the same formula — the disagreement is almost always index order, a 1-vs-0 base, or a precision assumption.
- For a hang, `gdb -p` then `thread apply all bt`: an OpenMP hang shows every thread parked inside the runtime barrier, which means one iteration diverged.
- Coarray and MPI deadlocks: `sync all` mismatches and a missing collective show as all ranks blocked; `-fcoarray=single` reproduces the logic without the parallel runtime.

Three tells that identify the usual culprit: a value that is exactly 0.0 where a computed number should be (implicit typing or integer division); a result that changes with `-O0` vs `-O3` but is stable within one build (uninitialised memory or a race); a run that is correct at `n=100` and wrong at `n=1000` (bounds, a fixed-size scratch array, or a stack limit).

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Symbol 'x' at (1) has no IMPLICIT type` | `implicit none` is on and `x` was never declared — often a typo | declare it, or fix the spelling |
| `Unclassifiable statement at (1)` | syntax the parser cannot place; usually a missing `&` on a continued line or a statement outside a procedure | check the continuation `&` at both ends of the line break |
| `Fortran runtime error: Index '11' of array 'a' outside of expected range (10)` | a real out-of-bounds access, caught by `-fcheck=bounds` | fix the index; check the loop bound and the array's declared extent |
| `Fortran runtime error: Loop variable has been modified` | `-fcheck=do` caught a write to the `do` variable inside the loop | use a separate counter |
| `Fortran runtime error: Floating point exception` | `-ffpe-trap` caught a divide by zero, invalid operation or overflow | find the zero denominator; check the expression, not the flag |
| `Fortran runtime error: Bad value during integer read` | the input stream held something that is not an integer for that field | read as character and parse; check the record format |
| `Fortran runtime error: End of file` | a `read` ran past the last record | test `iostat=ios`; `iostat_end` is a normal exit from a read loop |
| `Rank mismatch in argument 'a' at (1) (rank-1 and scalar)` | an array was passed where a scalar is declared, or vice versa | check the dummy declaration and the actual argument |
| `Explicit interface required for 'f' at (1): assumed-shape argument` | the callee is not in a module and has no interface block | move it into a module |
| `Type mismatch in argument 'n' at (1); passed REAL(4) to INTEGER(4)` | argument kinds/types disagree with the interface | fix the actual argument, or the declaration |
| `Allocatable array 'a' at (1) must have a deferred shape` | `allocatable :: a(n)` — an allocatable needs `:` and is shaped by `allocate` | declare `a(:)`, allocate in the body |
| `undefined reference to 'foo_'` | link failure: the object is missing, in the wrong order, or the symbol name differs (C interop without `bind(C)`) | put the object/library after the caller; add `bind(C, name="foo")` |
| `Cannot open module file 'heat_grid.mod' for reading` | the `.mod` directory is not on the include path, or the module failed to compile | pass the same `-J`/`-I` dir to every compilation |
| `Error: Duplicate dummy argument 'x'` | the same name twice in a procedure's argument list | rename one; check a copy-pasted interface |

## Performance

The cost in Fortran is almost never arithmetic — it is memory traffic and the compiler's freedom to vectorise. Measure first with `perf stat` (cache misses, IPC) or `gprof`/`perf record` for the hot routine; a loop at 1 IPC with high LLC misses is a layout problem, not a floating-point problem. Always time the release build: `-O0` measurements rank the wrong functions.

Wins, in order of return:

1. **Fix the loop order.** Innermost over the first index. This alone is frequently a 10x win and requires no flags.
2. **Remove array temporaries.** `-Warray-temporaries`, then restructure the call or mark the dummy `contiguous`. Hidden copies in a hot loop are the second-biggest single cost.
3. **Make interfaces explicit and pass assumed-shape arrays.** Explicit interfaces let the compiler inline, check and vectorise; `external` procedures cannot be optimised across.
4. **`-O3 -march=native`.** Vectorisation and AVX-512 width. Verify numerics afterwards — `-march=native` changes FMA contraction, so the last digits move.
5. **Use BLAS/LAPACK for linear algebra.** `matmul` is not competitive with a tuned GEMM; `-fexternal-blas` routes `matmul` to it.
6. **Parallelise with OpenMP over independent iterations**, then check scaling rather than assuming it: memory-bound loops stop scaling at a few cores.
7. **Reuse allocations.** `move_alloc` or a module-level workspace instead of `allocate` inside the timestep loop; the allocator is not free at scale.
8. **Consider single precision or mixed precision** where the error analysis allows it — halving the bytes moved beats any instruction-level tuning on a memory-bound kernel.

The waste of time: **`-ffast-math` (or `-Ofast`) as a first performance step.** It changes association, assumes no NaNs, and can disable the compiler's own error checks; on a well-structured kernel it buys single-digit percent while destroying reproducibility and making NaN-based debugging impossible. Fix layout and temporaries first, and only enable fast-math for a specific kernel after a numerical comparison against the strict build.

## Security

- **Out-of-bounds writes from explicit-shape dummies.** A release build has no bounds checking, so `a(n+1)` corrupts adjacent memory. Fix: assumed-shape dummies, `-fcheck=bounds` in CI, and a sanitizer build (`-fsanitize=address`).
- **Integer overflow in size arithmetic.** `n*m*8` in a default `integer` (4 bytes) overflows and under-allocates, then the copy overruns. Fix: compute sizes in `int64` from `iso_fortran_env` and check against `huge()`.
- **Format-string injection.** Passing a user-supplied string as the `fmt=` of a `write` executes format descriptors, including repeat counts and `T`/`TL` positioning that can move the record pointer. Fix: never take `fmt` from input; use list-directed or a fixed format and pass data as arguments.
- **Uninitialised memory disclosure.** A buffer written partially and then sent over the wire leaks whatever was in the allocation. Fix: zero-init (`a = 0`) before filling, and `-finit-real=snan` in debug builds to catch it.
- **`execute_command_line` with a constructed string.** Shell metacharacters in a filename become commands. Fix: avoid it entirely, or validate against an allowlist and quote with a fixed, escaped builder.
- **C interop size and kind mismatch.** `iso_c_binding` `c_int` vs a C `long`, or `size_t` mapped to `integer(4)`, silently truncates and produces a short copy. Fix: `c_size_t`, `c_int64_t`, and a static assertion on `storage_size`.
- **`-ffast-math` in a validation path.** NaN/Inf sentinels and `x /= x` checks stop working, so corrupt input passes the guard. Fix: compile input validation and physics guards without fast-math.
- **Unvalidated array extents read from a file or header.** `allocate(a(n))` on an attacker-controlled `n` exhausts memory or overflows. Fix: bounds-check `n` against a documented maximum before allocating.

## Review checklist

1. `implicit none` present in every program unit, and every dummy argument has `intent`.
2. All procedures live in modules; no new `external`, `common`, `equivalence` or `entry`.
3. Numeric kinds come from `iso_fortran_env` or one shared kinds module — no `real*8`, no bare `real` in a numerical kernel.
4. Loop nests iterate the first array index innermost.
5. Every `open`, `read`, `write`, `allocate` and `deallocate` checks `iostat=`/`stat=` and handles the failure.
6. No local variable initialised in its declaration unless `save` semantics are intended and documented.
7. Arrays are assumed-shape (`a(:)`), and sizes are derived from the array rather than passed separately.
8. Development build with `-fcheck=all -ffpe-trap=... -finit-real=snan` passes, and CI runs it.
9. No array temporary in a hot loop (`-Warray-temporaries` clean), and `allocatable` used in place of `pointer` where possible.
10. Any OpenMP loop has `private`/`reduction` on every per-iteration variable, and the absence of cross-iteration dependencies is stated, not assumed.
11. Real comparisons use a tolerance; no `-ffast-math` on a path whose results are validated.
12. A known case is compared against an independent reference (NumPy, analytic solution, previous version) with the delta recorded.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://fortran-lang.org/learn/](https://fortran-lang.org/learn/)
