# OpenCL

**एक नज़र में (हिंदी):** GPU और multi-core CPU पर parallel code चलाने का मानक — CUDA का cross-vendor विकल्प।

| | |
|---|---|
| पहला रिलीज़ | 2009 (1.0); OpenCL 3.0 current — Apple (proposal), maintained by Khronos Group |
| Paradigm | Data-parallel kernels, C-based |
| Typing | Static, with vector types |
| File extension | `.cl, .h (host)` |

## 1. What it is

OpenCL lets one program run kernels across GPUs, CPUs and accelerators from any vendor. Work-items execute in parallel, memory spaces are explicit, and the host API manages buffers and queues.

**Used for:** cross-vendor GPU compute, image and signal processing, scientific simulation, ML inference on non-NVIDIA hardware.

## 2. Syntax at a glance

```opencl
__kernel void scale(__global const float *in, __global float *out, const float gst) {
    int i = get_global_id(0);
    out[i] = in[i] * (1.0f + gst);
}
```

`__kernel` marks a device function; `get_global_id(0)` gives the work-item index. Memory spaces (`__global`, `__local`, `__private`) must be declared.

## 3. Token colours

| Token | Example in OpenCL | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `__kernel, __global, const` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `1.0f` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `get_global_id` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `__global` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `out` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Runs on almost any GPU or CPU; no vendor lock-in.

**Weak at:** Verbose host code; performance tuning is hard; CUDA has more tooling.

## 5. Use it when

- **Use it when:** you need portable GPU compute across vendors.
- **Avoid when:** NVIDIA-only projects where CUDA is simpler.

## 6. Ecosystem

Tools: Intel oneAPI, POCL, CLBlast, OpenCL headers; CUDA and SYCL as alternatives.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
