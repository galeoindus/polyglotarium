# Pascal / Delphi

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, structured, OOP (Object Pascal); static, nominal, strong; generics in `objfpc` or `delphi` mode; sets, records with methods, class helpers |
| Runtime or VM | Native code, no VM. RTL linked in; `string`, dynamic arrays and interface references are reference-counted, `class` instances are not |
| Dialects that matter | Free Pascal (`fpc`, open source, cross-platform) and Delphi (`dcc32`/`dcc64`, Windows-first, commercial). Turbo Pascal and ISO Pascal modes exist for porting |
| Package and build tool | `fpc` for units and programs; `lazbuild` for `.lpi`; `msbuild`/`dcc32` for `.dproj`. Packages are `.lpk` (Lazarus) or `.dpk` (Delphi) |
| Test runner | FPCUnit with `consoletestrunner` on FPC; DUnitX on Delphi |
| Linter | The compiler itself: `fpc -vw -vn -vh` plus `-Cr -Co`; no official Delphi linter (FixInsight, SonarDelphi are third party) |
| Formatter | JEDI Code Format (`jcf`), shipped with Lazarus as `jcf2`; the Delphi IDE has a built-in formatter |
| Debugger | gdb on an `-gl` build; the Lazarus and Delphi IDE debuggers |
| Profiler | `-pg` plus `gprof`; `-gh` (heaptrc) for allocations and leaks; Delphi Sampling Profiler |
| Release cadence | FPC ships occasional point releases (the documentation set served is 3.2.2, May 2021); Delphi ships a named release roughly annually. Check the current release |
| Where it is used | Windows line-of-business software (POS, ERP, billing, healthcare, industrial HMI), Lazarus cross-platform desktop tools, Inno Setup's script language |
| String model | FPC: `string` is `AnsiString` with `{$H+}`, `ShortString` without. Delphi 2009+ and `{$modeswitch unicodestrings}`: UTF-16 `UnicodeString` |

## Snapshot

Static, nominally typed, compiled to native code. One unit per `.pas` file, with an `interface` half every client compiles against and an `implementation` half that stays private — the unit is both the module and the compilation boundary, which is why compile times stay flat as a project grows and why a change to an `interface` rebuilds everything downstream.

Memory is mixed, and the mix is the bug. `string`, dynamic arrays and interface references are reference-counted and freed for you; `class` instances on the desktop compilers are not, and are released by an explicit `Free`. Every leak and half the access violations in a real codebase trace back to that asymmetry.

Array bounds are inconsistent by design. Static arrays take whatever bounds you write (`array[1..n]`, `array[0..n-1]`, `array['a'..'z']`), dynamic arrays created with `SetLength` are always 0-based, and `Low`/`High`/`Length` are the only portable way to talk about either. Code that assumes one convention and meets the other is the classic off-by-one.

Concurrency is OS threads: `TThread` with `Synchronize`/`Queue`, critical sections, and on Delphi the `System.Threading` task library and `TParallel`. There are no green threads and no shared-nothing default.

It is built into a single executable and run directly. It survives in Windows line-of-business software — POS, ERP and billing, healthcare, industrial control — in Lazarus/FPC cross-platform desktop tools, and as the embedded script language of products such as Inno Setup. Delphi dominates fiscal software in Brazil and parts of Europe, which is where much of the ecosystem's energy now sits.

## Free Pascal and Delphi: two compilers, one language

These are two implementations of the same language family with different owners, different licences and diverging edges. Knowing which one a project targets determines half the answers below.

**Free Pascal** is open source (GPL for the compiler, LGPL with a static-linking exception for the RTL and packages), self-hosting, and cross-compiles from one host to a long list of targets: `-Tlinux -Px86_64`, `-Twin64`, `-Tdarwin -Parm64`, `-Twince`, `-Tembedded`, `-Tgo32v2`, `-Twasm32`. Its documentation is a set of books — Language Reference, Programmer's Guide, User's Guide, RTL and FCL references — and the set currently served is version 3.2.2, dated May 2021. [cite:a8cc9ce2] Point releases are years apart, so check the current release before assuming a feature exists, and remember the development snapshots carry features the documentation does not.

**Delphi** is Embarcadero's commercial compiler, Windows-first (Win32/Win64, and Linux64 in recent versions), with the VCL and FMX frameworks, a large component market and the strongest database tooling in the Pascal world. Its language is a superset in places — inline variables and type inference, custom managed records, `[Weak]` attributes — and behind FPC in others: no cross-compilation to ARM from a Windows host, no embedded targets.

**Modes** are how FPC bridges them. `-Mfpc` is the default and most restrictive; `-Mobjfpc` adds `Result`, exceptions, `const` parameters, properties and generics; `-Mdelphi` adds Delphi's syntax quirks (`@` behaviour, `out` params, class helpers) and is what you compile a Delphi unit with; `-Mtp` is Turbo Pascal 7 compatibility, `-Miso` the standard dialect. Put the mode in the source, not only on the command line, or the unit means different things to different callers:

```pascal
program hello;
{$mode objfpc}{$H+}     // objfpc dialect, AnsiString as `string`
```

The practical rules that follow:

- `{$H+}` (or `-Sh`) makes `string` an `AnsiString`; without it, `string` is a `ShortString` limited to 255 characters. `objfpc` and `delphi` modes usually imply it, but a unit that omits the directive inherits whatever the compiler was told.
- In FPC, `string` is `AnsiString` — bytes with a code page. In Delphi 2009 and later, `string` is `UnicodeString` (UTF-16) and `Char` is two bytes; FPC follows with `{$modeswitch unicodestrings}` in Delphi mode.
- Generics need `objfpc` or `delphi` mode, and `specialize` is required in objfpc mode (`specialize TDictionary<string, Integer>`) but optional in Delphi mode — a difference that breaks a naive port.
- FPC's `-Mdelphi` is a *syntax* mode, not a VCL emulation: a VCL application does not compile with FPC, and an LCL application does not compile with Delphi. Anonymous methods and inline variables are Delphi-only in practice.

## Language tour

```pascal
program tour;
{$mode objfpc}{$H+}

uses
  SysUtils;

type
  TColour = (cRed, cGreen, cBlue);
  TPoint = record
    X, Y: Double;
    function Length: Double;
  end;
  TShape = class
  private
    FName: string;
    FColour: TColour;
  public
    constructor Create(const AName: string);
    property Name: string read FName write FName;
    property Colour: TColour read FColour write FColour;
    function Describe: string; virtual;
  end;

function TPoint.Length: Double;
begin
  Result := Sqrt(X * X + Y * Y);
end;

constructor TShape.Create(const AName: string);
begin
  inherited Create;
  FName := AName;
  FColour := cRed;
end;

function TShape.Describe: string;
begin
  Result := Format('%s (%d)', [FName, Ord(FColour)]);
end;

var
  Shape: TShape;
  P: TPoint;
  Colours: set of TColour;
  I: Integer;
begin
  P.X := 3;
  P.Y := 4;
  WriteLn('length = ', P.Length:0:1);

  Colours := [cRed, cBlue];
  if cRed in Colours then WriteLn('red is set');

  Shape := TShape.Create('box');
  try
    WriteLn(Shape.Describe);
  finally
    Shape.Free;                       // no owner, no GC: this is the whole discipline
  end;

  for I := Low(TColour) to High(TColour) do
    WriteLn(Ord(I));
end.
```

The differences from C-family languages that matter most in review:

- `:=` is assignment, `=` is comparison, `<>` is not-equal. `@x` takes an address, `x^` dereferences.
- Procedures and functions are separate; a function assigns to `Result` (or to its own name, the old form that still compiles and hides bugs when something shadows it).
- Parameters are by value unless marked `var`, `out`, `const` or `constref`. `const` on a `string` or record avoids a copy and is the cheapest optimisation in the language.
- `and`/`or` are not guaranteed to short-circuit: use `and then` / `or else` when the second operand must not run.
- `case` works on ordinals and strings (Delphi, and FPC in objfpc/delphi mode) and does not fall through; there is no `break` inside it.
- `set of` is a bitmap of at most 256 elements — perfect for enum flags, wrong for anything larger. `in` tests membership.
- A record is copied on assignment; a class variable is a pointer and copying it aliases. Records can have methods and operators; classes are heap-allocated.
- `with Obj do ...` is legal and should be banned; a new field with the same name silently captures the assignment.

## Units and the interface contract

A unit is a `.pas` file with a fixed skeleton: `unit Name;`, an `interface` section, an `implementation` section, optional `initialization` and `finalization` sections, and `end.` as the last token.

```pascal
unit Config;

{$mode objfpc}{$H+}

interface

uses
  Classes, SysUtils;

type
  TConfig = class
  private
    FValues: TStringList;
    function GetValue(const Key: string): string;
    procedure SetValue(const Key, Value: string);
  public
    constructor Create;
    destructor Destroy; override;
    procedure LoadFromFile(const FileName: string);
    property Values[const Key: string]: string read GetValue write SetValue; default;
  end;

implementation

constructor TConfig.Create;
begin
  inherited Create;
  FValues := TStringList.Create;
  FValues.NameValueSeparator := '=';
  FValues.CaseSensitive := False;
end;

destructor TConfig.Destroy;
begin
  FValues.Free;                  // free owned objects first
  inherited Destroy;             // then the ancestor
end;

function TConfig.GetValue(const Key: string): string;
begin
  Result := FValues.Values[Key];     // TStringList already parses name=value
end;

procedure TConfig.SetValue(const Key, Value: string);
begin
  FValues.Values[Key] := Value;
end;

procedure TConfig.LoadFromFile(const FileName: string);
begin
  FValues.LoadFromFile(FileName);
end;

initialization
  // runs once per process, in unit initialization order

finalization
  // runs in reverse order at process exit

end.
```

Everything the `interface` names is public API and creates a compile dependency in every client. Everything in `implementation` is invisible, including its `uses` list — so a helper unit referenced only by the implementation belongs there, and moving a `uses` from `interface` to `implementation` is the standard fix for a circular unit reference.

Circular references are this model's one structural problem: `A` using `B` in its interface while `B` uses `A` in its interface does not compile. Fixes, in order of preference: move the `uses` to `implementation`; extract the shared types into a third unit; or forward-declare (`TShape = class;`) in `interface` and declare the body in `implementation`, which works when only pointers are exchanged.

`initialization`/`finalization` replace the C++ static-constructor problem, but they run in an order determined by the unit graph, and a unit that depends on another's initialized state without a `uses` edge will fail intermittently. Prefer an explicit `Init` call from the program file for anything that touches files, sockets or the registry.

## Project structure

```text
myapp.lpr / myapp.dpr        program file: the only unit with a main begin..end block
myapp.lpi                    Lazarus project (XML): units, search paths, build modes
myapp.dproj                  Delphi MSBuild project
src/                         units, one .pas per unit
src/mainform.pas             form unit
src/mainform.lfm / .dfm      the form's resource, linked by {$R *.lfm} in the unit
tests/                       FPCUnit or DUnitX test units plus a testrunner program
packages/*.lpk               Lazarus packages (*.dpk for Delphi runtime/design packages)
bin/                         executables (-FE)
lib/                         compiler unit output (-FU): build artefact, not source
```

Four misplacements account for most early failures. Putting `.pas` files next to the project file and then wondering why a clean build cannot find them. Pointing `-FU` at `src/`, so `.ppu` and `.o` artefacts sit among the sources and get committed. Hand-editing the `.lfm`/`.dfm` while the `.pas` still declares the old components, which fails at load with `Error reading ...`. And adding a unit to the folder but not to the `.lpi`/`.dproj` unit list, so the IDE builds it and the command line does not.

The form link is a compiler directive, not a build step: `{$R *.lfm}` in a Lazarus form unit (or `{$R *.dfm}` in Delphi) embeds the resource into the executable, and the `.lfm`/`.dfm` and the `.pas` must be committed together or the form loads a component that no longer exists.

A Lazarus program file, for reference, is short and entirely boilerplate:

```pascal
program MyApp;
{$mode objfpc}{$H+}

uses
  Interfaces, Forms, MainForm;

{$R *.res}

begin
  RequireDerivedFormResource := True;
  Application.Scaled := True;
  Application.Initialize;
  Application.CreateForm(TMainForm, MainForm);
  Application.Run;
end.
```

## Toolchain

```bash
# create: FPC has no project generator. The Lazarus IDE (Project > New Project)
# writes the .lpi and a program file; a console program is a single .pas file.
fpc -Mobjfpc -Sh hello.pas                 # build one program; units found on the path
lazbuild myapp.lpi                         # build a Lazarus project
lazbuild --build-all myapp.lpi             # full rebuild, ignore cached state
msbuild MyApp.dproj /p:Config=Release /p:Platform=Win64   # Delphi
dcc32 -B MyApp.dpr                         # Delphi command-line compiler, full rebuild

# dependencies: units on the search path, or installed packages
fppkg list                                 # installed FPC packages

# build with checks on: the strict development build
fpc -Mobjfpc -Sh -O2 -gl -Cr -Co -Ci -Ct -vw -Fu./src -FE./bin -FU./lib hello.pas
./bin/hello

# test
fpc -Mobjfpc -Sh -gl -Sa -Fu./src -Fu./tests tests/testrunner.pas
./tests/testrunner --all --format=plain

# lint: the compiler's own diagnostics, promoted to build failures
fpc -Mobjfpc -Sh -vw -vn -vh -Fu./src hello.pas

# format
jcf -config=jcfsettings.cfg -R src -inplace -y

# type-check only (no link)
fpc -Mobjfpc -Sh -Cn -Fu./src hello.pas

# debug and profile
gdb ./bin/hello
fpc -pg -O2 hello.pas && ./hello && gprof ./hello gmon.out
fpc -gh -gl hello.pas && ./hello           # heaptrc report printed at exit

# release build: optimised, no checks, symbols stripped afterwards
fpc -Mobjfpc -Sh -O3 -Fu./src -FE./bin hello.pas
strip ./bin/hello
lazbuild --bm=Release myapp.lpi            # named build mode from the .lpi

# CI on Linux
fpc @release.cfg -Fu./src hello.pas        # @file reads extra options, like a response file
valgrind --leak-check=full --error-exitcode=1 ./tests/testrunner --all
```

Switches worth memorising: `-Sh` long strings, `-Sd` Delphi syntax, `-Sa` assertions, `-Cr` range checks, `-Co` overflow checks, `-Ci` I/O checks, `-Ct` stack checks, `-CR` verify method calls, `-gl` line info, `-gs` stack frames, `-gh` heaptrc, `-pg` gprof, `-Fu` unit search path, `-FE` executable directory, `-FU` unit output directory, `-o` output name, `-T` target OS, `-P` target CPU, `-d` define, `-B` rebuild everything, `-Cn` compile without linking, `-vw -vn -vh` warnings, notes and hints.

Delphi's equivalents: `-B` full rebuild, `-Q` quiet, `-U` unit search path, `-I` include path, `-N` unit output directory, `-E` executable output directory, `-D` conditional define, `-H+` long strings.

## Where the code still runs

The honest geography, because it decides whether a question about this language is about maintenance or about new development:

- **Windows line-of-business.** POS terminals, retail back office, pharmacy and clinic systems, ERP and billing, warehouse and logistics, industrial HMI and SCADA front ends. These are Delphi VCL applications talking to SQL Server, Firebird or Oracle through `FireDAC` or `dbExpress`, often ten to twenty years old, still shipping.
- **Fiscal and tax software**, especially in Brazil, where Delphi is the default for `NF-e` and state tax integration, and in parts of southern and eastern Europe for invoicing.
- **Desktop utilities and tools.** Lazarus/FPC is behind Double Commander, CudaText, PeaZip and a long tail of cross-platform tools that needed a native binary and a form designer without a runtime dependency.
- **Installer and macro scripting.** Inno Setup's `[Code]` sections are a Pascal dialect compiled into the installer; so are many in-house macro languages. If you have written an installer event function, you have written Pascal.
- **Embedded and retro targets.** `-Tembedded`, `-Twince` and `-Tgo32v2` keep DOS, Windows CE and bare-metal ARM projects building; `-Twasm32` and Pas2JS compile Pascal to WebAssembly and JavaScript.

What it is not: a web-backend or data-science language. There are frameworks (`fcl-web`, `mORMot`, Delphi's RAD Server, `Brook`, `Horse`), and they work, but the hiring pool and the library ecosystem are elsewhere. New development in this language is nearly always an extension of an existing Delphi or Lazarus product.

## Idioms that matter

- Treat `interface` as public API: it is the compile-time dependency edge, so keep helpers in `implementation` or a private unit.
- Every `Create` goes inside `try ... finally obj.Free end`; class instances on the desktop compilers have no other owner.
- Prefer `FreeAndNil(x)` to `x.Free` when the reference outlives the block — it nils it too, so a second free is harmless and a later `Assigned` check is meaningful.
- Turn on `-Cr -Co` (or `{$R+}{$Q+}`) for every debug build; range and overflow checks are off by default and silent corruption is the alternative.
- Never index an array by a literal bound: use `Low(a)..High(a)` and `Length(a)`, because static arrays follow their declared bounds and dynamic arrays are 0-based.
- `const` for read-only parameters — without it a `string` or record argument is copied; `var` for out-parameters, `out` when the callee must assign.
- Use `and then` / `or else` when the second operand must not run (nil checks, bounds checks); plain `and`/`or` are not guaranteed to short-circuit.
- Money in `Currency` or integer minor units, never `Single`/`Double`; compare floats with an epsilon, never `=`.
- Build strings in a loop with `TStringBuilder`; `s := s + x` reallocates and copies the whole string every iteration.
- `string` is not one type across compilers or modes: in FPC its meaning follows `{$H}`/`-Sh`, and in Delphi 2009+ it is `UnicodeString` (UTF-16). Convert explicitly (`UTF8Encode`, `UTF8Decode`, `TEncoding`) at every file, socket and database boundary.
- Avoid `with`: it hides which record is being written, and a new field with the same name silently captures the assignment.
- Override `Destroy` with `override` and call `inherited Destroy` last; forgetting the `override` keyword creates a new method that never runs and leaks the ancestor's fields.

## Common tasks, with code

A complete console program — a word counter with a record result and a `try..finally` around the one allocation:

```pascal
program wc;
{$mode objfpc}{$H+}

uses
  SysUtils, Classes;

type
  TWordCount = record
    Lines, Words, Bytes: Int64;
  end;

function CountText(const S: string): TWordCount;
var
  I: Integer;
  InWord: Boolean;
begin
  Result := Default(TWordCount);
  Result.Bytes := Length(S);
  InWord := False;
  for I := 1 to Length(S) do          // strings are 1-based
  begin
    if S[I] = #10 then Inc(Result.Lines);
    if S[I] in [' ', #9, #10, #13] then
      InWord := False
    else if not InWord then
    begin
      InWord := True;
      Inc(Result.Words);
    end;
  end;
end;

var
  Data: TStringList;
  WC: TWordCount;
begin
  if ParamCount < 1 then
  begin
    WriteLn(StdErr, 'usage: wc FILE');
    Halt(1);
  end;
  Data := TStringList.Create;
  try
    Data.LoadFromFile(ParamStr(1));
    WC := CountText(Data.Text);
    WriteLn(Format('%8d %8d %8d %s', [WC.Lines, WC.Words, WC.Bytes, ParamStr(1)]));
  finally
    Data.Free;
  end;
end;
```

A dictionary with generics — note the `specialize` keyword that objfpc mode requires and Delphi mode does not:

```pascal
{$mode objfpc}{$H+}
uses Generics.Collections, SysUtils;

var
  Cache: specialize TDictionary<string, Integer>;
  N: Integer;
begin
  Cache := specialize TDictionary<string, Integer>.Create;
  try
    Cache.AddOrSetValue('hits', 1);
    if Cache.TryGetValue('hits', N) then
      WriteLn('hits = ', N);
  finally
    Cache.Free;
  end;
end;
```

Reading a file line by line without slurping it, and writing it back atomically:

```pascal
var
  Src, Dst: TextFile;
  Line: string;
begin
  AssignFile(Src, 'in.txt');
  Reset(Src);
  try
    AssignFile(Dst, 'out.txt.tmp');
    Rewrite(Dst);
    try
      while not Eof(Src) do
      begin
        ReadLn(Src, Line);
        WriteLn(Dst, UpperCase(Line));
      end;
    finally
      CloseFile(Dst);
    end;
  finally
    CloseFile(Src);
  end;
  RenameFile('out.txt.tmp', 'out.txt');
end;
```

Delphi-only names that do not exist in FPC's RTL: `TFile.ReadAllText`, `TFile.WriteAllText`, `TParallel.For`, `TTask.Run`, `TObjectList<T>`, inline variables (`for var I := 0 to N do`), `TArray<string>`. Those are what fails to resolve on a port.

## Testing and CI

FPCUnit is the FPC test framework: descend from `TTestCase`, put test methods in a `published` section, register the class in `initialization`, and drive it from a runner program built on `consoletestrunner`.

```pascal
unit ConfigTests;

{$mode objfpc}{$H+}

interface

uses
  Classes, SysUtils, fpcunit, testregistry, Config;

type
  TConfigTest = class(TTestCase)
  published
    procedure TestRoundTrip;
    procedure TestMissingKeyIsEmpty;
  end;

implementation

procedure TConfigTest.TestRoundTrip;
var
  C: TConfig;
begin
  C := TConfig.Create;
  try
    C['host'] := 'db.internal';
    AssertEquals('db.internal', C['host']);
  finally
    C.Free;
  end;
end;

procedure TConfigTest.TestMissingKeyIsEmpty;
var
  C: TConfig;
begin
  C := TConfig.Create;
  try
    AssertEquals('', C['absent']);
  finally
    C.Free;
  end;
end;

initialization
  RegisterTest(TConfigTest);

end.
```

```pascal
program testrunner;
{$mode objfpc}{$H+}

uses
  consoletestrunner, ConfigTests;

var
  App: TTestRunner;
begin
  App := TTestRunner.Create(nil);
  try
    App.Initialize;
    App.Title := 'Config tests';
    App.Run;
  finally
    App.Free;
  end;
end.
```

`./tests/testrunner --all --format=plain` runs every registered test; `--list` lists them; the exit code is non-zero on failure, which is all CI needs. On Delphi the equivalent is DUnitX — `[TestFixture]`, `[Test]`, `[Setup]`/`[TearDown]` attributes, `Assert.AreEqual`, and `TDUnitXConsoleRunner` or TestInsight.

A CI pipeline that catches the failures this language actually produces:

```bash
set -euo pipefail
fpc -iV                                     # record the compiler version in the log
fpc -Mobjfpc -Sh -gl -Cr -Co -Ci -Ct -Sa -vw -vn -vh \
    -Fu./src -Fu./tests -FE./bin -FU./lib tests/testrunner.pas
./bin/testrunner --all --format=plain
valgrind --leak-check=full --error-exitcode=1 ./bin/testrunner --all
fpc -Mobjfpc -Sh -O3 -Xs -Fu./src -FE./bin ./src/hello.pas
```

Two notes that save an afternoon each. `-gh` (heaptrc) plus `-gl` (line info) together produce a leak report with allocation line numbers; `-gh` alone gives addresses. And `-B` on the first CI build, because a stale `.ppu` in `lib/` will happily link against a unit that no longer matches its source.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Off-by-one on a declared array bound | `ERangeError` with checks on, wrong neighbour data with checks off | size from the domain, index with `Low`/`High` |
| Dynamic array treated as 1-based | first element never written, last index raises | `SetLength(a, n)` gives `a[0]..a[n-1]` |
| Class instance never freed | memory grows per operation, heaptrc lists the allocation line | `try..finally Free` at every `Create` |
| Use after free / double free | access violation or corrupted heap at a later, unrelated point | `FreeAndNil`, and never keep a borrowed reference past the owner's scope |
| Method called on a nil reference | access violation at address 0, no useful frame | `Assigned(obj)` before the call; initialise fields in the constructor |
| `except` with an empty body | failure vanishes, caller sees a plausible wrong result | log `E.ClassName`/`E.Message` and `raise;` (bare re-raise) |
| `Create` outside `try..finally` | leak only on the exception path, so tests pass | allocate first, then enter `try` |
| `FillChar`/`Move` over a managed type | refcount destroyed; crash or leak at an unrelated `Free` | only on plain records and buffers; use `Finalize`/`SetLength` for managed fields |
| UTF-8 and UTF-16 mixed | mojibake, or text that grows on each round trip | explicit conversion at every boundary; never cast bytes to `string` |
| Integer overflow wraps | negative totals, absurd offsets | `-Co`, and `Int64` for accumulators |
| `/` used where integer division was meant | result is a float, comparisons and indexes break | `div` and `mod` for integers |
| Interface implemented without refcounting | object freed while still referenced, or never freed | descend from `TInterfacedObject`, or implement `_AddRef`/`_Release` deliberately |
| `.dfm`/`.lfm` edited by hand | `Error reading ...` at form creation | edit in the IDE, or keep resource and unit in one commit |

## Debugging

Build with line info (`fpc -gl`) and with optimisations off while investigating; `-gl` is what makes gdb resolve unit and line. Attach with `gdb ./bin/hello` (or `gdb -p` with the process id), then `run`, `bt`, `frame N`, `info locals`, `p obj.Field`, `break unit1.pas:42`, `watch -l obj.FCount`.

- `-Cr -Co -Ci -Ct` convert silent corruption into an exception at the exact line. This is the highest-value flag set in the language: a range error with a line number beats an access violation with none.
- `-gh` (heaptrc) prints every unfreed block with its allocation line at exit; `HEAPTRC="log=heap.log nohalt"` redirects it and continues past a heap error.
- `break fpc_raiseexception` in gdb stops at every raise, which is how you get a stack for an exception the program later swallows.
- `-Sa` enables `Assert(cond, 'msg')`; assertions are compiled out without it, so a green build proves nothing about them.
- `-gl` plus the `lineinfo` unit turns a bare runtime error number into a unit/line backtrace; without it a crash reports only `Runtime error 216`.
- In the IDE, turn on language-exception notification in the debugger options, otherwise the debugger only stops on access violations and you never see the `raise` that started it.
- `gdb -batch -ex run -ex bt ./bin/hello` gives a stack in CI logs, where nobody can open an interactive session.
- `watch -l obj.FCount` (a data breakpoint) finds the statement that overwrites a field, when the crash happens long after the write.

A stack trace here tells you the unit and line of the fault, not the owner of the object — so the frame above the fault is usually where the wrong lifetime was decided. Three tells: an access violation at address 0 or at a small constant means a nil or freed object reference; a runtime error 201/215 at a line that looks correct means a bounds or overflow problem one statement earlier; a crash inside `Free` or `_LStrClr` means memory was corrupted earlier, usually by `FillChar`, `Move` or an off-by-one write, and `bt` will not name the real culprit.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Fatal: Can't find unit X used by Y` | unit not on the search path, or not compiled | add `-Fu` with the directory, or add the package to the project |
| `Error: Identifier not found "X"` | not in scope: missing `uses`, wrong unit, or declared later in the same unit | add the unit to `uses`, check `interface` vs `implementation` |
| `Error: Incompatible types: got "LongInt" expected "PChar"` | string/pointer mismatch at an API boundary | convert explicitly (`PChar(s)`, `StrPas`, `AnsiString`) |
| `Error: Forward declaration not solved "X"` | the `implementation` signature differs from the `interface` one | make the parameter list identical |
| `Error: Wrong number of parameters specified for call to "X"` | a defaulted or `overload`ed routine resolved to the wrong declaration | check `overload` directives and `const`/`var` markers |
| `Error: Generics without specialization cannot be used as a type` | objfpc mode needs the keyword | write `specialize TList<Integer>` |
| `Runtime error 201` | range check failed: an index or subrange out of bounds | look at the index expression, one statement up |
| `Runtime error 204` | invalid pointer operation: freeing something not on the heap, or a double free | `FreeAndNil`, one owner per object |
| `Runtime error 216` | general protection fault, usually a nil dereference | `Assigned`, then gdb `bt` |
| `Runtime error 217` | unhandled exception reached the top | add a handler that logs `E.ClassName` and re-raises |
| `EAccessViolation` / `EInvalidPointer` | nil or dangling object reference | rebuild with `-gl -Cr`, run under gdb, check lifetimes |
| `EConvertError: ... is not a valid integer value` | `StrToInt` on unvalidated input | `TryStrToInt`, or validate first |

## Performance

Cost lives in string work, heap churn and property access, not arithmetic. A property read is a function call, `Format` walks a format string with a `TVarRec` array, `TStringList.IndexOf` is a linear scan, and every `SetLength` growth copies. A database round trip or a VCL repaint will dominate all of it.

Measure first: `fpc -pg` plus `gprof` for a console program; the Delphi Sampling Profiler for a real application, because it needs no special build; `-gh` for allocation counts, since the count per operation tells you whether the cost is allocation or computation; `TStopwatch` around the suspect loop as a sanity check. Keep `-O2` off while measuring and on while confirming — optimisations move the hot line.

Wins, in order:

1. A better algorithm or a better query — the fastest loop is the one not run.
2. `TStringBuilder` instead of `+` in a loop; `s := s + x` reallocates and copies the prefix.
3. Stop creating and freeing objects per iteration: reuse one instance, pool them, or make the type a record.
4. `const` on record and string parameters, to remove the copy at every call.
5. Cache a property read in a local: `for I := 0 to List.Count - 1` re-reads `Count` through a getter each pass.
6. Preallocate dynamic arrays with one `SetLength` instead of growing inside the loop.
7. `-O2`/`-O3` and whole-program optimisation at release, after the first six.

The waste of time: hand-unrolling loops and rewriting `if` chains as `case` for speed. The compiler already emits a jump table for an ordinal `case`, and the profile almost never points at the branch — it points at the allocation or the string copy.

## Security

- SQL built by concatenation into `Query.SQL.Text` gives injection. Use parameters (`ParamByName('name').AsString`) and never interpolate identifiers.
- Length taken from input into `StrPCopy`, `StrLCopy`, `Move` or `CopyMemory` gives a buffer overflow. Bound every copy by the real destination size and prefer `SetLength` plus a checked `Move`.
- `TReader.ReadComponent` or `ReadComponentRes` on untrusted data instantiates the class names in the stream. Never stream objects from an untrusted source; parse a plain format instead.
- Certificate verification switched off — an empty `VerifyMode` on the SSL IO handler (`TIdSSLIOHandlerSocketOpenSSL`), or an `OnVerifyPeer` handler that always returns true — turns TLS into plaintext. Keep verification on and fix the certificate, not the check.
- File paths built from user input in `TFile.ReadAllText`, `AssignFile` or `TFileStream` give arbitrary read and write. Canonicalise the path and confirm it stays under the intended root.
- `Random`/`RandomRange` are not cryptographic. Use the OS CSPRNG (`BCryptGenRandom` on Windows, `/dev/urandom` elsewhere) for tokens, session ids and password resets.
- `LoadLibrary('foo.dll')` with a bare name is a DLL-hijack path on Windows. Load by full path from a directory only the installer can write.
- Returning `E.Message` or a stack trace to the client leaks SQL, paths and table names. Log it, return a generic message and a correlation id.
- `TRegistry` writes inherit the process's permissions; a service running as `LocalSystem` and writing a user-writable path is a privilege-escalation primitive.

## Review checklist

1. Every `Create` is inside `try..finally Free`, including on the early-return paths.
2. Every array index is derived from `Low`/`High`/`Length`, and no code assumes 1-based or 0-based without a comment.
3. Every `except` either logs and re-raises, or handles a specific exception class by name.
4. Debug builds carry range and overflow checks; the release build is the only one that does not.
5. Anything address-sized is `NativeInt`/`PtrInt`, not `Integer`.
6. Every string crossing a file, socket, database or API boundary is converted explicitly, not cast.
7. Money and quantities are `Currency` or integer minor units.
8. `Assigned` is checked before a method call through a reference that can be nil.
9. No `with` block, no `FillChar`/`Move` on a record with managed fields.
10. Interface implementations descend from `TInterfacedObject` or implement refcounting on purpose.
11. `.dfm`/`.lfm` changes are in the same commit as the unit change that matches them.
12. String building inside a loop uses `TStringBuilder`.
13. `uses` in `interface` is minimal; anything only the implementation needs sits in `implementation`.

## Primary sources and version checks

- [Free Pascal online documentation](https://www.freepascal.org/docs.html)
- [Free Pascal Language Reference guide](https://www.freepascal.org/docs-html/ref/ref.html)
- [Free Pascal User's Guide (compiler options and messages)](https://www.freepascal.org/docs-html/user/user.html)
- [Free Pascal and Lazarus wiki](https://wiki.freepascal.org/)
- [Delphi Language Guide (Embarcadero DocWiki)](https://docwiki.embarcadero.com/RADStudio/en/Delphi_Language_Guide)

Checked December 2026. The FPC documentation set served from `freepascal.org` is version 3.2.2, dated May 2021, so any feature newer than that is documented only in the compiler's own `docs/` tree and its release notes — check the current release before relying on it. The DocWiki URL is version-agnostic and resolves to whichever Delphi release is current, so record the release name you read it against.
