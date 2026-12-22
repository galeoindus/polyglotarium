# Ada

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, modular, OO via tagged types, tasking and contracts in the language. Strong static typing, nominal, no implicit conversion |
| Runtime or VM | GNAT runtime (`libgnat`) — exceptions, tasks, containers, `Text_IO`. Compiled to native code; no VM |
| Package and build tool | Alire (`alr` + `alire.toml`) over GPR projects (`gprbuild`, `*.gpr`); `gnatmake` for a single-unit build |
| Test runner | AUnit (`alr with aunit`), run from a test-driver executable; `gnattest` generates the stub harness |
| Linter | `gnatcheck` (rule checker) plus `-gnatwa` warnings; `gnatprove` for contract and flow proof |
| Formatter | `gnatpp` (GNAT Pro); otherwise `-gnaty` style checks and editor indentation in GNAT Studio or Emacs `ada-mode` |
| Debugger | `gdb` (Ada-aware, task-aware), GNAT Studio |
| Profiler | `gprof` (`-pg`), `perf`; GNATcoverage for coverage and MC/DC |
| Release cadence | The language is an ISO standard revised about once a decade — 1983, 1995, 2005, 2012, 2022 (ISO/IEC 8652:2023). GNAT follows the GCC release cycle; check the current release |
| Where it is used | Avionics (DO-178C), rail signalling (EN 50128), satellites and launchers, medical devices, defence, and high-integrity back ends where memory bugs must be absent by construction |
| Memory model | Scope-based: objects live in the enclosing block, `access` types give indirection, `Unchecked_Deallocation` is the only free. The safe default is `Ada.Containers`, with `Bounded_` variants that never touch the heap |
| Concurrency model | In the language: `task` types for execution, `protected` types for shared state with automatic mutual exclusion, `entry` calls for rendezvous, all scheduled by the GNAT runtime |
| Language versions | Ada 83, 95, 2005, 2012, 2022; the compiler selects with `-gnat95`/`-gnat05`/`-gnat12`/`-gnat2022`. SPARK is a provable subset, not a separate language |
| Editor / IDE | GNAT Studio, Emacs `ada-mode`, VS Code with the Ada Language Server (`als`) |
| Package registry | Alire crates (`alire.toml` pins, `alr with`), plus vendored GPR projects; no language-wide module registry |

## Snapshot

Ada is nominally and strongly typed: two integer types with the same representation are different types, and every conversion is written out. Subtypes carry ranges and the compiler inserts a check at every assignment, index, conversion and arithmetic operation, so an out-of-range value raises `Constraint_Error` where it appears rather than corrupting memory later.

Memory is managed by scope: objects live in the enclosing block, `access` types exist for indirection, and `Unchecked_Deallocation` is the only way to free. The safe default is `Ada.Containers` with `Bounded` variants that never touch the heap — which is why a well-written Ada program has no allocation in its steady state at all.

Concurrency is part of the language: `task` types for execution, `protected` types for shared state with automatic mutual exclusion, `entry` calls for rendezvous, scheduled by the GNAT runtime. That is the biggest difference from C or C++ here: a data race requires deliberately bypassing the type system, because shared unprotected variables are the exception, not the default.

It is built with `gprbuild` from a project file (or `alr build`, which generates one) and runs as a native binary. Today it is used in avionics, rail signalling, satellites and launchers, medical devices, defence systems, and increasingly in high-integrity back-end services where a whole class of memory bugs must be absent by construction rather than tested away.

The maintainer's reality: the code you inherit is probably correct and undocumented, the toolchain is pinned because re-qualifying a compiler is a project, and the hardest part of any change is proving to an auditor that it preserved the properties the original was certified for.

## Language tour

The type system is the language. Everything below is a distinct type, and none of it converts implicitly.

| Construct | What it buys |
|---|---|
| `type T is range 1 .. 100;` | a distinct integer type; `T` and `Integer` never mix |
| `subtype S is Integer range 0 .. 100;` | same type, narrower range, checked on assignment |
| `type F is delta 0.01 digits 15;` | decimal fixed point; exact money arithmetic without a library |
| `type M is mod 2 ** 32;` | modular type; wraps by definition, no check |
| `type R is record ... end record;` | plain aggregate |
| `type T is tagged record ... end record;` | extensible, the basis of OO dispatch |
| `type A is array (Positive range <>) of X;` | unconstrained array; bounds travel with the value |
| `type P is access all X;` | general access type; `not null access` removes a null class |

Packages split into a spec (`.ads`) that clients see and a body (`.adb`) that they do not. That split is the whole module system, and it is stricter than a header file: a client cannot name anything that is not declared in the spec, and a circular `with` between specs is a compile error with no flag to override it.

```ada
package Orders is
   type Cents is delta 0.01 digits 15;

   subtype Quantity is Integer range 1 .. 1_000;

   type Item is record
      Id         : Positive;
      Qty        : Quantity;
      Unit_Price : Cents;
   end record;

   type Item_Array is array (Positive range <>) of Item;

   function Line_Total (I : Item) return Cents
     with Pre  => I.Qty in Quantity,
          Post => Line_Total'Result >= 0.0;

   function Total (Items : Item_Array) return Cents;
end Orders;

package body Orders is
   function Line_Total (I : Item) return Cents is
   begin
      return I.Qty * I.Unit_Price;
   end Line_Total;

   function Total (Items : Item_Array) return Cents is
      Sum : Cents := 0.0;
   begin
      for I of Items loop
         Sum := Sum + Line_Total (I);
      end loop;
      return Sum;
   end Total;
end Orders;
```

Note `I.Qty * I.Unit_Price`: the predefined `*` for a fixed-point type takes an integer on one side, so the multiplication is exact and there is no cast to get wrong. Writing `Cents (I.Qty) * I.Unit_Price` would be two fixed-point operands and would not compile.

Tagged types give dynamic dispatch without a vtable you manage: `type Shape is abstract tagged record ... end record;` with `function Area (S : Shape) return Float is abstract;`, and a derived `type Circle is new Shape with record Radius : Float; end record;` that says `overriding function Area (S : Circle) return Float;`. `abstract` on the type prevents instantiation, `abstract` on the primitive prevents a missing body, and `overriding` makes the compiler reject a method that does not actually override — Ada 2005 added it precisely because a typo in a dispatch name is otherwise silent.

Tasking and protected objects are the concurrency model:

```ada
package Counter is
   protected type Tally is
      procedure Add (N : Integer);
      function Value return Integer;
   private
      Sum : Integer := 0;
   end Tally;
end Counter;

package body Counter is
   protected body Tally is
      procedure Add (N : Integer) is
      begin
         Sum := Sum + N;
      end Add;

      function Value return Integer is
      begin
         return Sum;
      end Value;
   end Tally;
end Counter;
```

Every call into `Tally` is mutually exclusive by construction. There is no lock to forget and no way to read `Sum` without the guard.

## Numerics, money and fixed point

Ada gives you three numeric worlds and expects you to pick one deliberately.

| Kind | Declaration | Arithmetic | Use for |
|---|---|---|---|
| Integer types | `type Qty is range 0 .. 1_000;` | exact, checked | counts, identifiers, anything discrete |
| Ordinary fixed point | `type Volt is delta 0.001 range -10.0 .. 10.0;` | binary `Small`, exact within the delta | physical units, DSP, hardware scaling |
| Decimal fixed point | `type Money is delta 0.01 digits 15;` | decimal `Small`, exact, rounds on conversion | currency, invoices, anything a human reads |
| Floating point | `Float`, `Long_Float`, `Long_Long_Float` | IEEE binary, approximate | measurement, geometry, anything after a `sqrt` |

The decimal fixed-point type is the one people do not expect in a compiled language, and it is why Ada needs no money library:

```ada
with Ada.Text_IO;
with Ada.Text_IO.Editing;

procedure Invoice is
   type Money is delta 0.01 digits 11;      --  9 integer digits, 2 decimals

   Net : constant Money := 1_234.56;
begin
   Ada.Text_IO.Put ("net ");
   Ada.Text_IO.Editing.Put
     (Net, Ada.Text_IO.Editing.To_Picture ("ZZZ,ZZZ,ZZ9.99"));
   Ada.Text_IO.New_Line;
end Invoice;
```

The picture has to be able to hold every value of the type: `To_Picture` raises `Picture_Error` if the string cannot accommodate the full range of `Money`, so a `digits 11` type with a six-integer-digit picture fails at elaboration rather than at the first large invoice.

VAT is where the type system earns its keep. Fixed point times fixed point is **not** defined by the language — the result would need a type whose `Small` is the product of the two `Small` values, and no compiler will invent one. What compiles is fixed point times a universal integer, then division:

```ada
   Rate_Pct : constant := 18;                       -- universal integer, no type
   Vat      : constant Money := Net * Rate_Pct / 100;
   Gross    : constant Money := Net + Vat;
```

The multiplication by a universal integer is exact, and the division rounds to the nearest representable `Money` value. That is the behaviour tax wants, and it is why real Ada money code is written as "scale by an integer, divide last".

Things that bite:

- **`delta` too coarse.** `type Money is delta 0.1 digits 10;` cannot represent paise at all; every assignment rounds and the error accumulates across a report. Choose `delta` from the smallest unit the domain has, not from the display format.
- **Mixing `Float` and fixed point.** There is no implicit conversion in either direction, and `Money (Some_Float)` truncates toward zero rather than rounding. Convert through `Long_Float` and round explicitly, or keep the whole calculation in fixed point.
- **`'Image` is not a format.** In Ada 2012, `Integer'Image (7)` is `" 7"` with a leading space; Ada 2022 changed it to `"7"`. A column that lines up under one compiler and not the other is this, not the font. Use `Ada.Text_IO.Integer_IO.Put` with an explicit `Width`, or `Ada.Text_IO.Editing` for money, or define `Put_Image` (Ada 2022) for a type you own.
- **Overflow in an intermediate.** `A * B / C` can overflow inside `A * B` even when the final result fits. Divide first where the domain allows, or compute in a wider type and convert into a constrained subtype so the check lands on the conversion.
- **`'Small` is a representation attribute, not a range.** Two fixed-point types with the same `delta` are still different types, and a conversion between them rounds. Writing the conversion once in a named function is cheaper than auditing it at every call site.

`Ada.Numerics.Big_Numbers.Big_Integers` (Ada 2022) covers the case no machine type is wide enough: `Big_Integer` with `To_Big_Integer`/`To_Integer` conversions, which is what an identifier or a hash wants when it will not fit in 64 bits.

## Project structure

```text
hello/
├── alire.toml              # crate name, version, dependencies, executables
├── hello.gpr               # project file: source dirs, object dir, switches
├── src/
│   ├── hello.adb           # procedure Hello — the main program
│   ├── config.ads          # package Config — spec, the public contract
│   ├── config.adb          # package body — implementation
│   └── config-parser.ads   # child unit Config.Parser; dash in the file name is a dot
├── tests/
│   └── test_suite.adb      # AUnit driver; built and run separately
├── obj/                    # .o, .ali, binder files. Generated — never committed
├── bin/                    # executables. Generated
└── config/                 # Alire-generated GPR configuration. Generated
```

Beginners put declarations in the `.adb` body that callers need — a caller can only see the `.ads` spec, so anything public must be declared there, and moving it later changes every client. Second, they name the file `config.parser.adb` for child unit `Config.Parser`: GPR builds require `config-parser.adb`, and the mismatch produces "file not found" rather than a name error. Third, they create a circular `with` between two package specs — Ada forbids it outright, and the fix is a design change (a spec-only child, a generic parameter, or a callback), not a compiler flag.

## Toolchain

```bash
# create a project
alr init --bin hello             # executable crate: alire.toml, hello.gpr, src/hello.adb
alr init --lib mathlib           # library crate

# dependencies
alr with aunit                   # adds AUnit to alire.toml and the lock file
alr update                       # refresh the dependency solution
alr pin aunit=/path/to/local     # build against a local working copy

# build and run
alr build                        # debug profile, generates config/ then runs gprbuild
alr build --release
alr run hello
alr clean

# the same build without Alire
gprbuild -P hello.gpr -j0
gprbuild -P hello.gpr -j0 -cargs:Ada -gnata -gnatwa -gnatVa -g   # checks and all warnings
gnatmake -gnata -gnatwa -gnatVa -g src/hello.adb                 # single-unit build

# type-check / warnings only (no link)
gcc -c -gnatc -gnatwa -gnatVa -I src src/config.adb

# lint: rule checker
gnatcheck -P hello.gpr -rules
gnatcheck -P hello.gpr -from=rules.txt

# prove the contracts (SPARK subset)
gnatprove -P hello.gpr --level=2 --report=all
gnatprove -P hello.gpr --mode=prove --timeout=60

# format
gnatpp -P hello.gpr

# test
gprbuild -P tests/tests.gpr -j0 && ./bin/test_suite

# debug
gdb ./bin/hello
gcc -c -gnatG -gnatwa -I src src/config.adb     # dump the expanded source, checks visible

# profile
gprbuild -P hello.gpr -cargs -pg -largs -pg && ./bin/hello && gprof ./bin/hello gmon.out
perf record -g ./bin/hello && perf report
```

The switches that matter, and what each one actually turns on:

| Switch | Effect |
|---|---|
| `-gnatwa` | all warnings, including the ones off by default |
| `-gnatwae` | all warnings, and warnings are errors — the right CI setting |
| `-gnatVa` | validity checking: reading an uninitialised scalar raises instead of returning noise |
| `-gnato` | numeric overflow checks on arithmetic; GNAT enables this by default in recent releases — verify on your compiler |
| `-gnata` | assertions on, so `Pre`/`Post`/`pragma Assert` are checked at runtime |
| `-gnat2022` | select the Ada 2022 language version |
| `-gnatE` | dynamic elaboration checks, turning an order-dependent initialisation into an exception at first use |
| `-gnatG` | dump the expanded source where each implicit check is a visible call |
| `-gnatn` | enable inlining across units at `-O2` |
| `-gnatp` | suppress all checks — a security decision, not a speed switch |

## Common tasks, with code

**Read a line and parse it without crashing.** `Get` leaves the line terminator in the buffer, which is why the second read returns an empty value if you forget `Skip_Line`.

```ada
with Ada.Text_IO;         use Ada.Text_IO;
with Ada.Integer_Text_IO; use Ada.Integer_Text_IO;
with Ada.IO_Exceptions;

procedure Read_Count is
   N : Integer;
begin
   loop
      begin
         Get (N);
         Skip_Line;
         exit;
      exception
         when Ada.IO_Exceptions.Data_Error =>
            Skip_Line;
            Put_Line ("not a number, try again");
         when Ada.IO_Exceptions.End_Error =>
            return;
      end;
   end loop;
   Put_Line ("count =" & Integer'Image (N));
end Read_Count;
```

**Accumulate an unknown number of strings.** `String` is a fixed-length array, so `S := S & C` in a loop copies the whole prefix every iteration — quadratic.

```ada
with Ada.Strings.Unbounded;  use Ada.Strings.Unbounded;
with Ada.Text_IO;

procedure Build_Report is
   Buffer : Unbounded_String;
begin
   for I in 1 .. 100 loop
      Append (Buffer, "line" & Integer'Image (I) & ASCII.LF);
   end loop;
   Ada.Text_IO.Put (To_String (Buffer));
end Build_Report;
```

**Call C.** Match the convention and the types exactly; a mismatch is undefined behaviour the compiler will not catch.

```ada
with Interfaces.C;         use Interfaces.C;
with Interfaces.C.Strings;
with Ada.Text_IO;

procedure Use_C is
   function Strlen (S : Interfaces.C.Strings.chars_ptr) return size_t
     with Import, Convention => C, External_Name => "strlen";
   Len : constant size_t := Strlen (Interfaces.C.Strings.New_String ("hello"));
begin
   Ada.Text_IO.Put_Line (size_t'Image (Len));
end Use_C;
```

**Bound a rendezvous in time** so a missing `accept` is a timeout rather than a deadlock:

```ada
select
   Worker.Done;                 -- entry call on the worker task
or
   delay 5.0;                   -- timeout branch
   Ada.Text_IO.Put_Line ("worker did not finish");
end select;
```

## Before and after: parsing untrusted input

A field device posts one line per measurement: `count=12`. The first version is the one everybody writes.

```ada
-- BEFORE
procedure Handle_Line (Line : String) is
   Eq : constant Natural := Ada.Strings.Fixed.Index (Line, "=");
   N  : constant Integer := Integer'Value (Line (Eq + 1 .. Line'Last));
begin
   Total := Total + N;
end Handle_Line;
```

Four defects, all of which are exceptions at run time and none of which is caught:

1. `Index` returns 0 when the separator is absent, so `Eq + 1` is 1 and the slice is the whole line — `"abc"` reaches `'Value` and raises `Constraint_Error`.
2. `'Value` accepts a leading sign and surrounding spaces but nothing else: `"12 "` is fine, `"1 2"` raises, `"1e3"` raises.
3. A value that fits the syntax but not the type (`"99999999999999999999"`) raises `Constraint_Error` from the conversion, not from the arithmetic, so the traceback points at the wrong place.
4. Nothing bounds the line length, so a large request is copied before it fails.

The rewrite makes the failure a value instead of an exception, so the caller decides what to do:

```ada
with Ada.Strings;          use Ada.Strings;
with Ada.Strings.Fixed;

package Line_Parsing is
   type Status is (Ok, Missing_Separator, Empty_Value, Not_A_Number, Out_Of_Range);

   Max_Digits : constant := 9;      -- largest count accepted, 999_999_999

   function Parse_Count (Line : String; Value : out Natural) return Status;
end Line_Parsing;

package body Line_Parsing is
   function Parse_Count (Line : String; Value : out Natural) return Status is
      Eq : constant Natural := Ada.Strings.Fixed.Index (Line, "=");
   begin
      Value := 0;

      if Eq = 0 then
         return Missing_Separator;
      end if;

      declare
         Tail : constant String :=
           Ada.Strings.Fixed.Trim (Line (Eq + 1 .. Line'Last), Both);
         Buf  : String (1 .. Max_Digits);
         Len  : Natural := 0;
      begin
         if Tail'Length = 0 then
            return Empty_Value;
         elsif Tail'Length > Max_Digits then
            return Out_Of_Range;
         end if;

         for C of Tail loop
            if C not in '0' .. '9' then
               return Not_A_Number;
            end if;
            Len := Len + 1;
            Buf (Len) := C;
         end loop;

         Value := Natural'Value (Buf (1 .. Len));
         return Ok;
      end;
   exception
      when Constraint_Error =>
         return Out_Of_Range;
   end Parse_Count;
end Line_Parsing;
```

Three things changed in kind rather than in style: the separator is checked before it is used as an index; the length is bounded *before* any digits are copied, so no allocation scales with the request; and the conversion is wrapped so a remaining `Constraint_Error` becomes `Out_Of_Range` instead of a terminated process.

Building `Buf (1 .. Len)` from validated digits only is deliberate: `'Value` then cannot see a stray character, and the constrained slice is what `'Value` needs.

The test covers the boundaries, which is where the defects were:

```ada
procedure Check_Parse (T : in out AUnit.Test_Cases.Test_Case'Class) is
   pragma Unreferenced (T);
   V : Natural;
begin
   Assert (Parse_Count ("count=12", V) = Ok and then V = 12, "happy path");
   Assert (Parse_Count ("count=", V) = Empty_Value, "empty value");
   Assert (Parse_Count ("count", V) = Missing_Separator, "no separator");
   Assert (Parse_Count ("count=1x", V) = Not_A_Number, "trailing junk");
   Assert (Parse_Count ("count=1234567890", V) = Out_Of_Range, "one digit too many");
   Assert (Parse_Count ("count=999999999", V) = Ok, "the largest accepted value");
end Check_Parse;
```

The last two lines are the point: one digit too many is rejected and the largest accepted value still parses. A test that checks only `12` passes against both versions.

## Idioms that matter

- **Put the contract in the `.ads` spec, the implementation in the `.adb` body.** A client can only `with` the spec, so the spec is the API and the body is free to change. Anything a caller needs and is not in the spec does not exist.
- **`with` a package, `use` it only where you need the names.** A `use` in a spec re-exports every name downstream and makes overload resolution ambiguous; `use type T;` inside a body is the narrow tool.
- **Constrain every value that comes from outside.** `subtype Percent is Integer range 0 .. 100;` turns a range bug into an exception at the boundary instead of a wrong number three modules later. This is the cheapest validation in the language.
- **Never `pragma Suppress` a check.** Suppressing converts a caught error into silent memory corruption or a wrong answer. If a check is genuinely too slow, suppress one named check on one proven kernel and document it.
- **Prefer `Ada.Containers` to hand-rolled `access` types.** `Vectors`, `Maps`, `Bounded_Vectors` and `Indefinite_Vectors` give growth, iteration and no manual `Unchecked_Deallocation`; `Bounded_` variants never allocate.
- **Use `not null access` for references that must exist.** It removes a whole class of null-dereference paths at compile time and documents the intent.
- **Write `Pre`/`Post` aspects on public subprograms.** They are documentation the compiler checks at runtime with `-gnata` and that `gnatprove` can prove statically; an aspect that cannot be proved is a design smell.
- **Share state through `protected` objects, never through task-visible variables.** A `protected procedure` gives mutual exclusion for free; a bare shared variable gives a race the language does not diagnose.
- **Do not concatenate in a loop.** Use `Ada.Strings.Unbounded` at the boundary, `Ada.Strings.Fixed` for slicing, and build in a character vector.
- **Never compare `Float` for equality.** Use a tolerance scaled to the magnitudes involved, or compute in `Long_Float`; range checks will not catch a convergence loop that never converges.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Range or index check fails on real input | `raised CONSTRAINT_ERROR : pkg.adb:57 range check failed` at a line that looks correct | the subtype is too narrow for the domain; widen the range or validate before assigning, do not suppress |
| Unhandled exception escaping a library | the whole program dies on one bad record or one missing file | handle at the boundary; convert to a status or a documented exception type |
| Elaboration order | `PROGRAM_ERROR : elaboration check failed`, or a package sees a zero/empty value it should have been given | `pragma Elaborate_All` on the dependency, or remove the body-level dependency between packages |
| Stack overflow from large locals or deep recursion | `STORAGE_ERROR : stack overflow` on a big array or a recursive parser | move large objects to `access`/containers; bound the recursion |
| `Get` leaves the line terminator | every second read returns an empty or wrong value | `Skip_Line` after a successful `Get`; or read the line and parse it |
| Integer sum overflows its type | `CONSTRAINT_ERROR` on overflow with `-gnato`, or a wrapped value without it | sum in a wider type, or use `Long_Long_Integer`/`Long_Float` and range-check the result |
| `Unchecked_Conversion` between different sizes | garbage value, no exception, corruption downstream | match `'Size` and alignment exactly, assert with a static check, and comment why |
| Double `Unchecked_Deallocation` or a dangling `access` | `STORAGE_ERROR`, or a value that changes for no reason | scope the object; use containers; set the access value to `null` after freeing |
| `Unchecked_Access` to a local | the reference survives the return and points at a reused frame | return a copy or a container element, never a reference to a stack object |
| `pragma Suppress (All_Checks)` for speed | wrong results instead of exceptions; the bug is now data corruption | remove it; suppress one check on a proven kernel with a comment and a test |
| `Bounded_String` capacity exceeded | `Length_Error` at run time under a long input | size from the protocol maximum and validate the length before appending |
| Fixed-point `delta` too coarse | accumulated error in a money or physical-unit calculation | choose `delta` from the required resolution; prefer scaled integers for currency |
| Circular `with` between specs | compile error, and no flag will fix it | break the cycle with a spec-only child, a generic formal parameter, or a callback |
| Task rendezvous that nobody accepts | deadlock, or `TASKING_ERROR` when a task dies mid-call | use `select ... or delay`/`or else` with a timeout; check task termination |
| `'Image` output used as a formatted field | alignment changes between Ada 2012 and Ada 2022 | format explicitly with a width, do not trim `'Image` |
| `'Value` on untrimmed input | `CONSTRAINT_ERROR` on `"12 "` or on a line carrying a trailing CR from a Windows file | `Ada.Strings.Fixed.Trim` first, then validate every character |
| Unconstrained array parameter copied at each call | the profile shows `memcpy` dominating a routine that "only reads" | take a constrained subtype, or `aliased` plus an access value |
| A `case` that lost its `others` before an enumeration grew | `PROGRAM_ERROR : case statement failed` on a value a library added | keep the compiler's completeness check; never write `when others` over an enumeration |
| A potentially blocking call inside a protected operation | compile error, and the workaround that moves it out reintroduces the race | use an `entry` with a barrier for the blocking case, not a function |
| An access value to a local object escaping its frame | `STORAGE_ERROR`, or a value that changes when the frame is reused | return a copy or a container element; `Unchecked_Access` is the tell |

## Debugging

Compile with the debug profile (`gprbuild -P hello.gpr -g`, or `-g -O0` through `gnatmake`) and run `gdb ./bin/hello`. GNAT emits Ada-aware debug info: `break config.adb:42`, `print X`, `ptype Percentage`, `info tasks`, and `task 3` to switch to a task's context. GNAT Studio wraps the same debugger if you prefer a UI.

An unhandled exception gives the exception name, the unit, the line, and — because GNAT stores traceback information — the call chain. `Constraint_Error` means a check fired: the name of the check (`range check`, `index check`, `discriminant check`, `divide by zero`, `length check`) says which, and the line says where. `Program_Error` is usually elaboration or a `raise` you wrote; `Storage_Error` is the stack or a pool; `Tasking_Error` means a task terminated while somebody waited on it. `Ada.Exceptions.Exception_Information (E)` returns that traceback as a string, which is what you log.

- `-gnata` turns on assertions and `Pre`/`Post`; run every test with it. `-gnatwa` gives all warnings, `-gnatVa` adds validity checking on uninitialised scalars, `-gnato` adds numeric overflow checks.
- `-gnatG` dumps the expanded source, where each implicit check becomes a visible `[constraint_error]` call — the fastest way to see which check is firing on a line with three of them.
- `-gnatE` adds dynamic elaboration checks, turning an order-dependent initialisation into an exception at the point of use; `-gnatel` prints the elaboration order information.
- For a tasking problem, `info tasks` in gdb shows each task's state and the entry it is blocked on; a deadlock is visible as two tasks waiting on each other's entries.
- `gnatprove -P hello.gpr --mode=prove` on the suspect package either proves the contracts or names the exact unproved condition — often faster than reproducing the failing input.

Three tells that identify the usual culprit: a `CONSTRAINT_ERROR` on a line whose logic is obviously right (the subtype is too narrow, or a default `Integer` sum overflowed — check the types, not the statement); a program that works under the IDE and fails in the release build (checks suppressed, a different elaboration order, or uninitialised scalars that `-gnatVa` would have caught); a failure that appears only under load or with more tasks (a race on unprotected state, or a rendezvous with no matching `accept`).

## A debugging session, step by step

A nightly report dies at 02:10 with a traceback and no useful message:

```text
raised CONSTRAINT_ERROR : report.adb:57 divide by zero
```

1. **Read the check name, not the exception name.** `CONSTRAINT_ERROR` alone means "a check fired"; the suffix says which. `divide by zero` is arithmetic, `range check failed` is a subtype, `index check failed` is a bound, `length check failed` is a slice or a string assignment, `discriminant check failed` is a variant record. Each leads to a different first question.

2. **Rebuild with symbols and assertions**, because the release profile may have inlined the line away:

```bash
gprbuild -P report.gpr -g -O0 -cargs:Ada -gnata -gnatwa -gnatVa -gnatE
```

3. **Reproduce under gdb**, with the same input the job used:

```text
$ gdb ./bin/report
(gdb) break report.adb:57
Breakpoint 1 at 0x40a1c2: file report.adb, line 57.
(gdb) run < /var/data/nightly.csv
Breakpoint 1, report.process (rows=...) at report.adb:57
57            Pct := Done * 100 / Total;
(gdb) print Done
$1 = 1000
(gdb) print Total
$2 = 0
(gdb) bt
#0  report.process (rows=...) at report.adb:57
#1  report.run at report.adb:31
#2  report at report.adb:12
```

`Total` is zero because that day's input file was empty. The statement is correct; the domain is not.

4. **Ask why the type allowed a zero denominator.** `Total` is a plain `Natural`, so zero is legal and nothing in the declaration says the division requires otherwise. That is the actual defect, and it is fixed in the type or the contract rather than with an `if`:

```ada
   subtype Nonzero_Count is Positive;

   function Percentage (Done : Natural; Total : Nonzero_Count) return Percent
     with Pre  => Done <= Total,
          Post => Percentage'Result in Percent;
```

Now a call site cannot pass zero without a check of its own, and `gnatprove` proves the division safe instead of the nightly job discovering it.

5. **Find the siblings before closing it.** `grep -rn "100 /" src/` finds the copy-paste, and `-gnatwa` would not have warned about any of them, because this is a domain problem rather than a language one.

A second session, for the failure gdb is genuinely needed for — a hang with two tasks:

```text
(gdb) info tasks
   ID       TID P-ID Pri State                  Name
*   1 7ffff7f8    0  48 Running                main_task
    2 7ffff6a0    1  46 Accept Statement       worker
    3 7ffff5d0    1  46 Entry Call             feeder
```

`feeder` is blocked in an entry call that `worker` will never accept, because `worker` is waiting on an entry nobody calls. `info tasks` names the state and the entry, which is most of the diagnosis; `thread apply all bt` then shows the source line of each. The fix is a `select ... or delay` so the cycle breaks with an error instead of a hang, and the design fix is that the rendezvous graph must be acyclic — a review question, not a debugging one.

A third, cheaper technique before either: compile the suspect unit with `-gnatG` and read the expanded source. Each implicit check becomes a visible call, so a line carrying three checks becomes three lines and the traceback's line number points at the one that fired.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `raised CONSTRAINT_ERROR : pkg.adb:57 range check failed` | a value outside a subtype's range was assigned or converted | widen the subtype, or validate the input before the assignment |
| `raised CONSTRAINT_ERROR : pkg.adb:63 index check failed` | an array index outside `'Range` | bound the index; check the array's declared bounds, not the loop |
| `raised CONSTRAINT_ERROR : ... divide by zero` | a division whose divisor was zero | test the divisor; make zero unrepresentable in the type where possible |
| `raised PROGRAM_ERROR : elaboration check failed` | a unit was used before its elaboration completed | `pragma Elaborate_All` on the dependency, or restructure so the body does not need it |
| `raised STORAGE_ERROR : stack overflow or erroneous memory access` | stack exhausted by recursion or a large local object, or a bad access value | move the object off the stack; bound the recursion; check the `access` value |
| `raised ADA.IO_EXCEPTIONS.DATA_ERROR` | `Get`/`'Value` met input that is not the expected literal | read as a `String` and validate; handle the exception and skip the line |
| `raised TASKING_ERROR` / `PROGRAM_ERROR : task terminated` | a task died while another was in a rendezvous with it | handle exceptions inside the task body; never let one escape |
| `error: "Config" is not visible` | the unit was not `with`ed, or the name is not declared in the spec | add the `with` clause; check the name is in the `.ads`, not the `.adb` |
| `error: expected type "Integer"` / `types in operand are incompatible` | no implicit conversion exists between the two types | convert explicitly: `T (X)`, `Integer (Y)` |
| `gnatprove: medium: precondition might fail` | the prover could not establish a `Pre` on some path | add the missing range fact or a loop invariant, or weaken the contract |

## Performance

The cost in Ada is usually in heap traffic and copying, then in the checks — and the checks are cheaper than people assume. Measure with `perf record -g` or `gprof` on the release profile, and quantify the check cost with an A/B build (`-O2` versus `-O2 -gnatp`) on the same input; it is typically a few percent, and occasionally 2x in a tight arithmetic kernel.

Wins, in order:

1. **Build with `-O2` and cross-unit inlining (`-gnatn`).** Ada's heavy use of small subprograms and generics makes inlining the single biggest lever; `-O0` measurements rank the wrong functions.
2. **Stop copying strings.** Replace `Unbounded_String` concatenation in loops with `Ada.Strings.Fixed`, a `Bounded_String`, or a `Vector of Character`. Quadratic copying hides inside a one-line `&`.
3. **Avoid element copies in containers.** Use `Constant_Indexing`/`Variable_Indexing` and `Update_Element`/`Query_Element` rather than `V := C (I)` and `C (I) := V` on large elements.
4. **Take allocations out of the loop.** `Bounded_Vectors` and `Bounded_Maps` never touch the heap; for many small objects of one type, a storage pool beats `new` per object.
5. **Pass large arrays without copying.** Use a constrained subtype for the parameter, or `aliased` plus an access value; an unconstrained `in` array of a definite type can be copied at the call.
Two measurements settle most arguments here. First, what the checks cost:

```bash
gprbuild -P app.gpr -cargs -O2 -largs -o bin/app_checked
gprbuild -P app.gpr -cargs -O2 -gnatp -largs -o bin/app_unchecked
hyperfine './bin/app_checked < input.txt' './bin/app_unchecked < input.txt'
```

The typical result on integer-heavy code is 0–8 %; on a tight fixed-point kernel with a check per operation it can reach 2x. Either number is worth knowing, and neither justifies shipping `-gnatp` on a whole program.

Second, where the copies are. `perf record -g ./bin/app && perf report` sorts by self time and shows `memcpy` frames when a parameter is copied at each call — the fix is a constrained parameter, not a faster loop. For container-heavy code, `perf stat` on the same binary before and after a change tells you whether the cache behaviour moved, which is often the real difference between two implementations that look identical in the source.

The waste of time: **`-gnatp` (suppress all checks) as a first performance step.** It buys a few percent on ordinary code and removes the property you chose Ada for: the failing value becomes a wrong answer or memory corruption instead of an exception with a line number. Fix the copying and the allocations first, and never ship a whole program built with checks off.

## SPARK in practice

SPARK is a subset of Ada with a contract language strong enough to be proved rather than tested. It is not a separate compiler: `gnatprove` analyses the same source GNAT compiles, and `pragma SPARK_Mode (On)` on a package declares that everything inside is in the subset — the compiler then rejects what is not.

The workflow has two halves and they answer different questions:

| Mode | Question | Cost |
|---|---|---|
| `--mode=flow` | can every read be traced to a write, and is every object initialised? | seconds; run it on everything |
| `--mode=prove` | can every check, `Pre`, `Post` and invariant be proved for all inputs? | minutes to hours; run it on the units that carry risk |

`--level=0` to `--level=4` sets how much proof is attempted: 0 is flow analysis only, and the higher levels add absence of run-time errors, then proof of the contracts. Most projects stop at level 2 on business logic and level 4 on the kernels the certification credits.

A package that proves in seconds:

```ada
package Bounded_Counters with SPARK_Mode is
   Max : constant := 1_000;
   subtype Count is Natural range 0 .. Max;

   type Counter is record
      Value : Count := 0;
   end record;

   function Add (C : Counter; N : Count) return Counter
     with Pre  => C.Value <= Max - N,
          Post => Add'Result.Value = C.Value + N;
end Bounded_Counters;

package body Bounded_Counters with SPARK_Mode is
   function Add (C : Counter; N : Count) return Counter is
   begin
      return (Value => C.Value + N);
   end Add;
end Bounded_Counters;
```

The run looks like this (the exact wording shifts between gnatprove releases, the shape does not):

```text
$ gnatprove -P hello.gpr --mode=prove --level=2 --report=all
Phase 1 of 3: generation of data representation information ...
Phase 2 of 3: generation of Global contracts ...
Phase 3 of 3: flow analysis and proof ...
bounded_counters.adb:13:27: info: postcondition proved
bounded_counters.adb:13:27: info: range check proved
Summary logged in obj/gnatprove/gnatprove.out
```

Delete the `Pre` and the same command reports, at the same line:

```text
bounded_counters.adb:13:27: medium: overflow check might fail, in Add, in "Value => C.Value + N" (e.g. when N = 1000 and C.Value = 1000)
```

That message is the whole value of the tool: it names an input that breaks the code. The fix is normally a `Pre` that makes the input unrepresentable, not a defensive `if`.

What SPARK cannot do, and the workaround:

- **No access types** and no `Unchecked_Deallocation`. Data structures are arrays, records, and `Ada.Containers`, whose bodies are themselves proved.
- **No general exception handling** in proved code; errors come back as a `Status` enumeration or a discriminated record. That constraint is why SPARK code looks old-fashioned, and it is why it does not crash.
- **Tasking only under the Ravenscar profile** — static tasks, protected objects without entry queues, no dynamic task creation. Certifiable avionics code is written to it.
- **No recursion** without a terminating variant; `pragma Subprogram_Variant` gives the prover the decreasing expression it needs.

Loop invariants are where the effort goes. One that is too strong is unprovable, one that is too weak does not carry the fact you need after the loop, and the practical technique is to write the invariant for the last iteration and let the prover name what is missing:

```ada
function Sum (A : Nat_Array) return Natural is
   Total : Natural := 0;
begin
   for I in A'Range loop
      pragma Loop_Invariant (Total <= Natural'Last - A (I));
      Total := Total + A (I);
   end loop;
   return Total;
end Sum;
```

That invariant only bounds the addition. Proving `Total` equals the sum of the prefix needs a ghost function — the point at which a proof becomes a specification exercise and someone has to decide whether the property is worth owning.

## Testing and CI

AUnit is the xUnit framework, and the shape is fixed: a test case type derived from `AUnit.Test_Cases.Test_Case`, a `Register_Tests` that names each routine, and a driver that runs the suite and sets the exit status.

```ada
with AUnit.Test_Cases;             use AUnit.Test_Cases;
with AUnit.Test_Cases.Registration;
with AUnit.Assertions;             use AUnit.Assertions;
with Orders;                       use Orders;

package Orders_Tests is
   type Test is new Test_Case with null record;
   overriding procedure Register_Tests (T : in out Test);
end Orders_Tests;

package body Orders_Tests is
   procedure Check_Line_Total
     (T : in out AUnit.Test_Cases.Test_Case'Class)
   is
      pragma Unreferenced (T);
      I : constant Item := (Id => 1, Qty => 3, Unit_Price => 2.50);
   begin
      Assert (Line_Total (I) = 7.50, "3 x 2.50");
   end Check_Line_Total;

   overriding procedure Register_Tests (T : in out Test) is
      use AUnit.Test_Cases.Registration;
   begin
      Register_Routine (T, Check_Line_Total'Access, "line total");
   end Register_Tests;
end Orders_Tests;
```

`gnattest` will generate that scaffolding from the spec, including a stub per subprogram — worth running once on an inherited codebase to see how many of your subprograms are reachable at all.

A CI pipeline that matches how this language is actually certified:

1. `alr build --release` with `-gnatwa -gnatwae` — warnings as errors, so a new unhandled enumeration value fails the build rather than appearing in a log.
2. `gnatcheck -P proj.gpr -rules` with a checked-in rule file. This is the closest thing to a linter and it enforces the coding standard an auditor will ask about.
3. AUnit driver built with `-gnata`, run under `gnatcoverage` when the project needs structural coverage for DO-178C or EN 50128.
4. `gnatprove` at `--level=2` on the packages that carry contracts, and at `--level=4` on the ones the certification credits.

What is expensive here: the toolchain. Alire fetches and pins a specific GNAT per crate, which is what makes a build reproducible across machines, but it also means CI caches a compiler rather than installing one. If the project is qualified, the compiler version is frozen by the certification, and an upgrade is a re-qualification project rather than a dependency bump.

## Interop and FFI

Ada's foreign interface is deliberately narrow and entirely explicit — nothing crosses a boundary by accident.

- **`pragma Import` / `pragma Export` with `Convention => C`** is the standard route. Match the C types through `Interfaces.C` (`int`, `size_t`, `chars_ptr`), and remember that `char_array` is not NUL-terminated unless you add `To_C`.
- **`Interfaces.C.Strings`** owns the string conversion: `New_String`, `Value`, `Free`. Leaking a `New_String` is a real leak because it allocates with `malloc`.
- **`System.Address` and `'Address`** for the low-level route: a buffer handed to a device driver or a DMA region. This is where `aliased` and alignment become load-bearing.
- **`pragma Export` from a library** builds a `.so` callable from C, Python `ctypes`, or Java JNI. Ada's exception model does not cross that boundary: an uncaught Ada exception propagating into C is undefined behaviour, so every exported subprogram must have a `when others =>` handler at its outer level.
- **`Unchecked_Conversion`** is the in-language escape hatch for type punning and is not FFI, but it is reviewed the same way: match `'Size` and alignment with a static assertion and comment why.

The reverse direction — Ada calling a C library — is common enough that Alire crates exist for most of the C ecosystem, but the binding is hand-written or generated and its correctness is your problem. A wrong `Convention` on a callback is the classic bug: the C side calls with a different calling convention and the stack is corrupted on the first invocation.

## Security

- **Suppressing checks on a path that handles untrusted input.** A range or index violation becomes an out-of-bounds write rather than an exception. Fix: no `pragma Suppress` on input-handling units; prove or test the kernel that needs it.
- **`Unchecked_Conversion`, `Unchecked_Deallocation`, `Unchecked_Access`.** These are the three deliberate holes in the type system and the only realistic route to memory corruption in Ada. Fix: match `'Size`/alignment with a static assertion, null the access value after freeing, never return a reference to a local, and confine all three to a reviewed package.
- **Unhandled `Data_Error`/`Length_Error` from parsed input.** One malformed request terminates the process — a denial of service with a one-byte payload. Fix: parse into a `String`, validate length and characters, convert inside a handler, and answer with a protocol error.
- **Unbounded containers fed from the network.** `Unbounded_Vectors` growing per request exhausts memory. Fix: `Bounded_` containers with a capacity derived from the protocol limit, and reject over-limit input before allocating.
- **Task-shared state without a protected object.** Lost updates and torn reads the language does not diagnose. Fix: every shared variable behind a `protected` type; `entry` with a barrier for blocking conditions.
- **Money in `Float` or coarse fixed point.** Rounding error that accumulates into a wrong balance. Fix: scaled integers with range checks on, or a decimal fixed-point type whose `delta` matches the currency's minor unit.
- **Trusting `pragma Assert` or `Pre` as validation in a build without `-gnata`.** Assertions are compiled out in the default release profile, so the guard disappears. Validate in code and keep `-gnata` on for high-integrity paths.

## Where it hurts at scale

Ada's honest position: technically excellent, commercially narrow, and thriving exactly where the cost of a defect exceeds the cost of the toolchain.

- **The ecosystem is small and the binding constraint is libraries.** Anything outside numerics, containers, text and networking is a hand-written binding or a C library with a thin wrapper.
- **Toolchain acquisition is a project.** GNAT is in GCC, so a distro package works, but Alire pins a specific compiler per crate and a certified project freezes it outright. AdaCore's community edition wound down in 2021; the practical routes today are Alire-provided toolchains, distro `gnat` packages, or GNAT Pro. Check the current release rather than trusting a blog post.
- **`gnatprove` is a skill, not a switch.** Level 2 is reachable in a week; level 4 on an existing codebase is a design project, because unprovable code usually needs restructuring rather than more annotations.
- **Tasking bugs are the expensive ones.** The language prevents data races, not deadlocks. A rendezvous graph that cycles is a design error, and it shows up as a hang in a system that is hard to attach a debugger to.
- **Strings and text processing are painful by design.** Fixed-length arrays, explicit bounds, `Unbounded_String` for the general case. A team coming from Python writes quadratic code for a month before the profile tells them.
- **Hiring is inverted.** The people who know the Ravenscar profile and DO-333 are a small, senior population; the code they leave behind is correct, undocumented, and expensive to change without them.

Where it does not hurt: memory safety, the type system, tasking, and the fact that a range check failure in production gives you a line number instead of a corrupted heap. Where a defect costs a life or a satellite, the trade is obviously correct — which is why the language persists with no marketing.

## History and versions

- **1980**: the preliminary Ada reference manual, named after Ada Lovelace; the US Department of Defense runs a competition that C, Pascal and others lose.
- **1983**: ANSI/MIL-STD-1815A, "Ada 83" — packages, generics, tasking and exceptions from the first version. The first standard with a formally defined subset for safety.
- **1987**: ISO standardisation. Compiler validation (ACVC) becomes a requirement, which is why Ada implementations are unusually conformant.
- **1995**: Ada 95 — tagged types and OO dispatch, hierarchical child units, protected types replacing the rendezvous-only concurrency model, and `Ada.*` annexes for numerics and systems programming.
- **1997–2005**: the "Amendment 1" work lands as Ada 2005 — interfaces, `overriding`, `not null access`, the `Ada.Containers` library, and the Ravenscar profile formalised.
- **2012**: Ada 2012 — `Pre`/`Post`/`Type_Invariant` aspects, expression functions, conditional and quantified expressions, `Bounded_` containers, and the SPARK 2014 subset with `gnatprove`.
- **2014–2019**: SPARK matures into an industrially used proved subset, and Alire becomes the community package manager.
- **2022**: Ada 2022 — target name `@`, delta aggregates, `for ... of` over containers, container aggregates, `Put_Image`, parallel loops, `Nonblocking` and `Global`/`Depends` aspects, big numbers, and `'Image` without the leading space. Published as ISO/IEC 8652:2023.
- **Present**: GNAT tracks GCC releases, Alire pins toolchains per crate, and the language is on a roughly decadal revision cadence. Check the current compiler release and the exact language version your project compiles with (`-gnat2022` versus the default) before relying on any feature above.

## Review checklist

1. Every value from outside is constrained by a subtype range or validated before use, and no check is suppressed on that path.
2. Public declarations live in the `.ads` spec; nothing a client needs is only in the body.
3. `use` clauses are confined to bodies (or `use type`), and no spec re-exports a broad package.
4. `Pre`/`Post`/`Type_Invariant` aspects on public subprograms, and `gnatprove` runs clean or the unproved conditions are documented.
5. No new `Unchecked_Conversion`, `Unchecked_Deallocation` or `Unchecked_Access`; any existing one has a size/alignment assertion and a comment.
6. Shared state is behind a `protected` type; every `entry` call has a timeout or a documented reason not to.
7. No `String` concatenation inside a loop; no per-iteration heap allocation in a hot path.
8. Text input uses `Skip_Line` after `Get`, or parses from a `String`, and handles `Data_Error`/`End_Error` explicitly.
9. Every `case` over an enumeration is exhaustive, with no `when others` unless deliberately justified.
10. No circular `with`; elaboration dependencies are explicit (`Elaborate_All`) where a body is needed at initialisation.
11. The build uses `-gnatwa` clean and `-gnata` in test; no `-gnatp` anywhere in the release configuration.
12. A test exists for each range boundary the change introduces — the value just outside the subtype, not only the typical one.

## Primary sources and version checks

Version questions resolve in three places. The Ada Reference Manual (the `Ada 2022 Reference Manual` on the Ada Resource Association site, and the older manuals for 2012 and 2005) is the authority on what the language guarantees rather than what a compiler happens to do. The GNAT User's Guide covers the switches, and the GNAT Reference Manual covers the implementation-defined attributes and pragmas. Alire's crate index records which compiler each crate pins, which is how you find out why a build works on one machine and not another. `gnat --version` and `alr --version` answer what you actually have in front of you.

- [AdaCore documentation](https://www.adacore.com/documentation)
- [GNAT User's Guide (GCC online docs)](https://gcc.gnu.org/onlinedocs/gnat_ugn/)
- [GNAT Reference Manual (GCC online docs)](https://gcc.gnu.org/onlinedocs/gnat_rm/)
- [Alire package manager](https://alire.ada.dev/)
- [AUnit on GitHub](https://github.com/AdaCore/aunit)
