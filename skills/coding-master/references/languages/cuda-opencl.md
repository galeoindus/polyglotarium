# CUDA / OpenCL

## Snapshot
Data-parallel programming for GPUs. Thousands of threads in a specific hierarchy (thread → warp/wavefront → block → grid), a memory hierarchy with very different costs (registers, shared/local memory, L2, global/device memory, host memory), and SIMT execution: threads in a warp execute in lockstep, so divergence costs.

## Commands
```bash
nvcc -O3 -arch=sm_80 kernel.cu -o app
nvcc -g -G -lineinfo kernel.cu -o app_debug     # device debug info
compute-sanitizer --tool memcheck ./app         # out-of-bounds, misaligned
compute-sanitizer --tool racecheck ./app        # shared-memory races
compute-sanitizer --tool initcheck ./app        # uninitialised reads
ncu ./app                                       # Nsight Compute: per-kernel metrics
nsys profile ./app                              # Nsight Systems: timeline
clinfo ; oclgrind ./app                         # OpenCL equivalents
```

## The defects that matter
| Defect | Shows as | Fix |
|---|---|---|
| Out-of-bounds access | wrong results or a crash, often silent | bounds-check `idx < n` in every kernel |
| Missing `cudaDeviceSynchronize`/error check | silent kernel failure | check every CUDA call's return, sync before reading results |
| Race in shared memory | nondeterministic wrong sums | `__syncthreads()` after writes and before reads; `racecheck` |
| `__syncthreads` inside divergent branch | hang or undefined | keep barriers at uniform control flow |
| Uncoalesced global access | 10× slower | stride access so consecutive threads hit consecutive addresses |
| Bank conflicts in shared memory | slow | pad arrays, change the access pattern |
| Shared memory over the limit | launch failure | size it, or reduce the tile |
| Wrong block/grid size maths | partial results | `(n + block - 1) / block` |
| Register spilling | slow | reduce per-thread state, `__launch_bounds__` |
| Host↔device copy in a loop | dominated by PCIe | batch the transfer, use pinned memory |
| Atomic overuse | serialised | per-block reduction, then one atomic |
| Assuming `warpSize == 32` | breaks on other hardware | query the device property |

## Debugging
`compute-sanitizer` first — it names the exact kernel, thread and address for memory errors, which are otherwise invisible. `-lineinfo` + `cuda-gdb` for stepping in device code. `printf` in a kernel works (it is buffered and slow, but it is available). Compare against a CPU reference implementation on small inputs — the disagreement tells you which index or which thread is wrong. `ncu` for "why is it slow", not "why is it wrong".

## Error decoder
`an illegal memory access was encountered` → out of bounds or a bad pointer; run `compute-sanitizer`. `too many resources requested for launch` → registers/shared memory per block too high. `invalid configuration argument` → zero or oversized block/grid. `unspecified launch failure` → a prior asynchronous error; sync after every launch while debugging. Full table: `../core/error-message-decoder.md`.

## Performance
`ncu` and the roofline first: are you memory-bound or compute-bound? Wins: coalesced access, more work per thread (grid-stride loops), shared-memory tiling, `__restrict__` and `const` for the compiler, fewer branches in warps, `float4`/vectorised loads, `-use_fast_math` only when numerics allow, and stream overlap of copy and compute.

## Review checklist
1. Every kernel bounds-checks its index.
2. Every CUDA/OpenCL API call's return code is checked.
3. `__syncthreads` placement is uniform and correct.
4. Shared memory writes happen before the barrier that protects them.
5. Block/grid maths verified for a non-multiple size (e.g. n = 1000, block = 256).
6. `compute-sanitizer` clean for memcheck and racecheck.
7. Host/device transfers batched; pinned memory where it matters.
8. Results validated against a CPU reference on a small input.
