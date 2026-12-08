# PHOTON retrofits and Basalt HC overlap audit

Date: 2026-12-08  
lane_head: 204d5bb540ca46a5484b8304b159790418ef9de5  
Cluster: d10-photon-basalt-hc-overlap  
Intake IDs: intake-3714, intake-3715, intake-3716, intake-3717, intake-3731

1. Could a trained hierarchy or frozen-model sidecar reduce total context traffic enough to change our serving design?
2. Which invariant transfers to MI210 wave64 and Zen 5 SIMD: bounded state, exact backing recovery, or scratch/input disjointness?
3. Would quality drift, restoration traffic, restrictive licenses or an allocated-buffer overlap overturn the headline?

The immediate correctness lead is Basalt's BF16-HC write overlap. The inspected local paths already implement protection against the same class of allocator/fusion hazard; this audit establishes source-level safeguards, not runtime clearance. PHOTON, Lux, Rebuilt and the inline compressor are different architectures and evidence levels and must not inherit each other's quality or speed claims.

## Per-source verification

### intake-3714: PHOTON: Hierarchical Autoregressive Modeling for Lightspeed and Memory-Efficient Language Generation

Source: https://arxiv.org/abs/2512.20687v2  
Verification: dive-verified; read_depth: PARTIAL.

| Claim | Verdict | Exact Locator & Evidence |
|---|---|---|
| The context chunker can concatenate chunk representations followed by a linear projection, or use one-dimensional convolution; this study uses concatenation. | CONFIRMED | §2.1.1 Context Chunker; raw_text/intake-3714.txt: “In practice, 𝒞 θ ( l ) {\mathcal{C}}^{(l)}_{\theta} can be implemented by concatenating the representations within a chunk, followed by a linear projection or a one-dimensional convolution. This study utilizes concatenation as a representative instantiation. C” |
| The implemented context converter uses one-dimensional convolution to expand a latent into conditioning vectors. | CONFIRMED | §2.1.2 Context Converter; raw_text/intake-3714.txt: “In our implementation, 𝒰 θ ( l ) {\mathcal{U}}^{(l)}_{\theta} is a one-dimensional convolution that expands a single vector into R l R_{l} conditioning vectors. Context Decoder. Given U g − 1 ( l ) U^{(l)}_{g-1} , t” |
| Exact RecGen equivalence to bottom-up HierGen requires bottleneck recursive consistency; the regularizer encourages this condition. | PARTIAL | §2.3.3 Recursive Consistency and Equivalence; raw_text/intake-3714.txt: “A sufficient condition for exact equivalence to HierGen with bottom-up re-encoding is bottleneck recursive consistency , namely X ^ ( L − 1 ) = X ( L − 1 ) \widehat{X}^{(L-1)}=X^{(L-1)} . Under this condition, we have A ^ g ( L ) = A g ( L ) \widehat{A}^{(L)}_” |
| Reported perplexity and zero-shot quality are evaluated under teacher-forced HierGen; consistent likelihood-based RecGen evaluation is left for future work. | CONFIRMED | Appendix B.3 Evaluating Likelihood of RecGen; raw_text/intake-3714.txt: “We therefore report perplexity and zero-shot results under standard teacher-forced execution, i.e., HierGen, and leave a more rigorous likelihood-based evaluation of RecGen for future work. Dependence on Reconstruction Weight α \alpha . Figure 5(b) compares the rec” |

Low-rate global state can reduce MI210 HBM and Zen 5 DRAM traffic. A frozen-model retrofit needs separate quality evidence; paper TPM is not an EPYC speed forecast.

Evidence scope: PARTIAL: targeted architecture, generation, experiment/table and Appendix B.3/C excerpts from supplied paper HTML; not every reference or derivation read. No external fetch or measurement. Version date is v2 date, not original submission.

- Small 600M/900M/1.2B trained hierarchical architectures are not plug-in compression proofs for an arbitrary frozen GGUF.
- Main results use reconstruction weight alpha=0.0; Appendix B studies other strengths.
- The abstract says only the hierarchical decoder stays on GPU, but §2.3.3 explicitly retains the top-level encoder streaming update.
- Paper HTML carries CC BY-NC-ND 4.0; this is not evidence that third-party runtime implementations are permissively licensed.

Reported results (source claims; no local reproduction):

- Table 1, 600M, DGX H200, DE 128 input/2048 output: HierGen 70.43 K tokens/s, KV 0.023 GiB/sample, TPM 3062.17 K tokens/s/GiB; vanilla 1.69, 0.230, 7.35 respectively; concurrency and repeat n not specified in the cited protocol.
- Table 2, same 600M DE shape: RecGen 163.71 K tokens/s, KV 0.012 GiB/sample, TPM 13642.50; this is throughput per KV memory, not a 1000x single-stream decode measurement.
- Table 1, 600M: WikiText PPL 29.9055 for PHOTON versus 22.3793 vanilla (lower is better). PF uses 2048 input/128 output.

### intake-3715: Lux (PHOTON-R)

Source: https://github.com/Altena-Works/Lux  
Verification: dive-verified; read_depth: FULL.

| Claim | Verdict | Exact Locator & Evidence |
|---|---|---|
| Lux describes a 100%-frozen base-model retrofit combining hierarchical KV compression, dynamic raw restoration and CUDAGraph decoding. | CONFIRMED | README introduction; raw_text/intake-3715.txt: “Lux（内部エンジン名 PHOTON-R）は、既存の学習済み Transformer や GGUF モデルに対し、ベース重みを一切改変せず（100% 凍結）に階層型 KV 圧縮・動的 Raw 復元・高速 CUDAGraph デコードを導入する推論エンジンです。富士通の階層型アーキテクチャ PHOTON（ arXiv:2512.20687 ）および kmizu/photon-pl” |
| The README identifies 313.2x as the reduction in GPU-resident KV slots, rather than the paper throughput multiplier. | CONFIRMED | README 測定結果を読む際の注意点; raw_text/intake-3715.txt: “したがって 313.2x は GPU 常駐 KV スロットの削減率であり、論文（ arXiv:2512.20687 ）の 118B 事前学習モデルによるスループット倍率とは前提が異なります（実測の単流 Decode 高速化は 32K で 4.60x ）。公開読解 6 群平均は 50.21 （Full-KV 比 101.8% ）に達していますが、12K–58K の 4 択推論である LongBench v2 Std （ 25.0 vs Full-KV 33.” |
| The compressed-only ablation drops 16K quality to 0.0%; the reported reading performance uses raw restoration and backing storage. | CONFIRMED | README 測定結果を読む際の注意点; raw_text/intake-3715.txt: “動的 Raw 復元を無効にした圧縮単体（ Compressed-Only ）では 16K 品質評価が 0.0% に低下するため、Lux の読解性能は圧縮 KV の大域走査・Zero-Breaker 保証・動的 Raw 復元（CPU 側 k8v4 バッキング併用）と Clean-State Co-Refresh の組み合わせによって成り立っています。したがって 313.2x は GPU 常駐 KV スロットの削減率であり、論文（ arXiv:2512.20687 ）の 118B” |
| The README names Lux (PHOTON-R) Noncommercial No-Fee License 1.2 and requires separate prior written permission for commercial use. | PARTIAL | README ライセンス; raw_text/intake-3715.txt: “Lux (PHOTON-R) Noncommercial No-Fee License 1.2 （非商用・無償利用ライセンス）で公開しています。商用利用には別途事前の書面許諾が必要です。 About ” |

Treat Lux as a design and ablation lead for MI210/Zen 5 tiered context. The source does not establish a permissive component or a compression-only quality success.

Evidence scope: FULL supplied GitHub page/README snapshot, not linked docs or source tree; no repo SHA or publication date in fetched text. Full license text unavailable under this read-only raw-source contract.

- Actual LICENSE 1.2 body is not included in the supplied raw text, so redistribution, modification and paid/internal-service edge cases are NOT fully verified.
- Compressed-only quality collapse makes CPU backing traffic and retrieval latency load-bearing costs.
- README claims 118B pretrained paper model; supplied paper tables instead show 600M/900M/1.2B parameters, and Appendix C describes a 134B-token dataset. Do not propagate 118B as parameter count.

Reported results (source claims; no local reproduction):

- README self-report, RTX 5070 Ti 16 GB, Qwen3.5-4B BF16 frozen base: 1M context at 9.59 GB and 57.07 tokens/s, TTFT 312.7 s; repeat n not stated.
- README public reading six-group mean 50.21 vs Full-KV 49.31; LongBench v2 Std 25.0 vs 33.3.
- 100% bilingual recall uses two extraction tasks; GPU large-benchmark results cover Qwen3.5-4B, not real-weight Inkling/MoE/MLA GPU validation.

### intake-3716: PHOTON Rebuilt

Source: https://github.com/kiyo2010/Fujitsu-Kozuchi-PHOTON-Rebuilt-Ver  
Verification: dive-verified; read_depth: PARTIAL.

| Claim | Verdict | Exact Locator & Evidence |
|---|---|---|
| The independent, unofficial implementation converts compatible GGUF models to .photon HierGen bundles containing original weights, hierarchy weights and configuration, preserving original weights byte for byte. | CONFIRMED | README introduction; raw_text/intake-3716.txt: “PHOTON Rebuilt converts compatible GGUF text models into .photon bundles for local inference with PHOTON HierGen. Shino Engine is the runtime that runs these bundles. A bundle contains the original model weights, hierarchy weights, and runtime configuration. The original wei” |
| Matching hierarchy weights are verified by SHA-256; missing matches trigger sidecar calibration with the base model fixed. | CONFIRMED | README Select a GGUF and convert; raw_text/intake-3716.txt: “Matching hierarchy weights are verified by SHA-256. If no matching weights are available, the converter calibrates the sidecar with PyTorch or the native backend while keeping the base model fixed. For automatic backend selection use --calibration-back” |
| The README warns that conversion can reduce response quality and engine issues can reduce long-document reading accuracy. | CONFIRMED | README Known issues; raw_text/intake-3716.txt: “Known issues: The model converter may not convert some models correctly, which can reduce the quality of the model's responses. Inference engine issues can reduce accuracy on long-document reading and comprehension tasks. Pull requests that fix these issues are welcome.” |
| The original implementation uses the PHOTON Rebuilt Noncommercial No-Fee License; noncommercial no-fee use has no duration or scale limit, while other components retain their own terms. | PARTIAL | README License; raw_text/intake-3716.txt: “The PHOTON Rebuilt Noncommercial No-Fee License applies to the project's original implementation. Noncommercial, no-fee use has no duration or scale limit. The original PHOTON research, llama.cpp, and model weights retain their respective terms. Fujitsu's introduction to PHO” |

Bundle preservation is useful on MI210 and Zen 5, but calibration and quality validation determine adoption value. Noncommercial/no-fee restrictions require exact-text review before code reuse.

Evidence scope: PARTIAL targeted README excerpts; linked format, CUDA guide, LICENSE and implementation were not fetched/read. Remote repo SHA/date unavailable; dependency pin is explicitly observed.

- Full LICENSE body is not in raw snapshot; exact permission wording, redistribution and derivative conditions cannot be inferred.
- Conversion and generation checks do not establish recursive-generation equivalence or long-context fidelity.
- Pinned dependency revision is 527b67126edabbaec810786ef4ffa98046f6e7b0, not local frozen production. Build instructions must not be executed against production.

Reported results (source claims; no local reproduction):

- README Windows ARM64 RTX Spark N1X CUDA Toolkit 13.5.1: about 49 tokens/s versus about 34 Vulkan; context, output length, concurrency and n absent, so not an EPYC comparison.
- Portable CPU check verifies native token/continuous input paths and explicitly is not a model-quality result.

### intake-3717: Basalt 0.7.1

Source: https://github.com/jesdga95/basalt/releases/tag/v0.7.1  
Verification: dive-verified; read_depth: FULL.

| Claim | Verdict | Exact Locator & Evidence |
|---|---|---|
| The prompt HC read that sums MoE combine wrote row scales and a BF16 row image over the combine inputs. | CONFIRMED | Release Highlights: Long prompts, #1540/#1564/#1561; raw_text/intake-3717.txt: “Since a change shortly before 0.7.0, the prompt path's hyper-connection read that sums the MoE combine wrote its row scales and its BF16 row image over the combine's own inputs. On a pack with BF16 hyper-connection matri” |
| The first BF16-HC NVFP4 pack lost prompt tails around 2K tokens: 1965 worked and 2222 failed; the current FP8-HC pack was unaffected. | CONFIRMED | Release Highlights: BF16 first NVFP4 upload; raw_text/intake-3717.txt: “a prompt read as one chunk drifted from layer 2 on past the first few hundred rows of a chunk and lost its tail from about 2K tokens: 1,965 tokens read correctly, 2,222 did not, and the last instruction was no longer followed. The writes now sit outside the combine's in” |
| The release moves writes outside combine inputs and makes its layout check fail on overlap. | CONFIRMED | Release Highlights: layout check; raw_text/intake-3717.txt: “The writes now sit outside the combine's inputs, and the layout check fails when they overlap. The current pack (FP8 hyper-connections) was not affected. Inkling 2 Mini answered "!!!!" with ” |
| Batch-dependent rounding in int8-row projections and HC reads is unified; the release reports identical tokens at 2, 8, 32 and 64 requests. | CONFIRMED | Release Highlights: tokens alone and batched; raw_text/intake-3717.txt: “every width now runs one kernel family with the rounding of a solo window, and tools/batch_identity.py gives identical tokens at 2, 8, 32 and 64 requests. Identical tokens cost about 5 to 6% at 32 and 64 reques” |

Adopt the overlap invariant and regression shape on both MI210 and Zen 5. Existing guards materially address this defect class, but a bounded long-prompt test remains the way to validate allocated runtime graphs.

Evidence scope: FULL supplied release page @ tag v0.7.1 / short SHA 7f065b4 (no remote source checkout). Local production source @32a68f0 and HIP worktree @7c367be audited read-only; exact paths/lines in deep dive. Tests inspected, not executed. Cross-reference intake-3584 was supplied by operator; its raw text was not read.

- Local source already documents and guards a closely related late-read allocator-reuse defect; a Basalt defect is not evidence that current local production is broken.
- No local runtime or GPU test was run; inspected production and one relevant experimental tree do not exhaust all worktrees or prove deployed binary identity.

Reported results (source claims; no local reproduction):

- Release 0.7.1 tag 7f065b4 reports 1965-token passing / 2222-token failing boundary on the first BF16-HC pack before the fix; not a local reproduction.
- Release solo verification latency, RTX 5090 at 400 W, int8 KV/PLE RAM/DFlash 2, n=8 ABBA, microseconds per round (lower better): conversation/structured/prose 4949/6503/4445 vs 5120/6608/4639; NVIDIA-only source measurements.

### intake-3731: Learned PHOTON-style KV compressor on frozen Inkling-2-Mini in Basalt

Source: inline:orenoa7-photon-kv-compressor-basalt  
Verification: stage1-unverified; read_depth: PARTIAL.

| Claim | Verdict | Exact Locator & Evidence |
|---|---|---|
| All reported compressor performance/quality claims | PARTIAL | Exact locator_note: inline:operator-paste-2026-12-08-orenoa7-photon-kv-compressor-basalt (distilled from the X post by @orenoa7, 2026-12-07 02:29 UTC, its 4 screenshots' captions in text, its quoted post of 2026-12-06 05:05 UTC and one self-reply). Distilled paste only; no primary verification, claim_anchors: []. |

The learned sidecar is a promising MI210/Zen 5 KV-bandwidth probe, conditional on independent quality and total-traffic validation. The inline digest cannot establish the reported speed or parity.

Evidence scope: Only supplied distilled operator paste read; original X posts, four screenshots, code and numeric artifacts unavailable.

- Inline digest is not primary post/screenshots/code verification; no claim anchors are permitted.
- 12.53M trainable parameters and 2.9 MB exported compressor need artifact/dtype clarification; the latter may exclude reconstructor.
- Compression runs after prefill, so this is not a prefill-memory solution.

Reported results (source claims; no local reproduction):

- Unverified digest: 12.53M trainable parameters; 100 steps / about 15 minutes; about 2.9 MB trained compressor.
- Unverified single DGX Spark: 256K decode 20.04→35.43 tokens/s (+77% reported), -77.6% global KV length; concurrency, generation length and repeat n absent.

## Hardware & Local Codebase Grounding

All local inspection was read-only. Source checkout `/mnt/raid0/llm/llama.cpp` HEAD is `32a68f07aa52a7ece99bcccd365119071bb7feea` (@32a68f0); inspected tracked files have no status modifications. Relevant HIP worktree `/mnt/raid0/llm/worktrees-cow/worktrees/s1-qwen4-hip-fuse-20261204` HEAD is `7c367be7705a9bf15ca764c7314bfcbdf3955376` (@7c367be); inspected hc-fuse and ggml-cuda files have no diff. Neither source path proves which binary serves traffic.

### HC hazard audit: exact finding and limits

| Path and exact locator | What was inspected | Conclusion |
|---|---|---|
| `/mnt/raid0/llm/llama.cpp/src/models/qwen4exp.cpp:250` and `:290` @32a68f0 | Mix RMS/gamma, low-rank gate, mean; combine `residual + repeat(block_out)*weight`; MoE result feeds combine at :409/:412. | Correctness depends on late-read lifetime of block_out, injection and residual, not only tensor dimensions. |
| `/mnt/raid0/llm/llama.cpp/ggml/src/ggml-cuda/hc-fuse.cu:74` and `:113` @32a68f0 | F32 combine reads res/bo/inj and writes dst; mix-tail reduces H streams; no row-scale/BF16 image scratch writes in these kernels. | No exact Basalt scratch layout here; overlapping bo/inj/dst would still be hazardous because inputs are broadcast across threads. |
| `/mnt/raid0/llm/llama.cpp/ggml/src/ggml-cuda/hc-fuse-plan.h:6` and `:195` @32a68f0 | Historical comments document hc_inject reusing block_out and head dst inside u. Executable guards check global single-use at :69, dst/input intervals at :214, intervening writers at :222, fixed-point fallback at :281. | Same fundamental hazard already recognized and guarded; comments are historical attribution, current guard code is the evidence. Only exact same-index residual alias is accepted for combine. |
| `/mnt/raid0/llm/llama.cpp/ggml/src/ggml-cuda/ggml-cuda.cu:6166` and `:6225` @32a68f0 | Planner invocation and skip/anchor execution wiring; planning limited to single-stream graphs. | Protection is called by the local graph execution path, not an unused helper. |
| `/mnt/raid0/llm/llama.cpp/ggml/src/ggml-alloc.c:22`, `:638`, `:746`, `:809` @32a68f0 | In-place whitelist, same-layout and ownership/output guards, child/view tracking and release after last graph consumer. | Legal reuse under the unfused graph can become unsafe after delayed fused reads; allocator alone cannot prove a fusion safe. |
| `/mnt/raid0/llm/llama.cpp/ggml/src/ggml-cuda/dsv4-hc.cu:140` and `:257`; `/mnt/raid0/llm/llama.cpp/ggml/src/ggml.c:6882` @32a68f0 | DSV4 post reads x/residual/post/comb; output created as fresh F32 tensor with all four declared sources. DSV4 ops absent from allocator in-place whitelist. | No ordinary graph-allocation route to residual alias found. Kernel itself would be unsafe for forced in-place residual because it mixes streams, unlike elementwise combine. |
| `/mnt/raid0/llm/llama.cpp/ggml/src/ggml-cpu/hc-fuse-cpu.cpp:415`, `:53`, `:580` @32a68f0 | Actual CPU fast planner checks inputs/intervening writers to fixed point; cache hash includes addresses; combine SIMD writes 64-byte-aligned thread slices with 16-lane AVX-512 math. | CPU shares the defect class and has an implemented guard. Header's default-OFF comment is stale: :33 defaults the flag to 1; runtime env still matters. |
| `/mnt/raid0/llm/llama.cpp/tests/test-hc-fuse-plan.cpp:1`, `:25`, `:333` @32a68f0 | Existing regression source models CPU-expert/offload splits, cross-split consumers and partial dst overlap; dimensions configurable through HC_TEST_DIMS. | Meaningful pre-existing coverage; no test was run in this artifact-only task. |
| `/mnt/raid0/llm/worktrees-cow/worktrees/s1-qwen4-hip-fuse-20261204/ggml/src/ggml-cuda/hc-fuse-plan.h:235`; `ggml-cuda.cu:1830`, `:1935`, `:6933`; `hc-fuse.cu:147` @7c367be | BF16 seam eligibility requires private single-use F32 output, no view/output flag and no overlap with GEMM sources. Full F32 allocation is retained, packed BF16 producer/reader mode is tracked and cleared/rebuilt per graph. | BF16 storage is intentional and bounded inside its own output allocation; existing HC address guard still protects delayed reader. This is not a separate BF16 image written into live MoE inputs. |
| `/mnt/raid0/llm/worktrees-cow/worktrees/s1-qwen4-hip-fuse-20261204/ggml/src/ggml-cuda/qwen4-hc-fuse-plan.h:410`, `:455`, `:505`, `:563` @7c367be | Whole-HC scratch binding checks dst/x/gamma/lo/xn and intervening writers; combine checks expert/scales/weights/shared-gate inputs; folded batch combine rejects residual/dst overlap. | Newer whole-HC/MoE fusion also has explicit protections, including scratch and folded paths. Header default T gate is small-batch (8), so long prompts can execute other paths. |
| `/mnt/raid0/llm/worktrees-cow/worktrees/s1-qwen4-hip-fuse-20261204/ggml/src/ggml-cuda/mmq-q8-m1.cu:1938`; `hc-fuse.cu:84` @7c367be | Prequant values/scales use separate cudaMalloc storage with size checks and gfx90a-family/single-stream gates; overlapping producer address reuse invalidates cached association. | No graph-buffer row-scale overlap identified in this inspected cache producer path. |

**Audit verdict:** a local historical analogue exists, and current inspected GPU/CPU planners guard it. No present unguarded instance of the exact Basalt row-scale/BF16 overwrite was established. This is limited to the named files and two source revisions; it does not prove all worktrees, generic backend fusions, graph captures, manually aliased tensors or serving binaries safe. No kernels, running processes, handoffs or production files were changed.

### Transfer to both hardware targets

| Technique | MI210 gfx90a / CDNA2 | Zen 5 EPYC 9655 |
|---|---|---|
| PHOTON low-rate hierarchy | 64 GB HBM2e benefits from fewer global KV reads. Use BF16/FP32 rather than native FP8/FP4 assumptions; batch chunk projections into matrix tiles, bound local-attention LDS below 64 KB and map reductions to wave64. Quantized weights need explicit packing/dequantization. Training or calibration remains a separate cost. | Fewer DRAM KV reads can help bandwidth-bound decode at 96T/192T; contiguous chunks and 16-FP32-lane AVX-512 reductions transfer. BF16 projections can use available BF16 instructions; VNNI requires an explicit integer quantization path. NPS4 placement and thread count need controlled comparison. |
| Lux compressed + Raw | GPU-resident slot savings can trade for CPU RAM and host-link transfers; asynchronous restore and stable graph addresses are substantive HIP work. Measure total bytes and p95 recovery latency, not slot count alone. | Raw backing is local DRAM but retrieval scans, packing and restores still compete for memory bandwidth. k8v4 requires a concrete packing/scaling specification before port estimates; cost is medium/high until internals are read. |
| Rebuilt GGUF bundle | Byte-preserved base weights do not guarantee calibrated hierarchy quality. HIP backend/native latent-path plumbing is an estimated medium/high port cost, not a rejection reason. Keep experimental dependency separate from production. | First inspect metadata and token/continuous-input agreement without inference benchmarks; vectorize pooling/projection only after exact path checks. Bundle duplication affects disk/RAM capacity, not proof of speed. |
| Basalt disjoint writes | Byte-range safety is independent of warp size and dtype. Include quant scales, packed row images and all fused reads; wave64 concurrency can expose partial alias races. Existing guard fallback has value even if it costs fusion. | SIMD and threadpool workers create the same partial-alias hazard. Preserve exact same-index exceptions only where every worker reads its own element before writing; DSV4 stream mixing does not meet that rule. |
| Inline learned compressor | Weighted pooling/low-rank reconstruction are BF16-compatible; exact tail/landmarks introduce gathers and metadata. No DGX Spark speed number transfers without measuring full HBM/link traffic. | Small compressor may fit caches, but must save more DRAM traffic than projection/gather work adds. Looped-model per-loop KV savings require separate quality checks; 100 training steps do not prove generality. |

### Bounded probe contract

Question: can allocated HC fusion graphs overwrite still-live inputs at row/chunk boundaries? Begin with the existing planner regression in an authorized experimental tree, injecting adversarial offsets, partial aliases and sentinel tails before any model run. Then compare fused/unfused layer outputs and final greedy tokens for BF16-HC prompts at 1965/2048/2222/4096/8192 tokens, using ubatch boundaries and CPU-expert split variants. Run batch identity at 1/2/8/32/64 only after the cheap gate passes. Stop on the first overlap or mismatch; preserve input ranges, graph plan, revision and failing row. A deterministic identity question needs no throughput sample-size claim. This task did not execute those probes.

For compression, separate exact-KV, compressed-only and compressed+raw; fixed prompts must include late instructions, multi-needle, long code and long generation. Predeclare acceptable quality loss, report TTFT/steady decode and all memory tiers, and stop if quality fails or traffic saved cannot repay compressor/restoration work. Use bounded paired runs only after a correctness pass. CPU performance runs require the repository memory-bandwidth preflight; MI210 runs require linkage/residency evidence sampled during execution. Neither was run here.

### License disposition

Lux README explicitly names **Noncommercial No-Fee License 1.2** and says commercial use requires prior written permission. Rebuilt README explicitly limits its original implementation to noncommercial/no-fee use with no duration/scale limit and preserves separate research/llama.cpp/model terms. Neither supplied page contains the actual LICENSE body: exact redistribution, modification and paid-service clauses are **NOT-FOUND-IN-SOURCE**, not assumed permissive. No license approval or source-code reuse is inferred. Paper HTML's CC BY-NC-ND 4.0 label likewise is not a runtime license grant. A subsequent source intake must obtain exact license texts; this task was restricted to the assigned fetched files.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-D10-1 | intake-3717 | UNASSIGNED; owning intake session routes | probe: Experimental HC alias regression: poison/check row tails at 1965, 2048, 2222, 4096 and 8192 tokens; use ubatch 512/2048/4096, BF16 HC, fused on/off, CPU-expert splits and batch widths 1/2/8/32/64; require no overlap with live MoE inputs and matching outputs. | MI210 gfx90a + Zen 5 CPU |
| A-D10-2 | intake-3715 | UNASSIGNED; owning intake session routes | probe: Acquire the actual Lux License 1.2 and Rebuilt LICENSE bodies and identify redistribution/modification/commercial/paid-service clauses before any component reuse; README restrictions already exclude blanket permissive adoption. | MI210 + Zen 5 adoption |
| A-D10-3 | intake-3714 | UNASSIGNED; owning intake session routes | probe: Independent learned chunker/converter sidecar: exact KV versus compressed-only versus compressed+raw; sweep chunk ratios 2/4/10, retain exact tail, score long retrieval and continuation drift; include training/calibration cost. | MI210 BF16/FP32 + Zen 5 AVX-512 BF16/VNNI |
| A-D10-4 | intake-3715 | UNASSIGNED; owning intake session routes | probe: Measure total HBM/RAM/backing bytes and transfer latency for compressed+raw design; include restoration frequency, TTFT, decode and p95 under one stream and bounded concurrency. | MI210 64 GB HBM2e + Zen 5 NPS4 DRAM |
| A-D10-5 | intake-3731 | UNASSIGNED; owning intake session routes | probe: Ingest primary post/artifacts and reconcile compressor export size versus trainable parameter count; reproduce window/landmark and post-prefill-only ablations. | MI210 + Zen 5 |
| A-D10-6 | intake-3716 | UNASSIGNED; owning intake session routes | probe: Validate independent byte-preserving bundle/sidecar manifest, SHA-256 association and token/latent compatibility, then test chunk-boundary and long-document quality in experimental checkout. | Zen 5 CPU first; MI210 HIP port |

These are proposed smoke-testable rows, not claims that a handoff was created or a run was completed. No source was declined. Intake-3584 is an operator-provided re-encounter cross-reference only.

## Dive-Surfaced Sources

Only literal URLs or arXiv identifiers observed in the assigned raw text are listed. Relative document names, GitHub issue numbers and remembered URLs are not expanded into invented source URLs.

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://github.com/ggml-org/llama.cpp.git | intake-3716 | Compatibility of the explicitly pinned 527b671 dependency with native token/latent input and sidecar runtime. | ingest-and-dive |
| arXiv:2502.18845 | intake-3714 | Related-work KV efficiency mechanism and evidence; title/attribution requires separate intake verification. | ingest-and-dive |

Artifact audit: clean
