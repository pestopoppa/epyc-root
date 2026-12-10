# Stage-2b Wave-2 w2a — ROCm DPP and MoE PRs

Lane head: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969`. Frozen champion: `fdfabc802` (read-only `git show`, `/mnt/raid0/llm/llama.cpp`). Date: 2026-12-10. Scope: intake-3852..3855; combined Stage-1+2 artifacts only. No kernel changes, builds, GPU runs, handoff/index updates or performance reproduction.

## Findings

The immediately transferable component is a guarded DPP float-max reduction, with semantic and gfx90a hazard gates. The correctness prerequisite for later CPU/GPU overlap is full negative-ID skip handling, including local champion kernels. A single-graph MoE cache is a distinct implementation gap: CPU share exists today, but the reviewed new backend API returns null on HIP. Whole-layer vLLM fusion is feasible only as a redesigned gfx90a implementation; the supplied gfx942 FP8 port cannot run unchanged. These are build costs and constraints, not out-of-scope verdicts.

## Hardware Principles — MI210 / Zen5

| Principle | MI210: gfx90a / CDNA2 / wave64 | Zen5 EPYC | Champion comparison / implication |
|---|---|---|---|
| Resources | 64 KB LDS, 64 GB HBM2e, 104 CUs; no native FP8 MFMA | AVX-512, 12 × 32 MiB L3 / NPS4 (lane hardware baseline); CPU-cache/DRAM placement governs expert service | gfx942 six-token GEMV tiling fits the same LDS ceiling, but occupancy, CTA residency, arithmetic and weight layouts still require redesign. |
| Numeric primitives | DPP quad/row operations are a plausible max implementation; BF16/FP16 MFMA is the alternative arithmetic family | AVX-512 CPU expert paths are a separate execution backend | gfx942 still emits native FP8 MFMA and FP8 conversion. Equal LDS and wave size do not remove that ISA mismatch. |
| Result ownership | Logical width32 groups within wave64 must remain separate; width64 max must reach every caller lane | CPU skipped slots define a zero-row reference | Champion common.cuh max uses XOR-shuffles; sum/prefix already use DPP. Never copy a last-lane-only reduction into an all-lane helper. |
| Synchronization | Persistent CTA dependencies need a residency/liveness proof; mapped-host completion needs system visibility | CPU worker must see requests/results in order and exit on cancellation | Champion cache currently synchronizes selected IDs with host; PR32076 supplies a protocol but disables its CUDA implementation for HIP. |
| Memory economics | Source private copies cost 170.11 GiB/rank at TP4, exceeding one MI210 | CPU share trades expert compute time against upload latency, not merely memory-read bandwidth | Reuse current CPU-share maps/carry; model CPU service + PCIe + synchronization cost. No MI325X speedup transfer. |
| Measurement era | No GPU experiment performed | DDR5-5600 interleaved era required for any future CPU A/B; preserve fixed slice / NUMA placement | No old CPU-bandwidth timing used to predict this port. |

MI210 capacity/CU/bandwidth corroboration: [AMD MI210 acceptance guide](https://instinct.docs.amd.com/projects/system-acceptance/en/latest/gpus/mi210.html). Other architectural constraints are the supplied hardware baseline; source-specific resource requirements come from PR60731 and its diff.

## Exact DPP instruction audit

- `wave_reduce_ds`: six XOR stages at distances 1,2,4,8,16,32 using `__builtin_amdgcn_ds_bpermute`. This is a separate implementation, not the DPP tree.
- Generic `wave_reduce` on `__GFX9__`: `quad_perm:[1,0,3,2]` (0xb1), `quad_perm:[2,3,0,1]` (0x4e), `row_half_mirror` (0x141), `row_mirror` (0x140), `row_bcast:15` (0x142), `row_bcast:31` (0x143), followed by logical last-lane shuffle when broadcast is enabled.
- Runtime `multithread_reduce(64)` uses 0x124 and 0x128: **row_ror:4 and row_ror:8**, not row_shr. The specialized float-max asm has quad permutations, half-mirror, mirror, both row rotations, then both row broadcasts: **eight max-DPP steps** for width64. Width32 uses `row_mask:0xa` for row_bcast:15, then lane31 broadcast. Width64 uses lane63 broadcast.
- Each fused step is `s_nop 1` then `v_max_f32 %0, %0, %0 <DPP modifier> bound_ctrl:1` on gfx9. `multithread_reduce_max_dpp<64,true>` still ends with a shuffle, so a complete no-DS ISA claim is unverified. The header does not prove which form the compiler emits at our callers.
- Champion `common.cuh:543-550` is `fmaxf(x, __shfl_xor_sync(...))`, descending offsets width/2 to 1. Sum at :437-479 is already DPP and explicitly adds `s_nop 2` on gfx90a for a preceding VOP3P DLOPS producer. The max port must preserve that three-wait producer constraint as well as inter-step waits.
- Correct d01-a1: finite mathematical max is not universal byte equivalence. `aiter::Max` uses `(u > t) ? u : t`, while champion uses `fmaxf`; NaNs, signed zero, all-negative input, padding and lane ownership require conformance. Zero fill is not a valid general max identity. Do not prune source rotations or change masks based on superficial redundancy.

## Champion MoE applicability audit

| Surface at fdfabc802 | Evidence | Consequence |
|---|---|---|
| ADD_ID | `add-id.cu:22-25` builds/dereferences expert row directly, without negative-ID copy-src0 guard. | Concrete missing semantic contract. |
| Generic MMVQ | `mmvq.cu:1454,2007` reads IDs into unsigned expert indices. | PR33618 zero-before-read guards are meaningful. |
| Local HIP MMVQ | `mmvq.cu:2763` Q4_K and `:3716` Q8 direct expert-index paths lack the guard in inspected code; other compact paths have separate expert_id<0 checks. | Upstream patch cannot certify all champion-specific paths; enumerate dispatch variants. |
| MMID compaction | `mmid.cu:61-63` counts IDs less than expert in `nex_prev`; blocks own real experts. | Audit negative-slot ownership, valid gather indices and zero writes in staged/global/inverse helpers. |
| Existing CPU share | `llama-moe-cache.cpp:348-350,387-388,834-851` has CPU maps, zero slots, fixed-point share/carry; `:725-742` protects CPU placement when backend would offload it. | Do not create a second CPU-share implementation or assume the scheduler always keeps host experts on CPU. |
| Current host rendezvous | `llama-moe-cache.cpp:826-827` calls tensor_get_async then backend_synchronize before planning misses. | The operational gain sought by PR32076 is removal of this per-layer rendezvous. |
| New protocol absent | No `moe-cpu-misses` files/API found in frozen champion; supplied PR32076 defines availability only outside HIP/MUSA, otherwise get_api returns nullptr. | Build compatibility is not operational HIP support. Port protocol primitives, keep fallback; PR33618 alone cannot enable it. |

PR33618 covers MMVQ/MMVF, few-row MMQ, MMQ/MMF helper ownership, sorted fallback, scales and ADD_ID. Its tests poison outputs with NaN and include all-skipped, BF16, multi-token, shared-expert and fused cases. This is stronger evidence of the intended contract than positive-ID smoke, but the author explicitly did not compile HIP. PR32076 additionally has CUDA PTX timer/prefetch, mapped-host cache reads, polling/timeouts and a 32-lane victim-reduction assumption; a wave64 port needs explicit masks, subgroups and memory-order validation.

## Claim verification

### intake-3852 — [ROCm][Perf][DSv4.1] Mono decode on MI300X and MI325X (gfx942)

Source: [https://github.com/vllm-project/vllm/pull/60731](https://github.com/vllm-project/vllm/pull/60731). Verdict: **adopt_patterns**. Read depth: PARTIAL.

| # | Claim | Verification |
|---|---|---|
| 0 | The PR ports DeepSeek-V4.1-Flash mono decode to gfx942 and states that a standard decoder layer runs as 2 kernels instead of 32. | CONFIRMED as a source statement; exact quote in JSON anchor 0. |
| 1 | The gfx942 path is limited to TP4 and decode steps of at most 42 rows; its 64 KB LDS reduces each GEMV pass to 6 tokens. | CONFIRMED as a source statement; exact quote in JSON anchor 1. |
| 2 | Despite lacking scaled FP4/FP8 MFMA, gfx942 uses FNUZ FP8 and private weight copies costing 170.11 GiB per rank at TP4. | CONFIRMED as a source statement; exact quote in JSON anchor 2. |
| 3 | For MI325X TP4 with five DSpark drafts, the author reports a 115 us standard layer versus 320 us and a 7.2 ms one-request decode period versus 17.9 ms. | CONFIRMED as a source statement; exact quote in JSON anchor 3. |

2026-12-10: 64 KB LDS compatibility does not imply gfx90a compatibility. No-scaled-FP8 is not no-FP8: the gfx942 substitute still uses native unscaled FP8 MFMA. Preserve bounded fusion patterns; do not port the entire TP4 FP8 layout unchanged.

Read depth PARTIAL: PR overview, limits, validation and selected review passages; diff sections mono/common/{arch,gfx942}, mono_decode, weights942 and affected stage/runner dispatch were inspected. Not all unrelated conversation, tests, or the 9600-line diff were read. Against fdfabc802, common.cuh max remains shuffle-based while sum and prefix already have DPP. Existing dsv4-hc, qwen4-hc-mfma-w39, gdn-sublayer and qwen4-tail-fuse are separate graph-local fusions, not this vLLM layer. MI210/gfx90a CDNA2 has wave64 and 64 KB LDS but no FP8 MFMA: gfx942.py explicitly emits mfma_f32_16x16x32_fp8_fp8 and cvt_pk_f32_fp8. GFX942 is selected by architecture name, other targets use the gfx950 branch; changing the guard is insufficient. A gfx90a implementation needs new BF16/FP16 or quantized primitives, weight/scale layout work, retiled resource accounting, persistent synchronization and exact boundary fallbacks. At stated TP4 footprint, 170.11 GiB/rank cannot fit a 64 GB MI210; this is a constraint on this layout/model, not a dismissal of fusion. No extrapolated speedup or runtime coverage claim.

Reported results:
- Author report: MI325X TP4, DSpark five drafts, AgentX concurrency 1, one 3600 s fresh-server run per arm: P50 interactivity 216.85 -> 503.53 tokens/s/user; total per-GPU throughput 4024 -> 6546 tokens/s. Not an MI210 or champion comparison.
- Concurrency 2/4/8 comparisons use published older-nightly InferenceX baselines rather than contemporaneous main; do not treat as controlled champion A/B.
- GSM8K 5-shot greedy, 1319 questions, concurrency 7 pooled source comparison: p=0.49; no independent reproduction performed.

### intake-3853 — ROCm/aiter hip_reduce.h: DS and DPP wave reductions at 3b82abe81ae36b2cfefcf5a8280e2edc15bbf047

Source: [https://raw.githubusercontent.com/ROCm/aiter/3b82abe81ae36b2cfefcf5a8280e2edc15bbf047/csrc/include/hip_reduce.h](https://raw.githubusercontent.com/ROCm/aiter/3b82abe81ae36b2cfefcf5a8280e2edc15bbf047/csrc/include/hip_reduce.h). Verdict: **adopt_component**. Read depth: FULL.

| # | Claim | Verification |
|---|---|---|
| 0 | wave_reduce_ds performs six XOR-lane stages using __builtin_amdgcn_ds_bpermute. | CONFIRMED as a source statement; exact quote in JSON anchor 0. |
| 1 | The generic gfx9 wave_reduce uses DPP quad permutations, row mirrors and row broadcasts, then optionally shuffles the last logical lane to all lanes. | CONFIRMED as a source statement; exact quote in JSON anchor 1. |
| 2 | The specialized float max path fuses v_max_f32 with a DPP modifier and inserts gfx9 wait states in one asm chain. | CONFIRMED as a source statement; exact quote in JSON anchor 2. |
| 3 | The fused width-64 max chain extends the 16-lane chain with row rotations by 4 and 8, then row_bcast:15 and row_bcast:31. | CONFIRMED as a source statement; exact quote in JSON anchor 3. |

2026-12-10: Settles a concrete DPP implementation, not performance or universal bit-exactness. row_shr is not the selected max tree. Retain the rotations, all-lane broadcast, architecture guards, and gfx90a producer wait hazard; correct d01-a1's blanket exact/order-independent claim.

FULL extracted header read. No compilation, disassembly or GPU execution. Generic wave_reduce is not wave_reduce_ds and not multithread_reduce_max_dpp. Runtime multithread_reduce(64) uses 0x124/0x128 (row_ror:4/8, not row_shr); specialized float max also retains these rotations after row_mirror. The specialized wave64 float path has eight fused max-DPP steps, each preceded by s_nop 1 on __GFX9__, plus optional __shfl broadcast of lane 63. Width32 uses row_mask 0xa and logical lane31; width64 uses all row masks and lane63. A final __shfl can lower to DS, so do not claim zero ds_bpermute for the complete function without ISA. Champion common.cuh:543-550 uses fmaxf and descending XOR shuffle offsets; :437-479 already specializes sum with DPP and warns that gfx90a after VOP3P DLOPS needs s_nop 2 (three wait states), not the ordinary two. Preserve that input producer hazard in a max specialization. aiter::Max uses (u > t) ? u : t, which is not an unconditional substitute for fmaxf on NaNs. Test signed zero, negative-only inputs, infinities, inactive/padded lanes, and NaNs; quantize amax is nonnegative but fattn/topk are not. Finite-value mathematical max alone does not establish byte parity for the generic common helper.

Reported results:
- None; source-code mechanism only.

### intake-3854 — CUDA: skip the slots with id -1 in MUL_MAT_ID and ADD_ID (llama.cpp PR #33618)

Source: [https://github.com/ggml-org/llama.cpp/pull/33618](https://github.com/ggml-org/llama.cpp/pull/33618). Verdict: **adopt_component**. Read depth: PARTIAL.

| # | Claim | Verification |
|---|---|---|
| 0 | An ID of -1 skips a MUL_MAT_ID slot and requires a zero result row; the PR implements the CUDA paths and removes the test exclusion. | CONFIRMED as a source statement; exact quote in JSON anchor 0. |
| 1 | ADD_ID skips a negative expert by copying src0, and the change adds no kernel launch. | CONFIRMED as a source statement; exact quote in JSON anchor 1. |
| 2 | The negative-ID test cases prefill results with NaN to expose unwritten rows. | CONFIRMED as a source statement; exact quote in JSON anchor 2. |
| 3 | The author did not compile the change for HIP or MUSA, although removal of the test exclusion also affects ROCm and MUSA. | CONFIRMED as a source statement; exact quote in JSON anchor 3. |

2026-12-10: The functionality is merged upstream (Dec 6 per extract) but not established in the frozen champion. Do not equate CUDA test exclusion removal with HIP correctness; extend the contract to champion-specific Q4_K/Q8 paths.

PARTIAL: PR overview/testing and selected integration comments; diff path inventory and ADD_ID, MMVQ, MMVF, MMID, quantize and test changes inspected, not every arithmetic refactor or downstream cross-reference. fdfabc802 ADD_ID constructs src1_row with i11 without a negative guard (:22-25). Generic MMVQ :1454 and :2007 treat selected IDs as unsigned; HIP-specialized Q4_K path :2763 and Q8 path :3716 also index without a negative-ID return in the inspected regions. Existing expert_id<0 guards in compact kernels do not establish the full operator contract. MMID :61-63 includes negative IDs in nex_prev but creates blocks for actual experts, so skipped-slot ownership must be audited for staged/global mappings and inverse/tile variants. This CUDA PR touches shared CUDA/HIP implementation but is not a tested HIP fix and does not cover local champion-specific fast paths automatically. CPU-share maps already exist in llama-moe-cache.cpp; preserve CPU zero slots while enabling skipped GPU slots. Requires semantic forward-port into a new experimental version, not a production edit.

Reported results:
- Author CUDA tests: full test-backend-ops on RTX PRO 6000; selected MUL_MAT_ID/ADD_ID/fusion tests on DGX Spark GB10. No HIP validation.
- Author llama-bench: Qwen3.5-35B-A3B Q8_0, RTX PRO 6000, ngl99, mean five interleaved rounds. tg128 269.9 -> 269.5 tokens/s; pp512 13096.5 -> 13169.1 tokens/s. Correctness change, no established MI210 speed gain.

### intake-3855 — llama_moe_cache: run everything without syncs (llama.cpp PR #32076)

Source: [https://github.com/ggml-org/llama.cpp/pull/32076](https://github.com/ggml-org/llama.cpp/pull/32076). Verdict: **worth_investigating**. Read depth: PARTIAL.

| # | Claim | Verification |
|---|---|---|
| 0 | The proposed MoE-cache architecture uses GGML_OP_CUSTOM for signalling between host and GPU. | CONFIRMED as a source statement; exact quote in JSON anchor 0. |
| 1 | The author estimates about 10% improvement on CUDA/Linux and predicts larger gains on Vulkan or Windows. | CONFIRMED as a source statement; exact quote in JSON anchor 1. |
| 2 | The revised API is versioned; a backend version mismatch returns NULL and falls back to the split path. | CONFIRMED as a source statement; exact quote in JSON anchor 2. |
| 3 | A contributor reports 53% performance improvement with CPU share 0.5 and a 4 GB cache. | CONFIRMED as a source statement; exact quote in JSON anchor 3. |

2026-12-10: HIP build compatibility is not HIP operational support. Existing CPU-share support does not mean this graph protocol is integrated. Preserve versioned fallback; 10% and 53% are source reports, not a controlled MI210 comparison.

PARTIAL: PR overview, versioned-API review discussion, CI-fix commit summary and CPU-share result comment; diff docs, backend gating/API, mapped publish/merge, device LRU/32-lane victim reduction and cache integration sections inspected. Not all external conversation references, full CPU worker code or tests read. Supplied snapshot says Open. Critical difference: moe-cpu-misses.cu defines GGML_CUDA_MOE_CPU_MISSES_AVAILABLE only when neither GGML_USE_HIP nor GGML_USE_MUSA; get_api returns nullptr otherwise. HIP CI compilation fixes in the conversation do not turn this implementation on. Raw CUDA PTX globaltimer/prefetch, mapped host visibility, __ldcv, polling/timeouts and 32-lane ballot/victim assumptions need HIP/wave64 replacements and liveness tests. Champion already has cpu_share, fixed-point carry, host CPU maps/zero slots and an explicit tensor_get_async + synchronize at llama-moe-cache.cpp:826-827; no moe-cpu-misses API/files were found at fdfabc802. The distinct opportunity is removing per-layer host rendezvous, not adding CPU share from scratch. PR33618 is a semantic prerequisite for a general two-pass path, not sufficient for a HIP single-graph port.

Reported results:
- Author approximate 10% CUDA/Linux improvement: no complete workload, sample count or timing denominators in the overview.
- Contributor gaugarg-nv comment: CPU share 0.5, 4 GB cache, 53% improvement; insufficient evidence for transfer to MI210/Zen5.
- Vulkan/Windows large gain is a prediction, not a measured result.

## Derived-actionables ledger

Stage-2 proposals only; no task checkbox or handoff was created. Immediate candidates remain proposals for Stage 3; monitor rows require their stated trigger. The inspected opportunity scope is these four sources plus named champion consumers, not an exhaustive kernel or upstream audit.

### w2a-a1 — proposed — INF-82

Sources: intake-3853, intake-3815.

Refine existing d01-a1 DPP-max proposal: inspect actual gfx90a ISA at quantize.cu:116/229, topk-moe and fattn-vec, then port guarded width32/64 max-DPP with correct all-lane broadcast, eight-step source chain and producer hazard handling; do not duplicate the task.

Decision changed: Whether a common-helper max specialization merits activation for the Wave40 champion successor.

Gate: Experimental tree only. Freeze fdfabc802 baseline, compiler/toolchain, shape/width and input manifest. Save per-input raw output and ISA for baseline/candidate, including negative-only, +/-0, infinities, NaNs, subwarp padding and DLOPS producers; account for every mismatch/invalid case. Hold out input seeds and at least one consumer shape. Microbenchmark paired timings only after semantic gate, with a predeclared minimum gain exceeding timing error; stop immediately on semantic/hazard failure or on no hot-path instruction reduction. Broader model A/B only after the op gate.

### w2a-a2 — proposed — INF-82

Sources: intake-3854, intake-3820.

Forward-port the negative expert-ID contract into an experimental branch, including local HIP Q4_K/Q8 MMVQ variants, ADD_ID, MMVF, MMQ/few-row, MMID staged/global compaction, scale/fusion and sorted fallback; keep each feature and its tests together.

Decision changed: Whether skipped GPU expert slots are safe enough to enable future two-pass CPU/GPU miss overlap.

Gate: Freeze champion/source revisions and backend/type/batch manifest; NaN-prefill destination and compare CPU contract per case (zero MUL_MAT_ID row, src0 ADD_ID row). Include all skipped/mixed IDs, 1/multi-token and fallback shapes, biases/scales/shared experts. Record raw results and full pass/fail/unsupported denominators; hold out batch/type combinations. Stop on any wrong or unwritten row, out-of-bounds or HIP compile failure. Run targeted HIP backend tests after smoke; no end-to-end speed claim from correctness alone.

### w2a-a3 — proposed — INF-82

Sources: intake-3855, intake-3820.

Prepare a minimal HIP mapped-host publish/complete litmus and fallback design before porting the single-graph MoE path; reuse existing CPU-share maps/carry and keep the baseline split path. Resolve wave64 masks, timer, fence/cache visibility and worker cancellation.

Decision changed: Whether a bounded HIP single-graph implementation can replace per-layer synchronized lookup safely.

Gate: Experimental HIP harness only; frozen request manifest and known current split-path baseline, raw per-request sequence/output/status records, bounded timeout and poison/error injection. Include cache hit/miss/full, pinned/unmapped memory and unsupported-API fallback; account for completed/timed-out/invalid/aborted requests. Hold out replay ordering. Stop on stale read, incomplete request, deadlock, mapping failure or timeout corruption. CPU benchmarks require the approved memory-era preflight and fixed CPU slice; no compute performed in this dive. Full MoE port only after handshake and negative-ID gates pass.

### w2a-a4 — proposed — INF-82

Sources: intake-3852.

Reuse architecture/shape/all-rank fallback and resource-ledger patterns for the next gfx90a fusion candidate; inventory existing dsv4-hc, qwen4-hc and tail fusions first. Estimate BF16/FP16 or quantized replacement primitives and weight-copy bytes before choosing a whole-layer design.

Decision changed: Whether another local fusion boundary offers a measurable launch/traffic saving within 64 KB LDS and the existing model layout.

Gate: Static kernel/shape inventory first, no performance claim. Any later candidate freezes graph shapes and champion reference, emits exact per-boundary outputs, counts failures and fallback coverage, and reserves held-out shapes. Gate register/LDS feasibility and parity before paired microbench; stop if resource or semantics fail.

### w2a-a5 — monitor — INF-82

Sources: intake-3852, intake-3855.

Keep full TP4 FP8 mono-layer reproduction and complete single-graph MoE port conditional, with no active checkbox.

Trigger: Whole-layer reproduction needs a costed gfx90a arithmetic/layout plan that fits target weights and an op-level winning fusion. Full MoE port needs successful negative-ID and HIP host/device visibility gates. Neither trigger was executed by this audit.

## Surfaced sources

Recommendations below are follow-up source choices; only the four assigned entries are dive-verified.

- [https://github.com/vllm-project/vllm/pull/60397](https://github.com/vllm-project/vllm/pull/60397): Parent gfx950 mono decode implementation referenced by PR60731. Dive before a full layer-fusion design to recover persistent CTA/synchronization and arithmetic assumptions. (not_audited).
- [https://github.com/vllm-project/vllm/pull/62131](https://github.com/vllm-project/vllm/pull/62131): DSpark draft-layer mono follow-on referenced by PR60731. Dive if the candidate includes draft FFN fusion; separate from generic DPP work. (not_audited).
- [https://github.com/ggml-org/llama.cpp/pull/26631](https://github.com/ggml-org/llama.cpp/pull/26631): Original negative-ID semantics cited by PR33618. Read when specifying exact cross-backend skipped-slot conformance. (not_audited).
- [https://github.com/ggml-org/llama.cpp/pull/33963](https://github.com/ggml-org/llama.cpp/pull/33963): Merged in-graph cache lookup/fill follow-on mentioned in PR33618 extract. Prioritize a follow-up dive alongside still-open PR32076 before implementing the cache protocol. (not_audited).
- [https://github.com/ggml-org/llama.cpp/pull/32095](https://github.com/ggml-org/llama.cpp/pull/32095): Earlier closed negative-ID change linked in PR32076. Historical comparison only; PR33618 is the current audited contract. (not_audited).
- [https://instinct.docs.amd.com/projects/system-acceptance/en/latest/gpus/mi210.html](https://instinct.docs.amd.com/projects/system-acceptance/en/latest/gpus/mi210.html): Official corroboration of MI210 104 CUs, 64 GB HBM2e and up to 1.6 TB/s. Hardware reference, not a new performance intake. (web_primary_reference).

## Artifact audit

All 16 claim anchors are checked with `quote in txt`, consecutive indices, normalized quote SHA-256 and exact manifest effective URLs. No `anchor_mark` is included. Source snapshots are immutable local evidence; mutable PR URLs are backed by the supplied manifest snapshot hashes, not asserted to be live head commits. Selected source bodies and diffs were read directly; read-depth limitations are recorded above. No source result is relabelled as a local measurement. No production changes, commit or push.

Input SHA-256 inventory:

- `intake-3852.txt`: `a6ece81a187be5b570f7bd31e29ded3372d13750d9331d91f1e82938291ea354`; raw snapshot `79b216d7be104d8fb3c7c4704fab0a7bb6ef4d8a9e8f8f01b8e6c89c3c57a1f4`.
- `intake-3853.txt`: `f3edd06cd75deb9eb38938a339d4d83d124d5ba44c06b229372fca9a251b9bce`; raw snapshot `2c0e77cd04158a137e1137287a2544ae3b29d9a2bafa8efd258d2a280bdc84d8`.
- `intake-3854.txt`: `d1f6bd4b6c9b46fda3e4c6eb170378ee8b339e9ee48bd3d33d8416273fcdba24`; raw snapshot `9cbeec5e6b23c9fe378a36a364d0fdc3aa2cd4e5907a8708eee4069855fe97e4`.
- `intake-3855.txt`: `bfc93c8e17a24fe1529c0ae40d12e28e18eda5317380078dbda436209a8dc588`; raw snapshot `778c03288f16457a551abdbdd53790a63d7fbc8ade1f2dc78c091ab6a0175e81`.
- `vllm-pr60731.diff`: `6eafcf389b426c12f85d992eda7a8fad09edeb15007f23c22f30c1ec4275306a`.
- `pr-33618.diff`: `3b9769b9906f3aff688e75048dcc867e406df90fadec283f15774b9b763c6cc3`.
- `pr-32076.diff`: `b986463c39746b9bdefd82aa944ea782331ca8dae845427f35504d4b12794e05`.

Artifact audit: clean

Next: intake owning session — review w2a proposals alongside Wave-2 siblings before Stage-3 filing.
