# D01 — llama.cpp Qwen4/HIP PR and issue cluster

Lane: `5f735f71884b8264fe1e19ae07d430ff69336808`. Read-only local llama.cpp: `32a68f07aa52a7ece99bcccd365119071bb7feea` (production-consolidated-v11). Research date: 2026-12-07.

Artifact audit: clean

Seven entries read in full: retained extracted text, structured bodies/comments, metadata and every supplied diff. All 21 literal TXT quotes passed `build_verified_anchor` against retained raw HTML; no exception bypass and no invented anchor mark. JSON contains full anchors, source receipts and SHA-256 manifest. One read-only second-reader agent audited #33868/#33751. External source instructions were not executed. No local kernel writes, builds, inference, commits, pushes or handoff changes. Snapshot claims are distinguished from local code facts and hardware inferences.

## Local implementation audit

`git log -n 5` at `32a68f07aa52a7ece99bcccd365119071bb7feea`:
- `32a68f07a merge: unify frozen S1 GPU (C27-r20-GPU 48b191b4c) + S2 CPU (C27-r7-cpu-final d8e3ccea4) for production-consolidated-v11`
- `d8e3ccea4 cpu(wave28): query-tiled sparse prefill FA + safe QSA mask elision for Q38FN long-ctx`
- `48b191b4c ggml-hip: Waves 35A+35B gv7 AGPR-pin/mask-prefetch + asymmetric K=Q8_0/V=Q4_0 (C27-r20)`
- `d181ea6f2 kv-cache: add opt-in LLAMA_KV_HEAD_MAJOR=1 per-head contiguous KV layout (Wave 34 / RF6-E)`
- `3d9acf320 ggml-hip: C27-r19 Waves 32A+32B+33 (AITER I8gemm+BpreShuffle cache, vec FA Q8->F16/BF16, RF7 WG1=1 long-ctx)`

| Requested mechanism | Local source result | Evidence |
|---|---|---|
| fused `dsv4_hc_post<false,true>` | ABSENT | `ggml/src/ggml-cuda/dsv4-hc.cu:140,257,285`: non-template post kernel, only ctx/dst interface; no sigmoid gate arguments. Generic `hc-fuse.*` exists but does not establish this graph matcher. |
| DPP `warp_prefix_inclusive_sum` | ABSENT | `common.cuh:552` uses shuffle-up loop; float2/half2 overloads also shuffle. Upstream merged Dec 6 does not mean present in frozen production. |
| uint4 BF16 MMVF | PARTIAL / equivalent subset present | `mmvf.cu:44–60` CDNA2 M=1 BF16 expansion via uint4 and bit shifts, plus pair variant :122. :884–909 dense unbatched, no-IDs/no-fusion fast path. Generic ID float fusion still requires one token (`ggml-cuda.cu:2152`). CDNA F32/BF16 limit defaults to8 (`mmvf.cu:1000–1084`), not proposed 6-ID/3-dense policy. |
| `hc_*` Q8_0 quantizer floor | ABSENT | Full `src/llama-quant.cpp` search: no QWEN4EXP clause or hc_/ssm_beta/ssm_alpha/ple_conv1d family guards. Actual GGUF types not inspected. |

This pins source contents, not a running executable or kernel-store identity. The local tree had preexisting untracked `.gitnexusignore`, `coordination/`, and `tools/math-tools/`; they were untouched.

## Which Qwen operations reach the prefix helper on MI210?

All direct CUDA/HIP call sites were searched. F32 `CUMSUM` calls the float helper in `cumsum.cu:146,157` (data scan and warp-total scan, physical wave64); enclosing kernel retains LDS and barriers. Qwen4 (`qwen4exp.cpp:1252`), Qwen3.8-family graphs (`qwen35moe.cpp:489`, `qwen3next.cpp:517`, plus dense qwen35) use shared recurrent-attention builders. `delta-net-base.cpp:125` emits CUMSUM of contiguous transposed decay gates only in the decomposed multi-token chunking path. `:461–482` selects it when multi-token fused chunking is disabled; single-token autoregressive and fused GATED_DELTA_NET paths do not call this helper. Replay/keep-state paths can go straight to GDN (`:787–844`), so CUMSUM is conditional, not universal decode work. GPU sampler CDF construction (`llama-sampler.cpp:1173,1487`) can also emit CUMSUM if that sampler graph is GPU placed.

MoE `MUL_MAT_ID` compact expert-pair builders call `warp_prefix_inclusive_sum<uint32_t,64>` at `mmid.cu:443,547`, conditional on compact-WPR eligibility/configuration. These are integer scans and do NOT take #32867 float DPP specialization. Ordinary mm_ids_helper also contains its own shuffle compaction logic. `gated_delta_net.cu` has no direct prefix-helper call. These are static reachable paths; no live dispatch frequency is asserted.

## Claim verification and hardware implications

### intake-3628 — cuda : fuse 3-op SIGMOID -> SCALE -> DSV4_HC_POST for qwen4exp

Source: [https://github.com/ggml-org/llama.cpp/pull/33707](https://github.com/ggml-org/llama.cpp/pull/33707); state `MERGED`; head `a2c30a14975e7d2346fd6136b13446aa10cadbca`; merged `2026-12-06T19:32:16Z`. FULL / dive-verified means adjudicated source evidence, including overturned interpretations; it does not mean every initial claim is true.

- C0: **CONFIRMED** — The patch recognizes the missing three-node sigmoid/scale/HC-post graph and removes 160 launches per Qwen4 decode token. Body and diff agree; graph edge, F32 type, zero scale-bias and memory-overlap guards remain necessary. Anchor intake-3628/C0 in JSON.
- C1: **CONFIRMED** — The HIP author reports an isolated +2.3% tg128 gain on MI308X, with 160 fewer dispatches per token. Comment A/B: BF16 Qwen4-35B-A3B, gfx942 ROCm 7.2.3, baseline 0a069810e, 3 alternating rounds x 5 reps, HIP Graphs on. Not a local MI210 measurement. Anchor intake-3628/C1 in JSON.
- C2: **OVERTURNED** — The fused false,true HC-post variant is already present in our production source. Local dsv4-hc.cu:140 has a non-template kernel; :257 takes only ctx,dst. No optional gate arguments or three-node HC-post matcher. Upstream merged a8fd0643e0cb8055f97a0136e67e259b024606d8 on Dec 6, after the frozen local lineage. Anchor intake-3628/C2 in JSON.

Performance principles: Coalesce the two pointwise producers into the HC-post consumer, reading raw gate logits through the VIEW rather than requiring an adjacent pre-scale. Preserve identity/comb semantics and memory-range checks; 256-thread local HC-post is elementwise across embedding, HC stream and token, with zero LDS. No tiling/quant-format change.

MI210: F32 sigmoid/scale fusion needs no FP8 or MFMA and can use existing wave64 elementwise mapping. Port matcher and gated kernel to experimental only, then witness exactly two removed launches per HC-post.

Zen5: fuse sigmoid/scale with AVX-512 HC-post over contiguous embedding lanes; small gate values are reusable across embedding. Existing CPU HC SIMD does not prove producer fusion. NUMA-place residual/weights and compare NPS4 local versus interleaved after E22 preflight.

### intake-2962 — HIP: implement a dpp path for warp_prefix_inclusive_sum

Source: [https://github.com/ggml-org/llama.cpp/pull/32867](https://github.com/ggml-org/llama.cpp/pull/32867); state `MERGED`; head `a5ef3cd51edacfe82beb45b6a79168b97d8993e8`; merged `2026-12-06T17:30:24Z`. FULL / dive-verified means adjudicated source evidence, including overturned interpretations; it does not mean every initial claim is true.

- C0: **CONFIRMED** — The change implements a HIP DPP inclusive scan, with reported F32 CUMSUM gains on MI50 and RDNA4. MI50 CUMSUM latency in microseconds, shape [128,128,4,4], 19.47% lower; source does not supply repetition counts. No end-to-end Qwen or MI210 result. Anchor intake-2962/C0 in JSON.
- C1: **CONFIRMED** — The PR was merged and names #32215 as a prerequisite. Snapshot JSON: merged Dec 6 at 8e821c7292c94a291e9b8e8ae4b4bf0debcb0e5b; prior not-merged framing is stale. Anchor intake-2962/C1 in JSON.
- C2: **OVERTURNED** — Every local MoE prefix scan benefits from this float DPP specialization. DPP specialization is float width 32/64 only. Local mmid.cu:443,547 uses uint32_t and would retain shuffle fallback. Local common.cuh:552 itself still has only shuffle scan. Anchor intake-2962/C2 in JSON.

Performance principles: Four DPP row shifts (1,2,4,8) sum 16-lane rows; row_bcast15 with row mask 0xa carries into rows 1/3 and row_bcast31 mask 0xc carries lower half into upper half for wave64. Zero fallback is essential to avoid double-counting masked lanes. RDNA uses permlanex16/readlane instead. No extra LDS in scan helper; enclosing CUMSUM still uses LDS/block barriers.

MI210: CDNA wave64 maps directly to row broadcasts, but only float width32/64 changes. Test row boundaries 15/16/31/32/63 plus long scans, tolerance and state propagation; no claim that uint32 expert compaction accelerates.

Zen5: DPP is not a CPU primitive. Transfer hierarchical inclusive-scan structure to AVX-512 with within-vector/cross-vector carry; only if a CPU CUMSUM profile warrants it. NPS4 placement matters for long rows, not GPU lane masks.

### intake-3652 — hip : vectorize BF16 mmvf with uint4 loads and enable multi-token MUL_MAT_ID fusion

Source: [https://github.com/ggml-org/llama.cpp/pull/33953](https://github.com/ggml-org/llama.cpp/pull/33953); state `OPEN`; head `3a9284cd6245f113f50bf7ffa0bda047b439503c`; merged `None`. FULL / dive-verified means adjudicated source evidence, including overturned interpretations; it does not mean every initial claim is true.

- C0: **CONFIRMED** — The proposed HIP path loads eight BF16 weights per uint4 and converts pairs by bit placement into FP32. Diff requires K divisible by 8, compatible activation stride, 16-byte aligned x/y/gate; pair-load fallback handles other eligible layouts. Anchor intake-3652/C0 in JSON.
- C1: **CONFIRMED** — It combines CDNA block selection with multi-token expert fusion and a guarded expert-bias index. Diff: 64 threads for total_rows>=512 and K<=2048; 256 for rows<512 and K>=4096; otherwise 128 on divisible-by-8 CDNA wave64. Shared memory zero only for one wave. ID batch threshold 6, dense threshold 3. Anchor intake-3652/C1 in JSON.
- C2: **PARTIAL** — The reported +48.9% gain is a directly transferable MI210 result and the entire mechanism is absent locally. Reported tg128 gain is MI308X BF16 Qwen4, not gfx90a. Local CDNA2 M=1 and pair kernels already use uint4 BF16 bitshifts, zero LDS. Local F32/BF16 CDNA MMVF limit defaults to 8, while ID float fusion still rejects token count !=1. Multi-token/gated/BF16-activation coverage remains a real gap. Anchor intake-3652/C2 in JSON.

Performance principles: Vectorize contiguous K rather than quantize: uint4 is four 32-bit words containing eight BF16 values, not a 4-bit quant type. Bitshift exact BF16 expansion, FP32 accumulation; float activations load two float4s, BF16 activations one uint4. Single-wave rows avoid LDS/barrier; multi-wave blocks reduce partial sums through warp_size*sizeof(float), doubled when fused gate is present. PR dispatch guards and batch limits must be matched to local fork.

MI210: supports this BF16/FP32 path without FP8. Local dense M=1 overlaps heavily; useful delta is generic ID/gated/multi-token coverage with safe biases. The 105.05-GiB BF16 model cannot be fully resident in one 64-GB MI210: use bounded operator fixtures or document CPU offload and its traffic. Do not copy gfx942 thresholds blindly.

Zen5: use contiguous BF16 expansion/AVX-512 BF16 where compiler/CPUID permits, and vectorized accumulation; no GPU LDS or wave mapping applies. BF16 weight bandwidth can exceed low-bit alternatives, so compare matched quality and resident shapes under NPS4 placement. Multi-token reuse may favor GEMM before GPU-style row dispatch.

### intake-3653 — quant : protect qwen4exp control tensors and floor hc_* to Q8_0

Source: [https://github.com/ggml-org/llama.cpp/pull/33685](https://github.com/ggml-org/llama.cpp/pull/33685); state `OPEN`; head `d652d97047447e1913cb8bfc9fb80d31af73efde`; merged `None`. FULL / dive-verified means adjudicated source evidence, including overturned interpretations; it does not mean every initial claim is true.

- C0: **CONFIRMED** — The patch preserves Qwen4 control projections/convolution and floors HC mixers at Q8_0. Architecture-specific tensor selection; lower-bpw hc_* targets promoted by bits_per_weight, rather than blanket BF16. Diff has no new packed format. Anchor intake-3653/C0 in JSON.
- C1: **CONFIRMED** — Q8_0 HC plus protected controls approximately recovers BF16 quality at a smaller overhead. WikiText-2 c512 chunks40, Blackwell quality runs: Q2_K KLD .4581 vs .4572 all-BF16; Q4_K_M .0944 vs .0926. Near agreement, not mathematical equivalence; Q4 PPL ratio does not improve. Anchor intake-3653/C1 in JSON.
- C2: **OVERTURNED** — A BF16 HC policy has negligible overhead and the proposed HC quantizer floor already exists locally. Updated source gives BF16 +1.40–2.36% size and A100 decode -2.7–3.9%. Q8_0 +.48% Q4_K_M, +1.03% Q2_K. Local llama-quant.cpp contains neither QWEN4EXP rule nor these tensor-family guards; existing user overrides may still select those types. Anchor intake-3653/C2 in JSON.

Performance principles: Allocate precision by tensor sensitivity and dense reuse. Q8_0 packs 32 signed 8-bit weights plus an FP16 block scale (34 bytes/32 = 8.5 bpw), versus BF16 16 bpw; excluding small control tensors avoids amplified recurrent gate error. This patch changes tensor type policy, not kernel tiles/LDS/waves. --pure and manual tensor-type selection retain their precedence.

MI210: existing Q8_0 GEMV/MMQ can consume mixer floor; reduces HBM weight traffic relative to all-BF16 while protecting sensitive gates. Measure quality and 64-GB residency effects, not A100 speed extrapolation; inspect actual GGUF types, since changing quantizer does not rewrite existing artifacts.

Zen5: dense HC weights are read every token, so 8.5 versus 16 bpw has direct bandwidth implications; existing AVX-512 Q8 paths can help. Test KLD/held-out reasoning plus throughput and NUMA placement, not PPL alone. Protection is architecture-specific; extending to Qwen3.8 requires a tensor-sensitivity check.

### intake-3654 — Misc. bug: Qwen4-35B-A3B: greedy output depends on prompt batch split (-ub / chat checkpoint split), so /v1/chat/completions differs from /completion; identical with --skip-chat-parsing [update: not the chat parser]

Source: [https://github.com/ggml-org/llama.cpp/issues/33751](https://github.com/ggml-org/llama.cpp/issues/33751); state `OPEN`; head `n/a`; merged `None`. FULL / dive-verified means adjudicated source evidence, including overturned interpretations; it does not mean every initial claim is true.

- C0: **OVERTURNED** — Chat parsing is the established cause of endpoint divergence. Reporter retracts parser attribution. Last-user-message checkpoints change prompt splits; completion-only also changes with -ub, with checkpoints disabled. Anchor intake-3654/C0 in JSON.
- C1: **CONFIRMED** — Microbatch geometry is an experimentally supported variable and the first reported carried-state discrepancy is in GDN state. Later callback localizes cache_s_l0/state_predelta-0 after 1024 tokens. Matching tensor sums are not full-array equality; both compared geometries used the same C=16 MMA kernel. Anchor intake-3654/C1 in JSON.
- C2: **NOT-FOUND-IN-SOURCE** — The source establishes the root arithmetic bug or proves an MI210/Zen5 fix. Checkpoint disabling restores endpoint parity in a reported 5090 10-prompt test, but does not establish split invariance. CUDA and aarch64 CPU reports do not constitute gfx90a or Zen5 reproduction; mixed reduction rounding vs recurrent state mechanics remains unresolved. Anchor intake-3654/C2 in JSON.

Performance principles: Treat microbatch split/checkpoint geometry as an input to recurrent-state correctness. Compare exact prompt token stream and full state arrays before sampling; do not infer equality from sums. Separate launch-geometry/reduction-order effects, state cache lifetime, and endpoint scheduling. No new layout, tiling, packing or LDS optimization is demonstrated by the issue.

MI210: freeze kernel SHA, artifact hashes and backend, vary -ub and checkpoint geometry with no fusion delta first; capture GDN state and logits, A/A floor and earliest divergence. Then repeat with candidate fusions, recording AR/MMA dispatch.

Zen5: CPU-only reproduction exists on aarch64, not Zen5. Run the same token-level split matrix with fixed threads, AVX-512 path and NPS4 placement; CPU/GPU arithmetic need not be bit-identical, while within-path split effects need a declared numerical/behavioral envelope.

### intake-3655 — CUDA: fuse the GDN conv state and prologue chains

Source: [https://github.com/ggml-org/llama.cpp/pull/33868](https://github.com/ggml-org/llama.cpp/pull/33868); state `OPEN`; head `4d7dc0ae8995e369f6a1baebbd1bac33d429207d`; merged `None`. FULL / dive-verified means adjudicated source evidence, including overturned interpretations; it does not mean every initial claim is true.

- C0: **CONFIRMED** — Conv fusion combines history/state update, four-tap convolution and SiLU over at most 32 tokens. Diff: F32, C%128==0, one thread/channel, 128-thread blocks; registers preload old 3-column window before in-place store. Alias/stride/output-liveness guards and unfused fallback required. Anchor intake-3655/C0 in JSON.
- C1: **CONFIRMED** — The GDN prologue fuses q/k norms/scales and alpha/beta gates, but its source implementation requires warp32. S_v=128, scalar gate, op-param<=1, cache-store fusion, norm epsilon/scale/offset checks. Replay requires pending-input cache; nonreplay requires MMA ineligible. gfx90a wave64 is explicitly rejected. Anchor intake-3655/C1 in JSON.
- C2: **PARTIAL** — The reported dispatch reduction proves a tested HIP or Zen5 speedup. Blackwell sm_120 only: 30/30 GDN layers, tg128 about +3.3%, MTP about +4%; four interleaved rounds for tg. HIP/MUSA not built. Local GDN sublayer/cache fusion exists separately; source chain and lifetime semantics must be compared before porting. Anchor intake-3655/C2 in JSON.

Performance principles: Conv uses coalesced channel-major F32 loads, one thread/channel and register sliding history, removing CONCAT/transpose materialization and intermediate SiLU launches. GDN prologue computes q/k row norms and gates inside recurrence, preserving original reduction order on 128-wide rows split into four values per warp32 lane. Graph reorder adds allocation dependencies independent of ubatch; live inputs and cache stores are correctness constraints.

MI210: conv thread/channel fusion is portable in principle (128 threads = two wave64s), but GDN prologue rejects wave64. A real port must map 128-wide norm to two values/lane, preserve ordering/tolerances, audit LDS/register use against 64KB/CU and existing GDN sublayer fusion, and keep fallback above32/replay boundaries. No FP8 required.

Zen5: fuse four-tap conv+SiLU over AVX-512 channel blocks with register history; integrate q/k norm/gates with recurrence only where cache lifetime and vector reduction agree. Use current CPU fusion as baseline, maintain sequence isolation/replay semantics, and measure NPS4 locality rather than adopting warp32 templates.

### intake-3656 — vulkan : fuse qwen4exp's SIGMOID -> SCALE -> hc_post chain again

Source: [https://github.com/ggml-org/llama.cpp/pull/33710](https://github.com/ggml-org/llama.cpp/pull/33710); state `OPEN`; head `653ee6f29e260d8df7db8444d1ab8895bc65deb4`; merged `None`. FULL / dive-verified means adjudicated source evidence, including overturned interpretations; it does not mean every initial claim is true.

- C0: **CONFIRMED** — Vulkan repairs the same three-node HC-post miss while retaining the four-node pattern. Diff defaults input gate scale to 1 when the first node is sigmoid; shape/F32/zero scale-bias and edge guards remain. Reuses existing shader, no new tile or quant packing. Anchor intake-3656/C0 in JSON.
- C1: **OVERTURNED** — The added backend result tests alone prove fusion dispatch. New gate_prescaled=false cases pass on master too; dispatch logger/counter evidence is separately required. Anchor intake-3656/C1 in JSON.
- C2: **PARTIAL** — The reported R9700 eGPU gain generalizes to PCIe cards and MI210. R9700 TB3 tg128 d0 +3.1%, d8192 +1.2%; source reports about 2% tg noise. Independent Arc PCIe comments +.2–.5%, demonstrating dispatch-cost dependence. No MI210 Vulkan or EPYC CPU measurement. Anchor intake-3656/C2 in JSON.

Performance principles: Vulkan supplies graph-level test fixtures for both missing-input-scale and prescaled gate forms; shader input scale is unity for sigmoid-first graphs. Tests cover output numerics; explicit dispatch count proves optimization. Generated epilogue #33412 precedence can intercept the handwritten pattern. No new tensor packing, LDS budget or wave tile is introduced.

MI210: consume these graph fixtures in HIP HC-post port, instrument fusion hit counts and launches; Vulkan driver/eGPU numbers do not select a HIP kernel. Existing local generic HC fusion planner is a separate graph family.

Zen5: reuse fixture semantics for CPU producer fusion and shape/stride edge cases; GPU dispatch savings do not predict CPU gains. Small gate intermediates may fit cache, so evaluate loop/pass overhead on AVX-512 and NPS4 memory placement.

## Evidence limits and deciding probes

Performance values above are author observations at source hardware, workload and baselines; lower microseconds and KLD are better, higher tokens/s better. Missing context length, CPU threads, parallel slots or repetitions in source numbers remain unspecified, never inferred. MI210 is gfx90a/CDNA2 wave64 with 64KB LDS and no native FP8; none of these proposed paths needs FP8. BF16 capacity limits and host offload must be recorded. CPU is Zen5 AVX-512/NPS4; reuse E22-era evidence only and preflight memory bandwidth before any future CPU benchmark.

For each candidate screen: freeze source/build/GGUF hashes, prompt token IDs, tensor dtype/shape/stride and backend settings; retain per-item raw outputs including failure/invalid counts. Start with numerical and bit-exact controls where claimed, then targeted backend tests and resource audit, then bounded paired ABBA with dispatch witness. Compare strongest local baseline as well as upstream. Include held-out prompts or a later window, A/A noise floor, and explicit split/replay/sequence cases. Stop at correctness failure; stop on futility if benefit cannot exceed paired uncertainty; stop on answer once numerical envelope and practical benefit are decided. No benchmark was authorized or run in D01.

## Existing handoff grounding

- `kernel-champion-and-promotion.md`: existing aggregate champion, CPU HC SIMD and HIP GDN sublayer/cache fusion history set the baseline. Add no redundant primitive and never modify frozen production; prepare individual experimental deltas for whole-candidate validation.
- `amd-upstream-contribution.md`: AMD-UP-2 already lists local M=1 wave64 GEMV as a contribution candidate. #33953 overlap and newly merged #32867/#33707 must be included before selecting a public patch. Existing rebase-after-v12 sequencing and operator-owned publication remain intact.
- `quantization-and-low-bit.md`: use existing quant/quality recipe and KLD plus reasoning-accuracy guard, GGUF type audit, and resident-byte accounting. Source Q4 PPL does not prove an improvement despite its KLD change.

## Derived-actionables ledger

Stage-3 review candidates only; no handoff rows filed or checkboxes changed.

| ID | Source | Owner | Disposition | Action |
|---|---|---|---|---|
| D01-A1 | intake-3628, intake-3656 | kernel-champion-and-promotion.md / HIP owner | stage3-candidate | Prepare experimental HIP three-node HC-post consumer fusion plus prescaled/unprescaled graph fixtures; require memory guards, numerical outputs and fusion hit/launch counters before bounded ABBA. |
| D01-A2 | intake-2962 | kernel-champion-and-promotion.md / HIP owner | stage3-candidate | Port float DPP scan to experimental common.cuh after confirming #32215 prerequisites; screen float wave64 boundary/long-row correctness and real Qwen chunking CUMSUM frequency; do not count uint32 MMID as a beneficiary. |
| D01-A3 | intake-3652 | kernel-champion-and-promotion.md / HIP owner | stage3-candidate | Diff generic BF16 MMVF/ID/gate/bias coverage against local M=1 and pair kernels; add only missing aligned vector path and multi-token fusion with strongest local baseline; retain local threshold8 until measured shape sweep justifies changing it. |
| D01-A4 | intake-3653 | quantization-and-low-bit.md / quantization owner | stage3-candidate | Prepare Qwen4 quantizer policy and synthetic override/type-map checks, then bounded fixed-corpus KLD plus held-out reasoning and CPU/MI210 throughput comparison of stock, Q8 HC+protected control, and BF16 HC artifacts. |
| D01-A5 | intake-3654 | kernel-champion-and-promotion.md / correctness owner | stage3-candidate | Freeze token stream/checkpoint/-ub matrix and record full per-layer conv/GDN arrays, logits and dispatch, including A/A controls, across CPU and HIP before and after each fusion; locate earliest differing element and predeclare tolerance/greedy divergence stop rule. |
| D01-A6 | intake-3655 | kernel-champion-and-promotion.md / HIP owner | stage3-candidate | Compare current GDN sublayer/cache fusion to channel-major conv fusion; port conv with safe alias/lifetime tests at tokens1,32,33, then implement a distinct wave64 prologue mapping with replay/sequence boundary tests and resource audit. |
| D01-A7 | intake-3628, intake-3653, intake-3655 | kernel-champion-and-promotion.md / CPU owner | stage3-candidate | Inspect existing CPU HC/GDN SIMD fusion overlap, then prepare AVX-512 gate/conv producer-consumer fusion deltas with fixed NPS4 placement comparisons; no extrapolated GPU percentages. |
| D01-A8 | intake-3652, intake-2962, intake-3628 | amd-upstream-contribution.md / AMD-UP-0 | stage3-candidate | Update AMD-UP contribution overlap analysis with merged upstream fixes and open BF16 MMVF PR before selecting local M=1 wave64 GEMV; distinguish shared vectorization principle from multi-token/gated scope. |

## Dive-surfaced sources

Normalized scheme-free URL dedup checked against all `dedup_index.json` keys; selected intake IDs excluded. Titles below describe linked follow-ups; their contents are not adjudicated here. Existing #32215 (intake-3052) and #33626 (intake-3433) excluded as duplicates.

- [Vulkan generated epilogue fusion](https://github.com/ggml-org/llama.cpp/pull/33412) — **ingest-and-dive**; settles: Fusion precedence and baseline interaction for HC-post; bears on intake-3656. Source-linked and absent from normalized dedup_index; content not fetched in D01. Resolve a concrete overlap or correctness question.
- [In-place convolution state handling](https://github.com/ggml-org/llama.cpp/pull/33595) — **ingest-and-dive**; settles: Long-ubatch conv history alias handling; bears on intake-3655. Source-linked and absent from normalized dedup_index; content not fetched in D01. Resolve a concrete overlap or correctness question.
- [Separate BF16 GEMM nondeterminism report](https://github.com/ggml-org/llama.cpp/issues/33941) — **ingest-and-dive**; settles: Different backend numerical nondeterminism; distinguish from GDN split issue; bears on intake-3654. Source-linked and absent from normalized dedup_index; content not fetched in D01. Resolve a concrete overlap or correctness question.
- [Qwen4 fast-track companion PR #33791](https://github.com/ggml-org/llama.cpp/pull/33791) — **ingest-and-dive**; settles: Companion change scope and overlap not established in D01; bears on intake-3655. Source-linked and absent from normalized dedup_index; content not fetched in D01. Lower-priority companion, scope must be established.
- [Qwen4 fast-track companion PR #33682](https://github.com/ggml-org/llama.cpp/pull/33682) — **ingest-and-dive**; settles: Companion change scope and overlap not established in D01; bears on intake-3655. Source-linked and absent from normalized dedup_index; content not fetched in D01. Lower-priority companion, scope must be established.

## Artifact validation

Both requested outputs passed schema/completeness checks: seven expected entries, 2–4 anchors each, exact quote membership, per-claim verdict/index alignment, normalized surfaced-source dedup, lane and local SHA pins. All source anchors were reverified with the provided helper; full raw source identity retained. Report contains no raw source excerpts; all prose is analysis with provenance. Build/pytest/ruff commands: none needed for this data/report-only task.

Next: Stage-2 integrator — review D01 corrections and surfaced-source choices, then reconcile action candidates into Stage 3.
