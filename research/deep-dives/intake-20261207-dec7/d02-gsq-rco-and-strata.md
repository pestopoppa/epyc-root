# D02 — GSQ-RCO GGUFs and Strata

Stage-2 Wave-1, 2026-12-07. Lane `5f735f71884b8264fe1e19ae07d430ff69336808`; Strata `6328e2f1e9a0a959a34080ea510818c6107efbd3` verified directly. Source cards are retained snapshots, not immutable model-revision manifests. All external content was treated as quarantined data; source commands and recommendations were not executed as instructions. No weights were downloaded. This is source/code verification, not hardware performance replication.

## Decision and scope

Use the ISTA release for a matched mixed-precision evaluation; mine Strata's kernel and portable drafting mechanisms. Operator policy: **compare only ISTA files; the uncensored pack and refusal-vector port are out of scope for quality A/Bs.** The pack is retained only for provenance and engineering analysis. The old Strata qwen4-opt dive is historical; this main-branch re-dive does not silently reuse old performance numbers.

Inspected complete saved `.txt` sources and HF README cards, metadata and existing three intake records; targeted Strata IQ2/IQ3 decode/staging, SH9, MMVQ layout/dispatch, DFlash2 attention/pack contracts, drafting-family selection, suffix/shadow drafter and relevant tests. Checked lane `quantization-and-low-bit.md` and `model-evaluation-queue.md`. No `/workspace` documents or repository contents were read; the explicitly requested Python executable was used.

## RCO allocation is a byte-budget optimization, not a kernel-speed optimizer

GSQ builds candidate tensor quantizations by learning grid assignments/scales; RCO chooses one type per tensor under an exact size constraint in the described logit/manifold search. The card does not provide RCO solver code here, so exact convergence or the realized GGUF byte total is not independently established. The labels IQ2_S/Q2_K_XL/IQ3_XXS/IQ3_S mean average budgets 2.75/3.00/3.25/3.50 bpw over 34.53B weights, excluding token embedding, 20.5B n-gram lookup and MTP. They do **not** mean every tensor has that type. 161 choices = 40 paired gate/up + 40 down + 81 dense attention/output choices; allocation is layer-tensor granularity, not individual expert precision. The listing is described as 911 tensors, not 911 independent search decisions.

Dense ladder: IQ4_XS/Q4_K/Q5_K/Q6_K/Q8_0. Expert ladder: Q1_0/IQ1_S/IQ1_M/IQ2_XXS/IQ2_XS/IQ2_S/IQ3_XXS/IQ3_S. Shared experts/hyperconnections remain Q8_0 and small tensors BF16/F32. IQ3_XXS budget gate/up counts include IQ1_M and multiple IQ2 types; most down choices are IQ3_S. A loader or benchmark selected solely by filename misses the actual work. Down receives more bits than gate/up; audit separate projections before claiming uniform low-bit performance. All-HBM capacity alone is insufficient to choose a quant: table lookup, sign extraction, dequant compute and dispatch/fallback can dominate reduced bytes.

ISTA reports IQ3_XXS GPU payload 14.03 GB, model shard 15.54 GB and 76.08 five-task average versus base 75.91 (100.2% recovery); IQ3_S 74.67/98.4%. These are author claims at xhigh. AIME25 has 10 runs, GPQA/LCB three; Terminal-Bench/DeepSWE one seed. The source calls IQ3_XXS-versus-IQ3_S differences noise. No statistical superiority or our quality equivalence is established. BF16 PLE is 40.96 GB; optional Q8_0 is 21.76 GB and explicitly not benchmarked. Lookup precision can affect values, memory/cache/NUMA traffic and total latency even without a matrix product. Host placement is a runtime choice: current lane already has an all-HBM PLE ablation, so the card's universal no-VRAM/no-speed-impact wording is too strong.

## Strata implementation evidence at the pinned revision

Every file:line below is relative to Strata at `6328e2f`, not the EPYC kernel tree. Source presence establishes a mechanism, not a measured local speedup.

| Mechanism | Exact code locator | Principle and constraint |
|---|---|---|
| IQ2/IQ3 decode | `engine/src/kernels/cuda/iq_kernels.cu:119`, `:209`, `:1010`, `:1133` | Packed block scales, codebook indices and signs feed integer dot products with Q8_1 activations. Split load/apply reuses decoded weight values across columns. IQ3_XXS sign field has seven explicit bits plus parity; preserve packing semantics. |
| Grid and sign-mask staging | `engine/src/kernels/cuda/iq_kernels.cu:997`, `:1969`, `:1999` | IQ2 grids stage 256/512/1024 uint2 entries (2/4/8 KiB); IQ3_XXS stages 256 grid words plus 256 sign-mask words (2 KiB total), IQ3_S grid plus masks 4 KiB. Replace repeated sign arithmetic with LDS lookups and bytewise xor/add. `:1001` uses full barrier outside gfx12, not an unvalidated gfx90a special barrier. |
| Shared-expert fusion | `engine/src/kernels/cuda/moe_sh9_q4.cuh:41`, `:256`, `:417` | Fold shared Q8_0 expert as ninth route into GU+SwiGLU+Q8_1 and down. 512-thread launch and disjoint branch lifetimes aim to reduce launches/register overlap. Type whitelist includes 16/17/18/21/22/29. File comments claim exact reduction trees; MI210 parity remains to test. |
| Interleaved dense MMVQ | `engine/src/kernels/cuda/native_mmvq.cu:2028`, `:2787`, `:2801` | Same activation int across columns becomes coalesced; decode each weight block once for several columns. K-quants use block-major, IQ4_XS position-major activation copy. Fused quantize+interleave avoids a separate conversion launch. This is not an IQ3 expert table. |
| Measured dispatch tables | `engine/src/kernels/cuda/native_mmvq.cu:4310`, `:4320`, `:4532`, `:4569` | Separate sm86 and 80+-SM sm86 tables, type/column/output-size classes, rows-per-warp 1/2/4; zero means fallback. Wider 5–8 columns require measured per-card cells. Tables use >=3% speed-gain rule, not blanket interleaving. |
| HIP interleaving fallback | `engine/src/kernels/cuda/native_mmvq.cu:4729` | HIP returns unsupported/zero and throws for standalone interleave operations. Actual interleaved dispatch cases at `:4720` cover IQ4_XS/Q4_K/Q5_K/Q6_K/Q3_K, not IQ2/IQ3. Absence is an estimated port cost, not a dismissal. |
| MMQ contract | `engine/include/strata/prefill/moe_mmq.hpp:1`, `:17`, `:21`, `:53` | Quantized weights plus Q8_1 rows avoid expanding each expert to FP16; batch/group experts, scatter one token quantization across top-k routes. Tile fit checks shared-memory capacity. IQ1_M explicitly not covered: mixed-type fallback must be measured. Header documents contracts; full MMQ backend not audited here. |
| DFlash2 pack and geometry | `engine/src/core/dflash2.cpp:190`, `:247`, `:259`, `:310`; `terminal/tools/dflash2_pack.py:148` | DF2P v1 index, valid distinct taps, shape/tile/selector geometry and storage validation. Selector Q4_0 rows use block order, separate from tiled GEMM storage. Not a drop-in MTP pack. |
| DFlash2 attention | `engine/src/kernels/cuda/dflash2.cu:187`, `:211`, `:593`, `:809` | Four heads × eight rows share 32-key tiles; padded strides 132/36, online softmax, reuse K/V shared storage. Empty chunks return before reading Q; merge reads only active chunks. BF16 tensor-core variant uses warp32 mapping at `:605`. |
| DFlash2 target-family plumbing | `terminal/strata_control/drafting.py:1937` | Explicit pack and Qwen4 geometry recognized independent of quant filename; hidden 2048, 40/41 layers or matching target taps. DFlash2/MTP flags are reconciled as separate modes at `:1969`. |
| SuffixDrafter v5 | `engine/src/spec/suffix_drafter.cpp:798`, `:819`, `:834`, `:842`, `:851` | Append populates 3-/6-gram indexes, cursor tests sequential continuation first (advance <=256), then 6-gram candidates, then trigram fallback. Proposals remain guesses subject to target verification. |
| Lazy transformed shadows | `engine/src/spec/suffix_drafter.cpp:202`, `:754`, `:904`, `:956`, `:967` | Suffix automaton over escaped JSON/diff shadow text built on cue, acceptance feedback silences unproductive sources; raw wins equal match length. Tokenizer and escaping semantics are part of parity. |

`engine/src/kernels/mmvq_il_parity.cpp:1–26` defines bitwise reference checks, cold/hot/cache-gap modes and table emission only for >=3% gains. `engine/tests/cuda/mmvq_cg_wide_parity.cu:1–8` covers Q8_0/Q4_0/Q5_0 wide-window parity, **not IQ3_XXS expert correctness**. Match tests to the mechanism.

## MI210 and Zen 5 transfer assessment

| Topic | MI210 gfx90a / CDNA2, wave64, 64 KiB LDS, no FP8 | Zen 5 EPYC, AVX-512, NPS4 |
|---|---|---|
| Packing/layout | Preserve GGUF packed types; test fused decode plus int8 dot or FP16/BF16 MFMA path with measured quant/dequant overhead. No native FP8 dependency. | AVX-512 lookup/shuffle/sign decode and dot/repack costs may exceed saved bandwidth. Reuse existing optimized IQK contracts; census fallback by tensor. |
| Tiling/wave mapping | Warp32 shifts/masks, shuffles and 512-thread resource assumptions cannot be copied blindly. Choose wave64 rows/column tile and prove reductions; staging codebooks is only part of 64KiB LDS consumption. | Lane/vector packing and cache blocking replace CUDA warp/LDS mapping. Batch columns amortize weight decode; record repack time separately and keep weights cache-realistic. |
| Shared memory/fusion | Sum grid+activation+reduction LDS, VGPR/spills and occupancy per tile. SH9 or GU fusion can cut launches but may increase resource pressure. | Cache footprint and per-thread scratch replace LDS. Fuse GU/SwiGLU/quant where beneficial; measure synchronization and partitioning across NUMA nodes. |
| Dispatch | Build gfx90a tables from measured shapes and columns. Keep fallback for unmeasured or resource-invalid cells; re-evaluate MMVQ↔MMQ crossover. | Select by tensor type, dimensions, row count and placement, not file label. AVX-512 and current bandwidth era can move decode to compute-bound. |
| NPS4/placement | Pin host-side PLE and transfer buffers; compare resident versus host PLE within existing ablation. Sample VRAM/KFD during future runs. | Preflight post-reset memory bandwidth; test local, quarter/half and interleave-all, pin threads/memory, first-touch/repack consistently. Historical pre-reset timings do not predict this host. |
| DFlash2 and suffix | DFlash2 requires attention/selector/feature-tap/ring/rollback port; empty-chunk elimination alone is small and independently testable. Portable suffix CPU proposal can feed HIP target verifier. | Suffix is directly portable CPU logic. Learned drafter adds compute and may contend with target; measure accepted tokens per wall second, not only draft acceptance. |

No numerical MI210/Zen 5 speedup is inferred. The lane's Q38FN CPU quant ladder already shows IQ3_XXS can lose prefill/MTP despite lower bytes (`quantization-and-low-bit.md:41–49`), and its `C-L3-Q38FN` update (`:318–321`) identifies scalar Q2_0 down fallback and a later AVX-512 repair. These are different model/types and only diagnostic precedent, not a Qwen4 IQ3_XXS result. `GSQ-RCO-SLQ-27B-SMOKE` (`:33–37`) is a 27B row; do not silently tick it with 35B results. `model-evaluation-queue.md:233` already owns Qwen4 np1/4/8, CPU Q8/Q4 and built-in MTP before DFlash2; oracle completion at `:362` means model support need not be re-investigated from scratch.

## Port scope and estimated cost

Planning estimates, not measured development times: staged-grid/sign-mask parity probe 1–2 engineer-days; gfx90a dense interleave/dispatch prototype 2–4 days including wave64 reductions and real-shape parity; CPU suffix adapter 1–2 days plus target rollback/tokenizer integration 1–2 days. A complete DFlash2 port is a larger 5–10-day prototype: DF2P pack and tapped hidden-state extraction, Q4_0 selector/gather, context projection, attention/masking/ring epochs, target verification and accepted-prefix rollback, then backend parity and acceptance/latency screens. CPU needs its own packed GEMM/attention and context-cache cost assessment; HIP needs MFMA implementations or validated portable kernels, not CUDA PTX. Retain FP32 GDN state. Missing plumbing is a cost to plan, never a technical decline reason. Dependency on the existing MTP baseline controls empirical sequencing, not source extraction or CPU suffix prototyping.

## Required IQ3_XXS vs Q4_K_M matrix and measurement contract

| Device | np=1 MMVQ / MMQ / end-to-end | np=4 MMVQ / MMQ / end-to-end | np=8 MMVQ / MMQ / end-to-end |
|---|---|---|---|
| MI210 | Not measured in this dive; no matched source result | Not measured; no matched source result | Not measured; no matched source result |
| Zen 5 | Not measured in this dive; no matched source result | Not measured; no matched source result | Not measured; no matched source result |

Question: do lower bytes plus reuse beat IQ decode/repack/fallback cost at each concurrency without quality loss? Kernel column count is not server np: eight sequences can hit different experts, while verification/prefill produces different row populations. Record actual per-expert rows, route overlap and MMQ/MMVQ selection; force both kernels only in isolated controlled microbenchmarks. Q4_K_M is itself a mixed format; compare actual tensor assignments and a matched same-base Qwen4 artifact, not UD-Q4_K_XL or UD-IQ4_XS.

Freeze binary/source/model hashes, per-tensor allocation, BF16 PLE, tokenizer/template, prompts, seeds and scorer before runs. Use no control vector, MTP off first; keep identical KV dtype, context d1k/d32k, pp512/tg128, attention mode and placement. MI210 full-HBM when capacity permits; CPU report 24/48/96 threads as separately booked shapes, NPS4 policy and memory era. Report kernel microseconds (lower), per-request and aggregate tok/s (higher), p50/p95 latency (lower), peak resident bytes, dequant/repack time and error/invalid counts. No local throughput has been measured here.

Gate ladder: exact packed decode and arithmetic-preserving parity microbench first, targeted backend oracle/unit tests second, then end-to-end three paired interleaved rounds per cell. Expected actionable speed effect >=3%; use paired confidence intervals to distinguish error. Checkpoint each cell; stop at three if interval entirely above +3% or entirely below -3%; extend at most six if ambiguous, then record inconclusive/futile rather than choosing a winner. Stop immediately on a correctness failure. For different quantized weights, bitwise target equality is not expected: quality uses the BF16/reference KLD and paired held-out task gate instead. Proposed quality gate: KLD <= matched Q4_K_M and paired held-out pass-rate lower CI no worse than -2 percentage points; predeclare n and item budget after baseline variance is known, before booking a full screen. Retain all per-item outputs and full failed/truncated/abstain denominators. Quality screen is not yet immediate-ready until that manifest/n exists. Separate MTP-on arm captures acceptance per depth and total latency. Keep DFlash2 behind the existing MTP baseline trigger.

## Uncensored provenance and claim corrections

The saved pack describes `dir-NHT-gs.npz` → `qwen4-35b-a3b-cvec-nht.gguf` (~314KB), three Gram-Schmidt orthogonalized refusal directions per layer: N thinking-off, H thinking-high, T think-end. It cycles directions over layers 1–39, scale 1.0, project mode, residual `x ← x − (x·d)d`; once loaded it defaults on, with request override `experimental_speed_projection:false`. “Weights untouched” is publisher wording; model-byte identity was not audited. This is a runtime behavior change even if weights match. Refusal results use effort off, max256 and stock-model judge (64 training harmful, 82 held-out JBB, 32 harmless); they establish neither broad quality nor no side effects. PLE IQ4_NL 11.52GB differs from ISTA benchmark BF16; pack PPL and ISTA recovery cannot be combined.

Its 16K edit rate 1003.7 tok/s becomes 951.8 at 256K int8; c48 1026.3 aggregate tok/s uses two cards/q4_0 KV/4K, while c32 int8 is 967.2. These are end-to-end speculative/copy-heavy workloads, not IQ3_XXS kernel throughput. Recomputed three-benchmark recoveries 99.557% and 99.141% differ from ISTA's five-task 100.2% and 98.4%.

### intake-3629

Verdict: `worth_investigating`; credibility 4/5; verification `dive-verified`.

- Claim 0 **CONFIRMED** — GSQ supplies tensor variants; RCO selects per-tensor types under a total byte budget. Four labels denote mixed allocations, not uniform tensor types. Correction: 40 gate/up choices + 40 down + 81 attention/output choices; GGUF allocation is per layer tensor, not per routed expert. Budget excludes token embedding, n-gram table and MTP.
- Claim 1 **CONFIRMED** — ISTA reports five-task averages BF16 75.91, IQ3_XXS 76.08 (100.2%), IQ3_S 74.67 (98.4%); these are author results at xhigh, with single-seed agentic tasks. Correction: 100.2% is five-task average recovery, not proof of superiority; IQ3_XXS versus IQ3_S difference is called noise by the card.
- Claim 2 **PARTIAL** — Card reports BF16 token embedding, separate BF16/Q8_0 n-gram table and 14.03 GB GPU payload for IQ3_XXS; placement and speed claims depend on runtime. Correction: The card states host placement, but a universal no-VRAM/no-speed-impact assertion is unsupported across runtimes; the lane already plans an all-HBM PLE ablation. Q8_0 PLE was not benchmarked in the card.
- Claim 3 **PARTIAL** — Card requires Qwen4 runtime support and ships a Q4_K MTP layer excluded from search; short H200 three-prompt test reports 34–55% acceptance and 1.1–1.3x speedup. Correction: H200 observation is confirmed as attributed; transfer to MI210/Zen 5 or DFlash2 is unproven. Lane QWEN4-35B-SYNC-ORACLE-1 is already complete; do not reopen PR #33626 support as unknown.
- Claim 4 **PARTIAL** — Card describes 161 allocation choices and a 911-tensor allocation listing per build; artifact contents were not downloaded. Correction: The listing format/count is documented, but actual 911-tensor bytes, hashes and unsupported type census remain to be checked before smoke.

Verified retained-source anchors (the JSON embeds complete machine-verified source metadata and quote hashes):

- Claim 0; retained hf_ista_gsq.txt characters 2947:3013; retrieved 2026-12-07; quote: 'RCO assigns the per-tensor quantization types under a size budget.'; quote SHA256 `b89aa899d8a720631cafc14df329b699d1f256f5e34a99a31b4f6547fe9ede27`.
- Claim 1; retained hf_ista_gsq.txt characters 5538:5718; retrieved 2026-12-07; quote: "IQ3_XXS and IQ3_S reach 100.2% and 98.4% of the base model's task average over the five benchmarks (75.91). The difference between the two is noise: one AIME25 answer is worth 0.33"; quote SHA256 `d677a5932c192ad1b65aabb24b9c374273213172e70774105f89bb7784628bce`.
- Claim 2; retained hf_ista_gsq.txt characters 10752:10791; retrieved 2026-12-07; quote: 'We have not benchmarked the Q8_0 table.'; quote SHA256 `dfce60186f5eef988f659d78f703de7833e6e490a100025ebed9c3df12b1f1d7`.
- Claim 4; retained hf_ista_gsq.txt characters 13286:13506; retrieved 2026-12-07; quote: 'The search makes 161 choices per build: one for the gate and up projections ( ffn_gate_exps , ffn_up_exps ) and one for the down projection ( ffn_down_exps ) of each of the 40 layers, the input ( attn_qkv_gate ) and outp'; quote SHA256 `f56b5575e5f849251f2ab45d065118619d3c2b4d803de8a7c9dc16e7fd898556`.

### intake-3630

Verdict: `superseded`; credibility 2/5; verification `dive-verified`.

- Claim 0 **PARTIAL** — Pack bundles IQ3_XXS, IQ4_NL PLE, F16 vision, DFlash2 pack and default-enabled runtime refusal control vector; byte identity with ISTA weights is not proven. Correction: Contents confirmed as advertised; no model hash comparison. IQ4_NL n-gram table differs from ISTA benchmark BF16 table. Operator policy: compare only ISTA files; this pack is out of scope for quality A/Bs and vector porting.
- Claim 1 **PARTIAL** — Card reports PPL 8.369 versus UD-Q4_K_XL 8.538 and IQ3_S 8.539 using quant_quality.py, IQ4_NL PLE and its own setup. Correction: PPL numbers are source-attributed; quant_quality.py names a harness but does not establish a matched ISTA/BF16 reference. These are not local quality evidence.
- Claim 2 **OVERTURNED** — RTX3090 throughput is workload dependent: 16K IQ3_XXS solo prose/code/JSON/edit 265.2/298.1/409.2/1003.7 tok/s; 256K int8 edit is 951.8. Two-GPU c32 int8 is 967.2; c48 q4_0 4K is 1026.3 aggregate tok/s. Correction: Stage-1 blanket 265–1004 tok/s with int8/256K merges settings: 1003.7 is 16K; 256K int8 edit 951.8. c48 uses q4_0 at 4K, not full int8 KV. Neither UD-Q4_K_XL nor UD-IQ4_XS is a Q4_K_M control.
- Claim 3 **CONFIRMED** — Control vector uses three Gram-Schmidt orthogonalized N/H/T directions, cycles layers 1–39 and projects residuals at runtime; scale 1.0, project mode, default enabled when loaded. Correction: N=thinking-off, H=thinking-high, T=think-end. Runtime x ← x − (x·d)d, file qwen4-35b-a3b-cvec-nht.gguf:1.0. Refusal test uses effort off/max256/stock-model judge: harmful-train 62/64→0/64, heldout-jbb 67/82→1/82, harmless 0/32→0/32. This measures behavior, not general quality or absence of side effects.
- Claim 4 **CONFIRMED** — Pack recovery 99.6%/99.1% refers to three reasoning benchmarks, unlike ISTA five-task 100.2%/98.4%. Correction: Recomputed unweighted three-task recovery: IQ3_XXS 99.557%, IQ3_S 99.141%; benchmark sets differ from ISTA five-task recovery.

Verified retained-source anchors (the JSON embeds complete machine-verified source metadata and quote hashes):

- Claim 0; retained hf_alesha_gsq.txt characters 8834:10484; retrieved 2026-12-07; quote: 'Pack contents, IQ3_S variant & n-gram table options File Size Description Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf 15.54 GB Recommended quant (3.25 bpw, 14.03 GB GPU, PPL 8.369 , 99.6% recovery) Qwen4-35B-A3B-GSQ-RCO-IQ3_S-00001-of-00002.gguf 16.61 GB 3.50 bpw sibling (15.11 GB GPU, PPL 8.539 , 99.1% recovery) ngram/Qwen4-35B-A3B-ngram-IQ4_NL.gguf 11.52 GB Shared 20B n-gram PLE table (RAM-mapped, 0 VRAM, fits in 32 GB RAM) mmproj-F16.gguf 899 MB Official Qwen4 F16 vision projector (runs on CPU via strata-vision , 0 MiB VRAM) qwen4-35b-a3b-cvec-nht.gguf 314 KB Orthogonalized N/H/T refusal control vector (layers 1–39, ON by default) dir-NHT-gs.npz 1.9 MB Raw orthogonalized directions before GGUF export dflash2-q4_0-sel4.pack 213 MiB Pre-packed DFlash 2 drafter ( --q4_0 --q4_0-selector ) expert-profile-40x256.bin 81 KB 40×256 MoE expert profile configs/strata-qwen4-gsq-iq3xxs-1x3090-uncensored.json — 1× 3090 256K int8 KV + DFlash 2 + uncensored ( IQ3_XXS ) configs/strata-qwen4-gsq-iq3s-1x3090-uncensored.json — 1× 3090 256K int8 KV + DFlash 2 + uncensored ( IQ3_S ) configs/strata-qwen4-gsq-iq3xxs-batch-uncensored.json — 1× / 2× 3090 continuous batching ( int8 KV, --replicas 2 ) Running IQ3_S : swap IQ3_XXS for IQ3_S in steps 2–3 and pass configs/strata-qwen4-gsq-iq3s-1x3090-uncensored.json . Higher-precision n-gram tables: the included 11.52 GB IQ4_NL table keeps RAM usage low and was used for all PPL ( 8.369 ) and speed numbers above. If you have 64 GB+ RAM and want the original 21.76 GB Q8_0 or 40.96 GB BF16 n-gram table, download it from ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF and point --ple-gguf at it. Engine & qu'; quote SHA256 `dd899dc94074dd9e4a34ec8e703611cbf157d6b26bd62db2fee496537e4d5c99`.
- Claim 1; retained hf_alesha_gsq.txt characters 6268:6738; retrieved 2026-12-07; quote: 'Benchmarks Quant GPU Size quant_quality.py PPL ↓ AIME25 / GPQA-D / LCB v6 (Rec.) 256K on 1× RTX 3090 UD-Q4_K_XL (ref) 23.00 GB 8.538 — requires 2× 3090 GSQ-RCO-IQ3_XXS ⭐ 14.03 GB 8.369 95.00 / 87.54 / 71.24 (99.6%) Full int8 KV + DFlash 2 GSQ-RCO-IQ3_S 15.11 GB 8.539 94.33 / 86.20 / 72.19 (99.1%) Full int8 KV + DFlash 2 Measured on stock-clock RTX 3090 (no GPU overclock), 10,240/10,240 experts resident (0% offload) using alesha-pro/Strata . AIME25 / GPQA-Diamond / L'; quote SHA256 `39c895208f982385b995eac7b14aaedde5ccb10bbfa3b66ede031d3d59aa1f09`.
- Claim 2; retained hf_alesha_gsq.txt characters 8516:8606; retrieved 2026-12-07; quote: '1,026.3 tok/s ( 12,288 tok / 11.97s ) 1,071.7 tok/s ( 11.47s ) To hit 1,026 tok/s at c=48 '; quote SHA256 `922d1daa17902c8e749c66d00267dc843bf179860595c443cb5cf3a0b3d5b553`.
- Claim 3; retained hf_alesha_gsq.txt characters 11317:11557; retrieved 2026-12-07; quote: 'three Gram-Schmidt orthogonalized refusal directions per layer ( N thinking-off, H thinking-high, T think-end), cycled across layers 1–39 and projected out of the residual stream at runtime ( x ← x − (x·d)d ). Credits & License Engine: ales'; quote SHA256 `2cb0395452899d564f7ba6623d109fcba1215005c46d178673f5caa1b9115172`.

### intake-3436

Verdict: `adopt_patterns`; credibility 3/5; verification `dive-verified`.

- Claim 0 **CONFIRMED** — Pinned main 6328e2f advertises native IQ2/IQ3 CUDA expert kernels, DFlash2 and SuffixDrafter v5; earlier qwen4-opt 3c7556d headline is historical. Correction: git rev-parse HEAD confirms 6328e2f1e9a0a959a34080ea510818c6107efbd3; README lines 135–145 supersede old fork headline, not the old historical measurements.
- Claim 1 **CONFIRMED** — IQ2/IQ3 experts stage grids/sign masks and reuse decoded weights; SH9 folds Q8_0 shared expert into gate/up and down launches for supported mixed types. Correction: iq_kernels.cu:1133–1165 and :1969–2037; moe_sh9_q4.cuh:41–66, :256–283, :417–423. Implementation presence does not establish local speed or bit parity.
- Claim 2 **CONFIRMED** — Interleaved MMVQ tables specialize row count by GPU, output size and 1–8 activation columns; current interleaved path is CUDA-only and targets IQ4_XS/K-quants, not IQ3_XXS experts. Correction: native_mmvq.cu:2028–2035, :4310–4327, :4532–4569, :4720–4743. HIP support explicitly returns false; IQ3 expert kernels are a different family.
- Claim 3 **PARTIAL** — DFlash2 code implements tapped-context DF2P pack loading, Q4_0 selector support and empty attention-chunk early return with active-chunk merge. HIP/CPU port and universal 0-ULP claim are unvalidated locally. Correction: dflash2.cu:187–235 and :809–829 support dead-chunk omission; exact bitwise equivalence requires valid ring tags, causal masks, epochs and matching arithmetic. No gfx90a result here.
- Claim 4 **CONFIRMED** — SuffixDrafter v5 implements cursor plus 6-gram index, trigram fallback, lazy JSON/diff shadow matching and acceptance feedback; target verification is required. Correction: suffix_drafter.cpp:798–865 and :904–977 confirm cursor/6-gram and lazy shadow logic. Copy/edit-specific speed cannot be generalized to fresh prose.
- Claim 5 **NOT-FOUND-IN-SOURCE** — README throughput is self-reported stock RTX3090 end-to-end speculative/batching performance, not IQ3_XXS MMQ/MMVQ versus Q4_K_M at np=1/4/8 on MI210 or Zen 5. Correction: Requested MI210/Zen 5 IQ3_XXS MMQ/MMVQ vs Q4_K_M np1/4/8 matrix is absent from the retained page/card and inspected targeted code/tests. Do not manufacture ratios.
- Claim 6 **PARTIAL** — Host PLE is an engine placement choice, and FP32 GDN state is retained; universal PLE placement or zero quality cost is not established. Correction: FP32 GDN preservation and PLE host path are reported, but independent quality replication and universal placement invariance are absent. Lane all-HBM PLE work takes precedence over static card assumptions.

Verified retained-source anchors (the JSON embeds complete machine-verified source metadata and quote hashes):

- Claim 0; retained gh_strata.txt characters 8195:8385; retrieved 2026-12-07; quote: 'Native GSQ-RCO IQ2/IQ3 CUDA kernels ( iq_kernels.cu , moe_sh9_q4.cuh , drafting.py ): unlocked IQ2_XXS (16) , IQ2_XS (17) , IQ2_S (22) native down kernels and STRATA_MOE_SH9 for all GSQ-RCO '; quote SHA256 `904de3a50cb85dd7ddb7e58e68508692df5bdae5a7e6596a5b603f274c5520e9`.
- Claim 2; retained gh_strata.txt characters 9487:9524; retrieved 2026-12-07; quote: 'sm_86 interleaved MMVQ + hoisted Q8_0'; quote SHA256 `f9620541ffc23b207b3009e352dbbf2e3af05ec604117da0d721bc1c8ed26ef7`.
- Claim 3; retained gh_strata.txt characters 9196:9336; retrieved 2026-12-07; quote: '0-ULP empty attention-chunk elimination in dflash2.cu + --q4_0-selector pack ( 213 MiB , -174 MiB VRAM). SuffixDrafter v5 (6-gram + cursor) '; quote SHA256 `4b91508caa7b7f1aeba7b244cd1cace00cf6059d16fdba8dbb21884dcce73568`.
- Claim 4; retained gh_strata.txt characters 9301:9461; retrieved 2026-12-07; quote: 'SuffixDrafter v5 (6-gram + cursor) combined with lazy JSON/diff shadow drafter ( 981 tok/s on JSON write_file , 1,004–1,039 tok/s on code edits). w2_3090 q4_lit'; quote SHA256 `44888bcab3ab0061781a100b59cc581ee341827f86eb38a84682de849b66185a`.

## Derived-actionables ledger

Stage-2 proposals only; no handoff rows, boxes or index entries changed. Stage-3 must route consumer ownership and finalize empirical manifests.

### D02-A1 — Pinned ISTA mixed-type manifest plus matched Qwen4 quality/throughput control

Disposition `proposed`; owner `model-evaluation-queue.md / QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1`; sources intake-3629. Hash IQ3_XXS and IQ3_S ISTA GGUFs, 911-tensor listings, tokenizer/template and shared BF16 PLE; map every tensor type to CPU/HIP operator path before load. Include IQ1_M and other rare types, not only the label. Conditions: No uncensored files/vector; production untouched; freeze candidate revision and same-model Q4_K_M/Q8_0 controls. Use the existing oracle receipt and current all-HBM PLE ablation.

### D02-A2 — Separate kernel and end-to-end crossover for IQ3_XXS vs Q4_K_M at np=1/4/8 on MI210 and Zen 5

Disposition `proposed`; owner `quantization-and-low-bit.md / bounded low-bit kernel probe`; sources intake-3629, intake-3436. Capture real gate/up/down/head shapes and active experts; microbench both MMVQ and MMQ at 1/4/8 columns plus actual prefill occupancy; freeze identical activation inputs and log dispatch, dequant, repack, bytes, occupancy and workspace. Conditions: Bit parity for arithmetic-preserving changes; backend oracle for algorithmic changes. Three paired rounds then up to six only if 95% paired CI straddles ±3%; stop for any parity failure, or futility at six. End-to-end probes only after gates; record d1k/d32k, pp512/tg128, per-slot and aggregate rates, MTP off; separate matched MTP-on arm.

### D02-A3 — gfx90a-specific codebook and interleaved activation prototype

Disposition `proposed`; owner `experimental HIP low-bit lane`; sources intake-3436. Port staged IQ3 sign masks independently from dense interleaving; preserve codebook and integer semantics. Tune wave64 rows and column tiles using a gfx90a table with zero fallback for unmeasured cells. Conditions: 64KB LDS budget includes codebook, activation tile and reductions; record VGPR/spill/occupancy. No FP8 or CUDA warp32/PTX assumptions. Use cold and realistic reuse states, not hot-cache-only timing. >=3% stable paired gain plus parity to advance.

### D02-A4 — Portable suffix/cursor draft arm separated from learned DFlash2

Disposition `proposed`; owner `speculative-decoding consumer (Stage-3 routing)`; sources intake-3436. Adapt 6-gram/cursor/trigram and lazy shadow matching to existing target verifier; freeze fresh-prose, fresh-code, JSON-escape and diff-copy strata with held-out prompts. Conditions: Use ISTA target only, exact target token verification and rollback; capture proposed/accepted/rejected, wall time and complete invalid/abstain denominators; promote only with output parity and positive paired latency CI on held-out tasks; stop on parity failure.

### D02-A5 — DFlash2 HIP/CPU port after measured built-in MTP baseline

Disposition `monitor`; owner `model-evaluation-queue.md / existing Qwen4 MTP baseline owner`; sources intake-3436. Trigger when existing Qwen4 built-in MTP acceptance/latency baseline closes; estimate DF2P loader, tapped features, selector and ring rollback port together. Conditions: Use separate drafter reference, fixed taps/pack/tokenizer, validate selector and mask parity before speculative quality; empty chunks must remain unread by merge. No active handoff created in Stage 2.

### D02-A6 — Preserve control-vector provenance and operator exclusion

Disposition `knowledge-only`; owner `Stage-2 report`; sources intake-3630. Completed by this report; no control-vector port or uncensored quality A/B. Conditions: Engineering extraction only; refusal counts do not establish quality.

## Dive-surfaced sources and deduplication

Normalized URL and arXiv-ID lookup against the supplied dedup index; reference discovery only, no additional intake rows or verification claim.

- [GSQ paper](https://arxiv.org/abs/2604.18556) — existing intake-2207; surfaced from ISTA card.
- [RCO paper](https://arxiv.org/abs/2605.00649) — existing intake-2470; surfaced from ISTA card.
- [GSQ implementation](https://github.com/IST-DASLab/GSQ) — existing intake-2465; surfaced from ISTA card.
- [RCO implementation](https://github.com/IST-DASLab/RCO) — existing intake-2470; surfaced from ISTA card.
- [Evaluation recipe](https://github.com/IST-DASLab/GSQ-RCO-eval) — existing intake-3046; surfaced from ISTA card.
- [Qwen4 DFlash2 drafter](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) — existing intake-3435; surfaced from Strata README.
- [Upstream IQ3 grid/sign-mask staging patches](https://github.com/shinbunbun/llama-cpp-p100-patches) — new candidate; included in surfaced_sources; surfaced from iq_kernels.cu:2030–2032 @6328e2f.

## Validation and artifact audit

Twelve anchors (four per entry) built with the requested venv Python and `EPYC_VIDYA_RAW_ANCHOR_ROOT`, invoking `build_verified_anchor(...)`; each quote is an exact substring of its saved `.txt` and verified against the retained raw artifact. No `anchor_mark` is written. JSON schema/key, anchor coverage, status labels, source dedup and artifact hash checks accompany this report. Source code remained unchanged; build/test outputs stay outside the source checkout. No git stash/commit/push, production edits, inference or hardware benchmark runs.

Test results are recorded in the accompanying validation receipt. Initial drafting pytest collection failed because `tests.terminal` could not resolve; retry with terminal PYTHONPATH still failed. This is an environment/packaging limitation, not a drafting assertion failure. It does not certify target-family behavior. Standalone suffix test result is recorded separately; it establishes CPU unit behavior, not target-model speculative parity or speed.

Artifact audit: clean

Next: Stage-3 owning session reviews D02-A1–A6, binds empirical manifests and routes approved tasks through existing Qwen4/quantization owners.
