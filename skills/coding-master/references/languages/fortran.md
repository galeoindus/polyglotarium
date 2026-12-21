# Fortran

## Snapshot
Compiled, statically typed, column-major arrays, 1-based indexing, designed for numerical work. Modern Fortran (2008/2018) has modules, `allocatable`, `pure`/`elemental` procedures, coarrays and interfaces — very different from FORTRAN 77. Legacy code is everywhere in HPC and scientific computing.

## Commands
```bash
gfortran -std=f2018 -Wall -Wextra -fcheck=all -g -O2 prog.f90 -o prog
gfortran -O3 -march=native -ffast-math prog.f90     # only after verifying numerics
gfortran -fcheck=bounds,do,mem,pointer -g prog.f90  # runtime checks
gfortran -fsanitize=address,undefined prog.f90
gdb ./prog
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Column-major loop order | 10× slower than needed | innermost loop over the **first** index |
| Array bounds (1-based) | out of bounds silently or with `-fcheck` | always `-fcheck=bounds` in development |
| Implicit typing (`implicit none` missing) | a typo becomes a new variable | `implicit none` in every program unit |
| Assumed-shape vs explicit-size mismatch | wrong strides, garbage | use modules with explicit interfaces |
| `real` vs `real(8)`/`kind` confusion | precision loss | `use iso_fortran_env, only: real64` |
| Uninitialised variable | garbage, nondeterminism | initialise, `-finit-real=snan` |
| `allocatable` not deallocated | memory growth | `deallocate` on all paths, or rely on scope |
| Integer division | `1/2 == 0` | convert to real first |
| `save` semantics on a local array | unexpected persistence | explicit `save` or `parameter` |
| Old `common`/`equivalence` blocks | action at a distance | replace with modules |
| `goto` spaghetti in F77 code | unmaintainable | refactor incrementally with tests |

## Debugging
`-g -fcheck=all -ffpe-trap=invalid,zero,overflow` catches most numeric and array errors with a line number. `-fbacktrace` prints a stack on a crash. `gdb` works; `print arr(1:5)` inspects slices. `-Wall -Wextra` catches undeclared and unused entities. Compare against a reference implementation (numpy/MATLAB) for numerical disagreements — the bug is usually an index order or a precision assumption.

## Error decoder
`Fortran runtime error: Index 'N' of array 'a' outside of expected range` → a bound. `Error: Symbol 'x' at (1) has no IMPLICIT type` → `implicit none` plus a missing declaration. `Unclassifiable statement` → a syntax error, often a missing `&` continuation. `undefined reference to 'foo_'` → a name-mangling/link issue (usually a missing `bind(C)` or the wrong library order). Full table: `../core/error-message-decoder.md`.

## Performance
Compiler flags plus memory layout decide almost everything. Wins: correct loop order (column-major), contiguous `allocatable` arrays, avoid array temporaries (check with `-Warray-temporaries`), `-O3 -march=native`, OpenMP (`!$omp parallel do`) for independent iterations, BLAS/LAPACK for linear algebra instead of hand loops, and profile before adding `-ffast-math` (it changes numerics).

## Review checklist
1. `implicit none` in every program unit.
2. `use iso_fortran_env` kinds, not magic numbers.
3. Loop order matches column-major layout.
4. Development builds use `-fcheck=all -ffpe-trap=...` and pass.
5. All `allocatable` arrays deallocated or scoped.
6. Modules with explicit interfaces instead of `common`/`external`.
7. Numerical results checked against a reference for a known case.
8. OpenMP loops have no cross-iteration dependencies (verified, not assumed).
