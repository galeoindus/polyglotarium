# HLSL — A to Z (complete reference)

**एक नज़र में (हिंदी):** HLSL में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 17 |
| Operators and punctuation | 10 |
| Number / literal forms | 7 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://learn.microsoft.com/en-us/windows/win32/direct3dhlsl/dx-graphics-hlsl |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Decorator / attribute | #DCDCAA yellow / #E5C07B yellow |

HLSL is Microsoft's shading language for DirectX. It looks like C with vector maths and runs on the GPU.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `cbuffer` | Keyword | Constant buffer, per draw or per frame | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `discard` | Control keyword | Drop the pixel | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `float4` | Type / class | Four-component vector | #4EC9B0 teal / #E5C07B yellow |
| `for` | Control keyword | Loop with a constant bound | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional, costs both paths when lanes diverge | #C586C0 mauve / #C678DD purple |
| `in / out` | Modifier / annotation | Parameter direction | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `numthreads` | Decorator / attribute | Compute shader thread group size | #DCDCAA yellow / #E5C07B yellow |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sampler2D` | Type / class | Texture sampler | #4EC9B0 teal / #E5C07B yellow |
| `static` | Modifier / annotation | Shader-local constant | #569CD6 blue / #E06C75 red |
| `struct` | Type / class | Grouped fields | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Texture2D` | Type / class | Texture object | #4EC9B0 teal / #E5C07B yellow |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `uniform` | Modifier / annotation | Same value for all invocations | #569CD6 blue / #E06C75 red |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic on scalars and vectors | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Swizzle, as in uv.xy | #D4D4D4 grey / #56B6C2 cyan |
| `[]` | Operator | Index a vector or matrix | #D4D4D4 grey / #56B6C2 cyan |
| `* (matrix)` | Operator | Matrix multiply | #D4D4D4 grey / #56B6C2 cyan |
| `?:` | Operator | Ternary | #D4D4D4 grey / #56B6C2 cyan |
| `= ` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `1.0` | Float literal | #569CD6 blue / #D19A66 orange |
| `1.0f` | Explicit float | #569CD6 blue / #D19A66 orange |
| `42` | Integer literal | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `float4(1,1,1,1)` | Vector constructor | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `float` | 32-bit float | #4EC9B0 teal / #E5C07B yellow |
| `half` | 16-bit float on modern hardware | #4EC9B0 teal / #E5C07B yellow |
| `int` | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `uint` | Unsigned integer | #4EC9B0 teal / #E5C07B yellow |
| `bool` | Boolean | #4EC9B0 teal / #E5C07B yellow |
| `float2/3/4` | Vectors | #4EC9B0 teal / #E5C07B yellow |
| `float4x4` | Matrix | #4EC9B0 teal / #E5C07B yellow |
| `Texture2D` | Texture | #4EC9B0 teal / #E5C07B yellow |
| `SamplerState` | Sampling configuration | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `clip` | Built-in function | Discard the pixel if negative | #DCDCAA yellow / #61AFEF blue |
| `cross` | Built-in function | Cross product | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `dot` | Built-in function | Dot product | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lerp` | Built-in function | Linear interpolation | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `normalize` | Built-in function | Unit vector | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pow` | Built-in function | Raise to a power | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `saturate` | Built-in function | Clamp between 0 and 1 | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tex2D` | Built-in function | Sample a 2D texture | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.hlsl`, `.fx`, `.hlsli` |
| Encoding | ASCII source |
| Comment | `//`, `/* */` |
| Compile | dxc or fxc, at build time or run time |
| Entry point | A vertex, pixel or compute shader function |

## Part 7 — What the machine actually runs

HLSL compiles ahead of time with `dxc` to DXIL bytecode, which the driver lowers to GPU instructions. Every shader runs in parallel across thousands of lanes, so divergent branches execute both paths. `half` is 16-bit on modern GPUs, which is fine for colour but not for coordinates or accumulated money-like values.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Intrinsic maths` | dot, cross, normalize, lerp, saturate, pow, rsqrt |
| `Texture sampling` | Sample, SampleLevel, tex2D, Load |
| `Buffers` | StructuredBuffer, RWStructuredBuffer, cbuffer |
| `Geometry` | mul for matrix multiply, transpose |
| `Flow intrinsics` | clip, discard, all, any |
| `Compute intrinsics` | GroupMemoryBarrier, InterlockedAdd, threadID |
| `Semantics` | SV_Position, SV_Target, TEXCOORD0 |
| `Attributes` | numthreads, maxvertexcount, earlydepthstencil |
