# Python

## Snapshot
Dynamic, strongly typed at runtime, garbage-collected, reference semantics for objects, immutable `str`/`bytes`/`tuple`/`frozenset`. Indentation-significant. CPython has a GIL: threads help I/O, not CPU. Type hints are optional but are the cheapest defect prevention available.

## Layout and commands
```
src/<pkg>/__init__.py      package
pyproject.toml             build + deps + tool config (preferred over setup.py)
tests/test_*.py            pytest
.venv/                     virtualenv — never install globally
```
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"          # or: uv sync / poetry install
python -m pytest -x -q           # stop at first failure
python -m pytest -q --cov=src --cov-report=term-missing
ruff check . && ruff format .    # or black + flake8
mypy --strict src/               # or pyright
python -m pdb script.py          # or: python -m debugpy --listen 5678 script.py
python -X dev script.py          # development mode: extra warnings
python -m cProfile -s cumtime script.py
py-spy top --pid <pid>           # sampling profiler, no code change
```

## Idioms that matter
- `if x is None` for absence; `if not x` also catches `0`, `""`, `[]` — decide which you mean.
- One obvious loop: `for item in items`; `enumerate` for indices; `zip` for parallel iteration.
- `with` for every resource: files, locks, connections, sessions. It is the only reliable cleanup.
- `dataclass(frozen=True)` or `NamedTuple` for value objects; plain `dict` for ad-hoc records.
- EAFP for the expected-failure case (`try/except KeyError`), LBYL for the cheap check. Do not use exceptions for control flow in a loop.
- F-strings for formatting; `logging` (never `print`) in anything that runs unattended.
- Type hints on public functions, and a `TypeVar`/`Protocol` when a duck type is intentional.
- `pathlib.Path` over `os.path` string juggling.
- Comprehensions for a single transform; a real loop when there is a side effect or three nested levels.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Mutable default argument | list accumulates across calls | `def f(x=None): x = x or []` |
| Truthiness vs None | `0` or `""` treated as missing | explicit `is None` checks |
| Late-binding closure in a loop | every lambda uses the last value | bind with `lambda i=i:` or a factory |
| Shadowing a builtin | `list = [...]`, `id = 3` | rename |
| Bare `except:` | swallows `KeyboardInterrupt`, `SystemExit` | `except Exception as e:` and handle |
| `except Exception: pass` | silent wrong results | propagate with context |
| Shared mutable default in a class | all instances share state | set in `__init__` |
| `is` for value comparison | works for small ints, fails elsewhere | `==` |
| Integer division `//` on negatives | off by one from floor rounding | `int(a / b)` if truncation intended |
| Float money | 0.01 errors | `Decimal` or integer paise |
| Circular imports | ImportError at startup | local import, or restructure modules |
| `sys.path` hacks | works locally, fails installed | proper package layout + editable install |
| N+1 queries in ORM code | slow list endpoints | `select_related`/`joinedload`, batch |
| Blocking the event loop | all requests stall | `await`, `run_in_executor`, async clients |

## Debugging
```bash
python -m pdb -c continue script.py          # then: b file.py:42, p var, n, s, c, w
breakpoint()                                  # drop into pdb (3.7+)
python -m trace --trace script.py             # call trace
python -X faulthandler script.py              # dump traceback on a hang/crash
python -c "import x; print(x.__file__)"       # which copy is imported
PYTHONASYNCIODEBUG=1 python script.py         # slow coroutine warnings
tracemalloc / memray run script.py            # memory
```
Tells: the traceback's last frame is the symptom; the frame *below* your code is usually the culprit. `KeyError` from a `.format()` or `%` string is a formatting bug, not a dict bug. A hang with no output is usually a lock, a socket without a timeout, or an un-awaited coroutine.

## Error decoder
`ModuleNotFoundError` → wrong interpreter or venv: check `sys.executable`. `UnicodeDecodeError` → `open(..., encoding="utf-8")`. `RecursionError` → convert to a loop. `AttributeError: 'NoneType'` → a function returned None. `sqlite3 "database is locked"` → concurrent writer. Full table: `../core/error-message-decoder.md`.

## Performance
Profile before optimising (`py-spy`, `cProfile`). Common wins, in order: fix the N+1, cache a pure function, batch I/O, use a `set`/`dict` for membership, build strings with `"".join`, move CPU work to `multiprocessing` or a native library (numpy). Vectorise with numpy/pandas instead of Python loops over numbers. `__slots__` only when a profiler says the object overhead matters.

## Review checklist
1. Every `open`/`connect` inside a `with`.
2. No mutable default arguments; no class-level mutable state.
3. `is None`, not truthiness, for absence.
4. Every `except` either handles or re-raises with context.
5. Type hints on public functions; `mypy` clean on the touched module.
6. UTF-8 explicit on every file read/write.
7. No float arithmetic on money.
8. Tests assert values, and each would fail if the code were reverted.
