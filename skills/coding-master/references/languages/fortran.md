# Fortran

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, array-oriented, procedural; modules and full OO since F2003. Static, nominal typing with explicit numeric `kind` parameters |
| Runtime or VM | None — native code from gfortran, ifx/ifort, nvfortran, flang or nagfor. Coarrays need a runtime library; MPI is external |
| Package and build tool | `fpm` with `fpm.toml` (fortran-lang); CMake, Meson or plain Make for legacy trees |
| Current release | Fortran 2023 (ISO/IEC 1539-1:2023) is the current standard; compiler support is partial and lagging, so record the exact compiler and `-std=` you built with — check the current release |
| Test runner | `fpm test` — one program per file in `test/`; `test-drive` for assertions, `vegetables` for a fuller harness |
| Linter | `gfortran -Wall -Wextra -Wimplicit-interface -Wconversion-extra -Wsurprising`; `fortitude` for style rules |
| Formatter | `fprettify` or `findent` (both work on fixed and free form) |
| Debugger | `gdb` with `-g -O0` (gfortran emits array descriptors, so slices print); DDT or Linaro DDT for HPC |
| Profiler | `gprof` (`-pg`), `perf record`, Intel VTune, Nsight Systems, `scorep` for MPI/OpenMP tracing |
| Release cadence | The ISO standard moves every 5–8 years: F2008, F2018, then Fortran 2023 (ISO/IEC 1539-1:2023). Compilers lag the standard by years — check the current release |
| Where it is used | Numerical simulation, climate and weather models, computational chemistry, finite elements, CFD, and the kernels under BLAS, LAPACK, SciPy and NetCDF |
| Array storage | Column-major, 1-based by default, with a descriptor carrying bounds and strides for assumed-shape dummies |

## Snapshot

Fortran is statically typed but freely converting. `real(real32)` and `real(real64)` are distinct types, yet an expression mixing them promotes to the wider one without a word, and assigning a `real` to an `integer` is legal and truncates. Nothing warns unless you ask (`-Wconversion-extra`), which is why silent precision loss is the language's characteristic numerical bug.

Arrays are first-class, column-major and 1-based. Whole-array expressions (`a = b + c`, `sum(a, mask=a>0)`, `matmul`, `cshift`) are the normal mode, not a trick, and the compiler is expected to fuse them. A dummy declared `a(:)` carries its own bounds and strides in a descriptor, so `size(a)`, `lbound(a,1)` and `ubound(a,1)` are the correct way to learn an array's shape — never a separate `n` argument that can disagree.

There is no manual memory management in the normal path: `allocatable` arrays deallocate on scope exit, assignment to an allocatable reallocates, and `move_alloc` transfers an allocation without a copy. `pointer` exists, and it should be reserved for genuinely aliased data, recursive structures and C interop, because a pointer blocks the compiler's aliasing assumptions and can dangle.

The build product is native code plus module interface files (`.mod`), and the `.mod` directory has to be on the include path of every compilation that uses the module. Getting that wrong is the single most common build failure in a Fortran tree.

## History and versions

The lineage explains most of the language's surface area, because nothing is ever removed:

- 1957–1978 — FORTRAN for the IBM 704 (1957, Backus's team), FORTRAN 66 as the first standard, then FORTRAN 77 with `character`, block `if` and list-directed I/O.
- 1991 — Fortran 90, the big break: free form, `module`, `contains`, `allocatable`, array sections and whole-array expressions, derived types, `kind`, `recursion`, `do ... end do`, `select case`, `interface`.
- 2004 — Fortran 2003: type extension and polymorphism (`class(...)`, `select type`), type-bound procedures, `iso_c_binding` C interop, `ieee_arithmetic`, `move_alloc`, `newunit=`.
- 2010 — Fortran 2008: coarrays, `do concurrent`, `submodule`, `block`, `contiguous`, `error stop`, `norm2`.
- 2018 — Fortran 2018 (ISO/IEC 1539-1:2018): `select rank`, assumed-rank `a(..)`, `implicit none (type, external)`, events (`event post`, `event wait`), teams, better `error stop` with a stop code, `random_init`.
- 2023 — Fortran 2023 (ISO/IEC 1539-1:2023): `do concurrent` with `reduce`, `local` and `shared` clauses, `split`/`tokenize` string intrinsics, `selected_logical_kind`, conditional arguments, `typeof`/`classof`. Compiler support is partial — check your compiler's status page before using any of it.

Practically: gfortran 13 and later implement nearly all of F2018 with `-std=f2018`; `ifx` is the actively developed Intel compiler and `ifort` is in maintenance; `nvfortran` tracks F2003 plus CUDA Fortran. Say which compiler and standard you built with, because "Fortran" alone does not identify a language version.

## Language tour

A modern program is modules plus a thin `program`. Everything lives in a module so the compiler sees an explicit interface.

```fortran
module heat
  use, intrinsic :: iso_fortran_env, only: real64
  implicit none (type, external)
  private
  public :: grid_t, diffuse

  type :: grid_t
     real(real64), allocatable :: u(:,:)
     real(real64) :: dx = 0.0_real64
   contains
     procedure :: mean => grid_mean
  end type grid_t

contains

  pure function grid_mean(self) result(m)
    class(grid_t), intent(in) :: self
    real(real64) :: m
    m = sum(self%u) / real(size(self%u), real64)
  end function grid_mean

  subroutine diffuse(g, alpha, dt, steps)
    type(grid_t), intent(inout) :: g
    real(real64), intent(in) :: alpha, dt
    integer, intent(in) :: steps
    real(real64), allocatable :: uold(:,:)
    integer :: s, i, j

    allocate(uold, mold=g%u)
    associate (u => g%u, n => size(g%u,1), m => size(g%u,2))
      do s = 1, steps
         uold = u
         do j = 2, m-1
            do i = 2, n-1
               u(i,j) = uold(i,j) + alpha*dt/(g%dx**2) * &
                        (uold(i-1,j) + uold(i+1,j) + uold(i,j-1) + uold(i,j+1) &
                         - 4.0_real64*uold(i,j))
            end do
         end do
      end do
    end associate
  end subroutine diffuse

end module heat

program main
  use heat, only: grid_t, diffuse
  use, intrinsic :: iso_fortran_env, only: real64
  implicit none (type, external)
  type(grid_t) :: g
  integer :: stat

  allocate(g%u(64,64), stat=stat)
  if (stat /= 0) error stop "allocation failed"
  g%u = 0.0_real64
  g%u(1,:) = 100.0_real64
  g%dx = 1.0_real64/63.0_real64

  call diffuse(g, alpha=1.0e-3_real64, dt=0.5_real64, steps=100)
  print '(a,f10.4)', 'mean = ', g%mean()
end program main
```

The features that matter in that listing, and why:

- `implicit none (type, external)` is the F2018 form and is strictly stronger than `implicit none`: it also requires an explicit interface for every procedure called, so a mistyped subroutine name is a compile error rather than an undefined external symbol at link time.
- `real(real64)` from `iso_fortran_env` is the portable way to say "8 bytes". `real*8` is a nonstandard extension some compilers reject; `selected_real_kind(15,307)` belongs in one module, not scattered.
- `type ... contains procedure` gives you methods; `class(grid_t)` in the dummy makes it polymorphic. `select type (x => obj)` and `select rank` are the dispatch tools.
- `allocate(mold=...)` (F2003) copies shape, bounds and type from another array — the right way to make a workspace that matches.
- `associate` binds a name to an expression for the duration of a block; it is not a copy and it does not create a pointer.
- `error stop "message"` (F2008) terminates with a nonzero status and prints the message; use it only in a `program`, never in a library routine.
- `pure` on `grid_mean` is a promise of no side effects, which is what lets the compiler call it from a `do concurrent` and vectorise it.

The syntax that still surprises people: array sections are `a(:, 2)` and `a(2:n:2)`, the lower bound is 1 unless declared otherwise, `a(i,j)` is `i` contiguous, `%` is the component selector, and a `do` loop's variable is `integer` and must not be assigned inside the loop.

## Fortran 2023 support and how to check it

The standard and the compilers are two different facts, and reviews conflate them constantly. Fortran 2023 was published as ISO/IEC 1539-1:2023; no compiler implements all of it, several implement parts of it behind `-std=f2023`, and the only support matrix that stays true is the one you generate from your own toolchain.

Start by recording what you built with — this is F2008 and works everywhere:

```fortran
program build_info
  use, intrinsic :: iso_fortran_env, only: compiler_version, compiler_options
  implicit none
  print '(a)', compiler_version()
  print '(a)', compiler_options()
end program build_info
```

```bash
gfortran -std=f2018 build_info.f90 -o build_info && ./build_info
 # GNU Fortran (GCC) 13.2.0
 # -std=f2018
```

Then probe each feature you intend to use, one tiny program per feature, in CI. A feature probe fails to compile on a compiler that lacks it, which is exactly the signal you want and is worth more than any table:

```fortran
! probe_reduce.f90 - F2023 do concurrent with a reduction clause
program probe_reduce
  implicit none
  integer :: i, total
  total = 0
  do concurrent (i = 1:10) reduce(+:total)
     total = total + i
  end do
  if (total /= 55) error stop "reduce gave the wrong answer"
  print '(a,i0)', 'ok: ', total
end program probe_reduce
```

```bash
for f in probe_*.f90; do
  gfortran -std=f2023 -fsyntax-only "$f" && echo "PASS $f" || echo "FAIL $f"
done
```

The F2023 features most likely to matter, in the order people reach for them: `do concurrent` locality and reduction specs (`local`, `local_init`, `shared`, `reduce`), `typeof` and `classof` for declaring a variable of another's type, `split` and `tokenize` for string work, `selected_logical_kind`, conditional arguments (passing an `optional` dummy as an actual argument when it is absent), and the revised `system_clock`. Everything in F2018 — `select rank`, assumed-rank `a(..)`, `implicit none (type, external)`, events, teams, `random_init` — is the safer floor today.

Practical advice: write to F2018 with `-std=f2018` and let the compiler reject anything newer. It costs nothing, it is portable across gfortran, ifx, flang and nvfortran, and it stops a feature that only one compiler has from becoming a load-bearing part of your build. Reach for F2023 only where it removes real code — `do concurrent` reductions and `typeof` are the two that do.

For the current state of any given feature, the compiler's own status pages are the source: the gfortran manual lists what is implemented per standard, ifx ships release notes per version, and `flang-new` tracks the standard closely. Check those rather than a blog post, and re-check after every compiler upgrade.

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

The commonest misplacements:

1. A module in `app/` or defined in the same file as the `program`. Nothing else can `use` it, so every consumer re-declares the interface by hand — which is exactly the class of bug modules exist to prevent.
2. A file named `heat_kinds.f90` containing `module kinds`. `fpm` requires the file name to match the module name, and a mismatch produces a confusing "cannot find module" error.
3. Committing `build/` and the `.mod` files, which then go stale and shadow freshly compiled interfaces.

## Toolchain

```bash
 # create a project
fpm new heat-solver --lib        # library crate: src/, test/, fpm.toml
fpm new heat-run --app           # executable crate: app/main.f90

 # dependencies: edit fpm.toml, then
fpm build                        # resolves and builds [dependencies]
fpm search sparse                # needs the third-party fpm-search plugin on PATH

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

 # release build with a tuned BLAS
gfortran -std=f2018 -O3 -march=native -J build/mod -I build/mod \
  src/*.f90 app/main.f90 -o build/app -lopenblas -llapack

 # debug
gdb ./build/app

 # profile
gfortran -O2 -pg src/*.f90 app/main.f90 -o build/app && ./build/app && gprof ./build/app gmon.out
perf record -g ./build/app && perf report
```

An `fpm.toml` that carries the checks and the dependencies:

```toml
name = "heat-solver"
version = "0.1.0"
license = "MIT"

[build]
auto-executables = true
auto-tests = true
link = ["openblas", "lapack"]

[dependencies]
test-drive.git = "https://github.com/fortran-lang/test-drive"
stdlib.git = "https://github.com/fortran-lang/stdlib"

[fortran]
implicit-typing = false
implicit-external = false
source-form = "free"
```

`implicit-typing = false` and `implicit-external = false` are the two settings that make `fpm` compile as if `implicit none (type, external)` were in every file, which is the cheapest quality win available.

## Array semantics

Arrays are the language. Get the storage order wrong and everything else is decoration.

- **Column-major.** `a(i,j)` strides by 1 in `i`. The innermost loop must be over the first index, or every access is a cache line apart and the code runs 5–20x slower with identical results.
- **Sections are not copies, but they can become copies.** `a(:, 1)` is a strided view; passing it to a dummy that expects a contiguous array forces a temporary. `-Warray-temporaries` names every such copy.
- **Assumed-shape dummies carry bounds.** `real(real64), intent(in) :: a(:,:)` plus `size(a,1)` is self-describing; `a(n,m)` with a separately passed `n` is a promise the compiler cannot check and the caller can break.
- **Reductions and rearrangements**: `sum`, `product`, `maxval`, `minval`, `any`, `all`, `count`, `maxloc`, `minloc`, `dot_product`, `matmul`, `transpose`, `reshape`, `spread`, `pack`, `unpack`, `merge`, `cshift`, `eoshift`, `norm2`. Learn these before writing a loop; they are clearer and the compiler fuses them.

- **Whole-array operators** are elementwise with shape conformance (`a + b`, `sin(a)`, `a > 0`); `where (mask)` and `forall` do masked assignment, and `do concurrent` (F2008) is a loop the compiler may parallelise. **`move_alloc`** transfers an allocation without copying, which is how a big array is returned and how a buffer grows by doubling.

A shape trap worth memorising:

```fortran
real(real64) :: a(3,4), b(4,3)
b = reshape(a, [4,3])       ! element order preserved: b(1,1)=a(1,1), b(2,1)=a(2,1), ...
b = transpose(a)            ! logical transpose: b(i,j) = a(j,i)
```

`reshape` reads and writes in array element order (column-major), so it is *not* a transpose; `transpose` is. Confusing the two produces a matrix that looks plausible and is wrong.

## BLAS and LAPACK

Link a tuned BLAS (OpenBLAS `-lopenblas`, MKL `-qmkl`, BLIS, or Accelerate on macOS) and LAPACK on top (`-llapack`, often included). `matmul` is a language intrinsic with no blocking and no threading; a tuned GEMM beats it by 5–50x on large matrices. For anything bigger than a teaching example, call BLAS and LAPACK.

- gfortran can route `matmul` to the library: `-fexternal-blas -lopenblas`. That is the cheapest way to speed up existing code without touching it.
- **`info` is the only error channel** — `dgesv` returns `info > 0` for a singular matrix and `info < 0` for an illegal argument, so check it every time.
- **The interfaces are not in the standard.** You must declare them. An explicit `interface` block (or the `lapack`/`lapack95` module from a package) gives the compiler the argument types; a bare `external dgemm` gives it nothing and lets a wrong argument list link cleanly and corrupt memory.
- **Column-major means no transposes on the Fortran side.** BLAS was written for Fortran, so a Fortran array is already in the layout `dgemm` expects. Code ported from C usually has a `transa='T'` that should not be there.

A complete, checkable example — solve `A x = b` with `dgesv`:

```fortran
program solve_system
  use, intrinsic :: iso_fortran_env, only: real64
  implicit none (type, external)
  integer, parameter :: n = 3
  real(real64) :: a(n,n), b(n,1)
  integer :: ipiv(n), info

  interface
     subroutine dgesv(n, nrhs, a, lda, ipiv, b, ldb, info)
       import :: real64
       integer, intent(in) :: n, nrhs, lda, ldb
       real(real64), intent(inout) :: a(lda,*), b(ldb,*)
       integer, intent(out) :: ipiv(*), info
     end subroutine dgesv
  end interface

  ! column-major: the first three values are column 1
  a = reshape([4.0_real64, 1.0_real64, 2.0_real64, &
               1.0_real64, 3.0_real64, 0.0_real64, &
               2.0_real64, 0.0_real64, 5.0_real64], [n,n])
  b(:,1) = [7.0_real64, 4.0_real64, 7.0_real64]

  call dgesv(n, 1, a, n, ipiv, b, n, info)
  if (info /= 0) error stop "dgesv: singular matrix or bad argument"

  print '(a,3f8.4)', 'x = ', b(:,1)
end program solve_system
```

The answer is `x = (1, 1, 1)`. Build it with `gfortran -O2 solve.f90 -llapack -lblas -o solve`.

Which routine for which job:

| Task | Routine | Notes |
|---|---|---|
| Dense `A x = b` | `dgesv` | LU with partial pivoting; destroys `A` |
| Symmetric positive definite solve | `dposv` / `dpotrf` | Cholesky; half the work, more stable for SPD |
| Eigenvalues, Hermitian complex | `zheev` | The one to use for quantum-chemistry matrices |
| Matrix multiply | `dgemm` | `C = alpha*A*B + beta*C`, transposes as flags |

For a modern Fortran-native layer over these, `stdlib` (fortran-lang) has `stdlib_linalg` with `solve`, `eig`, `svd` and `lstsq` that already handle the interfaces and the `info` checks.

## Floating point and numerical accuracy

`real(real64)` is IEEE 754 binary64 with the usual 53-bit significand and 11-bit exponent, and the language exposes the constants you need to reason about it: `epsilon(x)` (the gap to 1.0), `tiny(x)`, `huge(x)`, `spacing(x)` (the ULP at `x`), `digits(x)`, `precision(x)`, `range(x)`, `nearest(x, s)` and `exponent(x)`. Write tolerances in those terms rather than as a hardcoded `1.0e-6`, which is meaningless for a value of 1.0e9.

```fortran
pure logical function close_enough(a, b, ulps) result(ok)
  use, intrinsic :: iso_fortran_env, only: real64
  real(real64), intent(in) :: a, b
  integer, intent(in), optional :: ulps
  real(real64) :: tol
  integer :: k
  k = 8; if (present(ulps)) k = ulps
  tol = real(k, real64) * max(spacing(abs(a)), spacing(abs(b)))
  ok = abs(a - b) <= tol
end function close_enough
```

Catastrophic cancellation is the bug this catches: subtracting two nearly equal numbers keeps the absolute error and destroys the relative one. Summing a million small terms in a long double-ish loop is the other classic — the running sum stops growing once it is larger than the next term by more than the significand can represent, and the rest of the input silently vanishes.

`sum(a)` is not compensated, so a large array of mixed magnitudes loses low-order bits. When the answer is a total that has to reconcile, sum with compensation:

```fortran
pure function neumaier_sum(a) result(s)
  use, intrinsic :: iso_fortran_env, only: real64
  real(real64), intent(in) :: a(:)
  real(real64) :: s, c, t
  integer :: i
  s = 0.0_real64; c = 0.0_real64
  do i = 1, size(a)
     t = s + a(i)
     if (abs(s) >= abs(a(i))) then
        c = c + ((s - t) + a(i))
     else
        c = c + ((a(i) - t) + s)
     end if
     s = t
  end do
  s = s + c
end function neumaier_sum
```

Neumaier's variant handles a term larger than the running sum, which plain Kahan does not. It costs about four extra flops per element and it is the difference between a total that reconciles and one that does not.

NaN and infinity are detectable, and the detection is worth having:

```fortran
use, intrinsic :: ieee_arithmetic, only: ieee_is_finite, ieee_is_nan, &
     ieee_value, ieee_quiet_nan, ieee_get_rounding_mode, ieee_round_type
```

- `ieee_is_nan(x)` is the portable test; `x /= x` also works and is optimised away under `-ffast-math`, which is precisely the trap.
- `-finit-real=snan` fills uninitialised reals with a *signalling* NaN, so under `-ffpe-trap=invalid` the first use traps with a line number instead of propagating a quiet NaN through a hundred iterations. `-finit-real=nan` gives a quiet one and does not trap; use `snan` in development.
- `-ffpe-trap=invalid,zero,overflow` turns the three arithmetic faults into a runtime error with a backtrace. Do not add `underflow` unless you enjoy stopping on denormals.
- `real128` on x86-64 is real quad precision via libquadmath: correct, roughly 10–50x slower per operation, and not vectorised. Use it to validate a `real64` kernel, not to ship one.

Reproducibility is a separate axis from accuracy. `-O3 -march=native` allows FMA contraction, so `a*b+c` becomes one fused operation with a single rounding instead of two — a *better* answer that differs in the last bits from the scalar build. `-ffp-contract=off` pins it, `-fno-fast-math` keeps association and NaN semantics intact, and either is worth setting when two builds have to agree bit for bit. `-ffast-math` gives up all of that for single-digit percent, and it also silently disables the compiler's own `ieee_*` handling.

The three questions to ask of any numerical kernel in review: what is the condition number of this operation, what happens on the first NaN, and what is the reference the test compares against.

## Idioms that matter

- **`implicit none (type, external)` in every unit** — without it a mistyped name is not an error: it becomes a new `real` initialised to zero, and the wrong answer is silent.
- **Use `newunit=` for file units** — a hard-coded unit 10 collides with the library that also chose 10; `newunit=` is negative and can never clash.
- **Declare kinds once, in a module, from `iso_fortran_env`** — `use iso_fortran_env, only: real64, int32`. `real*8` is a nonstandard extension that some compilers reject, and `selected_real_kind(15, 307)` belongs in one place, not scattered.
- **Put every procedure in a module, never `external`** — a module gives the compiler an explicit interface, which is mandatory for assumed-shape arrays, optional arguments and keyword calls, and which is what makes an argument mismatch a compile error.
- **Take arrays as assumed-shape `a(:)`, derive the size from the array** — `size(a)`, `lbound(a,1)`, `ubound(a,1)` instead of a separate `n` dummy that can disagree with reality.
- **First index innermost in every loop** — `a(i,j)` is contiguous in `i`. Reversing the order turns a streaming access into one cache line per element.
- **Prefer `allocatable` to `pointer`** — allocatable arrays deallocate automatically, cannot alias, and keep the compiler free to vectorise; `pointer` blocks optimisation and can dangle.
- **Declare `intent(in|out|inout)` on every dummy argument** — it documents the contract, turns an accidental write to an input into a compile error, and lets the compiler pass by reference safely.
- **Check `iostat=` and `stat=` everywhere** — Fortran has no exceptions. An unchecked `open` or `read` either aborts the program or leaves the target variable holding its previous value.
- **Never initialise a local in its declaration unless you want it `save`d** — `integer :: count = 0` gives the variable static storage and it keeps its value between calls. That is the single most common source of order-dependent test failures.
- **Compare reals with a tolerance, and never under `-ffast-math`** — `abs(a-b) <= tol*max(abs(a),abs(b))`; fast-math assumes no NaNs and reassociates freely, so both the comparison and your NaN sentinels stop working.
- **Use `pure` and `elemental` liberally** — purity forbids side effects, which is what lets the compiler parallelise, vectorise and reorder calls to your function.

## Common tasks, with code

Reading a numeric file where the format is not trusted:

```fortran
subroutine read_series(path, values, ios)
  use, intrinsic :: iso_fortran_env, only: real64, iostat_end
  implicit none (type, external)
  character(*), intent(in) :: path
  real(real64), allocatable, intent(out) :: values(:)
  integer, intent(out) :: ios
  integer :: u, n, i, stat
  character(len=256) :: line

  open(newunit=u, file=path, status='old', action='read', iostat=ios)
  if (ios /= 0) return

  n = 0
  do
     read(u, '(a)', iostat=ios) line
     if (ios /= 0) exit          ! iostat_end is the normal exit
     if (len_trim(line) == 0) cycle
     n = n + 1
  end do
  if (ios /= iostat_end) then
     close(u)
     return                       ! a real read error, not end of file
  end if

  allocate(values(n), stat=stat)
  if (stat /= 0) then
     ios = stat; close(u); return
  end if

  rewind(u)
  do i = 1, n
     read(u, *, iostat=ios) values(i)
     if (ios /= 0) exit
  end do
  close(u)
end subroutine read_series
```

Two passes is deliberate: the first counts records, the second parses them. Reading into a `character` buffer first means a malformed record is a handled `iostat` rather than a runtime abort, and `iostat_end` is distinguished from a genuine error — the distinction people forget.

Growing an array by doubling uses `move_alloc` rather than a copy: allocate a `tmp` of `max(need, 2*size(buf))`, copy the old contents into the front, `call move_alloc(tmp, buf)`. Reallocating with `a = [a, x]` inside a loop is quadratic and is the single most common performance defect in student Fortran.

Calling C is the `iso_c_binding` chapter:

```fortran
module c_glue
  use, intrinsic :: iso_c_binding, only: c_double, c_int, c_ptr, c_f_pointer, c_loc, c_null_ptr
  implicit none (type, external)
  interface
     function c_hypot(a, b) bind(C, name="hypot") result(r)
       import :: c_double
       real(c_double), value :: a, b
       real(c_double) :: r
     end function c_hypot
  end interface
end module c_glue
```

`value` is what makes the argument pass by value like C; without it the C function receives a pointer and the call is silently wrong.

The before/after of the same loop, which is the highest-return change in the language:

```fortran
! before: i innermost over the second index - every access a cache line apart
do j = 1, m
   do i = 1, n
      b(j,i) = a(j,i) * 2.0_real64
   end do
end do

! after: j innermost over the first index - streaming, and vectorisable
do i = 1, n
   do j = 1, m
      b(j,i) = a(j,i) * 2.0_real64
   end do
end do
```

Identical results, often 5–20x apart in time, and the second version is the one the compiler can turn into a vector move. The whole-array form `b = a * 2.0_real64` expresses the same thing and leaves the loop order to the compiler, which is why it is the form to prefer when the operation is elementwise.

## Testing and CI

`fpm test` runs every program in `test/`; a nonzero exit status is a failure, so `error stop` is the assertion primitive.

`test-drive` gives you named cases and a summary instead of one process per assertion:

```fortran
program tester
  use testdrive, only: new_unittest, unittest_type, error_type, check, run_testsuite
  use heat, only: grid_t
  use, intrinsic :: iso_fortran_env, only: real64
  implicit none (type, external)
  type(unittest_type), allocatable :: tests(:)
  type(error_type), allocatable :: error

  tests = [new_unittest("mean of a filled grid", test_mean), &
           new_unittest("empty grid is rejected", test_empty)]
  call run_testsuite(tests)
contains
  subroutine test_mean(error)
    type(error_type), allocatable, intent(out) :: error
    type(grid_t) :: g
    allocate(g%u(2,2)); g%u = 2.0_real64
    call check(error, abs(g%mean() - 2.0_real64) < 1.0e-12_real64, "mean")
  end subroutine test_mean
  subroutine test_empty(error)
    type(error_type), allocatable, intent(out) :: error
    type(grid_t) :: g
    call check(error, .not. allocated(g%u), "unallocated")
  end subroutine test_empty
end program tester
```

A CI sequence that fails in the right order:

```bash
fpm build
fpm test
gfortran -std=f2018 -fsyntax-only -Wall -Wextra -Wimplicit-interface -Wsurprising src/*.f90
fpm run --profile release
```

And the debug build in a second job, because it catches different bugs:

```bash
gfortran -std=f2018 -g -O0 -fcheck=all -ffpe-trap=invalid,zero,overflow \
  -finit-real=snan -fbacktrace -J build/mod -I build/mod src/*.f90 app/main.f90 -o build/app-debug
./build/app-debug
```

Keep a small reference case — an analytic solution, a NumPy script, or the previous release's output — and compare with a recorded tolerance. Numerical code without a reference case is code whose correctness nobody can state.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Loop nest in the wrong order | correct but 5–20x too slow; flat scaling with problem size | innermost loop over the first array index |
| No `implicit none` | a typo silently becomes a zero-valued `real`; result subtly wrong | `implicit none (type, external)` in every unit |
| Local variable initialised in its declaration | value persists between calls; tests pass alone, fail in a suite | assign at the top of the executable part, or use `parameter` |
| Uninitialised local | garbage that changes between runs and between `-O0` and `-O3` | `-finit-real=snan -finit-integer=-999999` in development builds |
| Default-kind `real` where 8 bytes was meant | precision loss that only shows after many iterations | `use iso_fortran_env, only: real64` and declare the kind |
| Explicit-shape dummy `a(n)` with a wrong `n` | reads/writes past the caller's array; no check in a release build | assumed-shape `a(:)` plus `size(a)`; `-fcheck=bounds` in development |
| Array temporary from a strided or non-contiguous section | hidden copy per call, memory traffic doubles | `-Warray-temporaries`, then make the dummy `contiguous` or copy once outside the loop |
| Missing `iostat=` on `open`/`read`/`write` | run aborts on a missing file, or reads a stale value and continues | test `ios` and branch; `iomsg=` for the text |
| OpenMP loop sharing a scratch variable | results differ run to run with thread count | `private(...)` on every per-iteration temporary; `reduction` for accumulators |
| Format or list-directed read mismatch | `Bad value during integer read`, or a read that stops at the first separator | read into a character buffer, then parse with `iostat`; check the `format` |
| `stop` called inside a library routine | kills the host program, no cleanup, no return code to the caller | return a status argument; `error stop` only in the top-level program |
| Unchecked `info` from a LAPACK call | a singular matrix silently produces `NaN`s and the run continues | `if (info /= 0)` and handle it at the call site |

## Debugging

Attach with `gdb ./build/app` after compiling with `-g -O0`; `-O2` reorders and inlines, so variables read as `optimized out`. For an MPI job, `mpirun -n 4 xterm -e gdb ./app`, or `gdb -p` on the pid of the rank that hangs.

A Fortran stack trace from `-fbacktrace` gives you the call chain, the source line, and — for array errors — the offending index and the declared bounds. Read it bottom-up: the innermost frame is where the check fired, but the bug is usually the frame that supplied the argument. An `undefined reference to 'foo_'` is a link problem, not a runtime one: the trailing underscore is the compiler's name mangling.

- `-fcheck=all -ffpe-trap=invalid,zero,overflow -fbacktrace` on every development build. This converts silent out-of-bounds and NaN propagation into a line number.
- `gdb`: `break heat_grid.f90:57`, `run`, `print a(1:5)`, `print size(a)`, `info locals`, `bt full`. gfortran emits array descriptors, so slices and `size()` work in the debugger.
- For a wrong number, print the intermediate at the suspect line and compare against a NumPy or MATLAB reference of the same formula — the disagreement is almost always index order, a 1-vs-0 base, or a precision assumption.
- For a hang, `gdb -p` then `thread apply all bt`: an OpenMP hang shows every thread parked inside the runtime barrier, which means one iteration diverged.

A session on a wrong number, in the order that finds it fastest:

```text
$ gfortran -std=f2018 -g -O0 -fcheck=all -ffpe-trap=invalid,zero,overflow \
    -fbacktrace -J build/mod -I build/mod src/*.f90 app/main.f90 -o build/app-debug
$ ./build/app-debug
At line 57 of file src/heat_grid.f90
Fortran runtime error: Index '65' of array 'u' outside of expected range (64)
```

That is `-fcheck=bounds` doing its job: a line number, the offending index and the declared extent. In `gdb` on the same build:

```text
(gdb) break heat_grid.f90:57
(gdb) run
(gdb) print size(u)
$1 = 64
(gdb) print u(1:5,1)
$2 = (0, 0, 0, 0, 0)
(gdb) info locals
(gdb) bt full
```

gfortran emits the array descriptor, so `size(u)` and a slice both work in the debugger, which they do not in C without extra work. `bt full` then names the frame that *supplied* the bad bound — and it is nearly always the caller, not the line where the check fired.

`-Warray-temporaries` names every hidden copy, and `-finit-real=snan` makes an uninitialised value announce itself as `NaN` instead of hiding as 0.0. Three tells identify the usual culprit: a value that is exactly 0.0 where a computed number should be (implicit typing or integer division); a result that changes with `-O0` vs `-O3` but is stable within one build (uninitialised memory or a race); a run that is correct at `n=100` and wrong at `n=1000` (bounds, a fixed-size scratch array, or a stack limit).

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Symbol 'x' at (1) has no IMPLICIT type` | `implicit none` is on and `x` was never declared — often a typo | declare it, or fix the spelling |
| `Unclassifiable statement at (1)` | syntax the parser cannot place; usually a missing `&` on a continued line or a statement outside a procedure | check the continuation `&` at both ends of the line break |
| `Fortran runtime error: Index '11' of array 'a' outside of expected range (10)` | a real out-of-bounds access, caught by `-fcheck=bounds` | fix the index; check the loop bound and the array's declared extent |
| `Fortran runtime error: Floating point exception` | `-ffpe-trap` caught a divide by zero, invalid operation or overflow | find the zero denominator; check the expression, not the flag |
| `Fortran runtime error: Bad value during integer read` | the input stream held something that is not an integer for that field | read as character and parse; check the record format |
| `Explicit interface required for 'f' at (1): assumed-shape argument` | the callee is not in a module and has no interface block | move it into a module |
| `undefined reference to 'foo_'` | link failure: the object is missing, in the wrong order, or the symbol name differs (C interop without `bind(C)`) | put the object/library after the caller; add `bind(C, name="foo")` |
| `Cannot open module file 'heat_grid.mod' for reading` | the `.mod` directory is not on the include path, or the module failed to compile | pass the same `-J`/`-I` dir to every compilation |

## Performance

The cost in Fortran is almost never arithmetic — it is memory traffic and the compiler's freedom to vectorise. Measure first with `perf stat` (cache misses, IPC) or `gprof`/`perf record` for the hot routine; a loop at 1 IPC with high LLC misses is a layout problem, not a floating-point problem. Always time the release build: `-O0` measurements rank the wrong functions.

Wins, in order of return:

1. **Fix the loop order.** Innermost over the first index. This alone is frequently a 10x win and requires no flags.
2. **Remove array temporaries.** `-Warray-temporaries`, then restructure the call or mark the dummy `contiguous`. Hidden copies in a hot loop are the second-biggest single cost.
3. **Make interfaces explicit and pass assumed-shape arrays.** Explicit interfaces let the compiler inline, check and vectorise; `external` procedures cannot be optimised across.
4. **Use BLAS/LAPACK for linear algebra.** `matmul` is not competitive with a tuned GEMM; `-fexternal-blas` routes `matmul` to it, and an explicit `dgemm` call is better still.
5. **`-O3 -march=native`.** Vectorisation and AVX-512 width. Verify numerics afterwards — `-march=native` changes FMA contraction, so the last digits move.
6. **Parallelise with OpenMP over independent iterations**, then check scaling rather than assuming it: memory-bound loops stop scaling at a few cores.

The waste of time: **`-ffast-math` (or `-Ofast`) as a first performance step.** It changes association, assumes no NaNs, and can disable the compiler's own error checks; on a well-structured kernel it buys single-digit percent while destroying reproducibility and making NaN-based debugging impossible. Fix layout and temporaries first, and only enable fast-math for a specific kernel after a numerical comparison against the strict build.

## Parallelism: OpenMP, coarrays and do concurrent

Three mechanisms, three different problems. Pick by whether the parallel unit is a loop, an image, or a process on another machine.

**OpenMP** is the pragmatic one for a shared-memory loop:

```fortran
subroutine dot_omp(a, b, s)
  use, intrinsic :: iso_fortran_env, only: real64
  implicit none (type, external)
  real(real64), intent(in)  :: a(:), b(:)
  real(real64), intent(out) :: s
  integer :: i

  s = 0.0_real64
  !$omp parallel do default(none) shared(a, b) reduction(+:s)
  do i = 1, size(a)
     s = s + a(i) * b(i)
  end do
  !$omp end parallel do
end subroutine dot_omp
```

Build with `-fopenmp`, control with `OMP_NUM_THREADS`. Three rules that catch nearly every OpenMP bug in Fortran: `default(none)` forces you to classify every variable, so a forgotten `private` becomes a compile error rather than a wrong answer; the loop variable is automatically private, so listing it is noise; and any scratch array or temporary index inside the loop body **must** be in `private(...)` or two threads write the same slot and the answer changes with the thread count.

Reductions are not reproducible: the order of combination depends on the schedule, so `s` differs in the last bits between runs and between core counts. That is fine for physics and fatal for a regression test that compares bit for bit — pin `OMP_NUM_THREADS=1` in the reference test, or compare with a tolerance.

The other performance realities: memory-bound loops stop scaling at a few cores, so measure before adding threads; first-touch decides which NUMA node owns the pages, so initialise an array in parallel if it will be read in parallel; and two threads writing adjacent elements of the same cache line (false sharing) can cost more than the parallelism gains.

**Coarrays** put the parallel unit in the language. `-fcoarray=single` compiles them as one image; `-fcoarray=lib` with OpenCoarrays and MPI gives you real images, run with `cafrun -n 4 ./app`.

```fortran
program co_sum
  implicit none
  integer :: i, me, n
  integer :: partial[*]

  me = this_image(); n = num_images()
  partial = me * 10
  sync all                                    ! everyone has written partial
  if (me == 1) then
     do i = 1, n
        print '(a,i0,a,i0)', 'image ', i, ' contributed ', partial[i]
     end do
  end if
  sync all
end program co_sum
```

`sync all` is a barrier, `sync images([...])` is a pairwise one, `critical` is a global lock, and `error stop` on any image terminates the whole job. Coarrays are elegant for halo exchange and awkward for anything with irregular communication — the moment you need a gather, you are writing MPI with worse error messages. Most production HPC code stays on MPI through the `mpi_f08` module, which gives explicit interfaces for every routine.

**`do concurrent`** is a promise, not a directive: you assert that iterations are independent and the compiler may do what it likes. F2023 adds `local`, `local_init`, `shared` and `reduce` so the promise can be made precisely. Support is uneven — several compilers currently treat it as a hint and generate serial code — so measure rather than assume, and never put an impure procedure call inside one.

**GPU offload** is a fourth door: `nvfortran -acc` with `!$acc parallel loop` and `!$acc data copyin(a) copyout(c)`, or OpenMP target directives on the compilers that support them. The data movement is the whole problem; a kernel that is 10x faster on the device loses to the copy if the array crosses the bus on every call.

## Interop and FFI

`iso_c_binding` (F2003) is the standard door to C and it is the only one worth using.

- `bind(C, name="foo")` on an interface block or a procedure gives the exact C symbol; without it gfortran appends an underscore (`foo_`) and the link fails or, worse, binds to the wrong thing.
- `use iso_c_binding` for the kinds: `c_int`, `c_double`, `c_size_t`, `c_int64_t`, `c_char`, `c_bool`, `c_ptr`, `c_funptr`.
- `value` on a dummy makes it pass by value, which is what a C prototype means. Omitting it is the classic silent bug: C reads the argument as a pointer.
- `character(kind=c_char)` arrays are not C strings; a C string is NUL-terminated and a Fortran character has a length. Either pass `c_char` arrays with an explicit NUL or use `c_null_char` and a helper.
- `c_loc(a)` / `c_f_pointer(p, f, [n])` convert between Fortran arrays and `c_ptr`. `c_loc` requires a `target` or `pointer` array, contiguous, and interoperable.
- Callbacks: a `bind(C)` procedure with `type(c_funptr), value` lets C hold a pointer to a Fortran procedure; the Fortran side must be `bind(C)` too, or the call crashes.

The reverse direction — C calling Fortran — needs the Fortran procedure to be `bind(C)` and to take only interoperable arguments. `gfortran -fc-prototypes-external` prints C prototypes for your externals, which is the fastest way to check a header by hand.

## Security

- **Out-of-bounds writes from explicit-shape dummies.** A release build has no bounds checking, so `a(n+1)` corrupts adjacent memory. Fix: assumed-shape dummies, `-fcheck=bounds` in CI, and a sanitizer build (`-fsanitize=address`).
- **Integer overflow in size arithmetic.** `n*m*8` in a default `integer` (4 bytes) overflows and under-allocates, then the copy overruns. Fix: compute sizes in `int64` from `iso_fortran_env` and check against `huge()`.
- **Format-string injection.** Passing a user-supplied string as the `fmt=` of a `write` executes format descriptors, including repeat counts and `T`/`TL` positioning that can move the record pointer. Fix: never take `fmt` from input; use list-directed or a fixed format and pass data as arguments.
- **`execute_command_line` with a constructed string.** Shell metacharacters in a filename become commands. Fix: avoid it entirely, or validate against an allowlist and quote with a fixed, escaped builder.
- **C interop size and kind mismatch.** `iso_c_binding` `c_int` versus a C `long`, or `size_t` mapped to `integer(4)`, silently truncates and produces a short copy. Fix: `c_size_t`, `c_int64_t`, and a static assertion on `storage_size`.
- **`-ffast-math` in a validation path.** NaN/Inf sentinels and `x /= x` checks stop working, so corrupt input passes the guard. Fix: compile input validation and physics guards without fast-math.
- **Unvalidated array extents read from a file or header.** `allocate(a(n))` on an attacker-controlled `n` exhausts memory or overflows. Fix: bounds-check `n` against a documented maximum before allocating.

## Style and conventions

- Free form, `.f90` extension, lowercase keywords, `end do` / `end if` / `end subroutine name` rather than bare `end`. Three-space indent is the `fprettify` default and the de facto standard in fortran-lang projects; 100 columns, with `&` at both ends of a continuation.
- `implicit none (type, external)` in every program unit, no exceptions. It is two lines shorter than debugging a typo that became a zero-valued `real`.
- Every module is `private` by default with an explicit `public ::` list. A module's public surface is its API, and `use heat` pulling in forty private helpers is a namespace you did not agree to.
- Names: `snake_case` for modules and procedures, `CamelCase` ending in `_t` for derived types (`grid_t`, `SolverConfig_t` is the outlier — pick one and stop). Files are named after the module they contain, which `fpm` requires and hand-written makefiles should too.
- Literal kinds are suffixes: `1.0_real64`, `0_int32`, `100_int64`. A bare `1.0` is default `real`, which is 4 bytes on every compiler you will meet and is the language's most expensive silent assumption.
- `intent(in|out|inout)` on every dummy, and `result(...)` on any function whose name would otherwise shadow a local.
- Units go in the variable name — `temp_k`, `dt_s`, `mass_kg`, `count` — because the language cannot express them and the reviewer cannot guess them.
- No `common`, `equivalence`, `entry`, `goto`, arithmetic `if`, `pause`, or `data` in new code. They are legal, they are in every codebase from 1985, and none of them can be checked by the compiler.
- `error stop` only in a `program`. A library routine returns a status argument; killing the host program from inside a solver is how a batch job loses six hours of work.
- Prefer `write(*, '(a,f10.4)')` over list-directed `print *` for anything that is logged or parsed. List-directed output changes with the compiler's default width.
- Document with `!>` doxygen comments above each public procedure; FORD turns them into a site, and a numerical routine with no stated units and no stated tolerance is a routine nobody can validate.

## Review checklist

1. `implicit none` present in every program unit, every dummy argument has `intent`, and all procedures live in modules (no new `external`, `common`, `equivalence` or `entry`).
2. Numeric kinds come from `iso_fortran_env` or one shared kinds module — no `real*8`, no bare `real` in a numerical kernel.
3. Loop nests iterate the first array index innermost.
4. Every `open`, `read`, `write`, `allocate` and `deallocate` checks `iostat=`/`stat=` and handles the failure.
5. No local variable initialised in its declaration unless `save` semantics are intended and documented.
6. Arrays are assumed-shape (`a(:)`), and sizes are derived from the array rather than passed separately.
7. Development build with `-fcheck=all -ffpe-trap=... -finit-real=snan` passes, and CI runs it.
8. No array temporary in a hot loop (`-Warray-temporaries` clean), and `allocatable` used in place of `pointer` where possible.
9. Any OpenMP loop has `private`/`reduction` on every per-iteration variable, and the absence of cross-iteration dependencies is stated, not assumed.
10. Real comparisons use a tolerance; no `-ffast-math` on a path whose results are validated.
11. Every BLAS/LAPACK call has an explicit interface and its `info` checked, and a known case is compared against an independent reference (NumPy, analytic solution, previous version) with the delta recorded.
12. The build states the compiler and the standard it targets (`gfortran 13 -std=f2018`), because "Fortran" alone names no language.

## Primary sources and version checks

Record the compiler, not just the standard. `gfortran --version`, `ifx --version` and the `compiler_version()` call above are the only way to know what a given build will accept, and the gfortran manual's per-standard status list is the honest answer to "is this feature available" — more honest than any summary table, including the one in this file. J3 and WG5 publish the standards documents and the interpretation requests that clarify them, which is what you need when a compiler and your reading of the standard disagree. For the numerical libraries, the Netlib reference pages name every argument and every `info` code, and they are more reliable than a wrapper's documentation.

- [Fortran-lang learn pages](https://fortran-lang.org/learn/)
- [Fortran-lang standard library (stdlib)](https://stdlib.fortran-lang.org/)
- [fpm, the Fortran package manager](https://fpm.fortran-lang.org/)
- [gfortran manual](https://gcc.gnu.org/onlinedocs/gfortran/)
- [GCC Fortran project page](https://gcc.gnu.org/fortran/)
- [J3, the US Fortran standards committee](https://j3-fortran.org/)
- [WG5, the ISO Fortran working group](https://wg5-fortran.org/)
