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
- **Dependency drift.** A service whose transitive graph is not locked breaks on a Tuesday because a maintainer published a new minor version of a library three levels down. Fixes: a committed lockfile, `uv sync --frozen` in CI, a scheduled job that upgrades one package at a time, and a test suite that runs against the resolved graph rather than against what happens to be in your venv.
- **Observability, not print debugging.** Structured logs with a request id, a metric for database pool wait time and queue depth, and a trace id propagated through `contextvars`. The failures that page someone at scale are almost never logic errors; they are a saturated pool, a retry storm, or a timeout set to the default.
- **Pickle and cache format churn.** Anything written with `pickle`, `joblib` or a framework's cache keyed on a class path breaks when the class moves, and the error is an `AttributeError` inside `__setstate__` rather than a clean version mismatch. Version the payload and prefer a text format at any boundary a different release will read.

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

## Type checking in practice

Annotations are checked by two independent implementations that disagree at the edges. mypy follows PEP 484 literally: slower, stricter about inheritance and nominal types, and its `--strict` bundle is a well-defined target you can adopt file by file. pyright (the engine behind Pylance) infers more aggressively on unannotated code, understands more library patterns without stubs, and reports fewer errors on the same file. Pick one as the blocking gate in CI and run the other as advisory. Running both as blocking gates on a codebase older than a year turns every pull request into an argument about whose error is real.

What `--strict` turns on, and why each flag earns its place:

```bash
mypy --strict --show-error-codes --pretty src/
# --strict is shorthand for, among others:
#   --disallow-untyped-defs        a def with no annotations is an error
#   --disallow-incomplete-defs     half-annotated signatures are errors
#   --disallow-any-generics        bare list means list[Any]; write list[str]
#   --warn-return-any              returning Any from a typed def is an error
#   --no-implicit-optional         def f(x: int = None) is an error
#   --warn-unused-ignores          a stale # type: ignore is an error
#   --strict-equality              int == str is flagged before it is a bug
```

`--warn-unused-ignores` is the flag people forget and then regret: without it, `# type: ignore` accumulates and hides the next real error on the same line. Add `--enable-error-code ignore-without-code` so every suppression must name its code, and a grep for `type: ignore` becomes an audit rather than a shrug.

The codes you will meet most, and what each one is actually telling you:

| Code | What it means | Usual fix |
|---|---|---|
| `arg-type` | The value passed does not match the parameter | Fix the caller, or widen the parameter to what is genuinely accepted |
| `assignment` | The inferred type of the variable does not admit the new value | Annotate the variable at first assignment |
| `union-attr` | Attribute access on an optional type without narrowing | An early `if x is None: return`, or `assert x is not None` |
| `attr-defined` | The attribute is not on the declared type | Check the class; a `Protocol` is missing a member |
| `no-untyped-def` | A function has no annotations | Annotate it, or exclude the module in `[[tool.mypy.overrides]]` |
| `import-untyped` | The third-party package ships no stubs | Install the matching `types-` stub package, or declare an override block |
| `return-value` | The returned expression has the wrong type | Usually a missing `None` branch, or a `cast` hiding a real mismatch |
| `index` | Wrong key type for the mapping, e.g. `dict[str, int]` indexed by an `int` | Fix the key, or widen the mapping |
| `no-any-return` | A typed function returned something inferred as `Any` | Cast at the boundary, or annotate the intermediate |

Narrowing is what separates a useful annotation from decoration. `isinstance`, `is None`, truthiness, `match` with class patterns and a `TypeGuard` function all narrow; an arbitrary helper returning `bool` does not. Write the guard as a `TypeGuard` when the checker cannot see through it:

```python
from typing import Any, TypeGuard

def is_str_list(val: list[Any]) -> TypeGuard[list[str]]:
    return all(isinstance(x, str) for x in val)

def join_all(items: list[Any]) -> str:
    if is_str_list(items):          # narrows to list[str] for the rest of the block
        return ",".join(items)
    raise TypeError("expected strings")
```

Three habits keep a typed codebase honest. `reveal_type(x)` prints the inferred type at that point and costs nothing at runtime, so use it whenever inference surprises you. `cast(T, x)` is an assertion to the checker, not a conversion — every cast is a place where the runtime can still disagree, so keep them at deserialisation boundaries and prefer `isinstance` narrowing elsewhere. And a `TypedDict` for JSON-shaped dicts beats `dict[str, Any]`: it names the keys, and `NotRequired` marks the ones that may be absent.

```python
from typing import NotRequired, TypedDict, cast

class Row(TypedDict):
    sku: str
    on_hand: int
    note: NotRequired[str]

def parse_row(raw: dict[str, object]) -> Row:
    # the only cast in this module: validated here, trusted inward
    return cast(Row, {"sku": str(raw["sku"]), "on_hand": int(raw["on_hand"])})
```

Ship `py.typed` in the package root and include it in the wheel, or downstream checkers treat the whole package as `Any` and every annotation you wrote is decorative. Stub-only distributions (`types-requests`, `types-PyYAML`) belong in a dev extra, never in runtime dependencies.

## Packaging and distribution

The frontend/backend split is the thing to understand before debugging a build. `pip install`, `uv sync` and `python -m build` are frontends; the backend named in `[build-system].build-backend` turns source into a wheel. hatchling, setuptools, flit-core, scikit-build-core (CMake) and maturin (Rust) are the ones you will meet. `python -m build` runs the backend in an isolated environment with only the declared build requirements installed — which is why a build that succeeds locally fails in CI: your dev venv happened to have the missing build dependency.

```toml
[build-system]
requires = ["hatchling>=1.26"]
build-backend = "hatchling.build"

[project]
name = "mypkg"
version = "0.4.2"
description = "Inventory shortfall reporting"
readme = "README.md"
requires-python = ">=3.10"
license = "Apache-2.0"
dependencies = ["httpx>=0.27,<1", "pydantic>=2.8,<3"]

[project.optional-dependencies]
dev = ["pytest>=8", "pytest-cov>=5", "ruff>=0.6", "mypy>=1.11", "types-requests"]

[project.scripts]
mypkg = "mypkg.cli:main"

[dependency-groups]          # PEP 735, resolved by uv and pip 25.1+
dev = ["pytest>=8", "ruff>=0.6"]

[tool.hatch.build.targets.wheel]
packages = ["src/mypkg"]
```

Wheel filenames encode compatibility, and reading one tells you where it will run: `mypkg-0.4.2-py3-none-any.whl` is pure Python for any interpreter and platform; `numpy-2.2.0-cp313-cp313-manylinux_2_17_x86_64.whl` is CPython 3.13 only, Linux glibc 2.17 or newer, x86-64. A `-abi3-` tag means the Stable ABI: one wheel serves 3.9 and every later version, which is why projects with C extensions reach for `Py_LIMITED_API`. `musllinux_1_2` is Alpine; `macosx_11_0_arm64` is Apple silicon. If no wheel matches, pip falls back to the sdist and compiles, which is where `ERROR: Could not build wheels for X, which is required to install pyproject.toml-based projects` comes from — almost always a missing `-dev` system header or a compiler that is not installed.

For C extensions, `cibuildwheel` builds the matrix on CI and is the only practical way to publish manylinux, macOS and Windows wheels without a local toolchain for each. `auditwheel repair` bundles the shared libraries a manylinux wheel links against; skip it and the wheel fails at import on a machine with a different libssl.

Publishing is three commands and one credential rule:

```bash
python -m build                          # dist/*.whl and dist/*.tar.gz
python -m twine check dist/*             # validates metadata and the README rendering
python -m twine upload --repository testpypi dist/*   # rehearse on TestPyPI first
python -m twine upload dist/*            # real index; needs __token__ + API token
uv publish                               # the uv equivalent, reads the same env var
```

Use an API token in `TWINE_USERNAME=__token__` / `TWINE_PASSWORD`, scoped per project, stored as a CI secret. A committed `.pypirc` with a live token is a credential leak, and PyPI tokens cannot be scoped down after the fact — revoke and reissue.

For a private index, `--index-url` (primary) and `--extra-index-url` (additional) are environment-overridable through `PIP_INDEX_URL` and `PIP_EXTRA_INDEX_URL`. `--extra-index-url` has a known dependency-confusion exposure: a package of the same name on the public index can win. Prefer a single index that proxies upstream, and pin hashes (`--require-hashes` with a fully pinned requirements file) for anything that matters.

Version constraints worth having an opinion about: `~=1.4.2` allows `1.4.x` only, `>=1.4,<2` allows any 1.x, `==1.4.2` is for an application lockfile and never for a library. Libraries declare lower bounds and let the application pin; applications pin exactly, in the lockfile, and nowhere else.

## Data and numerics

Floats are binary fractions and the surprises are structural, not mysterious. `0.1 + 0.2 == 0.3` is `False` because none of the three is representable; `round(2.675, 2)` is `2.67` because 2.675 is stored slightly below it; `sum([0.1] * 10) == 1.0` is `False`. Compare with `math.isclose(a, b, rel_tol=1e-9)` and never with `==`.

Money gets `decimal.Decimal` built from a string, or integer minor units. Building it from a float reintroduces the error you were avoiding:

```python
from decimal import Decimal, ROUND_HALF_UP

PAISE = Decimal("0.01")
unit = Decimal("249.99")                  # from str, never Decimal(249.99)
qty = 3
total = (unit * qty).quantize(PAISE, rounding=ROUND_HALF_UP)   # Decimal('749.97')

# integer minor units, the other defensible choice
unit_paise = 24999
total_paise = unit_paise * qty            # 74997; format at the edge only
```

`Decimal` defaults to `ROUND_HALF_EVEN`, which is correct for statistics and wrong for invoices that a customer will re-add by hand — set the rounding explicitly at the boundary rather than relying on the context default. `float` in a database column named `amount` is a defect you will find in the reconciliation report, not in the code review.

NumPy's scalar types are not the builtins and the difference shows up in `isinstance` and in equality. `isinstance(np.int64(1), int)` is `False` on 64-bit Linux, so a `json.dumps` of a dict containing one raises `TypeError: Object of type int64 is not JSON serializable`; convert with `.item()` or `int(...)`. `np.float32(0.1) == 0.1` is `False` because 32 bits cannot hold the same value as 64. `np.nan != np.nan` is `True` by IEEE 754, so `nan in [np.nan]` is `False` and `array == np.nan` is all-`False`; use `np.isnan` or `np.isclose(..., equal_nan=True)`.

Time is the other place correctness quietly leaves. `datetime.now()` is naive and means "whatever the box thinks local time is". `datetime.now(timezone.utc)` is aware. Comparing the two raises `TypeError: can't compare offset-naive and offset-aware datetimes`, and serialising a naive datetime with `.isoformat()` produces a string that a consumer in another zone will misread by hours.

```python
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

stamp = datetime.now(timezone.utc)                      # store this
local = stamp.astimezone(ZoneInfo("Asia/Kolkata"))      # render this
assert local.utcoffset() == timedelta(hours=5, minutes=30)
parsed = datetime.fromisoformat("2026-12-22T09:15:00+05:30")   # 3.11+ accepts Z too
```

Store UTC, convert at the edges, and put the zone in the database column name if the column is local. Day arithmetic across a DST boundary is not `timedelta(days=1)`: use `dateutil.relativedelta` or the zone's own rules, and remember that a local time can be ambiguous or nonexistent (`fold=1` disambiguates).

For tabular work, pandas and polars fail differently and the difference is worth knowing. pandas infers `object` dtype for mixed strings, silently upcasts integers to floats when a `NaN` appears, and aligns on index during assignment, so `df[mask]["col"] = 1` writes to a temporary and does nothing — that is the `SettingWithCopyWarning`, and the fix is `.loc[mask, "col"] = 1`. polars is strict: a schema mismatch raises, there is no index, and `null` is distinct from `NaN`. Either way, pass `dtype=`/`schema=` on read so a column of ZIP codes or account numbers does not lose its leading zeros to integer inference.

## Async in production

One `asyncio.run()` per process. Calling it inside a running loop raises `RuntimeError: asyncio.run() cannot be called from a running event loop`, which is the standard Jupyter and pytest-asyncio complaint; the answer is to `await` the coroutine, not to install `nest_asyncio`.

Structure beats `gather` for anything with more than one failure mode. `asyncio.TaskGroup` (3.11+) cancels its siblings when one task raises and re-raises as an `ExceptionGroup`; `asyncio.gather(..., return_exceptions=True)` collects everything and makes you sort the results yourself. Both are legitimate; the first is what you want for "all of these must succeed", the second for "report which of these failed".

```python
import asyncio, logging

log = logging.getLogger("worker")

async def fetch(client, url: str, sem: asyncio.Semaphore) -> str:
    async with sem:
        async with asyncio.timeout(10):        # 3.11+
            resp = await client.get(url)
            resp.raise_for_status()
            return resp.text

async def main(urls: list[str]) -> None:
    sem = asyncio.Semaphore(8)                 # bounded concurrency, not unbounded fan-out
    async with httpx.AsyncClient() as client:
        async with asyncio.TaskGroup() as tg:
            tasks = [tg.create_task(fetch(client, u, sem)) for u in urls]
    log.info("fetched %d", len(tasks))
```

Every network call needs a timeout, and `asyncio.timeout` around the await is the only form that also covers a slow DNS lookup and a server that accepts the connection then says nothing. A client-level `timeout=` covers the socket read; the two are complementary, not alternatives.

Cancellation is not an exception you may swallow. `asyncio.CancelledError` inherits from `BaseException` precisely so `except Exception` does not eat it, and a `try/except` that catches it and returns normally leaves the task in a state the loop did not expect. Wrap only the cleanup you must run, and re-raise. `asyncio.shield(coro)` protects a critical section from a cancellation that is already in flight — a database commit, a file rename.

Graceful shutdown is a signal handler, a cancel, and an await:

```python
async def serve() -> None:
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, stop.set)      # POSIX only; Windows needs signal.signal
    worker = asyncio.create_task(consume())
    await stop.wait()
    worker.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await worker
```

Sizing: the default thread executor behind `asyncio.to_thread` has `min(32, os.cpu_count() + 4)` workers, and a database pool smaller than your concurrency starves tasks invisibly — they wait for a connection with no timeout and the service looks hung. Set `pool_size >= concurrency`, give connection acquisition its own timeout, and monitor pool wait time rather than average latency, which hides it.

Detecting a blocking call inside a coroutine is a one-flag change: `asyncio.run(main(), debug=True)` turns on slow-callback warnings, and `loop.slow_callback_duration = 0.05` lowers the threshold so a 60 ms `requests.get` shows up with its source line. `PYTHONASYNCIODEBUG=1` does the same for a process you cannot edit. uvloop is a drop-in faster loop on Linux and macOS; it changes timing, so benchmark rather than assuming, and skip it where you depend on the stdlib loop's exact scheduling.

## Cross-version compatibility

Supporting more than one interpreter is a constraint on syntax and on the standard library, and the two are tracked differently. `requires-python` in `pyproject.toml` is the machine-readable statement; the `python_requires` metadata it generates is what pip enforces, so a wheel that claims 3.9 must actually import on 3.9.

The features that force a floor, in the order they usually bite: `match` statements and `X | Y` in annotations at runtime (3.10), `ExceptionGroup` and `except*` plus `asyncio.TaskGroup` and `tomllib` (3.11), PEP 695 `type` aliases and generic syntax (3.12), `Path.walk` (3.12), `itertools.batched` (3.12), the removal of the last distutils remnants (3.12). `from __future__ import annotations` makes `X | Y` safe in annotations on 3.7+, but not in `isinstance()` calls or in a `TypeAlias` assignment evaluated at runtime — those still need `typing.Union`.

```python
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:                       # imported by the checker, never at runtime
    from mypkg.protocols import Sink

if sys.version_info >= (3, 12):
    from itertools import batched
else:
    def batched(it, n):
        it = iter(it)
        while chunk := tuple(__import__("itertools").islice(it, n)):
            yield chunk
```

A matrix in CI is the only way to keep the claim true. Run the suite on the oldest and newest supported minor versions at minimum, plus one free-threaded build if you claim to support it. `tox` and `nox` generate that matrix locally; `uv` can do it with `uv run --python 3.9 pytest` per version, and `cibuildwheel` does it for compiled extensions. Add `-W error::DeprecationWarning` on the newest version so a deprecation becomes a failure while the fix is cheap, and read `What's New` for the version you are about to adopt before adopting it rather than after.

## Primary sources and version checks

The release statements and core language/runtime semantics above were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported interpreter matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee or security behaviour, check the exact version in use and record it in the review. If an official source moves, find its current canonical replacement rather than substituting a third-party summary. Two entries below are normative rather than descriptive: the PEP for any behaviour change, and the packaging guide for anything that affects what ends up in a wheel. Cite the PEP number in a review comment instead of a blog post.

- [Python documentation](https://docs.python.org/3/)
- [What's New in Python (per-release change log)](https://docs.python.org/3/whatsnew/index.html)
- [Python downloads and release schedule](https://www.python.org/downloads/)
- [Python support for free threading (HOWTO)](https://docs.python.org/3/howto/free-threading-python.html)
- [Execution model and annotations](https://docs.python.org/3/reference/executionmodel.html)
- [PEP 703: making the GIL optional](https://peps.python.org/pep-0703/)
- [Python Packaging User Guide](https://packaging.python.org/)
- [PEP 8: style guide for Python code](https://peps.python.org/pep-0008/)
