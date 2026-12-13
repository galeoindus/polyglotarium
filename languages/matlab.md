# MATLAB

**एक नज़र में (हिंदी):** इंजीनियरिंग और साइंस का पुराना साथी — मैट्रिक्स पहले, loops बाद में। Simulink के साथ कंट्रोल सिस्टम का मानक।

| | |
|---|---|
| पहला रिलीज़ | 1984 (Cleve Moler's MATLAB from 1970s) — Cleve Moler; commercialised by MathWorks |
| Paradigm | Procedural, array/matrix-oriented, with object-oriented features |
| Typing | Dynamic; everything is a double array by default |
| Memory | Garbage collected, copy-on-write |
| File extension | `.m, .mlx, .mat, .slx` |
| Current version | R2025b (two releases per year) |
| TIOBE, Dec 2026 | 14 (1.37%) |

## 1. What it is and where it is used

MATLAB is a numerical computing environment where the matrix is the fundamental type: `A*B` is matrix multiplication, and most operations are vectorised. Toolboxes cover control systems, signal processing, communications, computer vision and Simulink model-based design.

**Used for:** control system design, signal and image processing, communications, automotive and aerospace simulation, academic research and teaching.

## 2. Syntax foundations

```matlab
gst = 0.18;
orders = [1000, 500];
status = ["paid", "cancelled"];

live = orders(status ~= "cancelled");
total = sum(live) * (1 + gst);

fprintf("Total: %.2f\n", total);
```

Indexing starts at 1 and uses parentheses: `A(1,2)`. `~=` means 'not equal'. A semicolon suppresses output — forget it and every line prints. `.*` is elementwise, `*` is matrix multiplication.

## 3. Syntax highlighting — this language's tokens

How MATLAB source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in MATLAB | Colour |
|---|---|---|
| Keyword | `function, end, if, for` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, break, continue` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `% note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `sum` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `table` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `live` | #9CDCFE light blue / #E06C75 red |
| Operator | `.*` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: The dot before an operator (`.*`, `./`) is a meaningful token — it decides elementwise vs matrix maths. Strings in double quotes vs char arrays in single quotes colour similarly but behave differently.

## 4. Strengths

- Fast, well-tested numerical linear algebra out of the box.
- Unmatched toolboxes for control, DSP, comms and vision.
- Simulink for model-based design and code generation.
- Excellent plotting and interactive exploration.
- Standard in engineering education and industry documentation.

## 5. Weaknesses and traps

- Commercial licence — expensive per seat and per toolbox.
- Slow for general-purpose programming; not a software-engineering language.
- Proprietary lock-in; portability to Python is real work.
- Poor for strings, networking, GUIs and large codebases.
- Deployment requires the MATLAB Runtime.

## 6. Common mistakes

- Growing arrays in loops instead of preallocating.
- Confusing `*` with `.*`.
- Using `i` or `j` as loop variables, shadowing the imaginary unit.
- Leaving off semicolons and flooding the console.
- Ignoring 1-based indexing when porting from C or Python.

## 7. Best practices in 2026

- Vectorise; preallocate arrays with `zeros`.
- Write functions in their own `.m` files with `arguments` blocks.
- Use `%` comments and a header block describing inputs and outputs.
- Test with the built-in `matlab.unittest` framework.
- Keep data in `table` for tabular work rather than parallel arrays.
- For long-term production code, consider Python with NumPy/SciPy.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Environment | MATLAB desktop, Live Editor |
| Simulation | Simulink, Stateflow |
| Toolboxes | Control, Signal Processing, Image Processing, Deep Learning |
| Testing | matlab.unittest |
| Interop | Python, C/C++ MEX, .NET |
| Deployment | MATLAB Compiler, MATLAB Online |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the MATLAB idiom: matrix operations, vectorisation and toolboxes | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you work in control, signal processing, communications or academic engineering with existing MATLAB code.
- **Avoid when:** general software products, web services, or teams that cannot pay for licences.
- **Compared with:** easier than C for matrix maths, far narrower than Python; Julia and Python+NumPy are the open alternatives.
