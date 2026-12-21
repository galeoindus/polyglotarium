# MATLAB / Octave

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative matrix-oriented with optional OOP (`classdef`); dynamically typed, every value is an ndarray, default class `double` |
| Runtime or VM | MATLAB Execution Engine (JIT, R2015b+) — proprietary; Octave is a tree-walking interpreter with an experimental LLVM JIT that is off by default |
| Package and build tool | Toolboxes, `+pkg` package folders, MATLAB Projects; `matlab.addons.toolbox.packageToolbox`; Octave: `pkg install -forge` |
| Test runner | `matlab.unittest` — `runtests`, `matlab -batch` in CI; Octave: `%!test` blocks run by `test("file.m")` |
| Linter | `checkcode` (Code Analyzer / mlint); no Octave equivalent |
| Formatter | No CLI formatter; MATLAB Editor smart indent (`Ctrl+I`) is the only shipped option |
| Debugger | `dbstop`, `dbstep`, `dbcont`, `dbquit`, editor breakpoints; Octave adds `keyboard`, `debug_on_error` |
| Profiler | `profile on` / `profile viewer` / `profile report`; Octave `profile on` + `profshow` |

## Snapshot

MATLAB is a matrix-first language: there are no scalars, only 1x1 arrays, so `x = 5` is a double array and every arithmetic operator has a matrix meaning (`*` is matrix multiply, `.*` is elementwise) — the single most important fact about the language. Indexing is 1-based and column-major, storage is a flat column-ordered buffer, and assignment uses copy-on-write with copy elision inside functions, so passing a large array is cheap but modifying one in a loop that grows it is not. There are two string representations: `char` arrays (a 1xN row of characters, so `'abc' == 'abd'` compares elementwise) and `string` arrays (R2016b+, one object per element, compared with `==` correctly) — mixing them is a steady source of bugs. Since R2016b arrays also broadcast on singleton dimensions (implicit expansion), which replaces `bsxfun` and silently permits shape mismatches that used to error. Whether a function stays JIT-compiled matters as much as the algorithm: `eval`, `evalin`, `assignin`, `load`, and `clear` inside a function force the interpreter to abandon compilation for the rest of it, so the same loop can be an order of magnitude slower in a library than in a script. Concurrency is explicit and toolbox-gated: `parfor`, `parfeval`, and `backgroundPool` in MATLAB, `parcellfun` in Octave's `parallel` package. Code runs interpreted-with-JIT through the desktop, `matlab -batch` for headless runs, or compiled by MATLAB Compiler / Embedded Coder; it is used today for signal and image processing, control design and Simulink model-based development, communications, and the research prototypes that precede them.

## Project structure

```
project/
  startup.m              path and preference setup, run once per session
  +mypkg/                package folder: functions are mypkg.foo(), no addpath needed
  +mypkg/private/        helpers visible only to functions in +mypkg
  src/                   loose .m functions, one per file, filename == function name
  tests/                 matlab.unittest classes, one tThing.m per unit under test
  data/                  .mat and .csv fixtures loaded by tests, never edited by tests
  out/                   generated figures and reports, git-ignored
  resources/project/     MATLAB Project metadata (.prj, path and startup config)
  +mypkg/resources/      toolbox resources: icons, templates, default configuration files
  build/                 generated artefacts: compiled executables, packaged toolboxes
  buildfile.m            task-based build/CI entry point, run with `buildtool`
```

Beginners put several functions in one script file and then cannot call them from elsewhere, name the file differently from the function inside it (MATLAB then cannot find it, and Octave warns), and rely on `addpath` calls scattered through scripts instead of a `+pkg` folder or a Project — so the code only works from the directory the author happened to be in.

## Toolchain

```bash
# run a script headless (R2019a+); -batch exits with a nonzero status on error
matlab -batch "run('main.m')"
matlab -batch "cd('src'); main"

# tests, with a nonzero exit status if any fail
matlab -batch "r = runtests('tests','IncludeSubfolders',true); assertSuccess(r)"
matlab -batch "r = runtests('tests/tParse.m'); disp(table(r))"

# static analysis per file (no folder form is reliable across releases)
# there is no static type checker: `arguments` blocks and mustBe* are runtime contracts
matlab -batch "checkcode('src/parse.m')"

# profile the real workload, then read the report
matlab -batch "profile on; main; profile off; profile report"

# debug non-interactively: stop at the first error and dump the stack
matlab -batch "dbstop if error; main"

# package a toolbox / install one
matlab -batch "matlab.addons.toolbox.packageToolbox('MyToolbox.prj')"
matlab -batch "matlab.addons.toolbox.installToolbox('MyToolbox.mltbx')"

# compile a standalone executable (MATLAB Compiler licence required)
mcc -m main.m -a src -d build

# list every file on the path that could be answering a call
matlab -batch "which -all sum"

# confirm the environment: release and installed toolboxes, or Octave packages
matlab -batch "disp(version); ver"
octave --eval "disp(version); pkg list"

# run the project's task-based build (R2022b+): tasks are defined in buildfile.m
matlab -batch "buildtool"
matlab -batch "buildtool test"

# Octave equivalents
octave --no-gui --eval "run('main.m')"
octave --eval "pkg install -forge statistics; pkg load statistics"
octave --eval "test('tests/test_parse.m')"        # runs the %!test blocks in the file
octave --eval "debug_on_error(1); main"           # drop into the debugger on error
mkoctfile --mex mymex.c                            # build a .oct/.mex from C
```

## Idioms that matter

- Preallocate before every loop that assigns by index: `out = zeros(1, n)` or `out = nan(n, 1)`. `A(end+1) = x` reallocates and copies the whole array each time, so an n-element fill is O(n²).
- Vectorise with logical indexing and implicit expansion: `x(x > 0)`, `A .* b`, `sum(A, 2)`. Loops are not forbidden, but a loop over elements of a numeric array is usually a missed vectorisation.
- `end` is the last index of the dimension it appears in — `A(end, :)`, `A(2:end-1)`. For sizes use `size(A, 1)` and `numel(A)`, never `length(A)`, which returns the largest dimension and is wrong for anything but a vector.
- Respect column-major order: an array is stored down the first column first, so a loop over rows touches memory with a stride while a loop over columns is contiguous. Fill columns, and put the outermost loop on the last index.
- Validate at the boundary with an `arguments` block (R2019b+) or `validateattributes`: `arguments; x (1,:) double {mustBeReal, mustBeNonnegative}; end`. `mustBe*` functions turn a shape or type mistake into an error at the call site instead of a wrong number later.
- Compare strings with `strcmp`/`strcmpi`/`startsWith`, not `==`. For `char` arrays `==` is elementwise and returns a logical array, so `if (a == b)` is either an error or a silently different test.
- Missing and empty are different: `NaN` is a value, `[]` is a 0x0 array, and `isnan` / `isempty` are the tests. `sum([])` is `0` while `max([])` is `[]`, so an empty-input case silently changes the type of a result.
- Integer classes saturate instead of wrapping: `int8(127) + int8(1)` is `127`. If you use `uint8`/`int16` for memory, check for silent clamping at the boundary.
- Use function handles, not `eval`: `f = @(x) x.^2; y = f(3);` and `str2func` when the name is genuinely dynamic. `eval` defeats the JIT, breaks the workspace, and turns any interpolated string into code.
- Use `onCleanup` for anything that must be released: `c = onCleanup(@() fclose(fid));`. It runs on error and on early return, which `fclose` at the end of the function does not.
- Prefer `handle` classes for objects with identity and mutable state, value classes (the default) for immutable data. A value class returned from a method must be reassigned (`obj = obj.setX(3)`) — the classic surprise for anyone arriving from Java or Python.
- Octave compatibility: `endfunction`/`endif`/`endfor` are optional there but `end` works in both; `!=` and `!` are Octave-only; `printf` exists in Octave, `fprintf` in both; there is no `string` type and no `arguments` block. Check `exist('OCTAVE_VERSION','builtin')` before writing version-specific code.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Growing an array inside a loop | quadratic time; the editor warns "the size of the variable appears to change on every loop iteration" | preallocate with `zeros`/`nan`/`cell` |
| `length()` on a matrix | returns the largest dimension, so loop bounds are wrong | `size(A, 1)`, `numel(A)` |
| `== NaN` | never true, so the filter returns nothing | `isnan(x)` |
| Float equality | comparison never true | `abs(a-b) < tol`, `ismembertol`, `uniquetol` |
| `==` between `char` arrays | elementwise logical array instead of a scalar test | `strcmp`, `strcmpi` |
| `i`/`j` as loop counters | the imaginary unit is shadowed; later complex arithmetic breaks | use `ii`/`jj`/`k`, write `1i` for the constant |
| Shadowing a builtin | `sum = 0;` then every later `sum()` is a variable | rename; `which -all sum` to diagnose |
| Logical index of the wrong orientation | a row where a column was expected, or a shape error downstream | `x(:)` to flatten, `reshape`, and check `size` of both sides |
| `num2str` for round-tripping numbers | defaults to about 5 significant digits, so data is silently rounded | `sprintf('%.17g', x)`, `mat2str(x, 17)`, or save a `.mat` |
| `find` where a logical mask would do | slower and loses shape information | index directly with the logical array |
| Implicit expansion on accidental shapes | a row and a column silently produce a matrix | assert `isequal(size(a), size(b))` where broadcasting is not intended |
| Assignment into a non-preallocated output | the "size grew" warning, then slow code | preallocate, or assign the whole output at once |
| `clear all` inside library code | wipes the caller's workspace and breaks the JIT | `clear` specific variables, or nothing |
| `global` variables | hidden coupling, order-dependent results | pass arguments; use `persistent` only for caches |
| Integer class overflow | saturates at the type maximum with no warning | `double()` before arithmetic, or check ranges |
| `A(i) = []` in a loop | O(n) per deletion | build a keep-mask and index once |
| `sprintf`/`fprintf` return value ignored | the formatted string is printed to the screen, not stored | `s = sprintf(...)`, and keep the semicolon |
| Missing `end` for `if`/`for` | parse error pointing at the wrong line | reindent with `Ctrl+I`; count blocks |

## Debugging

- `dbstop if error` then run: execution stops at the failing line with the workspace intact, which is worth more than any print statement. `dbstop if caught error` also stops inside `try` blocks; `dbstop if naninf` catches the silent-NaN class of bug; `dbstop in parse at 42` for a specific line.
- At the prompt: `dbstep` (next line), `dbstep in` (step into), `dbcont`, `dbquit`, `dbup`/`dbdown` to move between frames, `dbstack` for the call stack, and evaluate anything in the current workspace.
- `which -all f` is the first command when a function behaves unlike its source: it lists every file on the path that could be `f`, and shadowing is the usual answer. `which f -all` plus `path` shows the order.
- `whos` for every variable's class, size, and bytes; `disp(size(x))` and `class(x)` on the operands before the operation that fails. `format long g` before printing anything you intend to verify numerically.
- Errors are `MException` objects: `try, f(); catch e, disp(e.identifier); disp(e.message); disp(e.stack(1)); end`, or `getReport(e)` for the full formatted trace. `lasterr` and `lastwarn` retrieve the previous ones.
- `profile on` around the real workload, `profile viewer` for the line-level report, or `profile report` to write an HTML file in a headless run. `timeit(@() f(x))` for a robust single-call timing; `tic`/`toc` for a rough one.
- Octave: `keyboard` to break into the debugger at that line, `debug_on_error(1)`, `dbstop`, `disp`, and `whos` work as in MATLAB; `lasterror` instead of `lasterr`.
- `dbstop if warning` stops at the first warning — the preallocation, singularity, and near-singular-matrix warnings that otherwise scroll past and become wrong numbers three steps later.
- `profile on -memory` adds peak-memory per line to the profile report, which is what you want when the failure is "out of memory" rather than "too slow".
- `diary('run.log')` records the whole session, output and warnings included, which is the only log you have for a headless run that fails on a machine you cannot attach to.

The three tells: a shape mismatch (print `size()` of both operands — "Matrix dimensions must agree" and "Assignment has more non-singleton rhs dimensions" are the same bug); a shadowed name (`which -all` shows two files, or a variable named after a function); and a comparison that can never be true (NaN, float equality, or `char` compared elementwise).

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Unrecognized function or variable 'x'.` (older: `Undefined function or variable 'x'.`) | not on the path, misspelled, or a variable that was never assigned on this branch | `which -all x`; `exist('x','var')`; check the path and `startup.m` |
| `Index exceeds the number of array elements. Index must not exceed N.` (older: `Index exceeds matrix dimensions.`) | off-by-one, or an array that came back empty or smaller than assumed | `size`/`numel` before the index; check the previous computation |
| `Subscript indices must either be real positive integers or logicals.` | a 0, a negative, or a non-integer used as an index — often `x(i)` where `i` came from `find` on an empty result | `round`/`floor` deliberately, or index with the logical mask instead |
| `Matrix dimensions must agree.` | operands are not conformable for `*`, `+`, or `\` | print both `size()`; use `.*` if elementwise was intended |
| `Not enough input arguments.` | called with fewer arguments than the function signature declares | `nargin`/`narginchk`; check the call site |
| `Assignment has more non-singleton rhs dimensions than non-singleton subscripts.` | `A(1,2) = [1 2 3]` — assigning a vector into one slot | `A(1,2:4) = ...`, or store in a cell |
| `In an assignment A(:) = B, the number of elements in A and B must be the same.` | masked assignment with a mismatched mask | check `nnz(mask)` against `numel(rhs)` |
| `Undefined function 'foo' for input arguments of type 'double'.` | no method or function matches this argument class — often a `string` vs `char` mismatch | `class(x)`; `str2double`, `char`, `num2str` |
| `Function definitions are not permitted in this context.` | a `function` in the Command Window, or in a script on a release before R2016b | put it in its own `.m` file |
| `Out of memory.` | the array does not fit in the address space | `clear` large temporaries, `single` precision, `sparse`, chunk the work, `matfile` for >2 GB |
| `The end operator must be used within an array index expression.` (Octave) | `end` outside `()` indexing, common when porting MATLAB code | use `numel(x)`/`size(x,1)` outside an index |
| `parse error near line N of file F` (Octave) / `Error: File: f.m Line: N Column: M` (MATLAB) | unbalanced `end`, a missing bracket, or a keyword split by a line break | reindent; check the block structure |
| `error: 'x' undefined near line N, column M` (Octave) | Octave's version of "unrecognized variable" | check the path and that `pkg load` ran |
| `Cannot find an exact (case-sensitive) match for 'X'.` (R2021b+) | case mismatch; the old releases resolved this silently | fix the case; on case-insensitive filesystems this hid for years |

## Performance

Cost sits in four places: interpreter overhead per statement (a loop body costs tens of nanoseconds before any arithmetic), copies from growing or reshaping arrays, non-vectorised code that would map onto a BLAS/LAPACK call if written as a matrix operation, and graphics or file I/O hidden inside a loop.

Measure first with `profile on` around the real workload and `profile viewer` to read it; `timeit` for a reliable comparison of two implementations; `whos` to see which variable is actually large; `tic`/`toc` only for a rough sanity check.

Wins in order:

1. Vectorise the inner loop into array operations. A matrix expression calls compiled BLAS; a loop calls the interpreter once per element. This is where the 10-100x lives.
2. Preallocate every array that a loop writes into, and assign whole columns rather than elements.
3. Respect column-major order — make the innermost loop the first index, and operate on columns of a matrix rather than rows.
4. Remove `eval`, `evalin`, `assignin`, and `load` from anything inside a loop; they force the JIT to give up on the whole function.
5. Use `sparse` for matrices that are mostly zero, and `single` precision when the data does not need 53 bits; both cut memory traffic, which is the real bottleneck for large arrays.
6. Keep data in memory in one array instead of a cell array of small arrays, and use `containers.Map` or a sorted vector with `ismember` instead of a linear `strcmp` search over a cell array.
7. Add `parfor` only for iterations that are independent, heavy, and few enough to amortise the pool start-up; `parfeval`/`backgroundPool` when the work is I/O-bound rather than CPU-bound.
8. Move the proven hotspot to MEX or generated C (`codegen`, MATLAB Coder) — after profiling, not before, and only for code that is genuinely arithmetic-bound.

The optimisation that is a waste of time: replacing a `for` loop with `arrayfun`/`cellfun`/`bsxfun` to "vectorise" it. `arrayfun` is a loop with extra call overhead (often slower), and `bsxfun` has been redundant since implicit expansion arrived in R2016b. Neither changes the complexity; only a real array expression or a compiled kernel does.

A second waste: measuring with `tic`/`toc` around a single call. The first call includes JIT warm-up and file parsing, so a `tic`/`toc` benchmark of a 5 ms function can report 300 ms and send you optimising the wrong line. Use `timeit`, which warms up and takes the median of many runs.

## Security

- `eval`, `evalin`, `assignin`, and `str2func` on a string built from a file, a UI field, or a network response is arbitrary code execution. Fix: an explicit `switch` over allowed operations, and `arguments`/`validateattributes` on the inputs; treat `eval` as a last resort that needs a review comment.
- `load()` of an untrusted `.mat`, and installing an untrusted `.mltbx` add-on or Octave `pkg`, executes attacker-supplied content — add-ons and startup files run code by design. Fix: only load data you produced, prefer `readmatrix`/`readtable`/`jsondecode` for interchange, and pin add-on versions.
- `system()`, `unix()`, and `dos()` with an interpolated string is shell injection: a filename containing `; rm -rf` runs. Fix: validate the argument against an allowlist pattern and quote it, or avoid the shell entirely.
- Path traversal when a filename arrives from outside: `fullfile(base, user_name)` with `..` escapes the directory. Fix: `basename()` the component, then check that `startsWith(canonical_path, base)`.
- SQL built by `sprintf` into `exec`/`fetch`/`sqlread` is SQL injection. Fix: `databasePreparedStatement` / parameterised `sqlread`, or a whitelist of column names.
- Credentials hard-coded in `startup.m`, a script, or a `database()` call are committed to the repository and copied into every `.mltbx` you ship. Fix: `getenv`, a secrets store, and never a literal password in a `.m` file.
- Overwriting files without a guard: `save('data.mat','-append')` or `writematrix` onto a user-specified path can destroy data or write outside the sandbox. Fix: check `exist(path,'file')` and confirm, and build paths from a validated base directory.
- Octave's `pkg install` of an arbitrary URL and `source()` of downloaded `.m` files are the same supply-chain risk as `install.packages` from an arbitrary mirror. Fix: vendor the dependency and review it.

## Review checklist

1. Every loop that grows or indexes an array preallocates first; no `A(end+1)` in a loop.
2. `size`/`numel` used for loop bounds; no `length` on a matrix.
3. No `==` against `NaN`, no float equality without a tolerance, no `==` between `char` arrays.
4. `size()` of both operands is known wherever a matrix operation or implicit expansion appears.
5. No shadowed builtins and no `i`/`j` as counters; `which -all` on any suspicious name.
6. Inputs validated with an `arguments` block, `narginchk`, or `validateattributes` at every public function.
7. No `eval`/`evalin`/`assignin`; dynamic dispatch via function handles or `str2func` with a checked name.
8. Functions live in files named after them, or in `+pkg` folders; no `addpath` calls buried in scripts.
9. `checkcode` clean on every changed file, with no unread warnings.
10. Unit tests (`matlab.unittest` classes, or `%!test` blocks for Octave) cover empty, `NaN`, scalar, and matrix-shaped inputs.
11. Resources released via `onCleanup`; no `clear all` and no `global` in library code.
12. Anything claimed as an optimisation has a `profile` report or a `timeit` comparison behind it.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.mathworks.com/help/matlab/](https://www.mathworks.com/help/matlab/)
- [https://docs.octave.org/](https://docs.octave.org/)
