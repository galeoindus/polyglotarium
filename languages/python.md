# Python

**एक नज़र में (हिंदी):** पढ़ने में सबसे आसान, लिखने में सबसे तेज़। AI, data science, scripting और backend की डिफ़ॉल्ट भाषा — दिसंबर 2026 में TIOBE पर नंबर 1।

| | |
|---|---|
| पहला रिलीज़ | 1991 (design started 1989) — Guido van Rossum, CWI, Netherlands |
| Paradigm | Multi-paradigm: procedural, object-oriented, functional features |
| Typing | Dynamic and strong; optional type hints checked by mypy / pyright |
| Memory | Reference counting plus a cyclic garbage collector |
| File extension | `.py, .pyi, .ipynb` |
| Current version | 3.14 series (2025–26) |
| TIOBE, Dec 2026 | 1 (22.49%) |

## 1. What it is and where it is used

Python is a high-level, general-purpose language designed around readability: indentation instead of braces, one obvious way to do most things, and a very large standard library. It is the default language of machine learning, data analysis, automation and, increasingly, backend APIs.

**Used for:** machine learning and AI agents, data analysis and notebooks, web backends (Django, FastAPI, Flask), automation and DevOps scripts, scraping, scientific computing, education.

## 2. Syntax foundations

```python
from dataclasses import dataclass

@dataclass
class Invoice:
    amount: float
    gst_rate: float = 0.18

    def total(self) -> float:
        """Amount including GST."""
        return round(self.amount * (1 + self.gst_rate), 2)

def summarise(invoices: list[Invoice]) -> dict:
    totals = [i.total() for i in invoices]
    return {"count": len(totals), "sum": round(sum(totals), 2)}

if __name__ == "__main__":
    rows = [Invoice(1000), Invoice(2500, 0.05)]
    match summarise(rows):
        case {"count": 0}:
            print("nothing to bill")
        case {"count": n, "sum": s}:
            print(f"{n} invoices, total Rs {s}")
```

Indentation is syntax. `def`/`class` open a block, a colon starts it, and the body is indented by four spaces. Comprehensions, generators and context managers (`with`) are the idioms that make Python short. `match` (3.10+) gives structural pattern matching.

## 3. Syntax highlighting — this language's tokens

How Python source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Python | Colour |
|---|---|---|
| Keyword | `def, class, import, lambda` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, yield, if, for` | #C586C0 mauve / #C678DD purple |
| String | `f"total {n}"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `round()` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Invoice` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amount` | #9CDCFE light blue / #E06C75 red |
| Decorator / annotation | `@dataclass` | #DCDCAA yellow / #E5C07B yellow |

Practical reading tips: `self` is an ordinary variable, not a keyword, so it colours like any identifier. Dunder names (`__init__`) colour as functions. Decorators get their own token in most themes.

## 4. Strengths

- Fastest language to read and write for most problems; the syntax stays out of the way.
- Unmatched ecosystem for AI, data and science: NumPy, pandas, PyTorch, scikit-learn.
- Huge standard library — HTTP, JSON, CSV, SQLite, unittest, argparse all included.
- Portable: same code on Linux, macOS, Windows, containers and serverless.
- Excellent tooling for beginners: REPL, notebooks, and readable tracebacks.

## 5. Weaknesses and traps

- Slow for CPU-bound work — typically 10–100x slower than C; needs NumPy, Cython or Rust extensions.
- The GIL limits true thread parallelism for pure-Python code (free-threaded builds exist but are new).
- Packaging and environments still confuse newcomers (venv, pip, uv, conda).
- Dynamic typing lets type errors reach production unless you add mypy/pyright.
- Mobile, embedded and browser targets are weak.

## 6. Common mistakes

- Mutable default arguments (`def f(x=[])`) — the list is shared across calls.
- Catching bare `except:` and hiding real failures.
- Using `pip install` globally instead of a per-project virtual environment.
- Assuming `is` compares values — it compares identity; use `==`.
- Ignoring the difference between `None`, `0` and `""` in truthiness checks.

## 7. Best practices in 2026

- Add type hints to public functions and run mypy or pyright in CI.
- Format with Ruff or Black, lint with Ruff, and never argue about style again.
- Use `pathlib` for paths, `dataclasses` or Pydantic for records, `logging` instead of `print`.
- Pin dependencies in `pyproject.toml`; use `uv` or Poetry for reproducible installs.
- Write pytest tests; use fixtures and parametrisation instead of copy-paste tests.
- For services, choose FastAPI for typed async APIs or Django for batteries-included apps.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Package manager | pip, uv, Poetry, conda |
| Formatter / linter | Ruff, Black, flake8, pylint |
| Type checker | mypy, pyright |
| Testing | pytest, unittest, hypothesis |
| Web frameworks | FastAPI, Django, Flask |
| Data / ML | NumPy, pandas, Polars, PyTorch, scikit-learn |
| Runtime manager | uv, pyenv, venv |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Python idiom: comprehensions, generators, context managers and duck typing | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you need to ship working code quickly, work with data or AI, glue systems together, or teach programming.
- **Avoid when:** hard real-time control, tight memory budgets, or kernels and drivers where C, C++ or Rust belong.
- **Compared with:** slower than Go, Rust or C but far quicker to write; more readable than Perl or Ruby's cleverest code; less type-safe than TypeScript, Kotlin or Rust without hints.
