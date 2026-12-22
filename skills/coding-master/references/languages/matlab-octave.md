# MATLAB / Octave

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative matrix-oriented with optional OOP (`classdef`); dynamically typed, every value is an ndarray, default class `double` |
| Types | Numeric classes `double`/`single`/eight integer widths, `logical`, `char`, `string` (R2016b+), `cell`, `struct`, `table`, `function_handle`, `containers.Map`, user classes |
| Runtime or VM | MATLAB Execution Engine (JIT since R2015b) — proprietary; Octave walks the parse tree with no JIT (the prototype LLVM JIT was removed in Octave 7, 2022) |
| Licence | MATLAB: commercial, per named user or concurrent seat, each toolbox licensed separately, MATLAB Runtime free for deployed apps; Octave: GPLv3 |
| Package and build tool | MATLAB toolboxes, `+pkg` package folders, MATLAB Projects, `matlab.addons.toolbox.packageToolbox`, `buildtool` (R2022b+); Octave: `pkg install -forge`, `mkoctfile` |
| Test runner | `matlab.unittest` — `runtests`, `matlab -batch` in CI, `matlab.buildtool.tasks.TestTask`; Octave: `%!test` blocks run by `test("file.m")` |
| Linter | `checkcode` (Code Analyzer / mlint); no Octave equivalent |
| Formatter | No CLI formatter; MATLAB Editor smart indent (`Ctrl+I`) is the only shipped option |
| Debugger | `dbstop`, `dbstep`, `dbcont`, `dbquit`, editor breakpoints; Octave adds `keyboard` and `debug_on_error` |
| Profiler | `profile on` / `profile viewer` / `profile report`; Octave `profile on` plus `profshow` |
| Release cadence | MATLAB twice a year (`a` in spring, `b` in autumn) — R2026b is current, autumn 2026; Octave roughly two or three times a year — 11.3.0 on 2026-06-01 |
| Numeric core | LAPACK, BLAS, FFTW and SuiteSparse underneath both; a matrix expression calls compiled code, a scalar loop calls the interpreter |
| Where it is used | Signal and image processing, control design, Simulink model-based development, communications, radar, computational finance, and the research prototypes that precede production C++ |
| Version to quote in a bug report | `version` in MATLAB (e.g. `26.1.0`), `version` and `pkg list` in Octave |

## Snapshot

MATLAB is a matrix-first language: there are no scalars, only 1x1 arrays, so `x = 5` is a double array and every arithmetic operator has a matrix meaning (`*` is matrix multiply, `.*` is elementwise) — the single most important fact about the language. Indexing is 1-based and column-major, storage is a flat column-ordered buffer, and assignment uses copy-on-write with copy elision inside functions, so passing a large array is cheap but growing one inside a loop is not.

There are two string representations: `char` arrays (a 1xN row of characters, so `'abc' == 'abd'` compares elementwise and `a == b` on two char rows is a logical array, not a scalar) and `string` arrays (R2016b+, one object per element, compared with `==` correctly). Mixing them is a steady source of bugs, and functions disagree about which they accept — `strcmp` handles both, `isletter` handles only char, `sprintf` handles only char.

Since R2016b arrays also broadcast on singleton dimensions (implicit expansion), which replaces `bsxfun` and silently permits shape mismatches that used to error. Whether a function stays JIT-compiled matters as much as the algorithm: `eval`, `evalin`, `assignin`, `load`, and `clear` inside a function force the execution engine to abandon compilation for the rest of it, so the same loop can be an order of magnitude slower in a library than in a script.

Code runs interpreted-with-JIT through the desktop, `matlab -batch` for headless runs, or compiled by MATLAB Compiler / Embedded Coder.

Octave implements the same language surface with different machinery: a tree-walking interpreter, GPL licensing, and a package system that reimplements some toolboxes and not others. Code that is portable between them is a strict subset, and the subset is smaller than most porting guides suggest — see the portability table below.

## Language tour

The type system in one table, because the classes are where the bugs are:

| Class | What it is | The trap |
|---|---|---|
| `double` | 8-byte float, the default for every literal | Integer-valued doubles are exact to 2^53 only; IDs above that compare unequal |
| `int8`…`uint64` | Fixed-width integers | Arithmetic **saturates**: `int8(127) + int8(1)` is `127`, silently |
| `char` | 1xN row of UTF-16 code units | `'abc'` is an array, so `size` is `[1 3]` and `==` is elementwise |
| `string` | Array of string scalars, R2016b+ | `"abc"` is 1x1; `isempty("")` is false (an empty string is not empty) |
| `cell` | Heterogeneous container, `{}` indexing | `c(1)` is a 1x1 cell, `c{1}` is the contents — the classic confusion |
| `struct` | Field map, `s.f` | A struct array's fields must be identical across elements |
| `table` | Named columns of possibly different types, R2013b+ | `T.col` and `T{:,1}` differ; row ops are slower than on a matrix |

The syntactic shape of the language:

```matlab
% comments start with %; block comments are %{ ... %}
x = 1:0.5:3;              % 1, 1.5, 2, 2.5, 3
A = magic(4);             % 4x4 matrix
A(2, :)                   % second row, all columns
A(:, end)                 % last column
A(A > 10)                 % logical indexing: a column vector of matches
B = A';                   % ctranspose (conjugate); A.' is plain transpose
s = struct('a', 1, 'b', {{1, 2}});
c = {1, 'two', [3 4]};
f = @(t) exp(-t) .* sin(t);
y = f(0:0.01:1);
```

Three details in that snippet are worth naming because they cost people days. `A'` is the *conjugate* transpose — on complex data you want `A.'`, and on real data the two agree so the bug hides until the data goes complex. `A(A > 10)` always returns a column vector regardless of `A`'s shape, which is where "why did my matrix become a vector" comes from. And `struct('b', {{1,2}})` needs the double braces because a cell argument to `struct` would otherwise create a struct array.

Loops, branches and functions all close with `end`; there is no `endif`/`endfor` in MATLAB (Octave accepts both). Functions live in files named after them, or after the first function in the file, and multiple return values are positional rather than named: `[mu, sd] = stats2(v)`, with `~` to discard one. That is why inserting an output argument in the middle of a signature breaks every caller.

### Objects: two semantics in one language

`classdef` gives you value classes (the default) and handle classes, and the difference is the difference between a struct and a pointer:

```matlab
classdef Point
    properties
        X (1,1) double = 0
        Y (1,1) double = 0
    end
    methods
        function obj = Point(x, y)
            arguments
                x (1,1) double = 0
                y (1,1) double = 0
            end
            obj.X = x;
            obj.Y = y;
        end
        function d = norm(obj)
            d = hypot(obj.X, obj.Y);
        end
    end
end
```

`p = Point(3, 4); p.X = 10;` modifies a copy, and a method that mutates `obj` must return it: `p = p.translate(1, 1)`. A class deriving from `handle` mutates in place and is shared by reference — which is what you want for a figure, a file handle, or a database connection, and what you must not use for numeric data that should be copied.

## Licence, toolboxes and what they cost

This is the section that decides architectures, and it is not a language question.

MATLAB is commercial per seat: a base MATLAB licence plus a separate licence for every toolbox you call. A `parfor` needs Parallel Computing Toolbox; `fitlm` needs Statistics and Machine Learning Toolbox; `fmincon` needs Optimization Toolbox; `ss`/`bode` need Control System Toolbox; `codegen` needs MATLAB Coder; `mcc` needs MATLAB Compiler; Simulink is a separate product family. Nothing warns you at parse time — the code runs until it reaches the missing function and then throws `Unrecognized function or variable 'fitlm'`, or the more helpful `'fitlm' requires Statistics and Machine Learning Toolbox`.

Practical consequences:

- **CI is licensed.** Every CI node running MATLAB needs a licence (or a licence server). MathWorks ships official GitHub Actions (`matlab-actions/setup-matlab`, `run-tests`, `run-command`) precisely because the setup is not trivial.
- **Deployment is free, execution is not.** MATLAB Compiler produces an executable that needs the free MATLAB Runtime; the compiled artefact is royalty-free, which is why "MATLAB for the prototype, compiled for the customer" is a common shape. It also means the Runtime version must match the release that built the binary.
- **Toolbox functions leak into the codebase.** A prototype that uses `movmean`, `groupsummary`, `pagetimes` or `fitrgp` is not portable to a site with a smaller licence, and the dependency is invisible until someone runs it elsewhere. Grep for toolbox functions before quoting a project.
- **Octave is GPLv3.** Running your own `.m` scripts is unrestricted, but linking Octave's interpreter into a proprietary product, or distributing a binary that embeds `liboctinterp`, brings copyleft obligations. `mkoctfile`-built `.oct` files link against Octave's libraries. Ask a lawyer before shipping anything that embeds Octave; do not ask a forum.

Octave's package names do not map one-to-one onto toolboxes, and the coverage is uneven:

| Need | MATLAB | Octave |
|---|---|---|
| Signal processing | Signal Processing Toolbox | `pkg install -forge signal` |
| Image processing | Image Processing Toolbox | `pkg install -forge image` |
| Optimisation | Optimization Toolbox | `pkg install -forge optim` |
| Control systems | Control System Toolbox | `pkg install -forge control` |
| Parallel loops | Parallel Computing Toolbox | `pkg install -forge parallel` |
| Code generation / MEX | MATLAB Coder, MATLAB Compiler | `mkoctfile`, no code generation |
| Simulink | separate product family | none |

## Project structure

```text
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

Beginners put several functions in one script file and then cannot call them from elsewhere, name the file differently from the function inside it (MATLAB then cannot find it, and Octave warns), and scatter `addpath` calls through scripts instead of using a `+pkg` folder — so the code only works from the directory the author happened to be in. A `+pkg` folder is the only namespace mechanism the language has: `mypkg.foo()` resolves without touching the path, and `+mypkg/private/` gives internal helpers that callers cannot reach.

## Toolchain

```bash
# run a script headless (R2019a+); -batch exits with a nonzero status on error
matlab -batch "run('main.m')"
matlab -batch "cd('src'); main"

# tests, with a nonzero exit status if any fail
matlab -batch "r = runtests('tests','IncludeSubfolders',true); assertSuccess(r)"
matlab -batch "r = runtests('tests/tParse.m'); disp(table(r))"

# static analysis per file (there is no folder form that is reliable across releases)
# there is no static type checker: `arguments` blocks and mustBe* are runtime contracts
matlab -batch "checkcode('src/parse.m')"

# profile the real workload, then read the report
matlab -batch "profile on; main; profile off; profile report"

# debug non-interactively: stop at the first error and dump the stack
matlab -batch "dbstop if error; main"

# package a toolbox / install one
matlab -batch "matlab.addons.toolbox.packageToolbox('MyToolbox.prj')"

# compile a standalone executable (MATLAB Compiler licence required)
mcc -m main.m -a src -d build

# list every file on the path that could be answering a call
matlab -batch "which -all sum"

# confirm the environment: release and installed toolboxes, or Octave packages
octave --eval "disp(version); pkg list"

# run the project's task-based build (R2022b+): tasks are defined in buildfile.m
matlab -batch "buildtool"
matlab -batch "buildtool test"

# Octave equivalents
octave --no-gui --eval "run('main.m')"
octave --eval "pkg install -forge statistics; pkg load statistics"
octave --eval "test('tests/test_parse.m')"        # runs the %!test blocks in the file
octave --eval "debug_on_error(1); main"           # drop into the debugger on error
mkoctfile --mex mymex.c                            # build a .mex/.oct from C
```

The `buildfile.m` that makes `buildtool test` work:

```matlab
function plan = buildfile
plan = buildplan(localfunctions);

plan("lint") = matlab.buildtool.tasks.CodeIssuesTask("src");
plan("test") = matlab.buildtool.tasks.TestTask("tests", ...
    Strict = true);
plan("clean") = matlab.buildtool.tasks.CleanTask;

plan.DefaultTasks = ["lint" "test"];
end
```

`buildtool` replaces the pile of shell scripts most projects accumulate, and it is the only build entry point that is the same on every platform.

## Common tasks, with code

### A function that validates its own contract

```matlab
function y = movingAvg(x, window)
%MOVINGAVG Centred moving average that tolerates NaN at the edges.
    arguments
        x (:,1) double {mustBeVector, mustBeNonempty}
        window (1,1) double {mustBeInteger, mustBePositive} = 5
    end
    assert(mod(window, 2) == 1, "movingAvg:evenWindow", ...
        "window must be odd, got %d", window);

    half = (window - 1) / 2;
    padded = [nan(half, 1); x; nan(half, 1)];
    y = movmean(padded, window, "omitnan");
    y = y(half+1 : half+numel(x));
end
```

`arguments` (R2019b+) turns a class, size or value mistake into an error naming the parameter, at the call site, instead of a wrong number three functions later. `mustBeVector`, `mustBeInteger`, `mustBePositive` and friends are ordinary functions, so a project can define its own (`mustBeOdd`) and get the same message shape.

### A test that a CI run can fail on

```matlab
classdef tMovingAvg < matlab.unittest.TestCase
    methods (Test)
        function constantSignalStaysConstant(tc)
            y = movingAvg(ones(10,1), 3);
            tc.verifyEqual(y, ones(10,1), "AbsTol", 1e-12);
        end

        function windowLargerThanSignalIsStillShaped(tc)
            y = movingAvg((1:3)', 7);
            tc.verifySize(y, [3 1]);
        end

        function rejectsEvenWindow(tc)
            tc.verifyError(@() movingAvg((1:10)', 4), "movingAvg:evenWindow");
        end
    end
end
```

`?MException` is the type form for "any error"; naming the identifier is better because it survives a message rewrite.

### The same test in Octave

```octave
% tests/test_moving_avg.m
%!function y = moving_avg (x, w)
%!  half = (w - 1) / 2;
%!  y = movmean ([nan(half,1); x(:); nan(half,1)], w, "omitnan");
%!  y = y(half+1 : half + numel (x));
%!endfunction

%!test
%! assert (moving_avg (ones (10,1), 3), ones (10,1), 1e-12);

%!test
%! assert (size (moving_avg ((1:3)', 7)), [3 1]);

%!error <window must be odd> moving_avg ((1:10)', 4)
```

`octave --eval "test('tests/test_moving_avg.m')"` runs the `%!test` blocks; the file is otherwise a normal script, which is why Octave projects often keep tests beside the code instead of in a `tests/` tree.

## Vectorisation

Vectorisation is not a style preference in this language; it is the difference between calling BLAS and calling an interpreter once per element. The rules that actually matter:

1. **Preallocate anything a loop writes into.** `out = zeros(1, n)` or `out = nan(n, 1)`. `A(end+1) = x` reallocates and copies the whole array each time, so an n-element fill is O(n²) and the editor warns "the size of the variable appears to change on every loop iteration".
2. **Index with a logical mask, not `find`.** `x(x > 0) = 0` is one operation; `i = find(x > 0); x(i) = 0` is two and loses shape.
3. **Let implicit expansion do the work `bsxfun` used to.** `A .* b` where `A` is m-by-n and `b` is 1-by-n is legal since R2016b and is exactly the broadcast you meant. `bsxfun` still runs, and is redundant.
4. **Respect column-major order.** An array is stored down the first column first, so a loop over rows touches memory with a stride while a loop over columns is contiguous. Fill columns, and put the outermost loop on the last index.
5. **Reach for the grouped primitives before writing loops.** `accumarray` for grouped sums/means/counts, `histcounts` for binning, `movmean`/`movsum` for windows, `pagetimes` for batched matrix products, `tensorprod` for outer products, `groupsummary` for table-shaped aggregation.
6. **Do not "vectorise" with `arrayfun`/`cellfun`.** They are loops with extra call overhead, often slower than the loop they replace, and they hide the shape. `cellfun` with `UniformOutput = false` is a code smell that usually means the data wanted to be a struct array or a table.

Before and after, on the pattern that appears most often — a per-group reduction:

```matlab
% before: O(nGroups * n) because of the inner find
means = zeros(nGroups, 1);
for g = 1:nGroups
    means(g) = mean(values(group == g));
end

% after: one pass, one allocation, no loop
means = accumarray(group(:), values(:), [nGroups 1], @mean, NaN);
counts = accumarray(group(:), 1, [nGroups 1]);
```

## Numerics, precision and integer classes

Everything is a `double` until you say otherwise, and that default is usually right — but the places where it is wrong fail silently, so they are worth knowing by name.

**The floating-point facts you need.** `eps` is 2.220446049250313e-16, the gap at 1.0; `eps(x)` is the gap at `x`. `realmax` is 1.7976931348623157e+308, and `realmin` is the smallest *normalised* positive double. Integers are exact only to 2^53 (9007199254740992), so a database ID, a nanosecond timestamp or a 64-bit hash carried as a double loses digits without warning. Print with `format long g` (15 significant digits) when verifying anything numeric; the default 4-decimal display hides exactly the errors you are looking for.

**Comparisons.** `NaN == NaN` is false and `NaN ~= NaN` is true, so `x(x == NaN)` is always empty and `if (x == NaN)` is never taken. Use `isnan`, `isfinite`, `isinf`, and `isequaln` when you need equality that treats NaN as equal to itself — which is what `assert`-style test code and `unique`-style deduplication want. Two computed floats are equal only by accident: `0.1 + 0.2 == 0.3` is false, and `abs(a - b) <= tol * max(abs(a), abs(b))` is the comparison you meant. `ismembertol` and `uniquetol` exist for exactly this and are routinely forgotten.

**Integer classes saturate, silently.** This is the defect that costs the most money in this language:

```matlab
>> int8(127) + int8(1)
ans = int8
    127                      % saturated, no warning, no overflow flag
>> int8(200)
ans = int8
    127                      % saturated on conversion, not wrapped
>> int32(3) / int32(2)
ans = int32
    2                        % integer division rounds, it does not promote
>> int8(1.7)
ans = int8
    2                        % rounds to nearest, not truncates
```

`intmax` and `intmin` give the bounds per class, `class(x)` names the class, and `cast(x, "like", y)` converts to `y`'s class in one call. The rule that keeps code out of trouble: do arithmetic in `double`, store in the integer class. Convert at the boundary in both directions, and note that `double(int64(x))` is lossy above 2^53 — for 64-bit identifiers the honest options are keeping them as `int64` (no arithmetic beyond `==` and `~=`) or as `string` (no arithmetic at all, correct comparison).

**Bitwise operations need integer inputs.** `bitand`, `bitor`, `bitxor`, `bitshift`, `bitcmp` all error on a `double` that is not integral, which is the language forcing the distinction rather than guessing. `dec2bin`, `hex2dec` and `typecast` are the conversion escape hatches; `typecast` reinterprets bytes without changing them and is the only way to see the bit pattern of a float.

**Rounding and remainders.** `round` rounds half away from zero (`round(2.5)` is 3, `round(-2.5)` is -3), `fix` truncates toward zero, `floor` and `ceil` go down and up. Since R2014b `round(x, n)` rounds to `n` digits, which replaces the `round(x*100)/100` dance and its float error. `mod(a, b)` takes the sign of `b`; `rem(a, b)` takes the sign of `a`: `mod(-1, 3)` is 2 and `rem(-1, 3)` is -1. Wrap-around indexing wants `mod`; a remainder from a division wants `rem`. Getting this backwards produces an off-by-one that only appears for negative inputs, which is to say in production.

**`:` versus `linspace`.** The colon operator is the right tool for a range and the wrong tool when the *count* matters. `0:0.1:1` produces 11 elements and the arithmetic is done with a correction so the last value lands on 1, but a step that does not divide the interval still yields a shorter vector than the formula predicted — `1:0.3:2` has four elements, not four-and-a-bit. `linspace(a, b, n)` fixes the endpoints and the count, and is the correct choice for anything that feeds an FFT, a plot axis, or an interpolation grid.

**Precision as a design decision.** `single` halves the memory and roughly doubles throughput on memory-bound code, at about 7 significant digits. For an image pipeline or a neural network that is free performance; for a control loop accumulating over hours it is a bug. `whos` reports bytes per variable, and it is the first command to run when the failure is "out of memory" rather than "wrong answer". A `double` array of 1e8 elements is 800 MB before any temporary; a `single` copy is 400 MB; a `sparse` version of a mostly-zero matrix is often a few MB. Choose deliberately and write the choice down, because the next person will otherwise "fix" it.

## Files and data interchange

The file layer is where portability and correctness both leak, and the MATLAB answers are not the Octave answers.

**`.mat` is not a format, it is a family.** `save("out.mat", "x")` writes a compressed v7 file; `save("out.mat", "x", "-v7.3")` writes HDF5, which is the only version that can hold a variable above 2 GB and the only one that can be partially loaded. `matfile("big.mat", "Writable", true)` then gives you `m.x(1:1000, :)` without loading the array, which is the difference between working and not on large data. Octave reads v7 and earlier; for Octave to read your file, write `-mat7-binary` from Octave or `-v7` from MATLAB, and never `-v7.3`, which needs HDF5 support Octave does not ship.

**Tabular text.** The modern path is one call each way:

```matlab
opts = detectImportOptions("data.csv");
opts.VariableTypes(3) = "datetime";     % the column the detector got wrong
T = readtable("data.csv", opts);
writetable(T, "out.csv");

M = readmatrix("numbers.csv");          % numeric block, no table overhead
writematrix(M, "out.csv", "Delimiter", "tab");
C = readcell("messy.csv");              % everything as text, nothing coerced
```

`detectImportOptions` guesses, and the guesses that matter are the ones about dates, leading zeros in identifiers (`"007"` becomes 7), and columns with mixed content (which become `NaN` unless you set `TreatAsMissing`). Read the first ten rows yourself and pin the types explicitly; a pipeline that silently turns an account number into a float is a data-loss bug with a long tail.

**JSON.** `jsonencode` and `jsondecode` (R2016b+) round-trip through `struct`, `cell` and numeric arrays. The asymmetries are the ones that hurt: a JSON object becomes a struct, so keys that are not valid MATLAB identifiers cannot be reached with dot syntax — index with `s.("weird-key")`; a JSON array of objects becomes a struct *array*, which is column-oriented and breaks `jsonencode` on the way back if the array was empty; and JSON `null` becomes `[]`, so "absent" and "empty" are the same value after decoding. Where the shape matters, decode into `struct` and validate field presence explicitly rather than trusting the round trip.

**Streaming and hand-rolled parsing.** `fileread` for a whole small file, `fopen`/`fgetl`/`fclose` for a loop, `textscan` with an explicit format for anything large, and `dir` plus `fullfile` for paths:

```matlab
files = dir(fullfile(root, "**", "*.csv"));       % recursive glob, R2016b+
for k = 1:numel(files)
    p = fullfile(files(k).folder, files(k).name);
    fid = fopen(p, "r", "n", "UTF-8");
    assert(fid > 0, "cannot open %s", p);
    c = onCleanup(@() fclose(fid));
    header = fgetl(fid);
    % ...
end
```

Text encoding is the trap in that snippet. MATLAB's default character encoding became UTF-8 in R2020a; before that it followed the platform locale, and `feature("DefaultCharacterSet")` reports what you are actually on. Files with a byte-order mark, or written on Windows in CP-1252, will produce a first field with an invisible character in front of it — the classic `'ï»¿id'` header that fails every `strcmp`.

**Octave's side.** `csvread` and `dlmread` are the old interface (both still work and both are limited to numeric data); `textscan` is the same as MATLAB's; `jsondecode` and `jsonencode` arrived in Octave 7 (2022) and are worth checking per release; `save -mat7-binary out.mat x` is the interchange default; and spreadsheet reading lives in the `io` package (`pkg load io`), not the core. A `.m` file that reads `.xlsx` with `readtable` is MATLAB-only, full stop.

## MEX, C and hardware

Four ways out of the interpreter, in increasing order of commitment.

**MEX: C called as a function.** `mex -setup C++` picks a compiler once per machine; `mex mymex.c` produces `mymex.mexa64` on Linux, `.mexw64` on Windows, `.mexmaca64` on Apple Silicon — `mexext` prints the suffix for the current platform. The entry point is fixed:

```c
#include "mex.h"

void mexFunction(int nlhs, mxArray *plhs[], int nrhs, const mxArray *prhs[])
{
    if (nrhs != 1 || !mxIsDouble(prhs[0]))
        mexErrMsgIdAndTxt("mymex:badInput", "expected one double array");

    mwSize n = mxGetNumberOfElements(prhs[0]);
    const double *in = mxGetPr(prhs[0]);
    plhs[0] = mxCreateDoubleMatrix(1, n, mxREAL);
    double *out = mxGetPr(plhs[0]);
    for (mwSize i = 0; i < n; ++i) out[i] = in[i] * 2.0;
}
```

`-R2018a` switches to the interleaved-complex API, where `mxGetPr`/`mxGetPi` are replaced by `mxGetComplexDoubles` and a single interleaved buffer; the old split-complex API still works but is deprecated, and mixing the two in one session is the kind of error that produces plausible wrong numbers. Column-major order is the rule inside a MEX file exactly as it is outside: `mxGetPr` gives you the flat buffer down columns, so `in[i]` is `in(i+1)` in MATLAB terms.

**Octave's equivalent.** `mkoctfile --mex mymex.c` builds the same `mexFunction` and produces `mymex.mex`; `mkoctfile myoct.cc` builds an `.oct` file whose entry point is `DEFUN_DLD`. A MEX file built against MATLAB headers will not load in Octave, and vice versa — the ABI is not shared, which is the single most common "port" failure.

**Shared libraries without compiling a binding.** `loadlibrary("libfoo", "foo.h")` plus `calllib("libfoo", "foo_init", ...)` calls a plain C library through `libffi`. It is slower per call and awkward with structs, but it needs no compiler on the target machine, which is what makes it usable for a one-off integration.

**Python, `parfor`, and the GPU.** `pyenv` reports the interpreter, `py.importlib.import_module("numpy")` imports, `py.list`/`py.dict` convert, and `pyrunfile` (R2022a+) runs a `.py` file and returns its variables. Conversion is per element and slow, so the rule is the same as everywhere: cross the boundary once with an array, not once per element. `parfor` with `parpool` gives you processes, `spmd` gives you explicit per-worker code, `parfeval` gives you futures, and `gpuArray` moves an array to the device where `.*`, `mtimes`, `pagefun` and `arrayfun` run as kernels — `gather` brings it back, and an accidental `gather` inside a loop is the usual reason GPU code is slower than the CPU version.

**Code generation.** `codegen` (MATLAB Coder) turns a supported subset of the language into C, and `coder.ceval` lets that generated code call your own C functions. The subset excludes cell arrays of mixed types, dynamic field names, `eval`, most of the object system, and any function whose size cannot be determined statically — which is why "we'll generate the C later" is a constraint on how you write the MATLAB today, not a step at the end.

## Idioms that matter

- Preallocate before every loop that assigns by index; assign whole columns rather than elements.
- Validate at the boundary with an `arguments` block or `validateattributes`. `mustBe*` turns a shape or type mistake into an error at the call site instead of a wrong number later.
- Compare strings with `strcmp`/`strcmpi`/`startsWith`, not `==`. For `char` arrays `==` is elementwise and returns a logical array, so `if (a == b)` is either an error or a silently different test.
- Use function handles, not `eval`: `f = @(x) x.^2; y = f(3);` and `str2func` when the name is genuinely dynamic. `eval` defeats the JIT, breaks the workspace, and turns any interpolated string into code.
- Use `onCleanup` for anything that must be released: `c = onCleanup(@() fclose(fid));`. It runs on error and on early return, which `fclose` at the end of the function does not.
- Prefer `handle` classes for objects with identity and mutable state, value classes (the default) for immutable data. A value class returned from a method must be reassigned (`obj = obj.setX(3)`) — the classic surprise for anyone arriving from Java or Python.

## What does not port between MATLAB and Octave

Both directions matter, and the failures are asymmetric: MATLAB-only syntax fails loudly in Octave, while Octave-only syntax fails loudly in MATLAB, but Octave's *missing functions* fail only when the code path runs.

| Feature | MATLAB | Octave |
|---|---|---|
| `arguments` blocks, `mustBe*` validators | R2019b+ | not supported — use `narginchk`, `inputParser`, `validateattributes` |
| `string` arrays, `"double quoted"` literals | R2016b/R2017a | no `string` class; `"x"` is a `char` |
| `matlab.unittest` classes | yes | no — use `%!test` blocks and `assert` |
| `table`, `timetable` | yes | partial at best; check the release notes for your version |
| `+=`, `-=`, `*=`, `++`, `--`, `!=`, `!` | not available | available — code using them will not run in MATLAB |
| `dbstop if naninf`, `dbstop if caught error` | yes | limited `dbstop` options |
| `mcc`, MATLAB Compiler, `codegen` | yes | no; `mkoctfile` builds MEX/`.oct` only |
| `matlab.addons.toolbox.*` packaging | yes | `pkg build` / `pkg install` |
| JIT execution engine | yes (R2015b+) | no JIT at all |
| `end` inside a function call argument | works in indexing only | errors outside indexing: "the `end` operator must be used within an array index expression" |

The guard idiom for code that must run in both:

```matlab
function tf = isOctave()
    persistent cached
    if isempty(cached)
        cached = exist("OCTAVE_VERSION", "builtin") ~= 0;
    end
    tf = cached;
end
```

Then branch on `isOctave()` for the handful of places that genuinely differ — string handling, the test harness, `printf` — and keep the numeric core identical. Anything more than a handful of branches means the code is two codebases sharing a file.

## Style and conventions

- One function per file, file named after the function, lowerCamelCase for functions (`movingAvg`), `UpperCamelCase` for classes, `UPPER_SNAKE` for constants, `lowerCamelCase` for variables.
- A `+pkg` folder per component; `private/` for helpers. Never `addpath` from inside a function.
- `arguments` block at the top of every public function, in the order the parameters appear.
- Section comments with `%%` so the editor's section-run works; the Code Analyzer's `%#ok<...>` pragmas only with a reason on the same line.
- Two-space or four-space indent, consistently — `Ctrl+I`/`Ctrl+A` reindents the selection, and it is the only formatter available.
- Prefer `"` strings for new code in MATLAB (R2017a+), `'` char arrays at any API boundary that expects char. In code that must run on Octave, use `'` everywhere.
- Name the units in the variable: `timeoutSec`, `distanceM`, `freqHz`. There is no type system to catch a millisecond passed where seconds were meant.
- Put the help text directly under the `function` line, before any code: `help movingAvg` prints it, and it is the only documentation a caller sees at the prompt. One-sentence summary first, blank line, then the detail.
- `end` every block, even where it is optional — `if`, `for`, `while`, `function`, `classdef`. Omitting it compiles, and makes every subsequent diff ambiguous about which block it closes.
- Continue long lines with `...`, and never break a matrix literal across lines without it; smart indent will not save you from a missing continuation, it will just move the error somewhere less obvious.
- Suppress a Code Analyzer warning only with a reason on the same line (`%#ok<NASGU>`, `%#ok<AGROW>`), and a comment saying why. A file of unexplained pragmas is a file where the analyser has been switched off by degrees.

## Testing and CI

`matlab.unittest` is the real framework: `TestCase` subclasses, `Test` methods, `verify*`/`assert*`/`fatalAssert*`/`assume*` qualifiers, fixtures (`matlab.unittest.fixtures.*`) for temp folders and figures, and `matlab.unittest.TestRunner` for plugins and reports.

```matlab
% run everything under tests/, with a JUnit report for the CI server
suite  = testsuite("tests", IncludeSubfolders = true);
runner = matlab.unittest.TestRunner.withTextOutput(Verbosity = 2);
runner.addPlugin(matlab.unittest.plugins.XMLPlugin.producingJUnitFormat("out/results.xml"));
results = runner.run(suite);
assertSuccess(results);
```

```yaml
name: ci
on: [push, pull_request]
jobs:
  matlab:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: matlab-actions/setup-matlab@v2
        with:
          products: Statistics_and_Machine_Learning_Toolbox
      - uses: matlab-actions/run-command@v2
        with:
          command: addpath("src"); buildtool
  octave:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: sudo apt-get update && sudo apt-get install -y octave
      - run: octave --no-gui --eval "addpath('src'); test('tests')"
```

What to test that people forget: empty inputs (`[]`, `""`, zero rows), `NaN` and `Inf` propagation, scalar versus matrix shape, integer-class saturation at the boundary, and the error identifiers — a test that asserts *some* error was thrown keeps passing when the wrong error is thrown.

Octave's `test()` runs `%!test` blocks plus `%!assert`, `%!error`, `%!warning`, `%!shared` for shared setup, and `%!function` to define helpers; `__run_test_suite__` runs the package's own suite if you are maintaining one.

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
| `clear all` inside library code | wipes the caller's workspace and breaks the JIT | `clear` specific variables, or nothing |
| Integer class overflow | saturates at the type maximum with no warning | `double()` before arithmetic, or check ranges |
| `A(i) = []` in a loop | O(n) per deletion | build a keep-mask and index once |

## Debugging

- `dbstop if error` then run: execution stops at the failing line with the workspace intact, which is worth more than any print statement. `dbstop if caught error` also stops inside `try` blocks; `dbstop if naninf` catches the silent-NaN class of bug; `dbstop in parse at 42` for a specific line.
- At the prompt: `dbstep` (next line), `dbstep in` (step into), `dbcont`, `dbquit`, `dbup`/`dbdown` to move between frames, `dbstack` for the call stack, and evaluate anything in the current workspace.
- `whos` for every variable's class, size, and bytes; `disp(size(x))` and `class(x)` on the operands before the operation that fails. `format long g` before printing anything you intend to verify numerically.
- Errors are `MException` objects: `try, f(); catch e, disp(e.identifier); disp(e.message); disp(e.stack(1)); end`, or `getReport(e)` for the full formatted trace. `lasterr` and `lastwarn` retrieve the previous ones.
- `profile on` around the real workload, `profile viewer` for the line-level report, or `profile report` to write an HTML file in a headless run. `timeit(@() f(x))` for a robust single-call timing; `tic`/`toc` for a rough one.
- `profile on -memory` adds peak-memory per line to the profile report, which is what you want when the failure is "out of memory" rather than "too slow".
- Octave: `keyboard` to break into the debugger at that line, `debug_on_error(1)`, `dbstop`, `disp` and `whos` work as in MATLAB; `lasterror` instead of `lasterr`, and there is no `profile viewer` GUI — `profshow` prints the table.

The three tells: a shape mismatch (print `size()` of both operands — "Matrix dimensions must agree" and "Assignment has more non-singleton rhs dimensions" are the same bug); a shadowed name (`which -all` shows two files, or a variable named after a function); and a comparison that can never be true (NaN, float equality, or `char` compared elementwise).

### A debugging session, start to finish

The report is "the batch run gives wrong numbers on the customer's data, no error, one column". Wrong-but-not-crashing narrows the search enormously, and the sequence below is the one that works.

```matlab
>> dbstop if naninf          % or `dbstop if error` for a hard failure
>> runBatch("customer_data")
```

Execution stops at the first NaN or Inf. `dbstack` shows the call chain; `whos` shows every variable's class, size and bytes — read the *class* column, because that is where this class of bug lives:

```matlab
K>> class(t.Temp), max(t.Temp), intmax(class(t.Temp))
ans =
    'int16'
ans =
       32767
ans =
       32767
```

The column arrived from the database as `int16` and has been summed ever since; it saturated at 32767 the moment the running total crossed it, and every later addition was a no-op. Nothing errors, nothing warns, and the plot looks plausible because saturation is a plateau, not a spike. The fix is at the boundary, not in the loop:

```matlab
t.Temp = double(t.Temp);          % once, where the data enters
assert(all(t.Temp <= 1e6), "unexpected magnitude in Temp");
```

Two more moves when the class is not the answer. `which -all mean` shows every file that could be answering a call, and two lines of output there means a shadowed builtin or a stale copy on the path. And `size()` of both operands immediately before the operation that looks wrong separates a shape bug from an arithmetic one — "Matrix dimensions must agree" and "Assignment has more non-singleton rhs dimensions than non-singleton subscripts" are the same defect reported at two different lines.

The fourth tell, on top of the three in the section above: a number that is *stable* but wrong, and a variable whose class is not `double`. Silent saturation, `single` precision where the data needed 53 bits, and an integer division that rounded are all this shape, and all of them are found by reading `class` and `intmax` rather than by stepping through code.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Unrecognized function or variable 'x'.` (older: `Undefined function or variable 'x'.`) | not on the path, misspelled, or a variable never assigned on this branch | `which -all x`; `exist('x','var')`; check the path and `startup.m` |
| `Index exceeds the number of array elements. Index must not exceed N.` (older: `Index exceeds matrix dimensions.`) | off-by-one, or an array that came back empty or smaller than assumed | `size`/`numel` before the index; check the previous computation |
| `Subscript indices must either be real positive integers or logicals.` | a 0, a negative, or a non-integer used as an index — often `x(i)` where `i` came from `find` on an empty result | `round`/`floor` deliberately, or index with the logical mask instead |
| `Matrix dimensions must agree.` | operands are not conformable for `*`, `+`, or `\` | print both `size()`; use `.*` if elementwise was intended |
| `Out of memory.` | the array does not fit in the address space | `clear` large temporaries, `single` precision, `sparse`, chunk the work, `matfile` for >2 GB |
| `The end operator must be used within an array index expression.` (Octave) | `end` outside `()` indexing, common when porting MATLAB code | use `numel(x)`/`size(x,1)` outside an index |
| `Cannot find an exact (case-sensitive) match for 'X'.` (R2021b+) | case mismatch; older releases resolved this silently | fix the case; on case-insensitive filesystems this hid for years |
| `'fitlm' requires Statistics and Machine Learning Toolbox.` | the function exists but its licence does not | install the toolbox, or replace the call with base-MATLAB code |

## Performance

Cost sits in four places: interpreter overhead per statement (a loop body costs tens of nanoseconds before any arithmetic), copies from growing or reshaping arrays, non-vectorised code that would map onto a BLAS/LAPACK call if written as a matrix operation, and graphics or file I/O hidden inside a loop.

Measure first with `profile on` around the real workload and `profile viewer` to read it; `timeit` for a reliable comparison of two implementations; `whos` to see which variable is actually large; `tic`/`toc` only for a rough sanity check.

Wins in order:

1. Vectorise the inner loop into array operations. A matrix expression calls compiled BLAS; a loop calls the interpreter once per element. This is where the 10-100x lives.
2. Preallocate every array that a loop writes into, and assign whole columns rather than elements.
3. Respect column-major order — make the innermost loop the first index, and operate on columns of a matrix rather than rows.
4. Use `sparse` for matrices that are mostly zero, and `single` precision when the data does not need 53 bits; both cut memory traffic, which is the real bottleneck for large arrays.
5. Keep data in memory in one array instead of a cell array of small arrays, and use `containers.Map` or a sorted vector with `ismember` instead of a linear `strcmp` search over a cell array.

The optimisation that is a waste of time: replacing a `for` loop with `arrayfun`/`cellfun`/`bsxfun` to "vectorise" it. `arrayfun` is a loop with extra call overhead (often slower), and `bsxfun` has been redundant since implicit expansion arrived in R2016b. Neither changes the complexity; only a real array expression or a compiled kernel does.

A second waste: measuring with `tic`/`toc` around a single call. The first call includes JIT warm-up and file parsing, so a `tic`/`toc` benchmark of a 5 ms function can report 300 ms and send you optimising the wrong line. Use `timeit`, which warms up and takes the median of many runs.

## Where it hurts at scale

- **No modules, no visibility.** A `+pkg` folder is the entire namespace system, resolution is by path, and a name collision is a silent shadow. Above a few dozen functions the path becomes the architecture, and nobody can describe it.
- **Dynamic typing with no static checker.** `arguments` blocks are runtime contracts. A typo in a field name of a struct or table is a runtime error in a code path your tests happened to skip.
- **Single dispatch, no generics.** Methods dispatch on the first argument only. There is no way to write "works for any numeric type" without `isa` chains or `varargin` gymnastics.
- **Two dialects, one codebase.** Every function you write for both MATLAB and Octave must stay inside the portable subset, and the subset excludes `arguments`, `string` and `matlab.unittest` — which is to say, the modern parts of the language.
- **Toolbox creep.** Each toolbox function added to a prototype is a licensing dependency that surfaces at deployment, not at review.

## Security

- `eval`, `evalin`, `assignin`, and `str2func` on a string built from a file, a UI field, or a network response is arbitrary code execution. Fix: an explicit `switch` over allowed operations, and `arguments`/`validateattributes` on the inputs; treat `eval` as a last resort that needs a review comment.
- `load()` of an untrusted `.mat`, and installing an untrusted `.mltbx` add-on or Octave `pkg`, executes attacker-supplied content — add-ons and startup files run code by design. Fix: only load data you produced, prefer `readmatrix`/`readtable`/`jsondecode` for interchange, and pin add-on versions.
- `system()`, `unix()`, and `dos()` with an interpolated string is shell injection: a filename containing `; rm -rf` runs. Fix: validate the argument against an allowlist pattern and quote it, or avoid the shell entirely.
- Credentials hard-coded in `startup.m`, a script, or a `database()` call are committed to the repository and copied into every `.mltbx` you ship. Fix: `getenv`, a secrets store, and never a literal password in a `.m` file.

## Review checklist

1. Every loop that grows or indexes an array preallocates first; no `A(end+1)` in a loop.
2. `size`/`numel` used for loop bounds; no `length` on a matrix.
3. No `==` against `NaN`, no float equality without a tolerance, no `==` between `char` arrays.
4. `size()` of both operands is known wherever a matrix operation or implicit expansion appears.
5. No shadowed builtins and no `i`/`j` as counters; `which -all` on any suspicious name.
6. Inputs validated with an `arguments` block, `narginchk`, or `validateattributes` at every public function.
7. No `eval`/`evalin`/`assignin`; dynamic dispatch via function handles or `str2func` with a checked name.
8. Functions live in files named after them, or in `+pkg` folders; no `addpath` calls buried in scripts.
9. Unit tests cover empty, `NaN`, scalar, and matrix-shaped inputs, and assert error identifiers rather than "some error".
10. Resources released via `onCleanup`; no `clear all` and no `global` in library code.
11. Anything claimed as an optimisation has a `profile` report or a `timeit` comparison behind it.
12. Any code that must run under Octave stays inside the portability table: no `arguments`, no `string`, no `matlab.unittest`, and a `%!test` path that CI actually executes.
13. Every toolbox function in the diff is named in the licensing note for the project.

## History and versions

| Release | Date | Why it matters to working code |
|---|---|---|
| R2013b | 2013 | `table`, the first serious answer to heterogeneous columnar data |
| R2014b | 2014 | HG2 graphics: handles are objects, `gca` returns a `matlab.graphics.axis.Axes` |
| R2015b | 2015 | The new execution engine (JIT) — the performance cliff between old and new code |
| R2016b | 2016 | Implicit expansion; `string` arrays; `timetable` |
| R2017a | 2017 | Double-quoted string literals |
| R2019a | 2019 | `matlab -batch` for headless CI |
| R2019b | 2019 | `arguments` blocks and `mustBe*` validators |
| R2022b | 2022 | `buildtool` and `buildfile.m` |
| R2026a | 2026-04 | Current release: `metafunction` introspection, JSON read/write as tables, faster startup |
| Octave 4.0 | 2015 | `classdef` support, the point at which OO code had a chance of running |
| Octave 7 | 2022-04-06 | The prototype LLVM JIT was **removed** — current Octave has no JIT at all |
| Octave 10 | 2025-03-25 | Current major line for most distributions before 11 |
| Octave 11.3.0 | 2026-06-01 | Current stable release |

MATLAB's version string is not the release name: `version` returns something like `26.1.0` for R2026a, and `ver` lists the toolboxes with their versions. Quote both in a bug report — a toolbox version is often the thing that changed.

Octave's versioning is ordinary semantic-ish numbering with frequent point releases (11.1.0 in February 2026, 11.2.0 in May, 11.3.0 in June). A `.m` file that depends on an Octave 11 behaviour will not run on the Octave 9 that ships with an older LTS distribution, which is the most common "it works on my machine" in Octave work.

## Primary sources and version checks

- [MATLAB documentation](https://www.mathworks.com/help/matlab/)
- [MATLAB release notes](https://www.mathworks.com/help/matlab/release-notes.html)
- [R2026a release highlights](https://www.mathworks.com/products/new_products/release2026a.html)
- [GNU Octave manual (current release)](https://docs.octave.org/latest/)
- [GNU Octave news and release announcements](https://octave.org/news.html)
- [GNU Octave 7 release notes — JIT removal](https://octave.org/NEWS-7.html)
