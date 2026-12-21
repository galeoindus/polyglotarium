# Python

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm (imperative, OO, functional); dynamic and strongly typed; optional static typing through PEP 484 annotations checked by mypy or pyright |
| Runtime or VM | CPython compiles source to bytecode for a stack VM; PyPy (tracing JIT), GraalPy (on the JVM) and MicroPython are separate implementations with different C-API and performance behaviour |
| Current release | Python 3.15 is the current feature series (the annual October release); patch releases land roughly every two months — check python.org/downloads for the exact version in use |
| Package and build tool | `pip` + `venv` from the stdlib; `uv` or `poetry` for resolution and lockfiles; `python -m build` with a hatchling or setuptools backend; `twine` to upload |
| Test runner | `pytest` (stdlib `unittest` still supported); `pytest-cov` for coverage, `hypothesis` for property-based tests, `pytest-xdist` for parallel runs |
| Linter | `ruff check` (subsumes flake8, pyflakes, isort, pyupgrade, bugbear); `pylint` for stricter house rules; `bandit` for security-shaped findings |
| Formatter | `ruff format` (or `black`); isort's job is folded into ruff's `I` rule group, so one tool owns both |
| Debugger | `breakpoint()` / `python -m pdb` in-terminal; `debugpy` speaks DAP for VS Code and PyCharm; useful `pdb` commands are `b n s c w l pp interact` |
| Profiler | `cProfile` + `pstats` (deterministic), `py-spy` (sampling, no restart, production-safe), `memray` / `tracemalloc` for memory |
| Concurrency | `threading` (interpreter-bound under the GIL), `multiprocessing` / `ProcessPoolExecutor` for CPU parallelism, `asyncio` for cooperative I/O; an optional free-threaded build has shipped since 3.13 |
| Release cadence | One feature release each October under PEP 602, roughly five years of support: about two years of bugfix releases, then three of security-only fixes |
| Where it is used | Data science and ML (NumPy, pandas, PyTorch), web backends (Django, FastAPI, Flask), automation and glue code, infrastructure tooling, scientific computing, teaching |
| Interop | `ctypes` and `cffi` for C, `pybind11` / `nanobind` for C++, Cython for typed extensions, PyO3 with `maturin` for Rust |
| Docs | docs.python.org, plus PEPs for anything normative; `help()`, `pydoc`, and `inspect.getsource` are part of the language's ergonomics |

## Snapshot

Python is dynamically and strongly typed and garbage-collected: names are bindings to objects, and `str`, `bytes`, `tuple` and `frozenset` are immutable while `list`, `dict` and `set` are mutable. Nothing is copied on assignment — `b = a` binds a second name to the same object, so identity (`is`) and equality (`==`) answer different questions and both matter.

Type annotations are ordinary expressions stored in `__annotations__`; they are not runtime validation. Static checkers (mypy, pyright) consume them, and libraries such as pydantic or FastAPI interpret them at runtime, but a bare `def f(x: int) -> int` will happily accept `"three"`. Since 3.14, annotations are evaluated lazily through `__annotate__` (PEP 649), which means introspection can itself trigger evaluation and forward references no longer need `from __future__ import annotations` as a workaround. Keep that import in libraries that must also run on 3.9-3.13 if you rely on the old behaviour.

Memory management in the default build is reference counting for the common case plus a generational cycle collector for unreachable cycles. Reference counting frees an object the instant its count hits zero, which is why `with` blocks and `try/finally` matter more in Python than in tracing-GC languages; cycles are reclaimed later, and `__del__` may run at an unpredictable time, so never put essential cleanup there.

Concurrency has three shapes and they are not interchangeable. `threading` gives you parallelism only for I/O and for C code that releases the GIL; CPU-bound Python threads interleave and give you nothing but overhead. `multiprocessing` and `ProcessPoolExecutor` give real parallelism at the cost of pickling arguments and copying results. `asyncio` gives high concurrency for I/O on a single thread and demands that nothing blocking runs inside a coroutine.

The GIL situation, stated carefully: the traditional CPython build holds a global interpreter lock, so only one thread executes Python bytecode at a time. Since 3.13 an official free-threaded build exists (`python3.13t`; `python3.14t` and later), and PEP 779 made it a supported — not default — configuration from 3.14. In that build `sys._is_gil_enabled()` reports whether the GIL is actually off for the running process, and it can come back on: any imported C extension not marked as supporting free threading re-enables the GIL for the whole process. So free threading is a whole-dependency-stack decision, not a flag. Single-threaded throughput on the free-threaded build has been closing on the GIL build but is still measurably behind; benchmark your own workload on both builds before committing.

## Language tour

One file, no dependencies, exercising the parts of the language that decide whether a codebase ages well: a frozen dataclass as a value object, a `Protocol` for the seam, `asyncio.to_thread` around blocking I/O, `pathlib` for paths, explicit `encoding=` everywhere, and a `main()` that returns an exit code.

```python
#!/usr/bin/env python3
"""Reorder report: read a JSON inventory, emit the shortfall as CSV."""
from __future__ import annotations

import argparse
import asyncio
import csv
import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, Sequence

log = logging.getLogger("reorder")

@dataclass(frozen=True, slots=True)
class Item:
    sku: str
    on_hand: int
    reorder_point: int
    unit_cost_paise: int

    @property
    def shortfall(self) -> int:
        return max(0, self.reorder_point - self.on_hand)

class Source(Protocol):
    async def load(self) -> Sequence[Item]: ...

class JsonSource:
    def __init__(self, path: Path) -> None:
        self._path = path

    async def load(self) -> list[Item]:
        raw = await asyncio.to_thread(self._path.read_text, encoding="utf-8")
        return [
            Item(
                sku=row["sku"],
                on_hand=int(row["on_hand"]),
                reorder_point=int(row["reorder_point"]),
                unit_cost_paise=int(row["unit_cost_paise"]),
            )
            for row in json.loads(raw)
        ]

def report(items: Sequence[Item]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for item in sorted(items, key=lambda i: (-i.shortfall, i.sku)):
        if item.shortfall == 0:
            continue
        rows.append(
            {
                "sku": item.sku,
                "shortfall": item.shortfall,
                "value_paise": item.shortfall * item.unit_cost_paise,
            }
        )
    return rows

async def run(source: Source, dest: Path) -> int:
    items = await source.load()
    rows = report(items)
    with dest.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["sku", "shortfall", "value_paise"])
        writer.writeheader()
        writer.writerows(rows)
    log.info("wrote %d rows to %s", len(rows), dest)
    return len(rows)

def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("reorder.csv"))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
    try:
        asyncio.run(run(JsonSource(args.input), args.output))
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        log.error("failed: %s", exc, exc_info=True)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

What to notice, because each line is a decision a reviewer would otherwise raise:

- `slots=True` removes the per-instance `__dict__`, so a million `Item`s cost far less; `frozen=True` makes the object hashable and safe to share across threads.
- `Protocol` is structural: `JsonSource` never inherits from it, and any object with a compatible `load` satisfies a checker. That is the right seam for a data source you will swap in tests.
- `asyncio.to_thread` around `read_text` keeps the event loop honest. `pathlib` has no async API, and calling it directly inside `async def` blocks every other task.
- `main(argv=None)` makes the CLI testable: pass `["input.json", "-o", "out.csv"]` from a test instead of patching `sys.argv`.
- The exception tuple is narrow and named. A bare `except` would swallow `KeyboardInterrupt`, and `except Exception` would hide programming errors behind exit code 2.

## Project structure

```text
repo/
  pyproject.toml           single source of build backend, deps, and tool config (ruff, mypy, pytest)
  uv.lock | poetry.lock    committed lockfile — pins the whole transitive graph with hashes
  README.md
  src/
    mypkg/
      __init__.py          marks the package; keep it near-empty (re-exports and __version__ only)
      py.typed             PEP 561 marker — required for downstream type checkers to trust your hints
      __main__.py          makes `python -m mypkg` work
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
  .venv/                   virtualenv — never committed; created explicitly in local and CI workflows
  Dockerfile
```

The commonest mistake is the flat layout: `mypkg/` next to `tests/` at the repo root, so tests import the working copy from the current directory and pass locally while the installed wheel is broken — usually a missing subpackage, because `setuptools` only auto-discovers packages in the `src/` layout reliably. Use `src/`, install editable (`pip install -e .`), and run `python -c "import mypkg; print(mypkg.__file__)"` once to confirm you are importing the installed copy and not the directory you happen to be standing in.

The second is splitting configuration across `setup.py`, `setup.cfg` and `pyproject.toml` so that one silently wins. Put everything in `pyproject.toml`; a `setup.py` should be a two-line shim at most, and only for build steps that genuinely need Python.

## Toolchain

```bash
# create a project
uv init --package mypkg        # or: python -m venv .venv && . .venv/bin/activate
python -m venv .venv           # stdlib-only path; .venv/bin/python is the interpreter to use
python -m pip install --upgrade pip

# install dependencies
pip install -e ".[dev]"        # editable install + the dev extra declared in pyproject.toml
uv sync                        # or: poetry install
pip install -r requirements.txt   # only if the project has no pyproject

# run
python -m mypkg                # module form respects the package layout
python -m mypkg --help
PYTHONPATH=src python -m mypkg # only when the package is not installed

# test
python -m pytest -x -q                        # stop at the first failure
python -m pytest -q -k "parser and not slow"  # select by name expression
python -m pytest -q --cov=src --cov-report=term-missing
python -m pytest -q --lf                      # last-failed only
python -m pytest --durations=10               # find the slow tests
python -m pytest -q -n auto                   # xdist, one worker per core

# lint / format / type-check
ruff check . --fix
ruff format .
ruff check --select ALL --statistic | head    # what the full rule set would say, without applying it
mypy --strict src/
pyright src/                   # alternative checker; faster, different inference on untyped code

# package and publish
python -m build                # writes dist/*.whl and dist/*.tar.gz
python -m twine check dist/*
python -m twine upload dist/*

# debug and profile
python -m pdb script.py
python -m debugpy --listen 5678 --wait-for-client script.py   # attach VS Code / DAP
python -X dev script.py                        # dev mode: extra warnings, faulthandler, asyncio debug
python -X importtime script.py 2>&1 | sort -k2 -n | tail -20   # slowest imports
python -m cProfile -s cumtime script.py
py-spy top --pid 1234
py-spy record -o profile.svg --pid 1234 --duration 30
```

Virtual environments are not optional bookkeeping, they are the thing that makes "it works on my machine" answerable. A venv is a directory holding a `pyvenv.cfg`, its own `site-packages`, and symlinks to one base interpreter. Activate it (`. .venv/bin/activate`), or better, do not: call `.venv/bin/python -m pytest` directly so the interpreter is explicit and nothing depends on shell state. The three failures worth recognising:

- `ModuleNotFoundError` for a package you just installed means a different interpreter. `python -c "import sys; print(sys.executable)"` and `which -a python python3 pip` settle it in one step.
- `error: externally-managed-environment` is PEP 668: the system Python is protected, and `pip install` outside a venv is refused. Do not reach for `--break-system-packages`; make a venv, or use `pipx` for a CLI tool.
- `ImportError: cannot import name 'X' from partially initialized module` is a circular import, not a missing symbol. The module is still executing when the import runs.

## Idioms that matter

- `if x is None` for absence, `if not x` for emptiness. `not x` is also true for `0`, `0.0`, `""`, `[]`, `{}`, `set()` and `Decimal(0)`; pick one meaning per codebase and never mix them in the same function.
- Never write `def f(items=[])`. Defaults are evaluated once at function definition, so the list is shared across every call. Use `def f(items: list[str] | None = None) -> None:` and build inside.
- Bind loop variables in closures: `[lambda i=i: i for i in range(3)]`. A lambda closes over the variable, not its value, so the naive comprehension returns the last element three times.
- `with` for every resource — files, sockets, locks, DB sessions, temp dirs. `contextlib.ExitStack` when the number of resources is dynamic; `contextlib.suppress(FileNotFoundError)` when you genuinely mean "ignore this one".
- EAFP for the expected-miss path (`try: d[k] except KeyError:`), LBYL when the check is cheap and the exception is expensive. Exceptions are materially more expensive than a branch on a hot path, but the multiplier depends on the runtime, the exception path and how deep the traceback goes — measure rather than quoting a fixed factor.
- `dataclass(frozen=True, slots=True)` for value objects: generated `__eq__`/`__repr__`, no per-instance `__dict__`, hashable when fields are. `NamedTuple` when you need tuple unpacking; a plain `dict` only for genuinely ad-hoc records.
- `pathlib.Path` everywhere: `Path(root) / "sub" / "f.txt"`, `.read_text(encoding="utf-8")`, `.with_suffix(".json")`, `.resolve()`. String concatenation with `os.path` is where Windows separators and doubled slashes come from.
- `collections` before hand-rolled code: `defaultdict(list)`, `Counter`, `deque` for both-end queues, `OrderedDict.move_to_end` for LRU, `ChainMap` for layered config. `itertools` before a nested loop: `chain`, `groupby`, `islice`, `batched` (3.12+).
- `"".join(parts)`, never `s += x` in a loop. CPython's in-place `+=` optimisation is an implementation detail, it does not apply across function boundaries, and other implementations do not have it.
- Annotate public signatures and return types; skip annotations on locals. Use `Protocol` for an intentional duck type, `TypeVar`/`ParamSpec` for decorators, `Literal` for string enums, `NewType` for IDs, and PEP 695 syntax (`def first[T](xs: list[T]) -> T:`) on 3.12+ instead of three lines of `TypeVar` boilerplate.
- `logging.getLogger(__name__)` and log at the boundary, not in every helper. `print` in library code is a defect; `print` in a CLI's user-facing output is fine.
- Validate eagerly at the edge: parse untrusted input into a pydantic model or a hand-written guard, then pass typed objects inward. Type hints do nothing for a JSON payload.

## Common tasks, with code

Read and write a file safely, with a fallback and an explicit encoding:

```python
from pathlib import Path

def load_config(path: Path) -> dict[str, object]:
    text = path.read_text(encoding="utf-8")
    return json.loads(text) if text.strip() else {}

def save_atomic(path: Path, payload: str) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(payload, encoding="utf-8")
    os.replace(tmp, path)          # atomic on POSIX and on Windows same-volume
```

Walk a tree and summarise without loading everything:

```python
from pathlib import Path

def sizes_by_suffix(root: Path) -> dict[str, int]:
    out: dict[str, int] = {}
    for p in root.rglob("*"):
        if p.is_file() and not any(part.startswith(".") for part in p.parts):
            out[p.suffix] = out.get(p.suffix, 0) + p.stat().st_size
    return dict(sorted(out.items(), key=lambda kv: kv[1], reverse=True))
```

Run N things concurrently with a bounded pool and real error reporting — the pattern most scripts get wrong:

```python
import asyncio

async def fetch_all(urls: list[str], limit: int = 8) -> list[str]:
    sem = asyncio.Semaphore(limit)
    async with httpx.AsyncClient(timeout=10.0) as client:
        async def one(url: str) -> str:
            async with sem:
                resp = await client.get(url)
                resp.raise_for_status()
                return resp.text
        results = await asyncio.gather(*(one(u) for u in urls), return_exceptions=True)
    failures = [r for r in results if isinstance(r, BaseException)]
    if failures:
        raise ExceptionGroup("some fetches failed", failures)   # 3.11+
    return [r for r in results if isinstance(r, str)]
```

A `unittest`-style test that a reviewer would accept, and the same test in pytest:

```python
import pytest
from mypkg.core.models import Item

def test_shortfall_is_zero_when_stock_exceeds_point() -> None:
    item = Item(sku="A-1", on_hand=10, reorder_point=4, unit_cost_paise=250)
    assert item.shortfall == 0

@pytest.mark.parametrize(
    ("on_hand", "point", "expected"),
    [(0, 5, 5), (5, 5, 0), (6, 5, 0)],
)
def test_shortfall_boundaries(on_hand: int, point: int, expected: int) -> None:
    item = Item(sku="A-1", on_hand=on_hand, reorder_point=point, unit_cost_paise=1)
    assert item.shortfall == expected
```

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
| Import cycle | `ImportError: cannot import name X from partially initialized module` at startup | Move shared types to a leaf module, or import inside the function |
| `sys.path.append` hacks | Passes locally, fails when installed as a wheel | Proper `src/` layout plus editable install |
| Un-awaited coroutine | `RuntimeWarning: coroutine was never awaited`; the work never happens | `await` it, or `asyncio.create_task` and keep a reference |
| Blocking call inside `async def` | One slow request stalls the whole event loop | `await asyncio.to_thread(fn)`, async client libraries, `run_in_executor` |
| Missing `encoding=` on `open` | `UnicodeDecodeError` on Windows, mojibake on Linux CI | `open(p, encoding="utf-8")` always; `errors="replace"` only when deliberate |
| N+1 queries in ORM code | A list endpoint does 1 + N queries and gets slower as data grows | `select_related`/`joinedload`, `selectinload`, or a single batched query |
| Mutating a dict while iterating | `RuntimeError: dictionary changed size during iteration` | Iterate over `list(d.items())` or build a new dict |
| Comparing `datetime` naive vs aware | `TypeError: can't compare offset-naive and offset-aware datetimes` | Store UTC-aware (`datetime.now(timezone.utc)`), convert at the edge |

## Debugging

Attaching a debugger: `breakpoint()` in the source drops you into `pdb` when that line runs (`PYTHONBREAKPOINT=ipdb.set_trace` swaps the backend, `PYTHONBREAKPOINT=0` disables every breakpoint in a deployed environment). For an editor, `python -m debugpy --listen 5678 --wait-for-client script.py` and attach VS Code's Python debugger to port 5678 — this works for a process you cannot restart, including gunicorn started with `--timeout 0`.

What a traceback tells you: read it bottom-up. The last frame is where it broke; the frame above it (the caller) is usually where the mistake was made — `AttributeError: 'NoneType' object has no attribute 'x'` almost always means a function one frame up returned `None` on an error path. `During handling of the above exception, another exception occurred` means a second failure inside an `except` block; fix the first one first. `The above exception was the direct cause` is a chained `raise ... from e`, and that chain is the real story.

```bash
python -m pdb -c continue script.py     # then: b file.py:42, p expr, pp obj, n, s, r, c, w, l
python -X faulthandler script.py        # dumps every thread's stack on segfault or hang
python -X dev script.py                 # faulthandler, ResourceWarning, asyncio debug in one flag
python -X importtime script.py 2>&1 | sort -k2 -n | tail   # slow imports
python -c "import mypkg, sys; print(mypkg.__file__, sys.executable)"   # which copy, which interpreter
PYTHONASYNCIODEBUG=1 python -m pytest -q   # "coroutine was never awaited", slow callbacks
gdb -p <pid> -ex "py-bt" -ex detach     # C-level hang: what is Python actually doing
```

In a running service, `faulthandler.dump_traceback_later(30, repeat=True)` prints every thread's stack after 30 seconds, which turns "the worker is stuck" into a filename and line number without a restart. For a wedged asyncio process, `asyncio.all_tasks()` plus `task.get_stack()` from a signal handler shows which coroutine never resumed — usually one awaiting a socket with no timeout.

The three tells: (1) a hang with no output and no CPU is a lock, a socket without a timeout, or a deadlock in a thread pool — `faulthandler` prints where; (2) a `KeyError`/`IndexError` whose key looks correct is usually a shadowed builtin or a dict mutated elsewhere, not a typo; (3) "works in the REPL, fails in the app" is a name-resolution problem — check `sys.path`, `__file__`, and whether an installed copy is shadowing the working tree.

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
| `IndentationError` / `TabError` | Mixed tabs and spaces, or an invisible copy-paste indent | Configure the editor to insert spaces; run `ruff format` |

## Performance

Where the cost actually is, in the order that pays: (1) I/O — network round trips and per-row database queries dominate service latency, and no amount of Python tuning fixes a 40-query endpoint; (2) interpreter overhead in tight loops, which is why vectorised NumPy beats a Python loop by one to two orders of magnitude on numeric work; (3) allocation and GC churn from building large intermediate lists; (4) import time at cold start, which matters for serverless and CLI latency. The proportions vary by workload; profile before concluding anything.

Measure first: `py-spy top --pid` on a live process (no code change, no restart, production-safe), or `cProfile -s cumtime` for a repeatable run — read *cumtime* for where wall time goes and *tottime* for where the interpreter actually is. For memory, `tracemalloc` snapshots or `memray run` followed by `memray flamegraph`. Never optimise from reading the code.

Wins to investigate first: (1) eliminate N+1 queries where present; (2) put a cache in front of a pure, expensive function (`functools.lru_cache`/`cache`, or a real cache for cross-process); (3) batch I/O — one `executemany` instead of N inserts, one HTTP call instead of N; (4) swap a linear scan for a `set`/`dict` membership test, turning O(n²) into O(n); (5) move number crunching to numpy/pandas or a native library; (6) for genuine CPU-bound Python, `ProcessPoolExecutor`, or the free-threaded build if the whole dependency stack supports it — threads alone will not help under the GIL; (7) only then look at `__slots__`, local-variable hoisting or `functools.partial` binding.

Waste of time: micro-optimising a function that runs once; rewriting comprehensions as `map`/`filter` with lambdas (comprehensions are usually faster than `for` + `.append`, and `map` with a Python-level lambda usually loses that advantage); `__slots__` on objects you create a few thousand times. Measure on the target interpreter and data shape or leave it alone.

## Where it hurts at scale

- **Cold start and import time.** A big Django or data-science import graph costs 1-3 seconds before your first line runs. Fixes: lazy imports inside functions, `python -X importtime` in CI with a budget, and keeping heavy optional dependencies behind an extra.
- **Gunicorn/uvicorn sizing.** Sync workers: `2 x cores + 1`. Async workers: one loop per core and `--workers` equal to cores, with the DB pool sized as `workers x concurrency`, which must stay under Postgres `max_connections`. The arithmetic mistake here is the single most common production incident in Python services.
- **Timeouts.** Every socket, HTTP client and DB call needs an explicit timeout. A missing timeout is a thread pool exhausted at 3 a.m., and Python's default is "wait forever".

## Security

- **Deserialisation of untrusted data.** `pickle.loads`, `yaml.load` without `Loader=SafeLoader`, and `torch.load` on an attacker-supplied file are remote code execution, not parsing. Fix: `json` for interchange, `yaml.safe_load`, `torch.load(weights_only=True)` on current versions, and a signature check on any model artefact.
- **SQL built by string formatting.** `f"SELECT * FROM t WHERE id = {user_id}"` is injectable; `cursor.execute("... WHERE id = %s", (x,))` is safe because the driver binds the value rather than interpolating it. Identifiers (table and column names) cannot be parameters — allow-list them.
- **`eval`, `exec`, `compile` on input**, plus `os.system` and `subprocess.run(..., shell=True)` with a user-controlled string. Fix: `subprocess.run([...], shell=False)` with an argument list, and `ast.literal_eval` for the narrow "parse a literal" case.
- **`random` used for anything security-relevant.** It is a Mersenne Twister with a recoverable state; tokens and reset links built from it are forgeable. Fix: `secrets.token_urlsafe(32)` and `secrets.compare_digest` for constant-time comparison.
- **Weak password hashing.** `hashlib.md5`/`sha256`, even salted, is brute-forceable on a GPU. Fix: `argon2-cffi`, `bcrypt`, or `hashlib.scrypt` with tuned parameters, and rehash on login when parameters change.
- **`assert` as a security check.** Assertions vanish under `python -O` / `PYTHONOPTIMIZE`, so `assert user.is_admin` disappears in production. Fix: a real `if not ...: raise PermissionError`.
- **Archive extraction traversal.** `tarfile.extractall` and `zipfile.extractall` on untrusted archives can write outside the destination (`../../.ssh/authorized_keys`). `filter="data"` is available from 3.12 and the default for `tarfile` from 3.14; on older versions validate every member's resolved path against the root.
- **TLS verification off and Jinja2 autoescape off.** `requests.get(url, verify=False)` and `Environment(autoescape=False)` are two one-line changes that undo HTTPS and enable XSS. Never pass `verify=False` (point at a CA bundle instead), and let Django/Jinja autoescape HTML.

## Testing and CI

The shape that works: fast unit tests on pure functions, a thin layer of integration tests against a real Postgres/Redis in a container, and one end-to-end test per critical path. Mark the slow ones (`@pytest.mark.integration`) and exclude them from the default run with `addopts = -m "not integration"` in `pyproject.toml`, so the local loop stays under a few seconds.

```toml
# pyproject.toml
[tool.pytest.ini_options]
addopts = "-q -m 'not integration' --strict-markers --strict-config"
testpaths = ["tests"]
filterwarnings = ["error::DeprecationWarning:mypkg.*"]

[tool.coverage.run]
branch = true
source = ["mypkg"]
```

`filterwarnings = error` is the single highest-value line: it turns a future `SyntaxWarning` or `DeprecationWarning` into a failing test while the fix is still cheap. `--strict-markers` stops a typo in `@pytest.mark.slow` from silently doing nothing.

```bash
# CI in one block: same interpreter, same lockfile, same commands as local
uv sync --frozen
ruff check .
ruff format --check .
mypy --strict src/
pytest --cov=mypkg --cov-fail-under=85 --junitxml=report.xml
python -m build && python -m twine check dist/*
```

Test the installed artefact, not just the source tree, for a library: `pip install dist/*.whl` into a fresh venv and run the suite there. That is the only check that catches a missing `py.typed`, a package not included by the backend, or an undeclared dependency that happened to be installed locally.

## Review checklist

1. No mutable default arguments and no mutable class attributes — every default built inside the function or `__init__`.
2. Every `open`, `connect`, lock and session is inside a `with` (or a `try/finally`).
3. Every `except` names a type, logs with `exc_info=True`, and either handles or re-raises — no `pass`.
4. `is None` (not truthiness) for absence; `==` (not `is`) for values.
5. Every file read/write passes `encoding="utf-8"`; every user-supplied path is resolved and checked against an allowed root.
6. Public functions are annotated, and `mypy`/`pyright` is clean on the touched module.
7. No `eval`/`exec`/`pickle.loads`/`yaml.load`/`shell=True` on any value that came from outside the process.
8. SQL is parameterised; no f-string or `%` formatting inside a query string.
9. No float arithmetic on money or quantities that must reconcile — `Decimal` or integer minor units.
10. Every `async def` call site is awaited or explicitly scheduled and referenced; no blocking I/O inside a coroutine.
11. New tests assert concrete values and would fail if the change were reverted; empty, error and boundary cases are covered, not just the happy path.
12. `ruff check` and `ruff format --check` pass; no new dependency added without a pin in the lockfile.

## Primary sources and version checks

The release statements and core language/runtime semantics above were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported interpreter matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee or security behaviour, check the exact version in use and record it in the review. If an official source moves, find its current canonical replacement rather than substituting a third-party summary.

- [Python documentation](https://docs.python.org/3/)
- [What's New in Python (per-release change log)](https://docs.python.org/3/whatsnew/index.html)
- [Python downloads and release schedule](https://www.python.org/downloads/)
- [Python support for free threading (HOWTO)](https://docs.python.org/3/howto/free-threading-python.html)
- [Execution model and annotations](https://docs.python.org/3/reference/executionmodel.html)
- [PEP 703: making the GIL optional](https://peps.python.org/pep-0703/)
- [Python Packaging User Guide](https://packaging.python.org/)
- [PEP 8: style guide for Python code](https://peps.python.org/pep-0008/)
