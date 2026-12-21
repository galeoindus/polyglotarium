# CUDA / OpenCL

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | SIMT data-parallel; CUDA is C++ with `__global__`/`__device__` qualifiers, OpenCL is C99 with address-space qualifiers — both statically typed, no GC |
| Runtime or VM | CUDA runtime + driver API on the device; OpenCL ICD loader + vendor driver, kernels shipped as PTX/cubin or SPIR-V |
| Package and build tool | CUDA Toolkit `nvcc` + CMake (`project(x LANGUAGES CUDA)`); OpenCL: `-lOpenCL` and an ICD loader, or SYCL/oneAPI |
| Test runner | None native — GoogleTest + CTest, plus a CPU reference implementation to diff against |
| Linter | `nvcc -Xptxas -v` (registers, spills, shared memory), `compute-sanitizer`, `clang-tidy` on host code |
| Formatter | `clang-format` — no kernel-aware formatter exists |
| Debugger | `cuda-gdb` for device code; `compute-sanitizer`; `oclgrind` and host `gdb` for OpenCL |
| Profiler | `ncu` (Nsight Compute, per-kernel) and `nsys` (Nsight Systems, timeline) |

## Snapshot

You are programming a machine with thousands of lanes that execute one instruction stream in groups — a warp of 32 on NVIDIA, a wavefront of 32 or 64 on AMD — so divergence inside the group serialises and costs you the whole group's time. Memory is a hierarchy with costs that differ by two orders of magnitude: registers, local memory (which is really spills into DRAM), shared memory per block, L2, global memory, and host memory across PCIe. Nothing is protected: an out-of-bounds write in a kernel corrupts another allocation or faults the context, and kernel launches are asynchronous, so errors surface at a later API call rather than at the launch. There is no stack you can unwind and no exception mechanism in device code — correctness work is bounds checks, barriers, and a CPU reference to diff against. It is used today for dense linear algebra, deep-learning kernels, image and signal processing, simulation, and any inner loop that maps to element-wise or reduction patterns.

## Project structure

```
CMakeLists.txt              project(x LANGUAGES CXX CUDA), CMAKE_CUDA_ARCHITECTURES
src/main.cu                 host entry point — .cu is what nvcc compiles
src/kernels/reduce.cu       kernel definitions
src/kernels/reduce.cuh      __global__ declarations, shared by host and device code
src/host/allocator.cpp      plain C++ host code, compiled by the host compiler
include/cuda_check.h        CUDA_CHECK macro wrapping every API call
tests/reduce_test.cu        GoogleTest, registered with CTest
bench/                      standalone timing harness, one binary per kernel
data/                       small fixed inputs, so tests are reproducible
```

Beginners put kernels in `.cpp` files, which the host compiler then rejects with "`__global__` function cannot be called from host" or a link error — `nvcc` only treats `.cu` as device code. Second slip: leaving `CMAKE_CUDA_ARCHITECTURES` unset, so the binary targets a default architecture and dies at runtime with "no kernel image is available". Third: declaring a `__global__` function in a header included from a `.cpp` without separable compilation (`CUDA_SEPARABLE_COMPILATION ON`), which links fine on one machine and fails on the next.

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

# install dependencies: the toolkit itself, plus the maths libraries
sudo apt install nvidia-cuda-toolkit      # or the runfile / conda cuda-toolkit
nvcc --version && nvidia-smi
# cuBLAS, cuFFT, cuRAND, CUB and Thrust ship with the toolkit; CUTLASS is header-only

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
set(CMAKE_CUDA_ARCHITECTURES 80)
set(CMAKE_CUDA_STANDARD 17)
add_executable(app src/main.cu src/kernels/reduce.cu)
set_target_properties(app PROPERTIES CUDA_SEPARABLE_COMPILATION ON)
find_package(CUDAToolkit REQUIRED)
target_link_libraries(app PRIVATE CUDA::cudart CUDA::cublas)
```

```bash
# OpenCL: no build system of its own, the ICD loader is the only link dependency
clinfo                                        # devices, versions, limits
gcc -O2 -DCL_TARGET_OPENCL_VERSION=300 -o ocl ocl.c -lOpenCL
oclgrind ./ocl                                # software device with bounds/race/uninit checks
clpeak                                        # achievable bandwidth and FLOPs
```

## Idioms that matter

- **Write the grid-stride loop, not a fixed launch.** `for (int i = blockIdx.x*blockDim.x + threadIdx.x; i < n; i += blockDim.x*gridDim.x)` makes the kernel correct for any `n` and any grid, and lets one binary scale across GPUs.
- **Bounds-check `i < n` even when you launched an exact multiple.** Blocks are not guaranteed to run in any order and a later refactor will change the launch maths; the check is one instruction.
- **Mark pointers `__restrict__` and inputs `const`.** It is what lets the compiler keep values in registers and issue non-blocking loads instead of reloading after every store.
- **Pad shared-memory tiles.** A `[32][32]` tile has every row starting in the same bank; `[32][33]` removes the 32-way conflict for a few hundred wasted bytes.
- **Reduce to one atomic per block, not one per thread.** Thread-local accumulation, warp shuffle, shared-memory tree, then a single `atomicAdd` — otherwise the atomic serialises the whole kernel.
- **Use `__shfl_down_sync` for the last five reduction steps.** Warp shuffles need no shared memory and no barrier, which removes two `__syncthreads()` from every block.
- **Wrap every API call in a check macro.** `cudaGetLastError()` after each launch, `CUDA_CHECK(cudaMemcpy(...))` for each call — an unchecked return turns a clear error into a wrong number three functions later.
- **Keep `__syncthreads()` at uniform control flow.** A barrier inside a branch that only some threads reach is undefined behaviour on Volta and later, not a benign no-op.
- **Choose the block size with `cudaOccupancyMaxActiveBlocksPerMultiprocessor`.** 128-256 threads is a starting point; the API tells you what your register and shared-memory usage actually allows.
- **Cap registers with `__launch_bounds__` when occupancy matters more than ILP**, and check `-Xptxas -v` for spill stores afterwards.
- **Use vector loads (`float4`, `int4`) when the data is 16-byte aligned**, and make sure the alignment is guaranteed by the allocator, not hoped for.
- **In OpenCL, size the local workgroup at compile time** with `reqd_work_group_size` and pad the global size up to a multiple, because OpenCL 1.2 rejects a non-uniform NDRange with `CL_INVALID_WORK_GROUP_SIZE`.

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

## Debugging

Attach with `cuda-gdb ./app`, then `set cuda break_on_launch application` to stop at the first kernel, `info cuda kernels` to list live launches, and `cuda thread` / `cuda block` to switch the focus. For OpenCL there is no device debugger on most drivers: `oclgrind` simulates the device, and host `gdb` gets you the API-call sequence.

A device stack trace is short and tells you the kernel name, the `blockIdx`/`threadIdx` of the faulting lane and the source line if you compiled with `-lineinfo`; a host stack trace almost never shows the failing kernel, only the API call that noticed the error — which is the key asymmetry to internalise. Techniques that actually work, in order:

- `compute-sanitizer --tool memcheck ./app` — names the kernel, the exact address and whether it was a read or a write. Run this before reading any code.
- `compute-sanitizer --tool racecheck ./app` — shared-memory hazards, with both conflicting accesses and their threads.
- `compute-sanitizer --tool synccheck ./app` — divergent-barrier and invalid-usage detection, the one class that produces hangs rather than wrong numbers.
- `printf` inside a kernel, guarded to one block and one thread (`if (blockIdx.x==0 && threadIdx.x<4)`); it is buffered and slow but it is always available.
- A CPU reference on a tiny input (`n = 1..64`) diffed element by element — the first differing index tells you which thread and which term is wrong.
- `nvcc -g -G -lineinfo` for a debuggable build, then `cuda-gdb` single-step; keep this build separate because `-G` disables optimisation and changes timing.
- `ncu --kernel-name reduce_kernel --launch-count 1 --set full` for "why is it slow", never for "why is it wrong".

The three tells: the error appears at an API call unrelated to the kernel that caused it (an asynchronous fault reported late — add a sync after every launch and it moves to the right place); results are correct for `n` a multiple of the block size and wrong otherwise (index maths, not logic); results change between runs with no code change (a race, or float atomics whose order is not fixed).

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
| `out of memory` | Allocation exceeds free device memory | Free intermediates, chunk the work, or use a memory pool |
| `device-side assert triggered` | `assert()` failed inside a kernel | It poisons the context; run under `compute-sanitizer` for the location |
| `the launch timed out and was terminated` | A watchdog killed a long kernel (display GPUs, WSL) | Split the work into chunks; do not rely on long single launches |
| `cudaErrorNotReady` | You polled a result before the copy finished | Synchronise the stream, then read |
| `CL_INVALID_WORK_GROUP_SIZE` (OpenCL) | Global size is not a multiple of the local size, or the kernel has `reqd_work_group_size` | Pad the global size up, and mask out the extra work items |
| `CL_BUILD_PROGRAM_FAILURE` (OpenCL) | The kernel source failed to compile at runtime | Read `clGetProgramBuildInfo(..., CL_PROGRAM_BUILD_LOG, ...)` — the message is only there |
| `undefined reference to clCreateBuffer` | The ICD loader is not linked | Add `-lOpenCL` and install the vendor ICD (`clinfo` should list a device) |

## Performance

The cost is almost always data movement: a modern datacentre GPU can do far more arithmetic per byte than DRAM can supply, so most kernels are bandwidth-bound and the arithmetic is free. Start with `ncu`'s Speed-of-Light section — DRAM throughput and compute throughput as a percentage of peak — because that one number decides whether you are optimising the memory path or the instruction path. Then look at achieved occupancy, warp stall reasons, and the memory chart's sector-per-request ratio (a ratio well above 4 means uncoalesced access).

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
7. `compute-sanitizer --tool memcheck` and `--tool racecheck` are clean for the changed kernels, in CI, not just locally.
8. Results are validated against a CPU reference implementation on a small input, with a stated tolerance, and the tolerance is not so loose that it hides the bug.
9. Host/device transfers are batched, pinned host memory is used where the transfer matters, and no copy happens inside a loop.
10. Architecture list is explicit (`CMAKE_CUDA_ARCHITECTURES` or `-arch`), not left to the default, and the build was run on the oldest supported GPU.
11. `-use_fast_math` and any `--prec-*` relaxation are scoped to the files that need them and documented, since they change numerical results.
12. Any secret material in device memory is zeroed before free, and untrusted input never reaches `cuModuleLoad` or `clBuildProgram`.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://docs.nvidia.com/cuda/](https://docs.nvidia.com/cuda/)
- [https://registry.khronos.org/OpenCL/specs/](https://registry.khronos.org/OpenCL/specs/)
