# GLSL — A to Z (complete reference)

**एक नज़र में (हिंदी):** GLSL में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 20 |
| Operators and punctuation | 10 |
| Number / literal forms | 7 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://registry.khronos.org/OpenGL/specs/gl/GLSLangSpec.4.60.pdf |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Keyword | #569CD6 blue / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

GLSL runs on the GPU: a vertex shader transforms geometry and a fragment shader decides each pixel. Everything is parallel by construction.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `buffer` | Modifier / annotation | Read-write storage block | #569CD6 blue / #E06C75 red |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `const` | Modifier / annotation | Compile-time constant | #569CD6 blue / #E06C75 red |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `discard` | Control keyword | Drop the fragment | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `flat` | Modifier / annotation | Do not interpolate across the primitive | #569CD6 blue / #E06C75 red |
| `for` | Control keyword | Loop with a constant bound | #C586C0 mauve / #C678DD purple |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `highp / mediump / lowp` | Modifier / annotation | Float precision qualifiers | #569CD6 blue / #E06C75 red |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional, expensive in a shader | #C586C0 mauve / #C678DD purple |
| `in` | Modifier / annotation | Input from the previous stage | #569CD6 blue / #E06C75 red |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `layout` | Modifier / annotation | Memory or attribute layout qualifier | #569CD6 blue / #E06C75 red |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `main` | Built-in function | Entry point of the shader | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `noperspective` | Modifier / annotation | Interpolate without perspective correction | #569CD6 blue / #E06C75 red |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `out` | Modifier / annotation | Output to the next stage | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `precision` | Keyword | Set default float precision | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `smooth` | Modifier / annotation | Interpolate, the default | #569CD6 blue / #E06C75 red |
| `struct` | Type / class | Grouped fields | #4EC9B0 teal / #E5C07B yellow |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `uniform` | Modifier / annotation | Value constant for the whole draw call | #569CD6 blue / #E06C75 red |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `void` | Type / class | No return value | #4EC9B0 teal / #E5C07B yellow |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Loop, avoid when possible | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, works on vectors | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise, on integer types | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `?` | Operator | Swizzle, as in v.xyz | #D4D4D4 grey / #56B6C2 cyan |
| `[]` | Operator | Index into a vector or matrix | #D4D4D4 grey / #56B6C2 cyan |
| `* (matrix)` | Operator | Matrix multiplication | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `1.0` | Float literal, must have a decimal point | #569CD6 blue / #D19A66 orange |
| `1.0f` | Float with explicit suffix | #569CD6 blue / #D19A66 orange |
| `42` | Integer literal | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal integer | #569CD6 blue / #D19A66 orange |
| `vec3(1.0)` | Vector constructor | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `float` | 32-bit float | #4EC9B0 teal / #E5C07B yellow |
| `int` | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `uint` | Unsigned integer | #4EC9B0 teal / #E5C07B yellow |
| `bool` | Boolean | #4EC9B0 teal / #E5C07B yellow |
| `vec2 / vec3 / vec4` | Floating-point vectors | #4EC9B0 teal / #E5C07B yellow |
| `ivec3 / uvec4` | Integer vectors | #4EC9B0 teal / #E5C07B yellow |
| `mat3 / mat4` | Matrices | #4EC9B0 teal / #E5C07B yellow |
| `sampler2D` | Texture handle | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Grouped fields | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `clamp` | Built-in function | Constrain a value | #DCDCAA yellow / #61AFEF blue |
| `cross` | Built-in function | Cross product of two 3D vectors | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `dot` | Built-in function | Dot product of two vectors | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Magnitude of a vector | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mix` | Built-in function | Linear interpolation | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `normalize` | Built-in function | Unit vector in the same direction | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `smoothstep` | Built-in function | Smooth interpolation between edges | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `texture` | Built-in function | Sample a texture | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.glsl`, `.vert`, `.frag`, `.geom`, `.comp` |
| Encoding | ASCII source |
| Comment | `//`, `/* */` |
| Version | `#version 330 core` at the top |
| Compile | At run time, by the GPU driver |

## Part 7 — What the machine actually runs

GLSL is compiled by the GPU driver at run time into the hardware's instruction set (via SPIR-V on Vulkan). Every invocation runs in parallel across thousands of lanes, so a branch that diverges within a warp costs both paths. Floats are IEEE-754 but with relaxed precision allowed; `highp` is what you need for coordinates and money-like values.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Built-in functions` | dot, cross, normalize, length, mix, clamp, smoothstep |
| `Vector and matrix` | vec2/3/4, mat2/3/4, transpose, inverse |
| `Texture functions` | texture, textureLod, texelFetch |
| `Math functions` | sin, cos, pow, exp, log, sqrt, abs, sign |
| `Interpolation` | mix, step, smoothstep, fract, floor, mod |
| `Derivatives` | dFdx, dFdy, fwidth |
| `Precision qualifiers` | highp, mediump, lowp |
| `Built-in variables` | gl_Position, gl_FragColor, gl_FragCoord, gl_VertexID |
| `Discard and depth` | discard, gl_FragDepth |
