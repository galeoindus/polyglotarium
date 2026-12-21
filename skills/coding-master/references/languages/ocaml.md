# OCaml

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm, strict, functional-first with whole-program inference; nominal module system with signatures and functors; variants and GADTs; objects exist but are rarely the answer |
| Runtime or VM | Native code via `ocamlopt` or bytecode via `ocamlc`; OCaml 5 multicore runtime with per-domain minor heaps and a shared, concurrently marked heap |
| Package and build tool | opam 2.x for packages and compiler switches; dune 3.x for builds, tests, docs and formatting |
| Test runner | Alcotest or OUnit2 under `dune test`; `ppx_inline_test` for in-file tests; QCheck for properties; cram for CLI transcripts |
| Linter | No separate linter: the compiler's warning set is the linter (`-w`), surfaced by Merlin and ocaml-lsp |
| Formatter | `ocamlformat`, driven by `dune fmt` or `dune build @fmt`, configured in `.ocamlformat` |
| Debugger | `ocamldebug` on bytecode (needs a byte mode); gdb or lldb on native builds with `-g`; `OCAMLRUNPARAM=b` for backtraces |
| Profiler | `perf record -g` on native binaries; `memtrace` for allocation by call site; `landmarks` for source-level spans; `Gc.Memprof` for sampling |
| Compiler flags that matter | `-O3` and `-unbox-closures` only on a flambda switch; `-g` for backtraces; `-unsafe` and `-noassert` are the two that remove checks |
| Release cadence | A major every 6 to 12 months: 5.0 (Dec 2022), 5.2 (May 2024), 5.3 (Jan 2025), 5.4 (2025), 5.5.0 (19 June 2026), 5.5.2 (23 Oct 2026) with security fixes. Check the current release |
| Where it is used | The OCaml compiler itself, Rocq/Coq and Frama-C, Meta's Flow and Infer, Jane Street's trading stack, Tezos, MirageOS unikernels, and much compiler-adjacent tooling |

## Snapshot

OCaml is strict, statically typed and infers almost everything, so types are rarely written down while nothing is dynamically checked. The distinguishing feature is the module system: a `.mli` is a real signature, functors are parameterised modules, and the compiler enforces the abstraction boundary rather than convention.

Values are immutable by default and allocation is cheap and implicit. The GC is two-tier: a small copying minor heap for young values, and a major heap with incremental marking, which since 5.0 is shared across domains with concurrent marking slices. Errors come in two flavours, `result`/`option` for expected failure and exceptions for the unexpected, and there is no null.

OCaml 5 added real parallelism: `Domain.spawn` runs on separate cores with no global runtime lock, `Atomic`, `Mutex`, `Condition` and `Semaphore` come with the runtime, and effect handlers give one-shot continuations, which is what makes the Lwt, Async and Eio concurrency libraries possible. The 5.x line has kept moving on the two axes that matter here: the runtime (compaction came back in 5.2, statistical memory profiling returned, the MSVC port was restored in 5.3, the compiler became relocatable in 5.5) and the type system (labelled tuples and immutable arrays in 5.4, module-dependent functions and polymorphic function arguments in 5.5).

Compilation is per-module and fast enough to feel interactive: a `.cmi` interface file per module lets the build system decide what must be recompiled, and dune computes that graph from the `dune` stanzas rather than from a Makefile.

## Language tour

A complete program, no libraries beyond the stdlib:

```ocaml
(* bin/main.ml *)
let read_file path =
  let ic = open_in_bin path in
  Fun.protect
    ~finally:(fun () -> close_in_noerr ic)
    (fun () -> really_input_string ic (in_channel_length ic))

let is_sep = function
  | ' ' | '\t' | '\n' | '\r' -> true
  | _ -> false

let words text =
  let buf = Buffer.create 256 in
  let acc = ref [] in
  let flush () =
    if Buffer.length buf > 0 then begin
      acc := String.lowercase_ascii (Buffer.contents buf) :: !acc;
      Buffer.clear buf
    end
  in
  String.iter (fun c -> if is_sep c then flush () else Buffer.add_char buf c) text;
  flush ();
  List.rev !acc

let () =
  if Array.length Sys.argv < 2 then begin
    prerr_endline "usage: wordcount <file>";
    exit 64
  end;
  let counts = Hashtbl.create 1024 in
  List.iter
    (fun w ->
      let n = Option.value ~default:0 (Hashtbl.find_opt counts w) in
      Hashtbl.replace counts w (n + 1))
    (words (read_file Sys.argv.(1)));
  Hashtbl.fold (fun k v acc -> (v, k) :: acc) counts []
  |> List.sort (fun (v1, k1) (v2, k2) ->
         match compare v2 v1 with 0 -> compare k1 k2 | c -> c)
  |> List.filteri (fun i _ -> i < 20)
  |> List.iter (fun (v, k) -> Printf.printf "%d\t%s\n" v k)
```

The pieces worth naming, because they are where OCaml differs from a Python or Java reader's expectations:

- `let () = ...` is the entry point. There is no `main`, and a module is a sequence of definitions rather than a script.
- `Fun.protect ~finally` is the cleanup primitive; `try ... with e -> close (); raise e` loses the original backtrace.
- `ref` plus `Buffer` is the loop-with-accumulator idiom when a fold would be unreadable. Both stay inside one function and neither escapes.
- `Option.value ~default` and `Hashtbl.find_opt` replace the partial `Hashtbl.find`, which raises `Not_found`, and `List.filteri` is the readable way to take the first n.

Types, variants and records in one screen:

```ocaml
type role = Admin | Editor | Viewer

type user = {
  id : int;
  name : string;
  role : role;
  email : string option;
}

let describe u =
  match u.role with
  | Admin -> Printf.sprintf "%s (admin)" u.name
  | Editor | Viewer -> u.name

(* a variant that carries data, and a GADT where the type index earns its keep *)
type _ expr =
  | Int : int -> int expr
  | Bool : bool -> bool expr
  | If : bool expr * 'a expr * 'a expr -> 'a expr

let rec eval : type a. a expr -> a = function
  | Int n -> n
  | Bool b -> b
  | If (c, t, e) -> if eval c then eval t else eval e
```

Records need type-directed disambiguation: `{ id = 1; name = "a"; role = Admin; email = None }` is only accepted when the expected type is known, which is why the annotation `let u : user = ...` appears in real code. GADTs are how you write an interpreter that is type-safe by construction; `eval` above cannot return the wrong type because the index enforces it.

## Project structure

```text
myproj/
  dune-project              (lang dune 3.x) -- the root marker; defines the project and opam generation
  myproj.opam               package metadata; generated when (generate_opam_files true)
  bin/dune                  (executable (name main) (libraries myproj)) -- the stanza, not a Makefile
  bin/main.ml               entry point: let () = Myproj.run ()
  lib/dune                  (library (name myproj) (libraries ...)) -- dependencies live here
  lib/myproj.ml             module Myproj; the file name is the module name, capitalised
  lib/myproj.mli            the published interface; everything absent from it is private
  lib/core.ml               submodule Myproj.Core; the file path is the module path
  test/dune                 (test (name test_myproj) (libraries myproj alcotest))
  test/test_myproj.ml       the test binary's entry point
  .ocamlformat              version and profile; without it dune fmt refuses to run
  myproj.opam.locked        opam lock file for reproducible installs, if you use one
  _build/                   dune's output tree -- never edit, always git-ignore
```

Where people go wrong: a second `dune-project` in a subdirectory, which makes that directory a separate root so the parent's modules become invisible; a missing `(libraries foo)` in the stanza, which surfaces as `Unbound module Foo` rather than "missing dependency"; an `.mli` that omits a function the tests need, turning a working implementation into `Signature mismatch` at link time; and `.ml` files at the repository root where no stanza claims them, so they silently never compile.

A library stanza that carries the project's real policy:

```lisp
(library
 (name myproj)
 (libraries unix yojson)
 (flags (:standard -w +a-4-9-40-41-42-44-45-70))
 (preprocess (pps ppx_deriving.show)))
```

`(flags ...)` is where the warning policy lives, not your shell: `+a` enables everything, the `-` list disables the noisy ones, and replacing `+` with `@` promotes every remaining warning to an error. On an existing tree start with `+`, fix, then flip to `@` in CI.

## Toolchain

```bash
# toolchain and packages
opam init -y
opam switch create myproj 5.5.2      # or: opam switch create . 5.5.2 --deps-only
eval $(opam env)
opam install -y dune ocamlformat utop alcotest
opam list --installed --short        # what this switch actually has

# create a project
dune init proj myproj                # bin/, lib/, test/ skeleton with dune files
cd myproj
opam install . --deps-only -y

# build, run, test
dune build
dune build --display short
dune exec myproj -- --flag value
dune exec --profile release myproj -- --flag value
dune test                            # alias for dune runtest
dune runtest --force                 # rerun even if nothing changed
dune utop lib                        # REPL with the library loaded
dune clean

# quality gates
dune build @all
dune fmt                             # ocamlformat, promotes changes in place
dune build @fmt                      # check only; fails if a file is unformatted
dune build @check                    # type-check everything, build no executables

# release and packaging
dune build --profile release
dune build @install && opam install .
dune build @doc                      # odoc HTML under _build/default/_doc
dune describe                        # what dune thinks the project contains
opam lint                            # metadata check before publishing

# debug and profile
OCAMLRUNPARAM=b dune exec myproj             # exception backtraces (needs -g, on in dev profile)
OCAMLRUNPARAM=b,v=0x400 dune exec myproj     # also log major-GC events
ocamldebug _build/default/bin/main.bc        # bytecode only; add (modes byte) to the stanza
perf record -g ./_build/default/bin/main.exe && perf report
```

opam beyond the basics: `opam update` refreshes the repository index, `opam pin add myproj .` installs the working copy so other projects see it, `opam lock` writes a `.opam.locked` for reproducible installs, `opam switch list` shows which compiler each directory resolves to, and `eval $(opam env)` is the fix for "it builds in one terminal and not the other" nine times out of ten.

dune's aliases are the vocabulary to learn: `@all` (everything), `@runtest` (tests), `@fmt` (formatting check), `@check` (types only), `@install` (what opam installs), `@doc` (odoc), `@lint`, `@unused-libs`. Newer dune also has its own package management (`dune pkg lock`, a `dune-workspace` lock directory), which removes opam from the build path; check the dune documentation for the state of it in your version before adopting.

## Common tasks, with code

A module with an interface, which is the unit of design in OCaml:

```ocaml
(* lib/store.mli *)
module type KEY = sig
  type t
  val compare : t -> t -> int
end

module Make (K : KEY) : sig
  type key = K.t
  type 'a t
  val create : unit -> 'a t
  val get : 'a t -> key -> 'a option
  val set : 'a t -> key -> 'a -> unit
end
```

```ocaml
(* lib/store.ml *)
module type KEY = sig
  type t
  val compare : t -> t -> int
end

module Make (K : KEY) = struct
  module M = Map.Make (K)
  type key = K.t
  type 'a t = { mutable map : 'a M.t }

  let create () = { map = M.empty }
  let get t k = M.find_opt k t.map
  let set t k v = t.map <- M.add k v t.map
end
```

The `.mli` is the contract: `'a t` is abstract, so a caller cannot reach into the map, and you can replace `Map` with a hash table without touching a single caller. That is the whole value proposition of the module system, and it only works if you write the `.mli`.

Reading a file and parsing JSON, the task most tools start with:

```ocaml
let load_config path =
  let json = Yojson.Safe.from_file path in
  let open Yojson.Safe.Util in
  let name = json |> member "name" |> to_string_option |> Option.value ~default:"unnamed" in
  let port = json |> member "port" |> to_int_option |> Option.value ~default:8080 in
  if port < 1 || port > 65535 then Error (`Msg (Printf.sprintf "port out of range: %d" port))
  else Ok (name, port)
```

`to_string_option` and friends are the non-raising accessors; `to_string` raises `Type_error` and belongs only where the schema is already proven. Returning `('a, [> `Msg of string ]) result` is the convention that composes with the rest of the ecosystem.

A test, with Alcotest:

```ocaml
(* test/test_store.ml *)
open Store

module IntKey = struct
  type t = int
  let compare = Int.compare
end

module S = Make (IntKey)

let test_empty () =
  let s = S.create () in
  Alcotest.(check (option int)) "empty store" None (S.get s 1)

let test_roundtrip () =
  let s = S.create () in
  S.set s 1 "one";
  Alcotest.(check (option string)) "after set" (Some "one") (S.get s 1)

let () =
  Alcotest.run "store"
    [ ( "store",
        [ Alcotest.test_case "empty" `Quick test_empty;
          Alcotest.test_case "roundtrip" `Quick test_roundtrip ] ) ]
```

## Idioms that matter

- Write the `.mli`. It is the design document and the enforcement mechanism: everything not listed is private, so refactoring inside a module cannot break a caller.
- Tail recursion with an accumulator for anything that can be long, and annotate it: `loop (i + 1) acc [@tailcall]` turns "did the optimiser keep this a tail call" into a compile-time check.
- `=` is structural equality, `==` is physical identity. Use `=` on values and never `==`; note that `=` and `compare` are polymorphic, raise `Invalid_argument "compare: functional value"` on closures, and can loop forever on cyclic data.
- `result` for expected failure, exceptions for programmer error and IO. Never let an exception cross a Lwt or Async boundary without converting it: a `raise` inside a promise becomes a silent deadlock or an unhandled rejection.
- `Option.value ~default`, `Option.map`, `Result.bind` for one-liners; `match` when the branches build different shapes. Avoid `Option.get`, `List.hd` and `List.nth` entirely.
- Immutable by default, with `ref` confined to a loop body or a module's private state. Module-level mutable state breaks test isolation and any parallel test runner.
- `Buffer` for string building, `Bytes` for in-place mutation, `Array` for indexed access, `Hashtbl.create n` with a size hint when the cardinality is known.
- Hide representation with `type t = private ...` in the `.mli` plus a smart constructor, so an invariant is checked once and assumed everywhere.
- Label arguments when two parameters share a type: `~src ~dst` makes the swapped-argument bug a compile error.
- `[@@deriving show, eq, ord]` for debugging output and tests, but hand-write `equal` and comparators on hot paths: the derived versions use polymorphic compare.
- `Fun.protect ~finally` for cleanup, `Domain.DLS` for per-domain state rather than a global `ref`, and `List.fold_left` (or `List.rev_map` then `List.rev`) instead of a hand-written non-tail `map`.

The before/after that shows up most in review:

```ocaml
(* before: non-tail, quadratic append, partial match *)
let rec names users =
  match users with
  | [] -> []
  | u :: rest -> u.name :: names rest

let all_names lists = List.fold_left (fun acc l -> acc @ names l) [] lists

(* after: tail-recursive, linear, total *)
let names users = List.rev_map (fun u -> u.name) users |> List.rev

let all_names lists = List.concat_map names lists
```

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Non-exhaustive match | `Fatal error: exception Match_failure ("lib/x.ml", 42, 9)` in production | warning 8 is on by default: keep it fatal, add the arm, or make the type unrepresentable |
| Partial functions (`List.hd`, `Option.get`, `List.nth`) | `Invalid_argument "Option.get"` or `"hd"` | pattern match, `Option.value ~default`, `List.nth_opt` |
| Non-tail recursion on a long list | immediate `Stack_overflow` with no other output | accumulator plus `[@tailcall]`, or `List.fold_left` |
| `^` or `@` inside a loop | quadratic; fine on test data, minutes on real data | `Buffer`, `String.concat`, build reversed then `List.rev` |
| `==` used on values | always-false comparisons on immutable data, wrong branches | `=` for structure, `==` only to test physical sharing |
| Mutable record field shared after a "copy" | two structures change together; tests pass alone, fail together | `{ r with f = v }` is shallow: deep-copy mutable substructure or keep records immutable |
| Polymorphic compare on closures or cycles | `Invalid_argument "compare: functional value"` or an infinite loop | explicit comparator functions; never `compare` a type containing functions |
| `int` overflow | silent wraparound at 2^62 on 64-bit, negative sizes | `Int64` or Zarith for large or external numbers; check before multiplying |
| `.mli` out of sync with `.ml` | `Signature mismatch: ... is not included`, or a caller cannot see a new function | update the interface in the same commit as the implementation |
| Stale artifacts after a dependency bump | `inconsistent assumptions over interface X` | `dune clean` and rebuild; pin versions in the `.opam` file |
| Module-level `ref` used as a cache | tests interfere; memory never released | pass state explicitly, or own a `Hashtbl` in one component |
| `Bytes.unsafe_to_string` on a buffer you keep writing | strings change under the reader; corrupt data | `Bytes.to_string` (copies), or freeze and never mutate again |
| `float`/`int` operator mixing | `This expression has type int but an expression was expected of type float` | `float_of_int`, and the float operators `+.`, `*.`, `/.` |
| `Obj.magic` or `Marshal` used as a shortcut | crashes far from the cast, or a security exposure on untrusted input | typed serialisation (`yojson`, `bin_prot`), and no `Obj.magic` in parsing code |
| A `Domain` touching mutable state without a lock | corruption only under load, invisible in single-domain tests | `Atomic`, `Mutex`, or per-domain state via `Domain.DLS` |

## Debugging

`OCAMLRUNPARAM=b` makes uncaught exceptions print a backtrace, but only for code compiled with `-g`: dune's dev profile does this and the release profile does not, so reproduce with a dev build. In-process, `Printexc.record_backtrace true` at startup (or `Printexc.get_backtrace ()` inside a handler) gives you the trace as a string you can log.

A trace reads bottom-up: the top frame is where the exception was raised, the next is its caller. `Match_failure` carries the file, line and column of the *match*, not of the value's origin, so the fix is usually upstream in whatever produced the value. Native traces are more accurate than bytecode ones, and `-g` plus `perf` gives you both an OCaml trace and native frames.

```bash
OCAMLRUNPARAM=b dune exec myproj                 # backtrace on uncaught exception
OCAMLRUNPARAM=b,v=0x400 dune exec myproj         # also log major-GC events
dune utop lib                                    # poke the real types interactively
dune build 2>&1 | grep -A3 Warning               # warnings before they become crashes
ocamldebug _build/default/bin/main.bc            # break, backstep, print -- bytecode only
gdb --args ./_build/default/bin/main.exe         # native: bt, info frame, print
perf record -g ./_build/default/bin/main.exe     # native profile, then perf report
```

For anything you cannot reproduce under a debugger, catch at the boundary and re-raise: `try f () with e -> let bt = Printexc.get_backtrace () in log "%s %s" (Printexc.to_string e) bt; raise e` keeps the semantics while putting the trace in a log line.

The three tells. `Match_failure` pointing at a match that looks exhaustive means the value came from a `.mli` that widened the type, or from a `Marshal`/`Obj.magic` path: fix the producer, not the match. `Stack_overflow` as the very first thing that happens, before any output, is a non-tail recursive function over a large list, usually `@`-based append or a hand-written `map`. RSS growing steadily while your own code allocates nothing obvious is a global `Hashtbl`, a memo table, or a closure capturing a large array and keeping it alive; `Gc.stat` before and after the suspicious call tells you whether it is heap growth or just fragmentation, and `memtrace` names the call site.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `This expression has type X but an expression was expected of type Y` | a unification failure; the reported expression is usually the innermost one forced to Y | read the enclosing call and the printed type variables; annotate the argument you intended |
| `This expression has type int but an expression was expected of type float` with `Hint: Did you mean 3.?` | an integer literal where a float is required | write `3.` or `float_of_int 3`, and use `+.` and `*.` |
| `Unbound value foo` | typo, or the module is not opened or qualified | qualify as `Module.foo`; check the name in the `.mli` |
| `Unbound module Foo` | the library is not in the stanza's `(libraries ...)` | add it there and to the `.opam` `depends` |
| `The files a.cmi and b.cmi make inconsistent assumptions over interface X` | stale artifacts against a newer dependency | `dune clean`, rebuild, pin the dependency |
| `Warning 8: this pattern-matching is not exhaustive` plus `Here is an example of a case that is not matched: []` | a missing arm; the compiler names the exact value | add the arm; if you disagree, the type is wrong |
| `Fatal error: exception Match_failure ("lib/x.ml", 42, 9)` | a match got a constructor it has no arm for | add the arm and find the producer of the unexpected value |
| `Fatal error: exception Invalid_argument "index out of bounds"` | `Array.get` or `String.get` with a bad index | bounds-check the caller; a `try` here only at a boundary |
| `Fatal error: exception Stack_overflow` | non-tail recursion, or a genuinely enormous depth | accumulator plus `[@tailcall]`, or an explicit stack |
| `Fatal error: exception Invalid_argument "compare: functional value"` | polymorphic compare reached a closure or a cyclic value | explicit comparator; never structurally compare functions |
| `Signature mismatch: ... Values do not match: val x : int is not included in val x : string` | the `.mli` and `.ml` disagree | make them agree in the same commit; the `.mli` is the contract |

## Performance

Cost is allocation and indirection, not arithmetic: boxed floats, intermediate lists from chained `List.map`, string concatenation, and polymorphic compare on records. Measure with `perf record -g` for CPU and `memtrace` for allocation by call site. Allocation is usually the better signal in OCaml, because it predicts GC work.

`memtrace` is the tool that changes how you work: it records every allocation with its call site, so "this function allocates 40% of the heap" becomes a fact instead of a guess. Link it in a dev build, exercise the slow path, and open the trace; the fix is almost always a list that should have been a fold, or a `Buffer`.

1. Fix the algorithm and the data structure: one pass instead of `List.map` then `List.filter` then `List.map`, `Hashtbl` instead of `List.assoc`, `Array` when you index.
2. Make the recursion tail-recursive and the accumulator strict; replace `@` and `^` in loops with `Buffer` or a reversed-list build.
3. Stop allocating: `Buffer` for strings, `Bytes` for scratch space, `float array` or `Float.Array` for numeric work (both store unboxed doubles; a list of floats boxes every element).
4. Give `Hashtbl` a size hint and, on hot paths, use `Hashtbl.Make` with a specialised `hash` and `equal` instead of the polymorphic ones.
5. Build with flambda (`opam switch create 5.5.2+flambda`) and only then `-O3 -unbox-closures`; those flags do nothing on a non-flambda compiler.
6. Parallelise with `Domain.spawn` over genuinely independent work: the major heap is shared, so allocation-heavy parallel code contends on the GC and the win is smaller than the core count suggests.
7. Only at the end, hand-specialise the inner loop (monomorphic comparator, `Array.unsafe_get` with a proven bound) and re-measure.

The waste of time is compiling with `-unsafe` (drops bounds and match-failure checks) or sprinkling `Obj.magic` to shave allocation before you have a `perf` or `memtrace` profile. It buys a few percent, converts a clean exception into a segfault or silent corruption, and hides the real cost, which is almost always an intermediate list or a `^` in a loop.

## The module system

The module system is OCaml's answer to large-program structure, and it is more expressive than a class system in the places that matter: you can abstract over modules, and the abstraction is checked at compile time.

```ocaml
(* a signature is a type, and a functor is a function over modules *)
module type ORD = sig
  type t
  val compare : t -> t -> int
end

module Sort (O : ORD) = struct
  let insert x xs =
    let rec go acc = function
      | [] -> List.rev (x :: acc)
      | y :: ys as rest -> if O.compare x y <= 0 then List.rev_append acc (x :: rest) else go (y :: acc) ys
    in
    go [] xs
  let sort xs = List.fold_left (fun acc x -> insert x acc) [] xs
end
```

Four things worth knowing beyond that:

- `with type` constraints: `module M : S with type t = int` pins an abstract type so callers can talk about it. Without it, `M.t` is abstract everywhere and nothing unifies.
- `include` is textual: `include Base` copies every declaration, which is how a module re-exports another without wrapping it.
- First-class modules: `(module M : S)` packs a module into a value and `let (module M) = m in ...` unpacks it, which is how you pass an implementation at runtime, for example a storage backend chosen from config.
- Generative functors (`functor () -> ...`) produce a fresh abstract type on every application: right for a mutable store, wrong for a pure container.

`private` types are the third useful tool: `type t = private int` in the `.mli` lets callers read a value as an `int` and compare it but not construct one, so a smart constructor enforces an invariant once.

## Domains and effects

`Domain.spawn` starts a thread of execution with its own minor heap and its own scheduler, sharing the major heap. There is no global lock, so the compiler is happy to let you race; the runtime gives you the primitives and nothing more.

```ocaml
let parallel_map f xs =
  let half = List.length xs / 2 in
  let a, b = List.filteri (fun i _ -> i < half) xs, List.filteri (fun i _ -> i >= half) xs in
  let d = Domain.spawn (fun () -> List.map f b) in
  let ra = List.map f a in
  let rb = Domain.join d in
  ra @ rb

let counter = Atomic.make 0
let bump () = ignore (Atomic.fetch_and_add counter 1 : int)
```

`Atomic`, `Mutex`, `Condition` and `Semaphore` are in the stdlib since 5.0. `Domain.DLS` gives per-domain state, the right home for a buffer or a connection pool; a global `ref` is not. `Domain.recommended_domain_count ()` is the number of domains to start, and it is usually not the core count.

Effects are the other half of the 5.x story. A handler gives you a one-shot continuation, which is enough to implement async I/O, generators, and dependency injection without a monad transformer stack:

```ocaml
type _ Effect.t += Ask : string -> string Effect.t
let ask prompt = Effect.perform (Ask prompt)

(* deep handler syntax, 5.3 and later *)
let with_answers answers f =
  match f () with
  | v -> v
  | effect (Ask prompt), k ->
      let answer = Option.value ~default:"?" (List.assoc_opt prompt answers) in
      Effect.Deep.continue k answer

let () = assert (with_answers [ ("name", "ada") ] (fun () -> ask "name") = "ada")
```

An `effect` pattern in a `match` is a deep handler: it stays installed for the whole computation, and unhandled effects are forwarded to the enclosing handler, which is what makes handlers compose. The same thing is available as a record passed to `Effect.Deep.try_with` with `retc`, `exnc` and `effc` fields, and that form works on 5.0 and later; the `match ... with effect` syntax needs 5.3. Continuations are one-shot, so resuming one twice raises `Effect.Continuation_already_resumed`, and an effect with no handler raises `Effect.Unhandled` at the `perform`, because OCaml does not statically track which effects are handled. Eio is the library that turned this into a usable direct-style I/O stack, and it is what new concurrent OCaml code should reach for.

## Testing and CI

`dune runtest` (or `dune test`) runs every `(test ...)` stanza plus any `(rule (alias runtest) ...)`. Alcotest is the default choice for unit tests, OUnit2 for older trees, QCheck when the property is the point:

```ocaml
let () =
  QCheck.Test.check_exn
    (QCheck.Test.make ~count:1000 ~name:"rev is involutive"
       QCheck.(list int)
       (fun xs -> List.rev (List.rev xs) = xs))
```

Cram tests are the cheapest way to test a CLI: a `(cram ...)` stanza runs a `.t` directory of shell transcripts and diffs the output, so help text and exit codes become assertions without OCaml test code. `mdx` does the same for code blocks in your README.

The CI matrix worth running: two compiler versions (current and previous major, so a stdlib change shows up as a diff), one flambda switch if you ship flambda, `dune build @all @fmt` as the gate, `dune runtest`, `opam lint`, and one build with `(flags (:standard @a-4-9-40-41-42-44-45-70))`. Pin the switch with `opam switch create . <version> --deps-only` plus `opam lock`, or the build drifts as dependencies release.

## Interop and FFI

C interop is a stub file plus a dune stanza, and the runtime macros are not optional:

```c
/* lib/stub.c */
#include <caml/mlvalues.h>
#include <caml/alloc.h>
#include <caml/memory.h>

CAMLprim value my_add(value a, value b) {
  CAMLparam2(a, b);
  CAMLreturn(Val_long(Long_val(a) + Long_val(b)));
}
```

```lisp
(library
 (name myproj)
 (foreign_stubs (language c) (names stub))
 (c_library_flags (-lm)))
```

The rules that prevent the crashes: `CAMLparam`/`CAMLreturn` on every function that allocates (the GC can move values, and an unregistered local `value` becomes a dangling pointer), `CAMLlocal` for intermediates, never hold a pointer into an OCaml heap across an allocation, and use `caml_alloc_*` plus `Store_field` rather than writing struct fields by hand. `[@noalloc]` on a stub that never allocates lets the compiler skip the runtime lock, which is a real win for tight loops and a correctness bug if you are wrong about it.

Serialisation across a process boundary is `Marshal` at your peril (see Security), `yojson` or `bin_prot` in practice. For the JavaScript target, js_of_ocaml compiles bytecode to JS and Melange compiles OCaml to JS modules that look like ordinary npm packages; both work with dune, and both mean the FFI is now a JS object rather than a C pointer.

## Where it hurts at scale

- Build times are fine per module and grow with functor instantiation: the same functor applied at twenty types compiles twenty copies, and flambda makes that worse before it makes the code faster.
- The ecosystem is opinionated and split: Jane Street's `Base`/`Core` versus the stdlib, `Lwt` versus `Async` versus `Eio`, `ppx_deriving` versus `ppx_yojson_conv`. Pick a camp deliberately, and write down the `result`-versus-exception policy, or a large codebase becomes archaeology.
- Multicore is real but not free: the major heap is shared, allocation-heavy parallel code contends, and any mutable global state (including `Hashtbl` caches) is a race single-domain tests never show.
- Hiring is narrow, and the tooling (Merlin, ocamlformat, odoc, dune) is excellent but assumes fluency with the module system first.

## Security

- `Marshal.from_string` on untrusted bytes. The format is not safe against hostile input: it can create arbitrary values and has been a memory-safety surface. Recent releases hardened it (the 5.5.x OSEC advisories cover `Marshal.from_string`/`from_bytes` overflow and demarshalling issues) but it is still not a wire format. Use a schema-checked format and validate every field.
- Shell injection via `Sys.command`, `Unix.system` and `Unix.open_process`. All three go through `/bin/sh`. Quote with `Filename.quote` or, better, skip the shell with `Unix.create_process` and an argument array.
- Weak randomness. `Random` is a fast PRNG with a predictable seed and must never generate tokens, nonces or keys; use `Mirage_crypto_rng` or the OS.
- Non-constant-time secret comparison. `String.equal`, `=` and `Bytes.equal` return early on the first differing byte; compare MACs, tokens and password hashes with `Eqaf.equal`.
- `Obj.magic` and `Bytes.unsafe_to_string` in parsing code. Both break invariants the compiler relies on, one the type system and the other aliasing; a single cast in a decoder is a memory-corruption bug reachable from the network.
- Path traversal. `Filename.concat` only joins and happily produces `../../etc/passwd`; resolve with `Unix.realpath` and check the result is still under the intended root.
- TLS clients left unconfigured. Several OCaml HTTP and TLS stacks require you to supply the CA store and verification explicitly, and a client built with verification off accepts any certificate. Assert verification is on and test against a known-bad certificate.
- Integer overflow in size arithmetic. `int` is 63-bit and wraps silently, so a length from an untrusted header can go negative and pass a `< max` check. Compute sizes in `Int64` and bounds-check before allocating.

## Review checklist

1. Every `match` is exhaustive, and no warning was disabled in this diff to make it compile.
2. No `List.hd`, `Option.get`, `List.nth` or `Array.get` on data whose shape is not proven at that point.
3. Recursion that can be long is tail-recursive with an accumulator, ideally with `[@tailcall]`.
4. No `^`, `@` or `List.append` inside a loop; `Buffer` or a reversed build is used instead.
5. `=` is used for comparison; no `==` on values, no polymorphic `compare` on types containing functions.
6. The `.mli` was updated in the same commit as the `.ml`, and new public functions are documented in the signature.
7. No module-level mutable state, and no `ref` escaping the function that created it.
8. `dune build @all` and `dune build @fmt` are clean; `dune fmt` was applied.
9. Tests cover the empty, error and boundary cases, not just the happy path.
10. Both the dune stanza's `libraries` and the `.opam` `depends` list any new dependency.
11. No `Obj.magic`, `Marshal` or `unsafe_to_string` added on a path that touches external input.
12. Any new parallelism uses `Domain.spawn` over independent work, with shared mutable state behind `Atomic` or `Mutex`, and per-domain state in `Domain.DLS`.
13. Effect handlers resume their continuation at most once, and any handler that can raise documents it.

## Primary sources and version checks

- [OCaml Documentation](https://ocaml.org/docs)
- [The OCaml Manual](https://ocaml.org/manual/)
- [OCaml Releases](https://ocaml.org/releases)
- [OCaml Changelog](https://ocaml.org/changelog)
- [Dune Documentation](https://dune.readthedocs.io/en/stable/)
- [opam Documentation](https://opam.ocaml.org/doc/)
