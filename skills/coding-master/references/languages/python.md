# Python

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm (imperative, OO, functional); dynamic and strongly typed; gradual static typing via PEP 484 annotations checked by mypy/pyright |
| Runtime or VM | CPython 3.15.3 is the latest stable release checked on 2026-12-21; CPython compiles to bytecode, with PyPy, GraalPy and MicroPython as alternative implementations |
| Package and build tool | `pip` + `venv`; `uv` or `poetry` for lockfiles; `python -m build` with hatchling/setuptools backend; `twine` to upload |
| Test runner | `pytest` (stdlib `unittest` still works); `pytest-cov` for coverage, `hypothesis` for property tests |
| Linter | `ruff check` (replaces flake8, pyflakes, isort, pyupgrade, bugbear); `pylint` for the stricter house style |
| Formatter | `ruff format` (or `black`); `isort` folded into ruff's `I` rules |
| Debugger | `pdb` / `breakpoint()` in-terminal; `debugpy` speaks DAP for VS Code and PyCharm; `pdb` commands `b p n s c w l pp interact` |
| Profiler | `cProfile` + `pstats` (deterministic), `py-spy` (sampling, no code change), `memray`/`tracemalloc` for memory |

## Snapshot

Python is a dynamically and strongly typed, garbage-collected language: names are bindings to objects, and `str`, `bytes`, `tuple` and `frozenset` are immutable while `list`, `dict` and `set` are mutable. Type annotations remain introspectable at runtime; they are not automatic runtime validation, although static checkers such as mypy and pyright can analyse them and libraries may interpret them. From Python 3.14, annotation scopes are lazily evaluated, so introspection can itself trigger evaluation. In the traditional GIL-enabled CPython build, reference counting usually deallocates an object when its count reaches zero, while cyclic garbage collection handles unreachable reference cycles; this is an implementation detail, not a language-wide destruction guarantee. Concurrency choices include `threading`, process-based parallelism such as `ProcessPoolExecutor`, and cooperative asynchronous I/O with `asyncio`. CPython has provided optional free-threaded builds since 3.13; extension modules that are not marked compatible can re-enable the GIL, so verify the whole dependency stack before assuming parallel CPU speed-up. As checked on 2026-12-21, Python 3.15.3 is the latest stable maintenance release. Packaging commonly produces wheels or source distributions installed into virtual environments; the best deployment layout depends on the application and its dependencies.

## Project structure

```
repo/
  pyproject.toml           single source of build backend, deps, and tool config (ruff, mypy, pytest)
  uv.lock | poetry.lock    committed lockfile — pins the whole transitive graph
  README.md
  src/
    mypkg/
      __init__.py          marks the package; keep it near-empty (re-exports only)
      py.typed             PEP 561 marker — required for downstream type checkers to trust your hints
      cli.py               entry point; thin, argument parsing only
      core/
        __init__.py
        models.py          dataclasses / pydantic models — no I/O here
        services.py        business logic — takes deps as arguments, returns values
      adapters/
        db.py              the only place that knows SQL
        http.py            the only place that knows a vendor SDK
  tests/
    conftest.py            pytest fixtures/hooks discovered for the relevant test tree
    test_models.py         mirrors src/ layout one-to-one
    integration/           marked slow, excluded from the default run
  scripts/
    dev.sh                 local entry points, not importable code
  .venv/                   virtualenv — never committed; created/used explicitly in local and CI workflows
  Dockerfile
```

The commonest mistake is a flat layout: `mypkg/` next to `tests/` at the repo root, so the tests import the working copy from the current directory and pass locally while the installed wheel is broken. Use `src/` and install editable (`pip install -e .`). The second is dumping config into `setup.py` or `setup.cfg` when the project already has `pyproject.toml`, which silently makes one of them authoritative. The third is committing a `.venv` or a `__pycache__` and then debugging a stale `.pyc`.

## Toolchain

```bash
# create a project
mkdir mypkg && cd mypkg
uv init --package            # or: python -m venv .venv && . .venv/bin/activate
python -m venv .venv && . .venv/bin/activate     # stdlib-only path

# install dependencies
pip install -e ".[dev]"      # editable install + the dev extra from pyproject.toml
uv sync                      # or: poetry install
pip install -r requirements.txt   # only if the project has no pyproject

# run
python -m mypkg              # module form respects the package layout; `python mypkg/__main__.py` does not
python -m mypkg --help
PYTHONPATH=src python -m mypkg   # only when not installed

# test
python -m pytest -x -q                       # stop at the first failure
python -m pytest -q -k "parser and not slow" # select by name expression
python -m pytest -q --cov=src --cov-report=term-missing
python -m pytest -q -p no:randomly --lf      # last-failed only
python -m pytest --durations=10              # find the slow tests

# lint / format / type-check
ruff check . --fix
ruff format .
mypy --strict src/
pyright src/                 # alternative checker; faster, different inference

# package and publish
python -m build              # writes dist/*.whl and dist/*.tar.gz
python -m twine check dist/*
python -m twine upload dist/*

# debug and profile
python -m pdb script.py
python -m debugpy --listen 5678 --wait-for-client script.py   # attach VS Code / DAP
python -X dev script.py              # dev mode: extra warnings, faulthandler, asyncio debug
python -X importtime script.py 2>&1 | sort -k2 -n | tail -20   # slowest imports
python -m cProfile -s cumtime script.py
py-spy top --pid 1234
py-spy record -o profile.svg --pid 1234 --duration 30
```

## Idioms that matter

- `if x is None` for absence, `if not x` for emptiness. `not x` is also true for `0`, `0.0`, `""`, `[]`, `{}` and `Decimal(0)`; pick the one you mean and never mix them in the same codebase.
- Never write `def f(items=[])`. Default arguments are evaluated once at function definition, so the list is shared across every call. Use `def f(items=None): items = [] if items is None else items`.
- Bind loop variables in closures: `[lambda i=i: i for i in range(3)]`. Lambdas close over the variable, not its value, so an unbound comprehension returns the last element three times.
- `with` for every resource — files, sockets, locks, DB sessions, temp dirs. `contextlib.ExitStack` when the number of resources is dynamic.
- EAFP for the expected-miss path (`try: d[k] except KeyError:`), LBYL when the check is cheap and the exception is expensive. Avoid using exceptions as routine loop control when a direct condition is clearer. Raising/catching can be materially more expensive on a hot path, but the cost depends on the runtime, exception path and workload; measure rather than relying on a fixed multiplier.
- `dataclass(frozen=True, slots=True)` for value objects: generated `__eq__`/`__repr__`, frozen attribute assignment and no per-instance `__dict__`; a generated hash is available when the dataclass rules allow it and its fields are hashable. `NamedTuple` when you need tuple unpacking; plain `dict` only for genuinely ad-hoc records.
- `pathlib.Path` everywhere: `Path(root) / "sub" / "f.txt"`, `.read_text(encoding="utf-8")`, `.with_suffix(".json")`. `os.path` string concatenation is where Windows separators and double slashes come from.
- `collections` before hand-rolled code: `defaultdict(list)`, `Counter`, `deque` for both-end queues, `OrderedDict.move_to_end` for LRU, `ChainMap` for layered config.
- `"".join(parts)`, never `s += x` in a loop. CPython's in-place `+=` optimisation is an implementation detail, not a guarantee, and it does not apply across function boundaries.
- Annotate public function signatures and return types; skip annotations on locals. Use `Protocol` for an intentional duck type, `TypeVar`/`ParamSpec` for decorators, `Literal` for string enums, `NewType` for IDs.
- `logging.getLogger(__name__)` and log at the boundary, not in every helper. `print` in library code is a defect; `print` in a CLI's user output is fine.
- Eagerly validate at the edge: parse untrusted input into a `pydantic` model or a hand-written guard, then pass typed objects inward. Type hints do nothing for a JSON payload.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Mutable default argument | A list/dict parameter accumulates across calls; test order changes results | `= None` sentinel, then build the default inside the body |
| `is` used for value comparison | Works for small ints and interned strings, fails for `257`, computed strings, numpy scalars | `==` for values, `is` only for `None`/`True`/`False`/sentinels |
| Truthiness standing in for `None` | A valid `0`, `0.0`, `""` or `[]` is treated as missing | Explicit `is None`, or `isinstance` checks |
| `except Exception: pass` | Silent wrong results; the bug surfaces three layers away | Catch the narrowest type, log with `exc_info=True`, re-raise or return a typed failure |
| Bare `except:` | Swallows `KeyboardInterrupt` and `SystemExit`; Ctrl-C stops working | `except Exception as e:` at minimum, never bare |
| Class-level mutable attribute | Every instance shares one list/dict | Initialise in `__init__`, or use `field(default_factory=list)` |
| Late-binding closure in a loop | Every callback/lambda sees the final loop value | Default-arg binding, `functools.partial`, or a factory function |
| Float arithmetic on money | `0.1 + 0.2 != 0.3`; invoices off by a paisa, then by lakhs | `decimal.Decimal` with an explicit context, or integer minor units |
| `//` and `%` on negatives | `-7 // 2 == -4` (floor), not `-3`; slicing windows off by one | `int(a / b)` if truncation was meant, or use `math.fmod` |
| Shadowing a builtin | `list = [...]`, `id = 3`, `type = "x"` breaks later code in the same scope | Rename; `ruff` rule `A` catches it |
| Import cycle | `ImportError: cannot import name X from partially initialized module` at startup | Move shared types to a leaf module, or import inside the function |
| `sys.path.append` hacks | Passes locally, fails when installed as a wheel | Proper `src/` layout plus editable install |
| Un-awaited coroutine | `RuntimeWarning: coroutine was never awaited`; the work never happens | `await` it, or `asyncio.create_task` and keep a reference |
| Blocking call inside `async def` | One slow request stalls the whole event loop | `await asyncio.to_thread(fn)`, async client libraries, `run_in_executor` |
| Missing `encoding=` on `open` | `UnicodeDecodeError` on Windows, mojibake on Linux CI | `open(p, encoding="utf-8")` always; `errors="replace"` only when deliberate |
| N+1 queries in ORM code | A list endpoint does 1 + N queries and gets slower as data grows | `select_related`/`joinedload`, `selectinload`, or a single batched query |
| Mutating a dict while iterating | `RuntimeError: dictionary changed size during iteration` | Iterate over `list(d.items())` or build a new dict |
| Comparing `datetime` naive vs aware | `TypeError: can't compare offset-naive and offset-aware datetimes` | Store UTC-aware (`datetime.now(timezone.utc)`), convert at the edge |

## Debugging

Attaching a debugger: `breakpoint()` in the source drops you into `pdb` when that line runs (`PYTHONBREAKPOINT` selects a different backend, e.g. `PYTHONBREAKPOINT=ipdb.set_trace`). For an editor, run `python -m debugpy --listen 5678 --wait-for-client script.py` and attach VS Code's Python debugger to port 5678 — this works for a process you cannot restart, including under gunicorn with `--timeout 0`.

What a traceback tells you: read it bottom-up. The last frame is where it broke; the frame *below* it (the caller) is usually where the mistake was made — `AttributeError: 'NoneType' object has no attribute 'x'` almost always means a function above returned `None` on an error path. `During handling of the above exception, another exception occurred` means a second failure inside an `except` block; fix the first one first. `The above exception was the direct cause` is a chained `raise ... from e` — that chain is the real story.

```bash
python -m pdb -c continue script.py     # then: b file.py:42, p expr, pp obj, n, s, r, c, w, l
python -X faulthandler script.py        # dumps every thread's stack on segfault or hang
python -X dev script.py                 # enables faulthandler, ResourceWarning, asyncio debug
python -X importtime script.py 2>&1 | sort -k2 -n | tail   # slow imports
python -c "import mypkg, sys; print(mypkg.__file__, sys.executable)"   # which copy, which interpreter
PYTHONASYNCIODEBUG=1 python -m pytest -q   # "coroutine was never awaited", slow callbacks
python -m trace --trace script.py       # full call trace; pipe through grep, it is enormous
gdb -p <pid> -ex "py-bt" -ex detach     # C-level hang: what is Python actually doing
```

The three tells: (1) a hang with no output and no CPU is a lock, a socket without a timeout, or a deadlock in a thread pool — `faulthandler.dump_traceback_later(30)` prints where; (2) a `KeyError`/`IndexError` whose key looks correct is usually a shadowed builtin or a dict mutated elsewhere, not a typo; (3) "works in the REPL, fails in the app" is a name resolution problem — check `sys.path`, `__file__`, and whether an installed copy is shadowing the working tree.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `ModuleNotFoundError: No module named 'x'` | The interpreter running the code does not have `x`; usually the wrong venv | Compare `sys.executable` with `which python`; activate the venv; reinstall |
| `ImportError: cannot import name 'X' from partially initialized module` | Circular import — the module is still executing | Move the shared symbol to a leaf module, or import inside the function |
| `AttributeError: 'NoneType' object has no attribute 'y'` | A function returned `None` on a path you did not consider | Find the caller; return a typed failure instead of `None` |
| `TypeError: 'NoneType' object is not callable` | The name you call was never assigned, often a typo in a method name | Check the attribute exists; a `Protocol` or annotation would have caught it |
| `TypeError: object of type X is not JSON serializable` | `json.dumps` hit a `datetime`, `Decimal`, `set` or a custom object | Convert at the boundary, or pass `default=` |
| `ValueError: I/O operation on closed file` | A `with` block exited and the handle was used after | Move the use inside the block, or return the data, not the handle |
| `RuntimeError: dictionary changed size during iteration` | A mutation inside a `for` over the same dict | Iterate `list(d.items())`; mutate a copy |
| `RuntimeError: This event loop is already running` | `asyncio.run` called inside an existing loop, common in Jupyter | `await` the coroutine; use `nest_asyncio` only as a last resort |
| `RuntimeWarning: coroutine 'x' was never awaited` | An `async def` was called and the coroutine discarded | `await` it, or schedule it and keep a reference |
| `UnicodeDecodeError: 'utf-8' codec can't decode byte 0x..` | Reading non-UTF-8 bytes as UTF-8 (latin-1 CSV, Excel export) | Pass the real `encoding=`, or `errors="replace"` to inspect |
| `UnicodeEncodeError` on `print` | stdout's encoding (Windows cp1252) cannot represent the character | `PYTHONIOENCODING=utf-8`, or write to a file with explicit encoding |
| `RecursionError: maximum recursion depth exceeded` | Genuine deep recursion, or accidental self-reference | Rewrite as a loop or an explicit stack; raise the limit only with a real reason |
| `sqlite3.OperationalError: database is locked` | A concurrent writer holds the write lock | Single writer, shorter transactions, `timeout=` on connect, or a real server DB |
| `IndentationError` / `TabError` | Mixed tabs and spaces, or an invisible copy-paste indent | Configure the editor to insert spaces; run `ruff format` |

## Performance

Where the cost often is: (1) I/O — network round trips and per-row database queries can dominate service latency; (2) interpreter overhead in tight loops, which can make vectorised NumPy operations much faster for suitable numeric workloads; (3) allocation and GC churn from building large intermediate lists; (4) import time at cold start, which matters for serverless and CLI latency. The proportions vary by workload; profile before drawing conclusions.

Measure first: `py-spy top --pid` on a live process (no code change, no restart, production-safe), or `cProfile -s cumtime` for a repeatable run — read *cumtime* for where wall time goes and *tottime* for where the interpreter actually is. For memory, `tracemalloc` snapshots or `memray run` + `memray flamegraph`. Never optimise from reading the code.

Wins to investigate first: (1) identify and eliminate N+1 queries when present; (2) add a cache in front of a pure, expensive function (`functools.lru_cache`/`cache`, or a real cache for cross-process); (3) batch I/O — one `executemany` instead of N inserts, one HTTP call instead of N; (4) swap a linear scan for a `set`/`dict` membership test, turning O(n²) into O(n); (5) move number crunching to numpy/pandas or a native library instead of a Python loop; (6) for genuine CPU-bound Python, use `ProcessPoolExecutor` — threads will not help under the GIL; (7) only then look at `__slots__`, local-variable hoisting, or `functools.partial` binding.

The waste of time: micro-optimising a function that runs once, and rewriting comprehensions as `map`/`filter` with lambdas. Comprehensions are often faster than an equivalent `for` loop with `.append`, and `map` with a Python-level lambda often loses that advantage; confirm with a benchmark for the target interpreter and data shape. Equally wasteful is `__slots__` on objects you create a few thousand times — it costs readability and pays nothing until the profiler says allocation is the hotspot.

## Security

- **Deserialisation of untrusted data.** `pickle.loads`, `yaml.load` without `Loader=SafeLoader`, and `torch.load` on an attacker-supplied file are remote code execution, not parsing. Fix: `json` for data interchange, `yaml.safe_load`, `torch.load(weights_only=True)`, and a signature check on any model artefact.
- **SQL built by string formatting.** `f"SELECT * FROM t WHERE id = {user_id}"` is injectable; `cursor.execute("... WHERE id = %s", (x,))` is safe when `%s` is the driver's documented parameter marker and values are passed separately; the driver binds them according to its API rather than treating them as SQL text. Fix: use the correct parameter style for the chosen driver; allow-list identifiers (table/column names), since values cannot be used as identifiers.
- **`eval`, `exec`, `compile` on input.** Also `os.system` and `subprocess.run(..., shell=True)` with a user-controlled string, which is shell injection. Fix: `subprocess.run([...], shell=False)` with an argument list; a `ast.literal_eval` for the narrow "parse a literal" case; never `eval`.
- **`random` used for anything security-relevant.** `random` is a Mersenne Twister with a predictable state — tokens, password resets, session IDs generated with it are forgeable. Fix: `secrets.token_urlsafe(32)`, `secrets.compare_digest` for constant-time comparison.
- **Weak password hashing.** `hashlib.md5`/`sha256` on passwords, even salted, is brute-forceable on a GPU. Fix: `argon2-cffi`, `bcrypt`, or `hashlib.scrypt` with tuned parameters, and rehash on login when parameters change.
- **`assert` used as a security check.** Assertions are stripped by `python -O` / `PYTHONOPTIMIZE`, so `assert user.is_admin` disappears in production. Fix: a real `if ... raise PermissionError`.
- **Archive extraction path traversal.** `tarfile.extractall` and `zipfile.extractall` on untrusted archives can write outside the destination (`../../.ssh/authorized_keys`). Fix: `tarfile.extractall(path, filter="data")` on 3.12+, or validate every member's resolved path against the root.
- **TLS verification disabled, and Jinja2 autoescape off.** `requests.get(url, verify=False)` and `Environment(autoescape=False)` are two one-line changes that undo HTTPS and enable XSS respectively. Fix: never pass `verify=False` (use a CA bundle), and let Django/Jinja autoescape HTML templates; use `Markup` only on trusted strings.

## Review checklist

1. No mutable default arguments, and no mutable class attributes — every default built inside the function or `__init__`.
2. Every `open`, `connect`, lock and session is inside a `with` (or a `try/finally`).
3. Every `except` names a type, logs with `exc_info=True`, and either handles or re-raises — no `pass`.
4. `is None` (not truthiness) for absence; `==` (not `is`) for values.
5. Every file read/write passes `encoding="utf-8"`; every user-supplied path is resolved and checked against an allowed root.
6. Public functions are annotated, and `mypy`/`pyright` is clean on the touched module.
7. No `eval`/`exec`/`pickle.loads`/`yaml.load`/`shell=True` on any value that came from outside the process.
8. SQL is parameterised; no f-string or `%` formatting inside a query string.
9. No float arithmetic on money or quantities that must reconcile — `Decimal` or integer minor units.
10. Every `async def` call site is awaited or explicitly scheduled and referenced; no blocking I/O inside a coroutine.
11. New tests assert concrete values and would fail if the change were reverted; the `Err`/empty/boundary cases are covered, not just the happy path.
12. `ruff check` and `ruff format --check` pass; no new dependency added without a pin in the lockfile.

## Primary sources and version checks

The release/standard statements and core language/runtime semantics in this reference were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler/runtime matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [Python 3.15.3 release](https://www.python.org/downloads/release/python-3153/)
- [Python 3.15 language and library documentation](https://docs.python.org/3.15/)
- [Free-threaded CPython](https://docs.python.org/3.15/howto/free-threading-python.html)
- [Execution model and lazy annotations](https://docs.python.org/3.15/reference/executionmodel.html)
