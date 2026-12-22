# CUDA / OpenCL

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | SIMT data-parallel; CUDA is C++ with `__global__`/`__device__`/`__shared__` qualifiers, OpenCL is C99 with address-space qualifiers (`__global`, `__local`, `__private`); both statically typed, neither has a GC or exceptions on the device |
| Runtime or VM | No VM. CUDA runtime API (or the lower-level driver API) plus the kernel driver; OpenCL is an ICD loader (`libOpenCL.so`) dispatching to a vendor driver. Kernels ship as PTX (JIT-compiled by the driver), SASS/cubin, or SPIR-V |
| Hardware prerequisite | An actual GPU and a matching driver. CUDA needs an NVIDIA device of the right compute capability; there is no CPU fallback. OpenCL can fall back to POCL or `oclgrind` on a CPU, which is how most CI runs it |
| Package and build tool | CUDA Toolkit (`nvcc`, cuBLAS, CUB, Thrust) driven by CMake with `LANGUAGES CUDA`; OpenCL needs only headers plus `-lOpenCL`, or SYCL via oneAPI DPC++ / AdaptiveCpp |
| Test runner | None native — GoogleTest or Catch2 registered with CTest, plus a CPU reference implementation to diff against |
| Linter | `nvcc -Xptxas -v` for register/spill/shared-memory counts, `compute-sanitizer` for memory and races, `clang-tidy` on host code only |
| Formatter | `clang-format` — no kernel-aware formatter exists; `.cu` files are usually formatted with the C++ style plus `KernelDefinition` rules |
| Debugger | `cuda-gdb` for device code; `compute-sanitizer` for faults; `oclgrind` for OpenCL device simulation; host `gdb` for the API-call sequence |
| Profiler | `ncu` (Nsight Compute, per-kernel, one launch at a time) and `nsys` (Nsight Systems, whole-application timeline) |
| Release cadence | CUDA Toolkit ships several minor releases a year with a major roughly annually; the OpenCL spec is at 3.0 (last major revision 2020) with vendor extensions doing the interesting work — check the current release for both |
| Where it is used | Dense linear algebra, deep-learning kernels and inference, image and signal processing, molecular dynamics and CFD, ray tracing, video encode/decode, cryptography |

## Snapshot

You are programming a machine with thousands of lanes that execute one instruction stream in groups — a warp of 32 on NVIDIA, a wavefront of 32 or 64 on AMD — so divergence inside the group serialises and costs the whole group's time. Memory is a hierarchy with costs two orders of magnitude apart: registers, local memory (which is really spills into DRAM), shared memory per block, L2, global memory, and host memory across PCIe. Nothing is protected: an out-of-bounds write in a kernel corrupts another allocation or faults the context, and kernel launches are asynchronous, so errors surface at a later API call rather than at the launch. There is no stack you can unwind and no exception mechanism in device code — correctness work is bounds checks, barriers, and a CPU reference to diff against.

The part nobody says out loud: **you need a GPU and a driver, and neither is optional.** A CUDA binary without a matching NVIDIA device fails at `cudaSetDevice` with `cudaErrorNoDevice` or `cudaErrorInsufficientDriver`; a kernel built for the wrong compute capability fails at launch with `no kernel image is available`. OpenCL at least degrades — POCL and `oclgrind` provide a CPU device, which is what makes OpenCL testable in CI and CUDA mostly not.

And the other thing nobody says: **the kernel is a small fraction of the code.** A working GPU program is mostly host code — allocate, copy in, launch, synchronise, copy out, free, check every return code — plus build plumbing, a CPU reference path, and a fallback for machines with no device. Budget accordingly: for a first kernel, expect 200 lines of host code around 20 lines of kernel.

It is used today for dense linear algebra, deep-learning kernels, image and signal processing, simulation, and any inner loop that maps to element-wise or reduction patterns. Reach for it when the arithmetic intensity is high enough to pay for the data movement; if the kernel is a single pass over data with one multiply per byte, you are writing a memcpy and the GPU will not save you.

## What you actually need installed

Four separate things, and a version mismatch between any two of them is the most common "it does not work" report:

1. **A GPU.** NVIDIA compute capability 7.0 (Volta) or newer for anything current; 5.x and 6.x are dropped from recent toolkits. `nvidia-smi --query-gpu=name,compute_cap,driver_version --format=csv` tells you what you have.
2. **A driver.** `nvidia-smi` prints a "CUDA Version" in its header — that is the maximum CUDA runtime the *driver* supports, not the toolkit you installed. A toolkit newer than that ceiling fails at runtime. `cuda-compat` (the forward-compatibility package) raises the ceiling on datacentre drivers; it is not available for GeForce.
3. **The toolkit.** `nvcc`, the headers, `cuda-gdb`, `compute-sanitizer`, cuBLAS/cuFFT/cuRAND, CUB and Thrust (the last two are header-only and ship inside the toolkit).
4. **The host compiler.** `nvcc` delegates host code to `gcc`/`clang`/`msvc`, and each toolkit supports a specific range. A too-new `gcc` gives `#error -- unsupported GNU version! gcc versions later than 13 are not supported`. Pin the compiler or use `-allow-unsupported-compiler` only as a temporary workaround.

For OpenCL the stack is thinner but equally real: the ICD loader (`ocl-icd-libopencl1` on Debian/Ubuntu), one or more vendor ICDs registered in `/etc/OpenCL/vendors/*.icd`, and headers. `clinfo` lists what the loader can actually see — if it prints nothing, the loader is installed and no driver is, which is a different failure from "OpenCL is missing".

```bash
nvidia-smi                                   # driver + CUDA ceiling + running processes
nvidia-smi topo -m                           # NVLink/PCIe topology, matters for multi-GPU
nvcc --version                               # toolkit version and the host compiler it uses
clinfo | head -40                            # OpenCL platforms, devices, versions
clinfo --list                                # one line per device, fastest sanity check
ls /etc/OpenCL/vendors/                      # installed ICDs
```

Two more environments that break in their own way. **WSL2** exposes the GPU through `/dev/dxg` with a Windows driver; `nvidia-smi` works, `nvcc` works, but `cuda-gdb` does not, and the display watchdog applies so a long kernel dies with `the launch timed out and was terminated`. **Containers** need the NVIDIA Container Toolkit: `docker run --gpus all` (or `--gpus '"device=0,1"'`), with `NVIDIA_VISIBLE_DEVICES` and `NVIDIA_DRIVER_CAPABILITIES=compute,utility` set. A container with the toolkit but no `--gpus` flag sees no device at all, and `nvidia-smi` inside it prints `Failed to initialize NVML: Unknown Error` — that is a runtime-configuration failure, not a driver failure.

The version relationship that causes the most confusion: **the driver supports a maximum CUDA runtime; the toolkit requires a minimum driver.** `nvidia-smi`'s header shows the first number, `nvcc --version` shows the toolkit, and `cudaErrorInsufficientDriver` means the second exceeded the first. Check the toolkit release notes for the current minimum-driver table rather than trusting a blog post.

## Project structure

```text
CMakeLists.txt              project(x LANGUAGES CXX CUDA), CMAKE_CUDA_ARCHITECTURES
src/main.cu                 host entry point — .cu is what nvcc compiles
src/kernels/reduce.cu       kernel definitions
src/kernels/reduce.cuh      __global__ declarations, shared by host and device code
src/host/allocator.cpp      plain C++ host code, compiled by the host compiler
src/host/reference.cpp      CPU implementation used by every test
include/cuda_check.h        CUDA_CHECK macro wrapping every API call
tests/reduce_test.cu        GoogleTest, registered with CTest
bench/                      standalone timing harness, one binary per kernel
data/                       small fixed inputs, so tests are reproducible
```

Beginners put kernels in `.cpp` files, which the host compiler then rejects with "`__global__` function cannot be called from host" or a link error — `nvcc` only treats `.cu` as device code. Second slip: leaving `CMAKE_CUDA_ARCHITECTURES` unset, so the binary targets a default architecture and dies at runtime with "no kernel image is available". Third: declaring a `__global__` function in a header included from a `.cpp` without separable compilation (`CUDA_SEPARABLE_COMPILATION ON`), which links fine on one machine and fails on the next. Fourth: no CPU reference path, so the only test is "does it run", which passes on every race and half the bounds bugs.

One structural point that is specific to CUDA: the architecture list is part of the source contract. A kernel compiled for `sm_80` will not run on a `sm_90` card unless the fatbin contains a compatible entry (PTX for JIT, or a matching SASS target), and the failure is `no kernel image is available for execution on the device` at launch, not at build. Ship a fat binary that includes PTX for forward compatibility plus SASS for the architectures you actually deploy:

```cmake
set(CMAKE_CUDA_ARCHITECTURES "80;86;89;90")   # one SASS per arch
# or, for a shippable binary that also runs on future cards:
# nvcc --generate-code arch=compute_90,code=compute_90 ...
```

`-arch=native` is right for local development and wrong for a release artefact: it targets the card in the build machine, and a CI runner with no GPU resolves `native` to nothing useful.

## Toolchain

```bash
# create a project (there is no scaffolder; this is the whole setup)
mkdir -p src/kernels src/host include tests && touch src/main.cu

# build
nvcc -O3 -std=c++17 -arch=native -lineinfo -o app src/main.cu src/kernels/reduce.cu
nvcc -Xptxas -v -arch=sm_80 -c src/kernels/reduce.cu   # registers, spills, smem per kernel
nvcc -g -G -lineinfo -o app_debug src/main.cu src/kernels/reduce.cu

# CMake equivalent, which is what a real project uses
cmake -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_ARCHITECTURES=80
cmake --build build -j

# the toolkit itself; cuBLAS, cuFFT, cuRAND, CUB and Thrust ship with it, CUTLASS is header-only
sudo apt install nvidia-cuda-toolkit      # distro package, often older than the runfile
sh cuda_<version>_linux.run --silent --toolkit   # or the official runfile
nvcc --version && nvidia-smi

# run
./app --n 1048576

# test
ctest --test-dir build --output-on-failure
./tests/reduce_test --gtest_filter='Reduce*'

# lint / type-check: the compiler is the type checker, ptxas -v is the real linter
nvcc -std=c++17 -Wall -Wextra -Werror -arch=sm_80 -ptx src/kernels/reduce.cu -o /dev/null
clang-tidy src/host/allocator.cpp -- -std=c++17

# format
clang-format -i src/*.cu src/*.cuh src/host/*.cpp

# package
cmake --install build --prefix dist
cpack --config build/CPackConfig.cmake

# debug
compute-sanitizer --tool memcheck ./app
compute-sanitizer --tool racecheck ./app
compute-sanitizer --tool synccheck ./app
compute-sanitizer --tool initcheck ./app
cuda-gdb ./app
ncu --set full -k reduce_kernel ./app
nsys profile -o prof ./app && nsys stats prof.nsys-rep
```

```cmake
cmake_minimum_required(VERSION 3.24)
project(app LANGUAGES CXX CUDA)
set(CMAKE_CUDA_ARCHITECTURES 80)      # or "80;86;89" for a shippable binary
set(CMAKE_CUDA_STANDARD 17)
find_package(CUDAToolkit REQUIRED)

add_executable(app src/main.cu src/kernels/reduce.cu)
set_target_properties(app PROPERTIES CUDA_SEPARABLE_COMPILATION ON)
target_link_libraries(app PRIVATE CUDA::cudart CUDA::cublas)

enable_testing()
add_executable(reduce_test tests/reduce_test.cu)
target_link_libraries(reduce_test PRIVATE CUDA::cudart GTest::gtest_main)
add_test(NAME reduce COMMAND reduce_test)
```

```bash
# OpenCL: no build system of its own, the ICD loader is the only link dependency
clinfo                                        # devices, versions, limits
gcc -O2 -DCL_TARGET_OPENCL_VERSION=300 -o ocl ocl.c -lOpenCL
oclgrind ./ocl                                # software device with bounds/race/uninit checks
pocl                                          # a CPU OpenCL implementation, if you need one
clpeak                                        # achievable bandwidth and FLOPs
```

## A complete kernel and its host code

The whole shape of a GPU program in one file: a grid-stride reduction, checked API calls, and a host main that is longer than the kernel.

```cuda
// src/kernels/reduce.cu
#include <cuda_runtime.h>

__inline__ __device__ float warp_reduce_sum(float v)
{
    for (int offset = 16; offset > 0; offset >>= 1)
        v += __shfl_down_sync(0xffffffffu, v, offset);
    return v;
}

__global__ void reduce_kernel(const float* __restrict__ in,
                              float* __restrict__ out,
                              int n)
{
    float acc = 0.0f;
    for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < n;
         i += blockDim.x * gridDim.x)
        acc += in[i];

    __shared__ float warp_sums[32];
    acc = warp_reduce_sum(acc);

    const int lane = threadIdx.x & 31;
    const int warp = threadIdx.x >> 5;
    if (lane == 0) warp_sums[warp] = acc;
    __syncthreads();

    const int nwarps = (blockDim.x + 31) >> 5;
    acc = (threadIdx.x < nwarps) ? warp_sums[threadIdx.x] : 0.0f;
    if (warp == 0) {
        acc = warp_reduce_sum(acc);
        if (threadIdx.x == 0) atomicAdd(out, acc);
    }
}
```

```cuda
// src/main.cu
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cuda_runtime.h>

#define CUDA_CHECK(expr)                                                      \
    do {                                                                      \
        cudaError_t err_ = (expr);                                            \
        if (err_ != cudaSuccess) {                                            \
            std::fprintf(stderr, "%s:%d  %s -> %s\n", __FILE__, __LINE__,     \
                         #expr, cudaGetErrorString(err_));                    \
            std::exit(EXIT_FAILURE);                                          \
        }                                                                     \
    } while (0)

__global__ void reduce_kernel(const float*, float*, int);

int main(int argc, char** argv)
{
    const int n = (argc > 1) ? std::atoi(argv[1]) : (1 << 20);
    std::vector<float> host(n, 1.0f);

    float* d_in = nullptr;
    float* d_sum = nullptr;
    CUDA_CHECK(cudaMalloc(&d_in, (size_t)n * sizeof(float)));
    CUDA_CHECK(cudaMalloc(&d_sum, sizeof(float)));
    CUDA_CHECK(cudaMemset(d_sum, 0, sizeof(float)));
    CUDA_CHECK(cudaMemcpy(d_in, host.data(), (size_t)n * sizeof(float),
                          cudaMemcpyHostToDevice));

    const int block = 256;
    int grid = (n + block - 1) / block;
    if (grid > 1024) grid = 1024;

    reduce_kernel<<<grid, block>>>(d_in, d_sum, n);
    CUDA_CHECK(cudaGetLastError());          // catches launch-config errors only
    CUDA_CHECK(cudaDeviceSynchronize());     // catches everything else

    float sum = 0.0f;
    CUDA_CHECK(cudaMemcpy(&sum, d_sum, sizeof(float), cudaMemcpyDeviceToHost));
    std::printf("n=%d sum=%.1f expected=%.1f\n", n, sum, (double)n);

    CUDA_CHECK(cudaFree(d_sum));
    CUDA_CHECK(cudaFree(d_in));
    return 0;
}
```

Two things to notice, because they are the whole discipline: `cudaGetLastError()` immediately after the launch, and `cudaDeviceSynchronize()` before reading the result. Drop either and a broken kernel reports success and prints garbage.

The OpenCL equivalent has the same skeleton with more ceremony — platform, device, context, queue, program, kernel, buffers, NDRange:

```c
#define CL_TARGET_OPENCL_VERSION 300
#include <CL/cl.h>
#include <stdio.h>
#include <stdlib.h>

#define CL_CHECK(expr)                                                        \
    do {                                                                      \
        cl_int err_ = (expr);                                                 \
        if (err_ != CL_SUCCESS) {                                             \
            fprintf(stderr, "%s:%d  %s -> %d\n", __FILE__, __LINE__, #expr,   \
                    (int)err_);                                               \
            exit(EXIT_FAILURE);                                               \
        }                                                                     \
    } while (0)

static const char* src =
    "__kernel void axpy(const float a, __global const float* x,\n"
    "                   __global float* y, const int n) {\n"
    "    int i = get_global_id(0);\n"
    "    if (i < n) y[i] = a * x[i] + y[i];\n"
    "}\n";

int main(void)
{
    const int n = 1 << 20;
    float *hx = malloc((size_t)n * sizeof(float));
    float *hy = malloc((size_t)n * sizeof(float));
    for (int i = 0; i < n; ++i) { hx[i] = 1.0f; hy[i] = 2.0f; }

    cl_platform_id plat;
    cl_device_id dev;
    CL_CHECK(clGetPlatformIDs(1, &plat, NULL));
    CL_CHECK(clGetDeviceIDs(plat, CL_DEVICE_TYPE_GPU, 1, &dev, NULL));

    cl_int err;
    cl_context ctx = clCreateContext(NULL, 1, &dev, NULL, NULL, &err);
    CL_CHECK(err);
    cl_command_queue q = clCreateCommandQueueWithProperties(ctx, dev, NULL, &err);
    CL_CHECK(err);

    cl_program prog = clCreateProgramWithSource(ctx, 1, &src, NULL, &err);
    CL_CHECK(err);
    if (clBuildProgram(prog, 1, &dev, "-cl-std=CL3.0", NULL, NULL) != CL_SUCCESS) {
        char log[8192];
        clGetProgramBuildInfo(prog, dev, CL_PROGRAM_BUILD_LOG, sizeof log, log, NULL);
        fprintf(stderr, "build failed:\n%s\n", log);
        return EXIT_FAILURE;
    }

    cl_kernel k = clCreateKernel(prog, "axpy", &err);
    CL_CHECK(err);

    cl_mem dx = clCreateBuffer(ctx, CL_MEM_READ_ONLY | CL_MEM_COPY_HOST_PTR,
                               (size_t)n * sizeof(float), hx, &err);
    CL_CHECK(err);
    cl_mem dy = clCreateBuffer(ctx, CL_MEM_READ_WRITE | CL_MEM_COPY_HOST_PTR,
                               (size_t)n * sizeof(float), hy, &err);
    CL_CHECK(err);

    const float a = 3.0f;
    CL_CHECK(clSetKernelArg(k, 0, sizeof a, &a));
    CL_CHECK(clSetKernelArg(k, 1, sizeof dx, &dx));
    CL_CHECK(clSetKernelArg(k, 2, sizeof dy, &dy));
    CL_CHECK(clSetKernelArg(k, 3, sizeof n, &n));

    const size_t local = 256;
    size_t global = ((size_t)n + local - 1) / local * local;   // pad up
    CL_CHECK(clEnqueueNDRangeKernel(q, k, 1, NULL, &global, &local, 0, NULL, NULL));
    CL_CHECK(clEnqueueReadBuffer(q, dy, CL_TRUE, 0, (size_t)n * sizeof(float), hy,
                                 0, NULL, NULL));

    printf("y[0]=%.1f expected=5.0\n", hy[0]);
    return EXIT_SUCCESS;
}
```

The `if (i < n)` guard exists because `global` is padded up to a multiple of `local`; without the pad, OpenCL 1.2 rejects the launch outright with `CL_INVALID_WORK_GROUP_SIZE`.

## Idioms that matter

- **Write the grid-stride loop, not a fixed launch.** `for (int i = blockIdx.x*blockDim.x + threadIdx.x; i < n; i += blockDim.x*gridDim.x)` makes the kernel correct for any `n` and any grid, and lets one binary scale across GPUs.
- **Bounds-check `i < n` even when you launched an exact multiple.** Blocks are not guaranteed to run in any order and a later refactor will change the launch maths; the check is one instruction.
- **Mark pointers `__restrict__` and inputs `const`.** It is what lets the compiler keep values in registers and issue non-blocking loads instead of reloading after every store.
- **Pad shared-memory tiles.** A `[32][32]` tile has every row starting in the same bank; `[32][33]` removes the 32-way conflict for a few hundred wasted bytes.
- **Reduce to one atomic per block, not one per thread.** Thread-local accumulation, warp shuffle, shared-memory tree, then a single `atomicAdd` — otherwise the atomic serialises the whole kernel.
- **Use `__shfl_down_sync` for the last five reduction steps.** Warp shuffles need no shared memory and no barrier, which removes two `__syncthreads()` from every block. Pass the full mask `0xffffffff` and make sure the whole warp reaches the call, or the result is undefined rather than wrong-looking.
- **Wrap every API call in a check macro.** `cudaGetLastError()` after each launch, `CUDA_CHECK(cudaMemcpy(...))` for each call — an unchecked return turns a clear error into a wrong number three functions later.
- **Keep `__syncthreads()` at uniform control flow.** A barrier inside a branch that only some threads reach is undefined behaviour on Volta and later, not a benign no-op.
- **Choose the block size with `cudaOccupancyMaxActiveBlocksPerMultiprocessor`.** 128-256 threads is a starting point; the API tells you what your register and shared-memory usage actually allows.
- **Cap registers with `__launch_bounds__` when occupancy matters more than ILP**, and check `-Xptxas -v` for spill stores afterwards.
- **Use vector loads (`float4`, `int4`) when the data is 16-byte aligned**, and make sure the alignment is guaranteed by the allocator, not hoped for.
- **Batch transfers and overlap them with streams.** `cudaMemcpyAsync` on a non-default stream plus `cudaHostAlloc` pinned memory lets a copy run while the previous kernel computes; without pinned memory the "async" copy is silently synchronous.
- **In OpenCL, size the local workgroup at compile time** with `reqd_work_group_size` and pad the global size up to a multiple, because OpenCL 1.2 rejects a non-uniform NDRange with `CL_INVALID_WORK_GROUP_SIZE`.
- **Keep a CPU reference implementation and test against it on tiny inputs.** It is the only oracle that distinguishes "the GPU is wrong" from "my maths is wrong", and it runs on a machine with no device.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Missing or wrong bounds check | Wrong results near `n`, or an illegal-memory-access abort that kills the context | `if (i < n)` on every load and store; test with `n` not a multiple of the block |
| Unchecked API return code | Kernel never ran; results are the uninitialised buffer | Check every call; `cudaGetLastError()` after each launch; sync while debugging |
| Shared-memory race | Sums differ run to run; passes on one GPU, fails on another | `__syncthreads()` between the write and the read; `racecheck` in CI |
| `__syncthreads()` in divergent code | Hang, or silently wrong results on Volta+ | Restructure so the barrier is reached by every thread in the block |
| Uncoalesced global access | Correct but several times slower; DRAM throughput far below peak | Consecutive threads read consecutive addresses; transpose the access pattern |
| Shared-memory bank conflicts | Slower shared-memory phase, invisible in the source | Pad the tile, or change the index mapping |
| Shared memory over the limit | Launch fails with a resource error | Shrink the tile, or raise the dynamic limit with `cudaFuncSetAttribute` |
| Register spilling | Local-memory traffic appears in `ncu`; big slowdown | Reduce live per-thread state, or allow more registers via `__launch_bounds__` |
| Host-device copy inside a loop | Runtime dominated by PCIe, GPU idle | Batch the transfer, pinned host memory, `cudaMemcpyAsync` on streams |
| Atomic contention | Throughput collapses as thread count rises | Per-block reduction then one atomic; restructure so atomics are rare |
| Assuming `warpSize == 32` | Breaks on other hardware or on OpenCL | Query `cudaDeviceProp::warpSize` or `CL_DEVICE_PREFERRED_WORK_GROUP_SIZE_MULTIPLE` |
| Grid/block maths with integer truncation | Last partial block silently dropped | `(n + block - 1) / block`, computed in `size_t` |
| Integer overflow in the size calculation | Undersized allocation, then a heap overwrite on the device | `size_t`/`unsigned long long` everywhere; check `n * sizeof(T)` before allocating |
| Reading results before the kernel finishes | Stale or partially written output | `cudaDeviceSynchronize()` or a stream sync before the read, and an error check after it |
| Divergent branch inside a warp | Correct, but both paths execute | Restructure so the branch is uniform per warp where possible |
| `-use_fast_math` enabled globally | Tiny numeric differences that break tests or reproducibility | Apply per translation unit, and only where the accuracy budget allows |
| Non-deterministic float atomics | Results differ between identical runs | Fixed-order reduction tree, or accept and document the tolerance |
| Kernel that works on the dev box, fails on the target GPU | `no kernel image`, or a resource-limit failure on a smaller SM | Pin `CMAKE_CUDA_ARCHITECTURES` to the oldest supported card and test on it |
| Kernel launched with the default stream inside a library | Silent serialisation against every other stream in the process | Use an explicit `cudaStream_t`, and compile with `--default-stream per-thread` if you own the whole binary |
| `cudaMalloc` in a hot loop | The launch timeline shows gaps; every allocation synchronises the device | Allocate once outside the loop, or use `cudaMallocAsync` with a memory pool |
| `cudaMemcpyAsync` from pageable host memory | It is synchronous, whatever the name says | `cudaHostAlloc`/`cudaHostRegister` for pinned memory, then `cudaMemcpyAsync` |
| Shared memory declared larger than the static limit | Launch fails, or the kernel silently uses local memory | `extern __shared__` plus the size as the third launch parameter, or `cudaFuncSetAttribute` |
| `float` accumulation over millions of elements | Sum drifts from the reference; `n=1e6` and `n=1e7` disagree | Accumulate in `double`, or use a pairwise/Kahan tree |
| Occupancy computed from block size alone | Half the theoretical bandwidth, no obvious cause | `cudaOccupancyMaxActiveBlocksPerMultiprocessor` with the real register and smem numbers |
| Kernel reading a `__device__` global it never initialised | Correct on one driver, garbage on another | `cudaMemcpyToSymbol` at startup, or pass the value as a parameter |

## Debugging

Attach with `cuda-gdb ./app`, then `set cuda break_on_launch application` to stop at the first kernel, `info cuda kernels` to list live launches, and `cuda thread` / `cuda block` to switch focus. For OpenCL there is no device debugger on most drivers: `oclgrind` simulates the device, and host `gdb` gets you the API-call sequence.

A device stack trace is short and tells you the kernel name, the `blockIdx`/`threadIdx` of the faulting lane and the source line if you compiled with `-lineinfo`; a host stack trace almost never shows the failing kernel, only the API call that noticed the error — that asymmetry is the thing to internalise. Techniques that actually work, in order:

- `compute-sanitizer --tool memcheck ./app` — names the kernel, the exact address and whether it was a read or a write. Run this before reading any code.
- `compute-sanitizer --tool racecheck ./app` — shared-memory hazards, with both conflicting accesses and their threads.
- `compute-sanitizer --tool synccheck ./app` — divergent-barrier and invalid-usage detection, the class that produces hangs rather than wrong numbers.
- `printf` inside a kernel, guarded to one block and one thread (`if (blockIdx.x==0 && threadIdx.x<4)`); it is buffered and slow but always available.
- A CPU reference on a tiny input (`n = 1..64`) diffed element by element — the first differing index tells you which thread and which term is wrong.
- `nvcc -g -G -lineinfo` for a debuggable build, then `cuda-gdb` single-step; keep it separate because `-G` disables optimisation and changes timing.
- `ncu --kernel-name reduce_kernel --launch-count 1 --set full` for "why is it slow", never for "why is it wrong".

The three tells: the error appears at an API call unrelated to the kernel that caused it (an asynchronous fault reported late — add a sync after every launch and it moves to the right place); results are correct for `n` a multiple of the block size and wrong otherwise (index maths, not logic); results change between runs with no code change (a race, or float atomics whose order is not fixed).

One more that wastes days: the process dies with `the launch timed out and was terminated` only when a display is attached. That is the driver watchdog, not your kernel being wrong — split the work, or test on a compute-only device.

### A worked session: an illegal memory access

Symptom: the app runs fine at `n = 1024` and dies at `n = 100000` with `an illegal memory access was encountered`, reported at a `cudaMemcpy` three calls after the launch.

```bash
compute-sanitizer --tool memcheck ./app --n 100000
```

```text
========= Invalid __global__ write of size 4 bytes
=========     at 0x0 in reduce_kernel(const float *, float *, int)
=========     by thread (255,0,0) in block (390,0,0)
=========     Address 0x7f2a1c000000 is out of bounds
=========     and is 1,024 bytes after the nearest allocation at 0x7f2a1bfffc00 of size 4,096,000 bytes
```

Read that block in order: the *kind* of access (a write, not a read), the thread and block that did it, and the offset past the end of the allocation. `block 390` with `thread 255` and a 256-thread block means global index `390 * 256 + 255 = 100095`, against `n = 100000` — so the guard is missing or the grid maths is off by a block. With `grid` capped at 1024 and a grid-stride loop, the loop bound is correct and the bug is the store after it; the classic version is `out[threadIdx.x]` in a final reduction where `threadIdx.x >= nwarps`.

Two habits from this: run `memcheck` before reading the kernel, and re-run it after every index change. `racecheck` is the companion for the other half — shared-memory hazards show up as results that differ between identical runs, and `racecheck` prints both conflicting accesses and the threads that made them.

`synccheck` catches the third family, the one that produces hangs rather than wrong numbers: a barrier reached by some threads and not others. A kernel that hangs on one GPU and finishes on another is that bug, not a driver problem.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `an illegal memory access was encountered` | A kernel read or wrote an address it does not own; the context is now poisoned | `compute-sanitizer --tool memcheck`; check the index maths and every pointer argument |
| `an illegal instruction was encountered` | Often a corrupted function pointer, a bad `printf` format, or an assert in device code | Rebuild with `-lineinfo` and run under `cuda-gdb` |
| `misaligned address` | A vector load (`float4`, `double`) on a pointer that is not 16/8-byte aligned | Align the base allocation, or drop to scalar loads |
| `too many resources requested for launch` | Registers or shared memory per block exceed the limit | Lower the block size, or cut per-thread state; check `-Xptxas -v` |
| `invalid configuration argument` | Zero or oversized block/grid, or a null stream/kernel pointer | Print `grid`, `block` and `n` before the launch |
| `unspecified launch failure` | A prior asynchronous error surfacing now | Sync and check the return of every launch until it localises |
| `no kernel image is available for execution on the device` | The binary was compiled for a different architecture | Rebuild with `-arch=native` or the right `CMAKE_CUDA_ARCHITECTURES` |
| `cudaErrorInsufficientDriver` | The driver is older than the toolkit's runtime requires | Update the driver, or install the `cuda-compat` package on a datacentre GPU |
| `out of memory` | Allocation exceeds free device memory | Free intermediates, chunk the work, or use a memory pool |
| `device-side assert triggered` | `assert()` failed inside a kernel | It poisons the context; run under `compute-sanitizer` for the location |
| `the launch timed out and was terminated` | A watchdog killed a long kernel (display GPUs, WSL) | Split the work into chunks; do not rely on long single launches |
| `cudaErrorNotReady` | You polled a result before the copy finished | Synchronise the stream, then read |
| `#error -- unsupported GNU version` | The host compiler is newer than the toolkit supports | Install the supported `gcc`, or point `nvcc` at it with `-ccbin` |
| `CL_INVALID_WORK_GROUP_SIZE` (OpenCL) | Global size is not a multiple of the local size, or the kernel has `reqd_work_group_size` | Pad the global size up, and mask out the extra work items |
| `CL_BUILD_PROGRAM_FAILURE` (OpenCL) | The kernel source failed to compile at runtime | Read `clGetProgramBuildInfo(..., CL_PROGRAM_BUILD_LOG, ...)` — the message is only there |
| `undefined reference to clCreateBuffer` | The ICD loader is not linked | Add `-lOpenCL` and install the vendor ICD (`clinfo` should list a device) |
| `cudaErrorDevicesUnavailable` | All devices are busy, or `CUDA_VISIBLE_DEVICES` masks them out | Check the environment and `nvidia-smi` for exclusive-mode processes |
| `CUDA error: operation not permitted when stream is capturing` | A synchronising API (`cudaMalloc`, `cudaMemcpy`, a blocking call) inside a graph capture | Allocate before capture, use `cudaMemcpyAsync` on the captured stream |
| `cudaErrorMemoryAllocation` at a plausible size | Fragmentation, or a limit from `cudaDeviceSetLimit` / the container's memory cap | Free intermediates, use a pool, check `cudaMemGetInfo` |
| `ptxas error: Entry function 'x' uses too much shared data` | Static shared memory above the per-block limit | `extern __shared__` with a dynamic size, or a smaller tile |
| `identifier "__shfl_down_sync" is undefined` | Compiled as C++ host code, or an old toolkit | The file must be `.cu`, and the mask argument is required on Volta and later |
| `CL_OUT_OF_RESOURCES` (OpenCL) | Workgroup too large for the device, or too many registers | Query `CL_DEVICE_MAX_WORK_GROUP_SIZE`, shrink the local size |
| `CL_INVALID_MEM_OBJECT` (OpenCL) | A buffer from another context, or a stale handle after release | Create buffers from the same context; check every `clRelease*` |
| `No OpenCL platforms found` with `clinfo` empty | The loader is installed and no ICD is | Install a vendor ICD or POCL; check `/etc/OpenCL/vendors/*.icd` |

## Performance

The cost is almost always data movement: a modern datacentre GPU can do far more arithmetic per byte than DRAM can supply, so most kernels are bandwidth-bound and the arithmetic is free. Start with `ncu`'s Speed-of-Light section — DRAM throughput and compute throughput as a percentage of peak — because that one number decides whether you are optimising the memory path or the instruction path. Then look at achieved occupancy, warp stall reasons, and the sector-per-request ratio (well above 4 means uncoalesced access).

Wins, in order:

1. **Coalesce.** Every byte fetched should be used by the warp that fetched it; fix the thread-to-data mapping before touching anything else.
2. **More work per thread.** Grid-stride loops and unrolled element-wise loops amortise launch, index and load latency and cut total blocks.
3. **Tile through shared memory** for anything with reuse (matmul, stencils, convolution), with padding for banks.
4. **Vectorise the loads** (`float4`, 128-bit transactions) once alignment is guaranteed.
5. **Remove divergence** by sorting or bucketing work so a warp takes one path.
6. **Tune occupancy deliberately** — `__launch_bounds__`, register caps, and a block size from the occupancy API; sometimes 50% occupancy with more ILP beats 100% with spills.
7. **Overlap copy and compute** with streams and pinned host memory, and keep the transfer count small.
8. **Use the libraries** (cuBLAS, CUB, CUTLASS, Thrust) — a hand-written reduction or GEMM is usually both slower and less correct than the tuned one.

Roofline, in the form you can compute on a napkin. Arithmetic intensity is FLOPs per byte of DRAM traffic; a datacentre part with ~2 TB/s of HBM and ~60 TFLOP/s of fp32 has a ridge point near 30 FLOP/byte. Below the ridge you are bandwidth-bound and the only things that matter are coalescing, transaction size and reuse; above it you are compute-bound and instruction mix, FMA count and divergence matter. `ncu`'s Speed-of-Light section gives you both percentages directly, which is why it is the first screen to open.

Before and after, on the one-line change that most often turns a bandwidth-bound kernel from 30% to 90% of peak:

```cuda
// before: thread i touches element i*4 — each warp request spans 512 bytes
// for 4-byte elements, so the hardware issues 4 sectors per 32 bytes used
__global__ void scale_bad(const float* in, float* out, int n)
{
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n / 4) out[i * 4] = in[i * 4] * 2.0f;
}

// after: consecutive threads touch consecutive addresses; one 128-byte
// transaction per warp, and the vector type does four elements per thread
__global__ void scale_good(const float4* __restrict__ in, float4* __restrict__ out, int n4)
{
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n4)
    {
        float4 v = in[i];
        v.x *= 2.0f; v.y *= 2.0f; v.z *= 2.0f; v.w *= 2.0f;
        out[i] = v;
    }
}
```

Read it in `ncu` under Memory Workload Analysis: `Sectors per request` near 4 is ideal for a 32-thread warp reading 4-byte values, and 16 means you fetch four times the data you use. Neither that number nor the hit rates can be inferred from the source or the wall clock.

The common waste of time is chasing 100% occupancy as an end in itself. A bandwidth-bound kernel that already saturates DRAM gains nothing from more resident warps, and pushing occupancy by cutting registers often introduces spills that cost more than the latency hiding buys. Read the stall reasons first: if the stall is "long scoreboard" and DRAM is at 90%, the answer is a better access pattern, not more threads.

Second waste of time: benchmarking a kernel that includes the H2D copy in a loop. Time the copy and the kernel separately with `cudaEventRecord` on either side, or `nsys` will show you a timeline where 80% of the wall clock is PCIe and no kernel change can fix it.

## Portability: CUDA, OpenCL, SYCL

| Question | CUDA | OpenCL | SYCL |
|---|---|---|---|
| Vendor | NVIDIA only | Any vendor with an ICD | Any backend (CUDA, HIP, Level Zero, CPU) |
| Language | C++ with qualifiers | C99 with address-space qualifiers | C++17 with a single-source kernel model |
| Kernel source | Compiled ahead of time by `nvcc` | Compiled at runtime by the driver from source, or loaded as SPIR-V | Compiled ahead or at runtime by the implementation |
| Tooling maturity | Best in class (ncu, nsys, cuda-gdb, compute-sanitizer) | Thin: `clinfo`, `oclgrind`, vendor tools | Depends entirely on the backend |
| CI without a GPU | Not possible for real kernels | Yes — POCL or `oclgrind` as a CPU device | Yes, with a CPU backend |
| Where it wins | Performance work on NVIDIA, libraries, ML | Broad hardware reach, embedded GPUs, FPGAs | One source across vendors, if you can pay the abstraction cost |

Porting CUDA to OpenCL is mechanical but tedious: `threadIdx.x` becomes `get_local_id(0)`, `blockIdx.x` becomes `get_group_id(0)`, `__shared__` becomes `__local`, `__syncthreads()` becomes `barrier(CLK_LOCAL_MEM_FENCE)`, `atomicAdd` becomes `atomic_add`, and vector types become `float4` with `vload4`. The concepts map; the ergonomics do not. Porting to SYCL via AdaptiveCpp keeps the C++ and lets you target CUDA, HIP and CPU from one source, at the cost of an extra translation layer in every profiling session.

A porting checklist that keeps you honest, in the order the bugs appear: index mapping (`threadIdx`/`blockIdx`/`blockDim`/`gridDim` to `get_local_id`/`get_group_id`/`get_local_size`/`get_num_groups`), barrier (`__syncthreads()` to `barrier(CLK_LOCAL_MEM_FENCE)`), address spaces on every pointer parameter, warp-level intrinsics (OpenCL has no portable shuffle — you either use `intel_sub_group_shuffle`/`__shfl` extensions or restructure through local memory), atomics (a smaller, differently-typed set), and the launch shape (OpenCL rejects a non-uniform global size instead of masking for you). Port the CPU reference first and keep it: it is the only thing that will tell you the port is wrong rather than the original.

## Memory management in practice

The allocator is a synchronising call, and that one fact explains most of the strange gaps in a first GPU timeline. `cudaMalloc` and `cudaFree` serialise the device, so an allocation inside a loop turns an asynchronous pipeline into stop-and-go. Three replacements, in order of how much work they are:

- **Allocate once, reuse.** Hoist every allocation out of the loop and size it for the largest input you accept. This is the version that works everywhere.
- **`cudaMallocAsync` with a memory pool** (CUDA 11.2 and later). It takes a stream, does not synchronise, and the pool reuses freed blocks; `cudaMemPoolSetAttribute` tunes the release threshold so the pool stops handing memory back to the driver between iterations.
- **A hand-rolled arena.** One large allocation, a bump pointer, a reset per iteration. Forty lines, and the allocator leaves your profile.

```cuda
cudaMemPool_t pool;
int dev = 0;
cudaDeviceGetDefaultMemPool(&pool, dev);
uint64_t threshold = UINT64_MAX;                 // never release to the OS
cudaMemPoolSetAttribute(pool, cudaMemPoolAttrReleaseThreshold, &threshold);

float* buf = nullptr;
cudaMallocAsync(&buf, bytes, stream);
kernel<<<grid, block, 0, stream>>>(buf, n);
cudaFreeAsync(buf, stream);                      // freed in stream order, not now
```

**Unified memory** (`cudaMallocManaged`) is the other half of the story and a trap when used without thinking. The pointer is valid on both sides, which is genuinely convenient for a struct with pointers inside it; the cost is a page fault on first touch, and on a discrete GPU that fault migrates the page over PCIe. A kernel that touches memory in a different order from the host's write order can end up several times slower than an explicit copy. `cudaMemPrefetchAsync(ptr, bytes, device, stream)` before the launch, and back to `cudaCpuDeviceId` before the host reads, is what makes it competitive. Without prefetch you have replaced one predictable copy with thousands of unpredictable faults.

**Pinned host memory** is not optional if you want overlap. `cudaMemcpyAsync` from pageable memory is synchronous — the driver stages it through an internal pinned buffer — so the "async" in the name buys nothing. `cudaHostAlloc(&h, bytes, cudaHostAllocDefault)`, or `cudaHostRegister` on an existing buffer, makes it genuinely asynchronous at the cost of host memory that cannot be swapped. Pin once, reuse, and do not pin gigabytes: it degrades the whole machine.

Alignment and width are the last two rules. `float4` and `double2` loads require 16-byte alignment; a `cudaMalloc` result is 256-byte aligned, but a pointer *into* the buffer is not, and `misaligned address` at runtime is the symptom. Sizes need 64-bit arithmetic before they reach the allocator: `n * sizeof(T)` computed in `int` overflows at 2 GB, which is a plausible tensor size, an undersized allocation, and a heap overwrite on the device.

## Streams, events and overlap

A stream is an in-order queue; work in different streams may run concurrently. Overlapping copy with compute reduces to putting them in different streams and giving the copy pinned memory to read from.

- The **legacy default stream** synchronises with all blocking streams. A launch with no stream argument goes there, so a library that forgets a stream silently serialises the whole process. `nvcc --default-stream per-thread` gives one default stream per host thread, which is usually what a library wants; state the choice in the build files rather than relying on a default.
- `cudaStreamCreateWithFlags(&s, cudaStreamNonBlocking)` keeps a stream out of legacy-default synchronisation.
- `cudaMemcpyAsync(..., stream)` is asynchronous only with pinned host memory and only off the legacy default stream.
- Events are the only correct way to time a kernel: record on either side, synchronise, read `cudaEventElapsedTime`. Wall-clock timing around a launch measures the launch, which returns immediately.
- `cudaStreamWaitEvent` expresses a dependency across streams without a host sync — the primitive under any chunked pipeline.
- **Graphs** answer launch overhead: capture once, replay. A 3-microsecond kernel with 2 microseconds of launch cost becomes one graph launch. `cudaStreamBeginCapture`, `cudaStreamEndCapture`, `cudaGraphInstantiate`, `cudaGraphLaunch`.

```cuda
cudaEvent_t start, stop;
cudaEventCreate(&start);
cudaEventCreate(&stop);

cudaEventRecord(start, stream);
reduce_kernel<<<grid, block, 0, stream>>>(d_in, d_sum, n);
cudaEventRecord(stop, stream);
cudaEventSynchronize(stop);

float ms = 0.0f;
cudaEventElapsedTime(&ms, start, stop);
printf("kernel %.3f ms -> %.1f GB/s\n", ms, (2.0 * n * sizeof(float)) / (ms * 1e6));
```

The overlap skeleton, which is where bandwidth numbers usually double:

```cuda
const int chunks = 4;
cudaStream_t s[4];
for (int i = 0; i < chunks; ++i)
    cudaStreamCreateWithFlags(&s[i], cudaStreamNonBlocking);

for (int i = 0; i < chunks; ++i)
{
    size_t off = (size_t)i * chunkElems;
    cudaMemcpyAsync(d_in + off, h_in + off, chunkBytes, cudaMemcpyHostToDevice, s[i]);
    kernel<<<grid, block, 0, s[i]>>>(d_in + off, d_out + off, chunkElems);
    cudaMemcpyAsync(h_out + off, d_out + off, chunkBytes, cudaMemcpyDeviceToHost, s[i]);
}

for (int i = 0; i < chunks; ++i) cudaStreamSynchronize(s[i]);
```

Confirm the overlap in `nsys profile -o p ./app && nsys stats p.nsys-rep`: the copy row and the kernel row should intersect in the timeline. If they do not, the host buffer is pageable, every transfer is on one stream, or something synchronised between them without you noticing.

OpenCL's equivalent is `cl_command_queue` with `CL_QUEUE_OUT_OF_ORDER_EXEC_MODE_ENABLE` and explicit event wait lists per enqueue; kernel timing needs `CL_QUEUE_PROFILING_ENABLE` at creation, or `clGetEventProfilingInfo` returns `CL_PROFILING_INFO_NOT_AVAILABLE`.

## Numerical accuracy and reproducibility

A kernel that agrees with the CPU reference to six digits and disagrees in the seventh is normal, and the cause is almost never the hardware.

1. **FMA contraction.** `a * b + c` becomes one fused multiply-add by default (`--fmad=true`): faster, and more accurate per operation, but a different result from a reference compiled without contraction. For bit-identical behaviour use `__fadd_rn(__fmul_rn(a, b), c)` to force both roundings, or compile the reference with contraction on too.
2. **`-use_fast_math`** is not one flag: it implies `--prec-div=false`, `--prec-sqrt=false`, `--ftz=true` and `--fmad=true`. Denormals flush to zero, division becomes a reciprocal approximation, `sqrt` stops being correctly rounded. On well-scaled inputs that is a 10-20% win; on an accumulation of tiny increments it changes the answer.
3. **Atomic order.** `atomicAdd` from many blocks completes in a run-dependent order, so a float sum is not reproducible on identical input. No flag fixes that; it is a property of the reduction.

Reproducibility is therefore a design decision. In increasing cost: fix the reduction order (per-thread partials, a fixed tree, one final pass); accumulate in `double` even when the inputs are `float`; or accept non-determinism and write a tolerance-based test that says so.

```cuda
// deterministic within a block: the shuffle tree has a fixed order
__device__ float block_sum(float v, float* smem)
{
    const int lane = threadIdx.x & 31;
    const int warp = threadIdx.x >> 5;
    for (int off = 16; off > 0; off >>= 1) v += __shfl_down_sync(0xffffffffu, v, off);
    if (lane == 0) smem[warp] = v;
    __syncthreads();

    const int nwarps = (blockDim.x + 31) >> 5;
    v = (threadIdx.x < nwarps) ? smem[threadIdx.x] : 0.0f;
    if (warp == 0)
        for (int off = 16; off > 0; off >>= 1) v += __shfl_down_sync(0xffffffffu, v, off);
    return v;
}

// long accumulations: per-thread partial in double, then reduce and one atomicAdd
__global__ void sum_accurate(const float* __restrict__ in, double* out, int n)
{
    double acc = 0.0;
    for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < n; i += blockDim.x * gridDim.x)
        acc += static_cast<double>(in[i]);
    // block-reduce in double, then a single atomicAdd per block
}
```

Tolerance must be stated, not implied. `EXPECT_NEAR(gpu, cpu, 1e-4 * std::abs(cpu))` is a test; `EXPECT_FLOAT_EQ` on a million-element sum is a coin flip. And the reference has to be better than the thing it checks — accumulate the CPU reference in `double`, or you have a second opinion rather than an oracle.

Two hardware facts worth knowing before blaming your code: TF32 is the default for fp32 matmuls on tensor cores from Ampere onward, with a ~10-bit mantissa, so an unexpected precision loss in a matmul is usually that (cuBLAS exposes the mode); and `float` has 24 bits of mantissa, so 16,777,216 is the last integer where `x + 1 != x` — a counter accumulated in `float` stops counting at plausible sizes.
## Security

- **Out-of-bounds device writes.** A wrong index in a kernel writes into whatever allocation follows in device memory, silently corrupting another tenant's or another subsystem's data; there is no per-allocation protection. Fix: bounds checks on every access, 64-bit size arithmetic, and `compute-sanitizer --tool memcheck` in CI.
- **Secrets left in freed device memory.** `cudaFree` does not zero, and the driver reuses the allocation, so keys and tensors leak to the next allocation. Fix: `cudaMemset` before free, or a memory pool with a scrub-on-release policy; isolate tenants with MIG or separate devices.
- **Untrusted kernels as code execution.** `cuModuleLoad` of an attacker-supplied cubin, or `clBuildProgram` of untrusted OpenCL source, runs arbitrary code with the driver's privileges on the host. Fix: never JIT untrusted kernels; ship signed cubins and validate the source if you must compile it.
- **Unvalidated launch parameters from untrusted input.** Dimensions, strides and lengths that reach `n * sizeof(T)` overflow and produce an undersized allocation followed by a device heap overwrite. Fix: validate against device limits and the allocated size before every launch, in 64-bit arithmetic.
- **Non-constant-time comparison in a kernel.** Comparing secrets with `==` or an early-exit loop leaks through timing and, on shared hardware, through cache and power behaviour. Fix: constant-time compare and select, no data-dependent branches or addresses on secret material.
- **Reduction and atomic races in security code.** A racy accumulation in a MAC or checksum produces a value that verifies sometimes. Fix: deterministic fixed-order reductions and a race-free test in CI (`racecheck`), because a passing run proves nothing about a race.
- **Weak device isolation.** Containers that expose `/dev/nvidia*` without a device plugin, or a shared GPU with no MIG partitioning, let one workload read another's memory. Fix: proper device cgroups, MIG instances, and never share a device across trust boundaries.

## Testing and CI

Separate host-side tests from device-kernel tests. Host tests validate input validation, allocation sizes, launch dimensions and error propagation. Kernel tests should cover the smallest legal input, non-multiples of the block size, maximum supported dimensions, empty workloads where supported, aliasing assumptions and numerical tolerances. Use deterministic fixtures and compare against a simple CPU reference implementation; exact floating-point equality is usually the wrong assertion for parallel reductions.

For CUDA, run the functional test executable under the toolkit's Compute Sanitizer as distinct CI steps:

```bash
compute-sanitizer --tool memcheck ./build/kernel-tests
compute-sanitizer --tool racecheck ./build/kernel-tests
compute-sanitizer --tool initcheck ./build/kernel-tests
compute-sanitizer --tool synccheck ./build/kernel-tests
```

These tools cover different classes of device errors; a clean memcheck run does not imply race freedom or valid synchronization. If the project uses CMake/CTest, register the host and GPU test executables separately and run `ctest --test-dir build --output-on-failure` on a GPU-enabled runner. For OpenCL, test each supported vendor/runtime combination because compiler and device behavior can differ. Record GPU model, driver, toolkit/runtime version and target architecture with every CI result; skip GPU tests explicitly when the runner has no compatible device rather than silently reporting them as passed.

Sources: [NVIDIA Compute Sanitizer](https://docs.nvidia.com/compute-sanitizer/ComputeSanitizer/), [NVIDIA Compute Sanitizer overview](https://developer.nvidia.com/compute-sanitizer).

## Review checklist

1. Every load and store in every kernel is guarded by a bounds check against the real `n`, and the guard is tested with an `n` that is not a multiple of the block size.
2. Every CUDA or OpenCL API call's return code is checked, and `cudaGetLastError()` follows every launch.
3. `__syncthreads()` sits at uniform control flow and appears between the shared-memory write and the read that depends on it.
4. Shared-memory and register usage are within the device limits for the chosen block size, confirmed by `-Xptxas -v` rather than assumed.
5. Block and grid maths are computed in `size_t` and verified by hand for a partial final block.
6. All size arithmetic (`n * sizeof(T)`, `rows * cols`) is 64-bit and checked against the allocated buffer before it reaches a launch.
7. `compute-sanitizer --tool memcheck` and `--tool racecheck` are clean for the changed kernels, in CI on a real device, not just locally.
8. Results are validated against a CPU reference implementation on a small input, with a stated tolerance that is not so loose it hides the bug.
9. Host/device transfers are batched, pinned host memory is used where the transfer matters, and no copy happens inside a loop.
10. The architecture list is explicit (`CMAKE_CUDA_ARCHITECTURES` or `-arch`), not left to the default, and the build was run on the oldest supported GPU.
11. `-use_fast_math` and any `--prec-*` relaxation are scoped to the files that need them and documented, since they change numerical results.
12. Any secret material in device memory is zeroed before free, and untrusted input never reaches `cuModuleLoad` or `clBuildProgram`.
13. The build has a documented behaviour when no device is present — a clear error, or a CPU path — rather than a segfault at `cudaSetDevice`.
14. Every kernel has a documented arithmetic intensity or a stated reason it is bandwidth-bound, and the claim is backed by an `ncu` Speed-of-Light screenshot in the PR.
15. Streams are explicit, the default stream is not relied on, and pinned memory is used for every transfer the timeline says matters.
16. Numerical tolerance is written down next to the test, and the reference implementation accumulates in a wider type than the kernel under test.

## Primary sources and version checks

Version statements in this file describe the toolkit and driver behaviour as of late 2026; check the current release notes before relying on any of them. Kernel semantics, launch limits and driver ceilings move with every toolkit minor, and a flag that is a preview in one release is the default in the next. Where a claim here matters to your build, confirm it against the official source and record the toolkit, driver and architecture in the review.

- [CUDA C++ Programming Guide](https://docs.nvidia.com/cuda/cuda-c-programming-guide/)
- [CUDA C++ Best Practices Guide](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/)
- [CUDA Toolkit release notes](https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/)
- [nvcc compiler driver documentation](https://docs.nvidia.com/cuda/cuda-compiler-driver-nvcc/)
- [PTX ISA reference](https://docs.nvidia.com/cuda/parallel-thread-execution/)
- [Compute Sanitizer documentation](https://docs.nvidia.com/compute-sanitizer/)
- [Nsight Compute documentation](https://docs.nvidia.com/nsight-compute/)
- [OpenCL specification registry](https://registry.khronos.org/OpenCL/specs/)
