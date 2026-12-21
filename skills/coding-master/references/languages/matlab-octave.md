# MATLAB / Octave

## Snapshot
Matrix-first, dynamically typed, 1-based indexing, copy-on-write, everything is a double array by default. Vectorised operations are the idiom; loops are slow but not forbidden. Octave is the free, mostly-compatible alternative — check which one the code targets (`isOctave`, or functions Octave lacks).

## Layout and commands
```matlab
% project layout
main.m            script
+folder/          package directory
function files    one function per file, filename == function name
tests/            matlab.unittest
```
```matlab
run('main.m')
matlab -batch "run_tests"            % headless CI
matlab.unittest.TestCase / runtests
checkcode('file.m')                  % static analysis (mlint)
profile on; ...; profile viewer      % profiler
dbstop if error; dbstop in file at 42
which -all func                      % which version is on the path
whos                                 % variable sizes and classes
```

## Idioms that matter
- Preallocate: `x = zeros(1, n)` before a loop; growing an array in a loop is O(n²).
- Vectorise with logical indexing (`x(x > 0)`), `.*`, `./`, `sum(..., 2)`.
- `end` for the last index; `numel`/`size(x, 1)`, never `length` for a matrix.
- Functions in their own files; `arguments` blocks for validation (R2019b+).
- `%` comments; `...` line continuation; `;` to suppress output.
- Handle NaN with `isnan`, not `== NaN` (which is false, always).
- `validateattributes`/`mustBe*` at function boundaries.
- Avoid `eval`; use function handles `@(x) ...` and `feval`.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Growing an array in a loop | very slow | preallocate |
| `==` with NaN | never true | `isnan` |
| Float equality | false | `abs(a-b) < tol`, `ismembertol` |
| `length` on a matrix | max dimension, wrong | `size`/`numel` |
| Logical index of the wrong orientation | wrong shape or error | `(:)`, `reshape` |
| `i`/`j` used as loop variables | imaginary unit shadowed | use `ii`/`jj` or `k` |
| Shadowing a builtin (`sum`, `max`) | mysterious wrong results | rename |
| Missing `end` in a nested function | confusing parse error | check the structure |
| `eval` on user input | security and speed | function handles |
| `clear all` in a script | wipes the environment | never in library code |
| Implicit expansion surprise (R2016b+) | silently broadcast arrays | explicit `bsxfun`-style intent, or size checks |
| Single vs double precision | precision loss | `double(x)` deliberately |

## Debugging
`dbstop if error` (or `dbstop if naninf`) then run — MATLAB drops you at the failing line with the workspace intact. `dbstop in file at line`, `dbstep`, `dbcont`, `dbquit`. `disp(size(x))` and `class(x)` before operating on anything. `profile on` / `profile viewer` for hotspots. In Octave: `keyboard`, `dbstop`, `debug_on_error(1)`.

## Error decoder
`Index exceeds the number of array elements` → off-by-one or an empty array. `Undefined function or variable 'x'` → not on the path, or a typo. `Matrix dimensions must agree` → a shape mismatch; print both sizes. `Not enough input arguments` → a call with too few args. `Subscript indices must either be real positive integers or logicals` → a 0 or a float index. Full table: `../core/error-message-decoder.md`.

## Performance
`profile` first. Wins: vectorise, preallocate, avoid `eval`, use built-in functions (they are compiled), avoid copies by writing functions that modify in place where the language allows, `sparse` for large sparse matrices, `parfor` for independent iterations (with the Parallel Computing Toolbox), preallocate cell arrays with `cell(n,1)`.

## Review checklist
1. Preallocation in every loop that grows an array.
2. No `== NaN`; no float equality without a tolerance.
3. `size`/`numel` instead of `length` on matrices.
4. No shadowed builtins; no `i`/`j` as loop counters.
5. `arguments`/`mustBe*` validation at function boundaries.
6. `checkcode` clean; no `eval` on external data.
7. Unit tests with `matlab.unittest` covering empty, NaN and single-element inputs.
8. Functions in files named after them; no `clear all` in library code.
