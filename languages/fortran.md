# Fortran

**एक नज़र में (हिंदी):** पहली high-level भाषा (1957) — और आज भी मौसम, भौतिकी और सुपरकंप्यूटर पर राज करती है।

| | |
|---|---|
| पहला रिलीज़ | 1957 (FORTRAN), modern standard Fortran 2023 — John Backus and team, IBM |
| Paradigm | Procedural, array-oriented; modules and coarrays in modern versions |
| Typing | Static, strong for numerics; implicit typing historically |
| Memory | Manual allocation with automatic arrays; no GC |
| File extension | `.f90, .f, .f03, .F90` |
| Current version | Fortran 2023 standard |
| TIOBE, Dec 2026 | 17 (0.95%) |

## 1. What it is and where it is used

Fortran is the oldest high-level language still in serious use, and it remains one of the fastest for numerical arrays. Modern Fortran (90 and later) has modules, derived types, array operations, coarrays for parallelism and interfaces to C.

**Used for:** weather and climate models, computational fluid dynamics, physics simulation, linear algebra libraries (BLAS, LAPACK), HPC codes that run for decades.

## 2. Syntax foundations

```fortran
module billing
  implicit none
  real, parameter :: gst = 0.18
contains
  real function total(amounts, statuses) result(res)
    real, intent(in) :: amounts(:)
    character(len=*), intent(in) :: statuses(:)
    integer :: i
    res = 0.0
    do i = 1, size(amounts)
      if (trim(statuses(i)) == 'cancelled') cycle
      res = res + amounts(i)
    end do
    res = res * (1.0 + gst)
  end function total
end module billing

program main
  use billing
  real :: a(2) = [1000.0, 500.0]
  character(len=9) :: s(2) = ['paid     ', 'cancelled']
  print '(A,F8.2)', 'Total: ', total(a, s)
end program main
```

Arrays start at 1 by default. `implicit none` is mandatory in new code. Column position mattered in FORTRAN 77, not in free-form `.f90` files. Array operations work without loops: `a = b * c` is elementwise.

## 3. Syntax highlighting — this language's tokens

How Fortran source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Fortran | Colour |
|---|---|---|
| Keyword | `module, real, program, contains` | #569CD6 blue / #C678DD purple |
| Control keyword | `if, do, cycle, return` | #C586C0 mauve / #C678DD purple |
| String | `'cancelled'` | #CE9178 orange / #98C379 green |
| Comment | `! note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `billing` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `res` | #9CDCFE light blue / #E06C75 red |
| Operator | `=>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: In fixed-form `.f` files, columns 1–6 and 7 have meaning, so highlighting looks odd; always write free-form `.f90`. `!` starts a comment.

## 4. Strengths

- Exceptional performance for numerical arrays, often beating C.
- Huge legacy investment in science and engineering.
- Modern versions have modules, OOP, coarrays and C interop.
- Simple syntax for the maths it was designed for.
- Mature, well-optimised compilers (gfortran, ifort, nvfortran).

## 5. Weaknesses and traps

- Weak for general software: strings, GUIs, networking, data structures.
- Very small talent pool and few new libraries.
- Old fixed-form code is painful to read.
- Implicit typing has caused decades of bugs.
- Tooling lags modern languages.

## 6. Common mistakes

- Omitting `implicit none` and letting `i` to `n` become integers implicitly.
- Off-by-one errors from 1-based indexing when porting from C.
- Assuming array copies are free — slicing can copy.
- Mixing precisions (`real` vs `real(8)`) and losing accuracy.
- Ignoring column rules in fixed-form files.

## 7. Best practices in 2026

- Use free-form `.f90`, `implicit none`, `intent(in/out)` and modules.
- Declare kinds explicitly: `real(dp)` with `iso_fortran_env`.
- Compile with bounds checking in development (`-fcheck=all`).
- Use BLAS/LAPACK instead of hand-written loops.
- Add tests with pFUnit; document units in comments.
- Wrap Fortran libraries for Python with f2py or a C interface.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Compilers | gfortran, ifx/ifort, nvfortran, flang |
| Build | CMake, Make, fpm |
| Libraries | BLAS, LAPACK, MPI, OpenMP |
| Testing | pFUnit, FRUIT |
| Interop | iso_c_binding, f2py |
| Packages | fpm registry, Spack |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Fortran idiom: array operations, modules and explicit kinds | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you run large numerical simulations on HPC hardware, or maintain scientific code that already exists.
- **Avoid when:** web services, GUIs, text processing, or any new general-purpose software.
- **Compared with:** faster than Python for numerics without extra work; less flexible than C++ or Julia; Julia is the modern challenger but Fortran code still runs the world's weather models.
