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

## Security

- **Out-of-bounds device writes.** A wrong index in a kernel writes into whatever allocation follows in device memory, silently corrupting another tenant's or another subsystem's data; there is no per-allocation protection. Fix: bounds checks on every access, 64-bit size arithmetic, and `compute-sanitizer --tool memcheck` in CI.
- **Secrets left in freed device memory.** `cudaFree` does not zero, and the driver reuses the allocation, so keys and tensors leak to the next allocation. Fix: `cudaMemset` before free, or a memory pool with a scrub-on-release policy; isolate tenants with MIG or separate devices.
- **Untrusted kernels as code execution.** `cuModuleLoad` of an attacker-supplied cubin, or `clBuildProgram` of untrusted OpenCL source, runs arbitrary code with the driver's privileges on the host. Fix: never JIT untrusted kernels; ship signed cubins and validate the source if you must compile it.
- **Unvalidated launch parameters from untrusted input.** Dimensions, strides and lengths that reach `n * sizeof(T)` overflow and produce an undersized allocation followed by a device heap overwrite. Fix: validate against device limits and the allocated size before every launch, in 64-bit arithmetic.
- **Non-constant-time comparison in a kernel.** Comparing secrets with `==` or an early-exit loop leaks through timing and, on shared hardware, through cache and power behaviour. Fix: constant-time compare and select, no data-dependent branches or addresses on secret material.
- **Reduction and atomic races in security code.** A racy accumulation in a MAC or checksum produces a value that verifies sometimes. Fix: deterministic fixed-order reductions and a race-free test in CI (`racecheck`), because a passing run proves nothing about a race.
- **Weak device isolation.** Containers that expose `/dev/nvidia*` without a device plugin, or a shared GPU with no MIG partitioning, let one workload read another's memory. Fix: proper device cgroups, MIG instances, and never share a device across trust boundaries.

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

## Primary sources and version checks

- [CUDA C++ Programming Guide](https://docs.nvidia.com/cuda/cuda-c-programming-guide/)
- [CUDA C++ Best Practices Guide](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/)
- [CUDA Toolkit release notes](https://docs.nvidia.com/cuda/cuda-toolkit-release-notes/)
- [nvcc compiler driver documentation](https://docs.nvidia.com/cuda/cuda-compiler-driver-nvcc/)
- [PTX ISA reference](https://docs.nvidia.com/cuda/parallel-thread-execution/)
- [Compute Sanitizer documentation](https://docs.nvidia.com/compute-sanitizer/)
- [Nsight Compute documentation](https://docs.nvidia.com/nsight-compute/)
- [OpenCL specification registry](https://registry.khronos.org/OpenCL/specs/)
