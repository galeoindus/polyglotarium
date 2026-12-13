# HLSL

**एक नज़र में (हिंदी):** Microsoft का शेडर language — DirectX और Xbox गेम्स का GPU कोड।

| | |
|---|---|
| पहला रिलीज़ | 2002 (DirectX 9) — Microsoft |
| Paradigm | Data-parallel shading language, C-like |
| Typing | Static, strong, with vector and matrix types |
| File extension | `.hlsl, .fx, .hlsli` |

## 1. What it is

HLSL is Microsoft's shading language for DirectX. It looks like C with vector maths, runs on the GPU, and is the standard for Windows and Xbox rendering as well as Unreal Engine shaders.

**Used for:** DirectX games, Xbox titles, Unreal and Unity shaders (cross-compiled), compute shaders, visual effects.

## 2. Syntax at a glance

```hlsl
float4 PSMain(float2 uv : TEXCOORD0) : SV_Target {
    float gst = 0.18;
    return float4(uv.x, uv.y, 0.5, 1.0) * (1.0 + gst);
}
```

Semantics like `SV_Target` bind to pipeline stages. `float4` is a vector. Compute shaders use `[numthreads(x,y,z)]`.

## 3. Token colours

| Token | Example in HLSL | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `cbuffer, struct, return` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `PSMain` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `float4` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `uv` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Deep DirectX integration; excellent tooling in Visual Studio and PIX.

**Weak at:** Windows/Xbox-centric; not portable without translation layers.

## 5. Use it when

- **Use it when:** you target DirectX or Xbox, or write Unreal shaders.
- **Avoid when:** cross-platform GL/Vulkan-only projects.

## 6. Ecosystem

Tools: Visual Studio, PIX, RenderDoc, dxc compiler.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
