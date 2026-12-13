# OpenCL — A to Z (complete reference)

**एक नज़र में (हिंदी):** OpenCL में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 19 |
| Operators and punctuation | 10 |
| Number / literal forms | 7 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://registry.khronos.org/OpenCL/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Control keyword | #C586C0 mauve / #C678DD purple |

OpenCL runs kernels across GPUs, CPUs and accelerators from any vendor. Memory spaces and work-items are explicit.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `atomic_add` | Built-in function | Atomic add in global memory | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `barrier` | Built-in function | Synchronise a work-group | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `__constant` | Modifier / annotation | Read-only constant memory | #569CD6 blue / #E06C75 red |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `get_global_id` | Built-in function | Global work-item index | #DCDCAA yellow / #61AFEF blue |
| `get_group_id` | Built-in function | Work-group index | #DCDCAA yellow / #61AFEF blue |
| `get_local_id` | Built-in function | Index within the work-group | #DCDCAA yellow / #61AFEF blue |
| `get_num_groups` | Built-in function | Number of work-groups | #DCDCAA yellow / #61AFEF blue |
| `__global` | Modifier / annotation | Global memory, visible to all work-items | #569CD6 blue / #E06C75 red |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional, both paths run when lanes diverge | #C586C0 mauve / #C678DD purple |

### K

| Word | Category | What it does | Colour |
|---|---|---|---|
| `__kernel` | Modifier / annotation | Mark a device function | #569CD6 blue / #E06C75 red |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `__local` | Modifier / annotation | Shared within a work-group | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `__private` | Modifier / annotation | Per work-item memory | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `__read_only` | Modifier / annotation | Read-only image access | #569CD6 blue / #E06C75 red |
| `return` | Control keyword | Leave the kernel | #C586C0 mauve / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `vload4` | Built-in function | Vector load | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `__write_only` | Modifier / annotation | Write-only image access | #569CD6 blue / #E06C75 red |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic on scalars and vectors | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `?` | Operator | Ternary | #D4D4D4 grey / #56B6C2 cyan |
| `.s0 .xy` | Operator | Component access | #D4D4D4 grey / #56B6C2 cyan |
| `[]` | Operator | Index a vector or array | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 32-bit | #569CD6 blue / #D19A66 orange |
| `42u` | uint | #569CD6 blue / #D19A66 orange |
| `1.0f` | float, must have f or a decimal point | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0.18f` | float | #569CD6 blue / #D19A66 orange |
| `(float4)(1.0f)` | Vector constructor | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `char / uchar` | 8-bit | #4EC9B0 teal / #E5C07B yellow |
| `short / ushort` | 16-bit | #4EC9B0 teal / #E5C07B yellow |
| `int / uint` | 32-bit | #4EC9B0 teal / #E5C07B yellow |
| `long / ulong` | 64-bit | #4EC9B0 teal / #E5C07B yellow |
| `float` | 32-bit IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `double` | 64-bit, optional extension | #4EC9B0 teal / #E5C07B yellow |
| `half` | 16-bit float | #4EC9B0 teal / #E5C07B yellow |
| `float4` | Four-lane vector | #4EC9B0 teal / #E5C07B yellow |
| `image2d_t` | 2D image handle | #4EC9B0 teal / #E5C07B yellow |
| `sampler_t` | Sampling configuration | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `atomic_add` | Built-in function | Atomic add in global memory | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `barrier` | Built-in function | Synchronise the work-group | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `dot` | Built-in function | Dot product of two vectors | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `get_global_id` | Built-in function | Global work-item index | #DCDCAA yellow / #61AFEF blue |
| `get_group_id` | Built-in function | Work-group index | #DCDCAA yellow / #61AFEF blue |
| `get_local_id` | Built-in function | Index within the work-group | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `normalize` | Built-in function | Unit vector | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sqrt` | Built-in function | Square root | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.cl` |
| Encoding | ASCII source, compiled at run time |
| Comment | `//`, `/* */` |
| Build | clBuildProgram at run time, or offline with clang |
| Host API | C or C++ API, or a wrapper such as PyOpenCL |

## Part 7 — What the machine actually runs

OpenCL kernels are compiled at run time by the vendor driver into the device's instruction set, and the host program builds and queues them. Floating point is IEEE-754 but `float` is only 32-bit, so accumulating large sums loses precision — use `double` if the device supports it, or integer arithmetic in paise.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Math built-ins` | sin, cos, pow, sqrt, fma, mad |
| `Integer built-ins` | abs, min, max, clz, popcount |
| `Geometric built-ins` | dot, cross, length, normalize, distance |
| `Relational built-ins` | isequal, isnan, signbit, any, all |
| `Synchronisation` | barrier, mem_fence, atomic_* |
| `Work-item functions` | get_global_id, get_local_id, get_group_id |
| `Image functions` | read_imagef, write_imagef, get_image_width |
| `Async and atomics` | async_work_group_copy, atom_cmpxchg |
| `Host API` | clCreateBuffer, clEnqueueNDRangeKernel, clFinish |
