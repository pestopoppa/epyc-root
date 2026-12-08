# AMD-UP-3: library / runtime / compiler scout (INF-88)

**Dated:** 2026-12-08. Read-only: nothing built, run on a GPU, cloned or posted. **No live GitHub PR, issue or repo-status query was made for this report.** All duplicate checks in section 3 are open pre-PR gates.

Inputs: handoff sections 2-4, [`contribution-ledger.md`](contribution-ledger.md), [`cpu-candidates.md`](cpu-candidates.md), [`gpu-candidates.md`](gpu-candidates.md), local toolchain.

**Verdict: none of the six candidates justifies a library, compiler or runtime fix.** All six stay in llama.cpp. None is ready to be filed as an AITER issue.

## 0. Local toolchain (agent container, Ubuntu 24.04.5, kernel 6.8.0-149)

| Component | Found |
|---|---|
| ROCm | `/opt/rocm/.info/version` = `6.2.0-66`; library suffixes `60200` |
| HIP / compiler | `hipcc` HIP 6.2.41133-dd7f95766; AMD clang 18.0.0git (`roc-6.2.0`) |
| rocBLAS / hipBLASLt | `librocblas.so.4.2.60200` / `libhipblaslt.so.0.8.60200` |
| HIP runtime / HSA / comgr | `libamdhip64.so.6.2.60200` / `libhsa-runtime64.so.1.14.60200` / `libamd_comgr.so.2.8.60200` |
| CK | headers in `/opt/rocm/include/ck`; a version header reports 1.1.0 (not tied to a CK commit) |
| rocprofiler-sdk | 0.4.0 |
| Triton / torch | `dsenv`: Triton 3.2.0, torch 2.6.0+cu124. `ml-training`: Triton 3.6.0, torch 2.11.0+cu130. Both torch builds are CUDA, so neither is a ROCm test environment |
| vLLM, AITER, ZenDNN | not found in system `pip list` or the venvs probed (not an exhaustive disk search) |

**Version wording:** the program writes "ROCm 6.2.4". This container reports 6.2.0; `6.2.41133` is the HIP version string. The host install and the receipts' environment were not checked. Quote the exact strings above in any public text until that is reconciled. Either way the stack is below 6.3.

## 1. Upstream ownership map

"Repo home" notes marked (B) are background knowledge, not verified today.

| Repository | Owns | Our touch point | Repo home / caveat | Action now |
|---|---|---|---|---|
| `ggml-org/llama.cpp` | ggml CPU kernels; CUDA sources, which HIP also compiles (`ggml/src/ggml-hip/CMakeLists.txt` over `ggml/src/ggml-cuda/`) | all six candidates | upstream master requires ROCm >= 6.3 | **owner of all six** |
| `ROCm/aiter` | fused inference operators (HIP, CK, Triton) | separate A1 timing only (topksoftmax, i8gemm) | mainly gfx942/gfx950; FP8 and block-scaled paths fail to compile or dispatch on gfx90a without workarounds; community gfx90a INT8/CK gate patches exist | no patch; A1 census first |
| Composable Kernel | tiled GEMM/attention templates and instances | none | `ROCm/composable_kernel`; check for a move to `ROCm/rocm-libraries` (B) | none |
| hipBLASLt | GEMM algorithms, solution selection, tuning | none | source home likely `ROCm/rocm-libraries` (B) | none |
| `ROCm/rocm-systems` | HIP runtime, ROCr, profiling (B) | none | no runtime defect reproduced | none |
| `triton-lang/triton` | AMD backend lowering | none: all GPU candidates are hand-written HIP | | none |
| `vllm-project/vllm` | serving, scheduling, speculation | none: no candidate is a serving mechanism | | none |
| `amd/ZenDNN` | EPYC CPU primitives | none: C1-C3 are ggml graph ops or ggml block formats | llama.cpp has a ZenDNN backend (B); it does not make these ZenDNN defects | none |

rocBLAS is not on the handoff's target list. The one library-adjacent item in our lineage is `dad79160d` (13 exact-key rocBLAS Tensile solution-index overrides). It was rejected as version-specific and is not among the six. It would need a standalone GEMM reproduction on a current ROCm release before any library report.

## 2. Candidate-to-stack root-cause routing

"Library fix?" asks whether a library, compiler or runtime change is justified. Mechanisms and numbers come from AMD-UP-1/2 and the ledger; none was re-measured.

| Candidate | Where the cost originates | Library fix? | AITER issue? | Route | What would change the answer |
|---|---|---|---|---|---|
| C1 AVX-512 `quantize_row_q8_K` | llama.cpp x86 path calls the scalar reference | **NO** | NO (CPU) | llama.cpp; attribution review open | Nothing for ZenDNN unless it consumes the identical `block_q8_K` layout. A clang miscompile of the explicit mul+add form would be an LLVM report, not seen so far |
| C2 radix `ARGSORT` | `std::sort` and task count in ggml-cpu | **NO** | NO | llama.cpp | none identified |
| C3 parallel radix `TOP_K` | one thread per row `std::partial_sort` in ggml-cpu | **NO** | NO | llama.cpp, after a clean A/B (current parity hashes are of empty input) | none identified |
| G1 Q8_0 `SET_ROWS` 32-lane | ggml kernel runs a serial per-thread loop over each block | **NO** | NO: GGUF Q8_0 block layout; no AITER consumer identified | llama.cpp (operator-selected first PR) | a HIP-only `__shfl_xor` codegen fault reproduced outside ggml |
| G2 multi-block `ARGMAX` | ggml launches one block per row | **NO** | NO | llama.cpp, rebased over #33974, with large-row tests | none identified; the under-occupancy is in kernel authoring |
| G3 M=1 wave64 GEMV | ggml dispatch: LDS reduction and narrow loads | **NO** | **NO for now** | llama.cpp, after the #33953 overlap check | AITER A1/A2 finds a matching dtype and layout operator with a measured gap against its strongest path. Likewise hipBLASLt only if a same-shape M=1 call there is shown to be defective |

AITER: the existing A1 data (AITER ahead of our C12 on topksoftmax 8.39x and i8gemm 1.49x; indicative only, raw file in scratch) concerns neither G1-G3 nor an improvement we can offer. The sequence-2 issue therefore still has **no selected operator**. A "gfx90a build or dispatch gate" issue is a possible scope, but only after A1 reproduces a specific failure at a pinned AITER SHA. We have not done that.

## 3. Boundary and duplicate-check gates

### 3.1 ROCm 6.2.x vs >= 6.3 (gfx90a)

| Item | On this stack (6.2) | Needs >= 6.3 or external |
|---|---|---|
| llama.cpp fork build, MI210 microbench | possible; label as fork build on ROCm 6.2 | |
| Clean upstream HIP configure and build | **fails at configure** | isolated >= 6.3 environment or maintainer CI; do not upgrade the production host |
| `test-backend-ops` on upstream for G1/G2/G3 | not possible | same |
| CPU candidates C1-C3 | no ROCm dependency (CPU-only upstream build) | |
| CUDA behaviour (G2 especially) | not possible | NVIDIA run by maintainers |
| gfx942 / gfx950 | not possible | cloud, loan or maintainer CI |

Docker is present on PATH. Whether it can run a >= 6.3 container against the MI210 and its kernel driver was not tested.

### 3.2 Gates to run before opening anything (all unrun here)

Run per candidate on the day of submission. `R=ggml-org/llama.cpp`. Run each query as both `gh search prs` and `gh search issues`, with no state filter so closed and rejected work shows. Record query, date, upstream SHA and hits in the ledger.

**Common**
- [ ] `git fetch origin && git log --oneline 7a7142b20..origin/master -- <touched files>`
- [ ] Re-read `CONTRIBUTING.md`, `AGENTS.md` and the PR template at HEAD (AI disclosure, `Assisted-by:`).
- [ ] Re-read the ROCm minimum in `ggml/src/ggml-hip/CMakeLists.txt` at HEAD.
- [ ] `git apply --check` the candidate diff on that HEAD.

| Candidate | Searches (`gh search ... --repo $R "<q>"`) | File history and checks |
|---|---|---|
| G1 | `set_rows q8_0`; `SET_ROWS HIP`; `set-rows CDNA`; `quantized KV cache write slow ROCm` | `ggml/src/ggml-cuda/set-rows.cu`; confirm `ggml_cuda_shfl_xor` use, CDNA2 guard macro and `src_t == float` path |
| C1 | `quantize_row_q8_K`; `AVX512 quantize Q8_K`; `q8_K AVX2 quantize` | `ggml/src/ggml-cpu/arch/x86/quants.c`; confirm x86 still calls `_ref` |
| G2 | `argmax CUDA`; `argmax HIP large vocab`; `argmax.cu`; view #33974 | `ggml/src/ggml-cuda/argmax.cu`; preserve the all `-inf` row behaviour |
| G3 | `mmvf CDNA`; `mul_mat_vec_f HIP`; `GEMV wave64`; view #33953 diff and state | `ggml/src/ggml-cuda/mmvf.cu` |
| C2 | `argsort CPU`; `radix argsort`; `argsort MoE router` | `ggml/src/ggml-cpu/ops.cpp`, `ggml-cpu.c`; check tie-order expectations |
| C3 | `top_k CPU parallel`; `radix top_k`; `GGML_OP_TOP_K slow` | same two files; check the TOP_K workspace size plan |

**Only if a route changes** (not needed to open any llama.cpp PR)

| Target | Check |
|---|---|
| AITER (also required before the A1 issue) | in `ROCm/aiter`, search issues and PRs for `gfx90a`, `MI210`, `MI250`, `CDNA2`, plus the chosen operator name; re-read `CONTRIBUTE.md`; pin HEAD; record exact build or dispatch error |
| CK, hipBLASLt | first confirm the live source home (`ROCm/rocm-libraries` or the standalone repo); search `gfx90a` plus the op and shape |
| rocBLAS (`dad79160d` class) | reproduce on a current release; search `gfx90a gemm solution selection` |
| rocm-systems, Triton | require a minimal reproducer (for Triton, IR and ISA) before searching or filing |
| vLLM, ZenDNN | require a matching consumer and layout first |

Not covered: B1 (K-shift) and X1 (DPP prefix sum comment) are outside the six; their gates remain as the ledger states.
