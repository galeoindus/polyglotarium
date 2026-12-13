# GLSL

**एक नज़र में (हिंदी):** GPU का शेडर language — हर pixel का रंग इसी कोड से बनता है। गेम्स और ग्राफ़िक्स।

| | |
|---|---|
| पहला रिलीज़ | 2004 (OpenGL 2.0) — OpenGL ARB / Khronos Group |
| Paradigm | Data-parallel, C-like shading language |
| Typing | Static, strong, with vectors and matrices (vec2, vec4, mat4) |
| File extension | `.glsl, .vert, .frag, .geom` |

## 1. What it is

GLSL runs on the GPU: a vertex shader transforms geometry and a fragment shader decides each pixel's colour. Everything is parallel by construction, so branching is expensive and memory access patterns matter.

**Used for:** games and 3D engines, shader art (Shadertoy), post-processing effects, WebGL and OpenGL apps, visualisation.

## 2. Syntax at a glance

```glsl
#version 330 core
in vec2 uv;
out vec4 fragColor;

void main() {
    float gst = 0.18;
    vec3 base = vec3(uv.x, uv.y, 0.5);
    fragColor = vec4(base * (1.0 + gst), 1.0);
}
```

`in`/`out` pass data between stages. `vec3`/`vec4` are swizzled with `.x`, `.rgb`. `gl_Position` and `fragColor` are the built-in outputs.

## 3. Token colours

| Token | Example in GLSL | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `#version, in, out` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `main` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `vec3` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `uv` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Runs thousands of operations in parallel; the only way to program a GPU directly in the graphics pipeline.

**Weak at:** Hard to debug; performance depends on hardware; no general-purpose I/O.

## 5. Use it when

- **Use it when:** you render graphics or compute per-pixel effects.
- **Avoid when:** CPU-side logic.

## 6. Ecosystem

Tools: Shadertoy, RenderDoc, glslangValidator, SPIR-V.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
