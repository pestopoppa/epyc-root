# d04 — llama.cpp PRs and NoCompiler

Date: 2026-12-10. Stage 2 only; proposed actions below are inputs to Stage 3, not filed handoffs.

Lane head: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969` (checked against HEAD). Frozen champion: `fdfabc802ac26c13b1b1bd9dfd6de53508b80972`; all champion reads used `git show fdfabc802:<path>` in `/mnt/raid0/llm/llama.cpp`. NoCompiler: `5088f563949277cefa7871c54213b48534fc2466` (checked against checkout HEAD).

## Conclusions

#33963 solves host-resident MoE cache synchronization, but its kernels explicitly exclude HIP. #34164 offers a real fusion opportunity against our shifted-sum PLE graph, with a filter-type gap on frozen HIP; the upstream im2col speedup ratio is not our baseline. #34209 is an RDNA2-only cutoff addition; our CDNA2 cutoffs are already earlier. NoCompiler contributes proof-carrying rewrite patterns, but its verification backends do not cover EPYC x86-64 or MI210 AMDGCN today. Unsupported backends are implementation costs, not grounds for dismissing a source.

## Evidence and exact diff overlap

Read every line of supplied `pr-33963.diff` (2029 lines), `pr-34164.diff` (252), `pr-34209.diff` (20), their JSON metadata, and the four supplied HTML extractions. Repository audit depth is explicitly bounded: NoCompiler README, support/trust docs, proof/audit modules and cycle-estimation methodology; no full repository proof audit or Lean build. No hardware run, kernel modification, build, commit or push.

The companion evidence directory `/mnt/raid0/llm/tmp/dive-20261210/d04-evidence/` contains pinned champion text copies and `overlap.json`. The latter tests contiguous whole old/new hunk text (including context) against each frozen file; a textual mismatch is not by itself proof of a semantic gap. Manual code tracing below resolves that distinction.

| PR | Frozen overlap (whole new hunk exact matches) | Concrete finding |
| --- | --- | --- |
| 33963 | 0/32; old cache cpp 11/12, old header 3/3, old graph 1/1 | Existing host cache integration remains; new internal ops, device state and async joins absent. `internal-ops.cu/.cuh` and `test-moe-cache-ops.cpp` do not exist at champion. |
| 34164 | 0/16; old CPU ops 2/2; old Qwen graph comment 1/2 | Direct-depthwise backend primitive exists, graph fusion/probe does not. Upstream old im2col body appears locally only in the opt-in branch with different formatting. Metal kernel path has moved relative to frozen layout. |
| 34209 | 0/1; old hunk also differs because champion has local CDNA tuning/logging | No RDNA2 cutoff branch in champion `should_use_mmvq`; rule is a net RDNA2 addition. |

### intake-3820: host-offload MoE cache

`internal-ops.cu` additions are enclosed by `#if !defined(GGML_USE_HIP) && !defined(GGML_USE_MUSA)` and registration by `GGML_CUDA_INTERNAL_CACHE_OPS`. Thus HIP compiles surrounding context/no-op join plumbing but does not implement assign/fill/book. The implementation uses warp-32 ballot/shuffle, inline PTX `prefetch.global.L1`, and a CUDA pointer-attribute check requiring host memory readable at the identical device address. A HIP port must replace these assumptions, prove mapped-host access and verify side-stream capture/alias ordering.

Assign returns four planes: slots, experts to fill, hit-only slots, miss-only slots. Book moves hit frequency/list/counter work to a side stream; fill reads pinned host expert banks over the bus on side streams. Joins follow tensor dependencies/overlaps, and capture chunk boundaries cannot cut outstanding async work. Two passes compute hits while misses copy, then misses and add; expert biases or LoRA force one post-fill pass. Host/device cache state transfers occur on route transitions, not every steady decode step.

The enablement gates are cumulative: no CPU miss share (`n_zero==0`), no trace, Hadamard rotation or per-expert scales; device host-buffer allocation (not mmap/in-place mmap pinning), backend support for all three ops, no eval callback, 1–8 ubatch tokens and enough slots for the worst-case distinct selected experts. `LLAMA_MOE_CACHE_IN_GRAPH=0` disables it. Larger batches and unsupported cases retain host lookup.

Frozen `src/llama-graph.cpp:2759–2761` already invokes `build_lookup`, with the old six-field layer initializer; `src/llama-moe-cache.cpp:912–970` creates host slot-map `GET_ROWS` and documents the scheduler split/copy callback. This is overlap in infrastructure, not an already-integrated in-graph lookup. The diff also changes CRF updates to FMA and supplies host-computed decay/class tables for device parity, adds transition synchronization, destructor ordering and 686 lines of reference tests. Tests can skip all unsupported devices and still exit success: a future HIP run must assert nonzero supported/passed cases.

On MI210 64 GiB, a fully HBM-resident model has no host-expert miss/fill round trip for this patch to remove. Hybrid host-expert offload with a bounded HBM cache is the target; total weights + cache + KV + workspace must fit HBM. CPU-only decode has no direct benefit. CPU-computed misses may compete favorably with PCIe uploads, but this patch excludes that CPU-share mode. The upstream measurements show both latency wins and small-cache prompt regressions; no MI210 speed estimate is warranted.

### intake-3821: actual frozen PLE operation and HIP feasibility

`src/models/qwen4exp.cpp:1888–1927` checks `LLAMA_QWEN4_PLE_CONV_IM2COL`; unset/zero selects shifted-sum. For K taps, the convolution has exactly K `GGML_OP_MUL` and K−1 `GGML_OP_ADD` nodes, plus per-tap shifted VIEW/TRANSPOSE/CONT and weight CONT/optional F32 CAST; SILU follows it. A four-tap graph therefore has 4 MUL and 3 ADD nodes. This is a static graph count from the frozen source, not a runtime timing; no model-specific K or kernel profile was measured here. No IM2COL, MUL_MAT or direct convolution is emitted by the default convolution branch.

The opt-in branch at 1894–1905 emits `ggml_im2col` → batched `ggml_mul_mat` → permute/CONT. Therefore Dec 7 intake-3679's default-path conclusion remains correct, while the absolute claim that local PLE *never* calls im2col needs qualification at this champion. Historical intake-3679 inspected `32a68f07...`, not this champion; do not silently rewrite that historical evidence.

The PR adds a backend-neutral `LLM_FUSED_OP_CONV_2D_DW` probe, flags and a direct graph: padded `[time,1,channels,sequences]`, kernel `[K,1,1,channels]`, stride 1, dilation n-gram size, then output transpose/CONT. The im2col graph remains fallback. CPU and Metal gain BF16 filter support and targeted tests. Contrary to Stage-1 technique metadata, this supplied diff does **not** add Vulkan BF16 support and changes no `ggml-cuda` kernel.

HIP is not excluded by a new preprocessor guard. Frozen HIP CMake lines 89–125 glob `../ggml-cuda/*.cu` and define `GGML_USE_HIP`; dispatch at `ggml-cuda.cu:3136` calls existing `ggml_cuda_op_conv2d_dw`. But supports-op at 9020 accepts only F32 filter tensors, and `conv2d-dw.cu:123` asserts F32 kernel/input/output. The primitive handles dilation and both contiguous image/channel layouts. Therefore an F32 graph has an existing HIP execution route by static inspection; F16/BF16 PLE weights cannot use that frozen route without conversion or typed-kernel work. The upstream probe should select fallback for unsupported GPU types (and needs the supplied CPU BF16 changes to reserve its probe). We have not compiled or run the PR on HIP and do not claim that it passes.

The correct experiment compares direct depthwise with the champion shifted-sum default on both CPU and MI210, preserving per-sequence history and accumulation policy; upstream CUDA/Vulkan per-op ratios versus im2col cannot substitute for that comparison.

### intake-3822: exact crossover gates

Champion `ggml-cuda/mmvq.cuh:3` defines `MMVQ_MAX_BATCH_SIZE=8`. In `mmvq.cu:836–907`, there is no RDNA2 branch. CDNA2's Q4_K rule is `ne11<=4` and Q5_K is `ne11<=3`; gfx1032 uses generic `<=8`. These are quantized dense matmul column counts, not a universal concurrency rule.

| Device/type | Champion MMVQ | First MMQ column, normal eligible dense route | With PR |
| --- | --- | --- | --- |
| gfx90a CDNA2 Q4_K | 1–4 | 5 | unchanged |
| gfx90a CDNA2 Q5_K | 1–3 | 4 | unchanged |
| gfx1032 RDNA2 Q4_K/Q5_K | 1–8 | 9 | 7 (MMVQ 1–6) |

`ggml-cuda.cu:2533–2544` tests MMVQ before MMQ; the earlier opt-in `GGML_HIP_Q4_MF=1` path (2519–2531) may supersede these rules on eligible CDNA2 shapes and must be fixed in any experiment. `mmq.cu:1461–1580` is eligibility, not the MMVQ cutoff: quant type/compiled DP4A gates first, MFMA true for <=128 columns or >64 experts, Q4_K/Q5_K also <=256, plus local expert overrides; non-CDNA fallback permits RDNA2. Force-CUBLAS/MMQ builds and MUL_MAT_ID routing are distinct cases. Hence changing the RDNA2 branch does not transplant the author's improvement onto MI210. CPU dispatch is untouched.

The author tested gfx1032 RX6600M (28 CUs), ROCm6.4.4 with gfx1030 build/HSA override; positive model-level results coexist with slower small-row projections. Preserve both observations; no direct CDNA2 regression or gain is measured by that source.

### intake-3823: proof scope and modeled-cycle caveat

Pinned NoCompiler has proof ISA modules only for RV64, AArch64 and Armv7EM (Thumb-2). Its binary-analysis toolkit *does* handle x86-64: do not confuse that with typed safety/equivalence support. No AMDGCN proof backend was found. Adding EPYC or MI210 proof support requires decoder/ISA semantics, lowering/footprint obligations, checker soundness and binary-binding work; GPU wave/concurrency/FP semantics make MI210 broader still. These are costed opportunities, not a platform-mismatch dismissal.

`docs/trust.md` distinguishes Rust checker acceptance (implementation-trusting, not a proof), native Lean proof (default; trusts Lean compiler/runtime too) and kernel-only proof (standard three axioms). Machine/contract definitions and user/deployment/environment assumptions remain trusted; ISA correspondence is tested, not proved. `lean/TypedTests/SoundnessAudit.lean` guards axiom lists and `Typed/Checker/Soundness/Prog.lean` proves accepted functions meet signatures conditional on callee contracts. Source inspection confirms proof structure; it does not independently recheck the full Lean project.

The linked optimization blog specifies llvm-mca RV64 cycles/call, six kernels, one run/model, clang15 -O3 baseline and clang23 tuned control, core/path dependence and narrowed input preconditions. U74 fix16_sadd 8→3 modeled cycles is 62.5% fewer cycles (~2.67x modeled speed), not a measured EPYC throughput improvement. Partial equivalence for finished runs must not be relabeled termination or total equivalence. Small supported-ISA proofs and certificate/report contracts are transferable patterns; native hardware proof support remains substantial work.

## Claim verification table

All key claims below have exactly one zero-based, verbatim HTML anchor in the JSON. Code-derived findings above are separate from source claims so a page quote is never used to warrant local behavior.

| Intake / claim | Verified source statement | Audit qualification |
| --- | --- | --- |
| intake-3820 / 0 | The patch moves lookup and copies into the device graph for ubatches up to eight tokens. | Requires pinned device-host buffer, 1..8 tokens, capacity, no CPU share/scales/rotation/trace/eval callback; no VRAM-resident-MoE benefit. |
| intake-3820 / 1 | The three cache ops are CUDA implementations, excluding HIP and MUSA. | Explicit preprocessor guard excludes HIP/MUSA, not merely missing test coverage. |
| intake-3820 / 2 | Cache fill copies missing experts from host memory into cache slots. | Host-offload cache fills; does not eliminate PCIe expert bytes. |
| intake-3820 / 3 | Small-cache prompt processing can regress because kernel-driven pinned-host copies are slower than uploads. | Author benchmark, not MI210 evidence. |
| intake-3821 / 0 | Upstream PLE changes from im2col plus matmul to one direct depthwise convolution. | Upstream baseline only: fdfabc802 default uses K shifted MUL terms and K−1 ADDs; im2col is env opt-in. |
| intake-3821 / 1 | Unsupported direct-convolution backends retain im2col plus matmul. | Frozen HIP direct depthwise support accepts F32 weights only; F16/BF16 weights need fallback or a port/cast. |
| intake-3821 / 2 | The author reports faster direct convolution on CUDA and Vulkan. | NVIDIA CUDA/Vulkan timings do not establish improvement over the champion shifted-sum path on MI210. |
| intake-3821 / 3 | The patch adds CPU BF16 depthwise-kernel acceptance and conversion. | Correct Stage-1 technique metadata: this diff adds BF16 to CPU and Metal, not Vulkan. |
| intake-3822 / 0 | RDNA2 Q4_K/Q5_K switch to MMQ from seven columns. | RDNA2 branch only. MI210 gfx90a is CDNA2: champion Q4_K MMVQ<=4, Q5_K<=3. |
| intake-3822 / 1 | Only RX 6600M was tested. | gfx1032, ROCm 6.4.4, gfx1030 build with HSA override. |
| intake-3822 / 2 | The author reports all 2883 MUL_MAT backend checks passed. | Author test report, not rerun here. |
| intake-3822 / 3 | Small 256-row K/V projections regress even though whole-model results improve. | Use both per-shape and model-level gates; threshold should not be generalized to all rows. |
| intake-3823 / 0 | NoCompiler offers machine-code memory safety and equivalence with Lean 4 soundness proofs. | Rust checker-accepted is not a Lean theorem; native Lean proof mode additionally trusts Lean compiler/runtime; contracts and deployment hypotheses remain. |
| intake-3823 / 1 | The verification support table covers RV64, AArch64 and Thumb-2, with Thumb equivalence partial for finished runs. | Original Stage-1 x86-64 and RISC-V target claim conflates analysis toolkit with proof ISA coverage. Proof backends RV64/AArch64/Armv7EM; no x86-64 or AMDGCN proof backend found. |
| intake-3823 / 2 | The README reports up to 62% fewer estimated cycles for proved-equivalent rewrites. | llvm-mca modeled cycles, not measured speed. U74 fix16_sadd 8→3 cycles is 62.5% fewer cycles and ~2.67x modeled speed, not 62% throughput gain. |
| intake-3823 / 3 | RISC-V semantics are tested against other implementations without a formal Sail-equivalence proof. | Soundness is relative to formal semantics; ISA/hardware correspondence is a separate assumption. |

## Derived-actionables ledger

All rows are proposed Stage-3 candidates; none creates or modifies handoffs/index rows. Inputs/controls and stop gates are prerequisites for any later empirical screen, not claims that screens ran.

### d04-A1 — Remove host synchronization from pinned-host MoE decode on MI210

Owner: experimental HIP/MoE-cache owner. Sources: intake-3820. Disposition: stage3_candidate.

**Gap:** Champion lacks custom cache ops and their async dependency/capture machinery; CPU-share mode is not covered.

**Smallest probe:** In experimental tree implement HIP assign/book state ops and mapped-host fill with wave64-safe reductions; run host-reference state/byte parity before a one-layer replay.

**Benefit:** Potentially lower hybrid decode latency; no full-VRAM or CPU-only uplift asserted.

**Cost:** High: internal-op plumbing, wave width/PTX replacement, pinned host address mapping, async capture/alias joins, sentinel -1 matmul support audit.

**Controls:** Freeze champion/candidate SHAs, model+expert-bank hashes, pinned load mode, cache budget, ubatch 1/2/4/8 and >8 fallback, CPU-share=0 and separate CPU-share control; compare to host callback and resident control. Archive all state/rows, skips/failures and raw timings.

**Gate:** Bitwise assign/fill/book parity including eviction, replay, host↔device transitions, biases/LoRA and zero slots before backend/unit tests; then paired held-out high/low-hit model runs. Stop on any correctness failure or a resolved latency regression; no production promotion.


### d04-A2 — Reduce actual shifted-sum PLE overhead on CPU and MI210

Owner: experimental Qwen4 PLE owner. Sources: intake-3821, intake-3679. Disposition: stage3_candidate.

**Gap:** Local graph never selects direct depthwise by default; HIP primitive F32-only, model filter type must be captured.

**Smallest probe:** Add an experimental guarded direct PLE candidate with cached F16/BF16→F32 filter conversion or typed HIP kernel; preserve shifted-sum and im2col controls.

**Benefit:** Fewer graph ops and intermediate bytes; upstream 9x+ per-op ratios are not a local estimate.

**Cost:** Medium: backend capability probe adaptation, type coverage, history/order parity, CPU reference.

**Controls:** Freeze model metadata K/dilation/hc_dim/type, state and tensors, ubatches 1/8/512/2048, multisequence and chunked prefill, CPU+HIP devices, cast accounting and raw outputs; held-out shapes and complete failure denominator.

**Gate:** Match the champion output policy before timing; assess rounding/FMA drift explicitly. Target backend tests before paired per-op plus whole-model runs. Stop on parity failure, or no material end-to-end benefit; no production edits.


### d04-A3 — Preserve architecture-specific crossover while checking shape dependence

Owner: experimental HIP quant dispatch owner. Sources: intake-3822. Disposition: stage3_candidate.

**Gap:** RDNA2 threshold missing; CDNA2 already has different local cutoffs.

**Smallest probe:** Use an isolated RDNA2-gated threshold candidate and route-decision fixture for gfx1032/gfx90a; no MI210 threshold replacement.

**Benefit:** Potential RDNA2 7–8-column gain; zero direct gfx90a rule change.

**Cost:** Low code cost, bounded RDNA2 hardware measurement cost; no RDNA2 hardware run performed here.

**Controls:** Pinned builds, Q4_K/Q5_K with Q8_0 control, widths 1..9, 256-row and larger matrices, output parity and route receipts. Current gfx90a default and Q4_MF opt-in recorded separately; held-out models and invalid/failed runs included.

**Gate:** First prove dispatch unchanged for gfx90a. Then microbench parity, targeted MUL_MAT, paired model decode on actual RDNA2 if that hardware is allocated. Stop a candidate at failed gate; keep small-row regressions visible.


### d04-A4 — Separate proof acceptance from performance acceptance for tiny rewrite experiments

Owner: kernel correctness/tooling owner. Sources: intake-3823. Disposition: stage3_candidate.

**Gap:** No x86-64/AMDGCN proof backend; existing source offers supported-ISA examples and reusable certificate/report design.

**Smallest probe:** Review one existing RV64 integer rewrite and its original/candidate bytes, theorem preconditions, proof mode and modeled-cycle record; produce a concrete x86/AMDGCN port-cost inventory before selecting any new proof primitive.

**Benefit:** Better rejection of wrong/narrowed rewrites; no EPYC or MI210 runtime speedup claimed.

**Cost:** Low for certificate audit; high for native x86-64 or AMDGCN decoder/semantics/lowering/soundness port, especially GPU concurrency and floating point.

**Controls:** Pin 5088f56 full SHA, original/candidate bytes and theorem/report, kernel-only versus native trust, rejected/assumed hypotheses and modeled versus hardware evidence. No claim that modeled gains meet hardware gate.

**Gate:** Stage-3 review decides scope after cost inventory. A supported-ISA sample must retain every precondition; backend implementation is costed work, never dismissed merely as unsupported.

## Dive-surfaced sources

These are observed links, not newly filed intake entries; companion papers and prerequisite PRs remain unaudited unless explicitly marked locally read.

- [https://github.com/ggml-org/llama.cpp/pull/33000](https://github.com/ggml-org/llama.cpp/pull/33000) — intake-3820: Internal-op prerequisite named by PR; not separately audited.
- [https://github.com/ggml-org/llama.cpp/pull/33600](https://github.com/ggml-org/llama.cpp/pull/33600) — intake-3820: Internal-op prerequisite named by PR; not separately audited.
- [https://github.com/ggml-org/llama.cpp/pull/33618](https://github.com/ggml-org/llama.cpp/pull/33618) — intake-3820: Negative expert-ID skip semantics needed for hit/miss two-pass port; not separately audited.
- [https://github.com/ggml-org/llama.cpp/pull/32076](https://github.com/ggml-org/llama.cpp/pull/32076) — intake-3820: CPU-share in-graph follow-on; distinct from audited no-CPU-share path.
- [https://github.com/ggml-org/llama.cpp/pull/33380](https://github.com/ggml-org/llama.cpp/pull/33380) — intake-3821: Upstream PLE layout/im2col baseline; reference found in frozen code.
- [https://github.com/ggml-org/llama.cpp/pull/33791](https://github.com/ggml-org/llama.cpp/pull/33791) — intake-3821: Existing intake-3679; reconcile default-only im2col exclusion, do not mint duplicate.
- [https://github.com/h5i-dev/NoCompiler/blob/5088f563949277cefa7871c54213b48534fc2466/docs/trust.md](https://github.com/h5i-dev/NoCompiler/blob/5088f563949277cefa7871c54213b48534fc2466/docs/trust.md) — intake-3823: Read locally: native/compiler trust and kernel-only distinction.
- [https://github.com/h5i-dev/NoCompiler/blob/5088f563949277cefa7871c54213b48534fc2466/docs/blog/ai-optimize-beyond-o3.md](https://github.com/h5i-dev/NoCompiler/blob/5088f563949277cefa7871c54213b48534fc2466/docs/blog/ai-optimize-beyond-o3.md) — intake-3823: Read locally: llvm-mca methodology and precondition caveats.
- [https://nocompiler.dev/paper/nocompiler-memory-paper.pdf](https://nocompiler.dev/paper/nocompiler-memory-paper.pdf) — intake-3823: README companion memory-safety preprint, discovered but not fetched.
- [https://nocompiler.dev/paper/nocompiler-equivalence-paper.pdf](https://nocompiler.dev/paper/nocompiler-equivalence-paper.pdf) — intake-3823: README companion equivalence preprint, discovered but not fetched.

## Artifact audit

Artifact audit: clean

16/16 anchor quotes passed exact Python substring checks before saving. Claim indices are contiguous and one-to-one; every source_revision equals manifest effective_url exactly; no anchor_mark is emitted. Supplied diff and text hashes, code pins and overlap data are recorded in the JSON/evidence files. No local speed, full Lean proof validation, HIP build success or production deployment is asserted. Only the requested report is written in the lane; JSON and audit evidence are under the supplied temporary dive directory. No handoff/index or intake entry was mutated. No git stash, commit or push was run.

Next: Stage-3 integrator reviews d04-A1–A4 and the surfaced-source list before any handoff filing.
