# Stage-2b Wave-1 — worker w1l (run intake-20261224-dec24, policy stage2-quality/v1)

<!-- ENTRY: intake-4533 -->
## intake-4533 — Multi-layer Indexer: Overlapping Selection and Attention in DeepSeek Sparse Attention (arXiv 2611.03768v1)

**Authors:** Serdarcan Dilbaz, Arjun Krishna, Kiran Kamble, Daniel M. Bikel (Writer AI Research). **License:** CC BY 4.0.
**Read depth:** FULL (all 4 chunks, 79,802 extracted chars, receipt `receipts/w1l_reads.json`). **Verdict:** `worth_investigating`. **Relevance:** medium.
**Expanded from:** intake-4511 (FlashAdapter-KV). **Source revision:** `https://arxiv.org/html/2611.03768v1`.

### Mechanism

DeepSeek Sparse Attention (DSA) is the attention of DeepSeek-V3.2 and the GLM-5 family. It puts a *lightning indexer* in front of every layer. The indexer is a small multi-head ReLU-weighted bilinear scorer (Eq. 1) that scans every cached index key and keeps the top k=2048 tokens. Sparse MLA then attends only those rows. Sparse attention costs the same at any context length L, but the scan grows linearly with L. On an H100, timing the kernels in isolation, the scan becomes the largest term on the attention side beyond a few tens of thousands of tokens, about two thirds of it at 128K (Figure 1). The top-k set is the only link between the indexer and attention, yet the two run one after the other.

The paper's observation is that adjacent DSA layers select overlapping sets. On GovReport the Jaccard overlap is about 0.42 (DSV3.2) and 0.26 (GLM-5) from 16K to 128K. So layer ℓ can attend the selection already made by the previous indexer layer, and its own indexer can run at the same time as its attention, feeding the next layer. Equation 2 writes this as σ(ℓ)=π_k(p(ℓ)), with lag depth k independent of IndexCache's retention 1/r. k=0 gives standard DSA or IndexCache; k≥1 gives MLI or the IndexCache+MLI composition.

The portable realization changes no kernel. Inside SGLang's decode path, the indexer's projections, its paged index-key scan and its top-k are queued on a second CUDA stream at the layer input. They are joined at the layer that consumes the selection. Tensor references are held until the join so the allocator cannot reuse them, and the whole fork/join is captured once into the decode CUDA graph (Figure 2). Every selection is still recomputed every step with the production kernels, so the selections are bit-identical to the serial schedule; only which layer consumes each one changes. An optional fused kernel computes sparse attention and the indexer prefix scan in one launch.

The paper also gives a quality-recovery recipe: indexer-only distillation (about 0.5% of parameters, 0.5·KL + 0.5·Plackett–Luce ListMLE on the consumer layers' teacher rankings, 300 AdamW steps), applied identically to IndexCache for paired comparisons.

### Quantitative findings (8×H200, TP8, fp8 KV, SGLang v0.5.16)

- **MLI alone (r=1, one request):** +19.8 to +26.1% decode on DeepSeek-V3.2 (fused kernel) and +14.4 to +16.8% on GLM-5 (deferred stream), from 10K to 195K. The indexer-free ceiling (IndexCache 1/32, two indexers left) is +31% / +24%, so MLI hides about four-fifths and two-thirds of the exposed scan. Neither a high-priority stream nor lag depth 2-3 changes the gain (Table 3), so scheduling is not the limiter.
- **Composition at equal retention:** up to 14.5% faster than IndexCache at 1/2 on DSV3.2 and 9.8% on GLM-5, and 7.9% / 5.1% at 1/4. The margin grows with context and approaches parity at 1/32.
- **Free halving:** IndexCache+MLI at 1/r beats IndexCache at 1/2r. At 128K, 1/4+MLI reaches 1.32× base against IndexCache 1/8's 1.28× while keeping twice the fresh selections. This survives the parity correction (the authors' build is 0.4-1.1% slower than stock on IndexCache arms) by 2-6 pp on DSV3.2 and up to 3 pp on GLM-5.
- **Concurrency limit (Table 5):** at 64 requests MLI alone is −2.2% and the composition trails IndexCache by up to 4 points. At 43 requests and below MLI alone is +4.3 to +11.3%, and at the longest context the composition leads IndexCache by up to 6 points. Under attention data-parallelism the per-request gain shrinks to +3.9% / +5.8%. The authors attribute the limit to HBM bandwidth that attention and the FFN leave idle; they state this was not profiled directly.
- **Quality:** MLI alone stays within 0.4-0.8 points of base on LongBench and LongBench v2. On RULER it is −2.1 on DSV3.2 (the CI excludes zero) and +2.3 on GLM-5. Through 1/8 the composition costs at most one to two points over IndexCache, and the CIs span zero on LongBench and LBv2. Collapse happens at IC 1/16 on GLM-5 (RULER −61.3%) and IC 1/32 on DSV3.2 (LBv2 −29.8%). Distillation rescues GLM-5 1/16 (RULER −7.4, needle 1.00) but is neutral to slightly negative at mild retention: distilled DSV3.2 RULER sits 3-4 points below base for the composition. All quality numbers are single-seed.

### Methodological assessment

The serving protocol is unusually careful. Every arm of a cell runs in one Slurm job with base booted first and last (drift ≤2%, observed ≤0.4%). Engagement markers prove the overlapped path was captured on every TP rank. A stock-release parity control bounds bias to ≤1.1 pp, within-boot SE is 0.01-0.03 tok/s, and between-cell replicate deltas are ≤0.8%. The weaker points:
1. Quality rests on single seeds, with LongBench v2 at 0.2-point-per-question resolution.
2. The bandwidth explanation is an inference.
3. Figure 1's 2/3-of-attention-side figure is an isolated-kernel H100 measurement, not end-to-end decode.
4. The gain is concentrated in one regime: few requests at long context.

The Section 5.6 text also prints the DSV3.2 equal-speed RULER CI as [−5.9,−0.6], while Table 10 prints [−6.0,−0.7]; this is a cosmetic discrepancy.

### Transferability to MI210 (gfx90a) and EPYC 9655

**Qwen4-35B-A3B QSA on one MI210 is the relevant target.** Our production long-context model has a native QSA indexer (`indexer_n_heads=4`, 4-token pooled keys, 10 QSA layers placed every `full_attention_interval`-th layer, GDN layers in between; `build_qsa_top_k` in `llama.cpp/src/models/qwen4exp.cpp@b50185a54`).

The 2026-12-12 rocprofv3 profile puts QSA attention plus top-k at 17.17% of decode wall at 256K (7.55% sparse attention, 6.38% `k_top_k_w34c`) and 15.69% at 704K. That leaves an indexer-side ceiling of roughly 9.6% at 256K. Holding the first QSA layer serial (1 of 10) and applying the paper's realized fraction (two-thirds to four-fifths) gives a working hypothesis of about 6-7% decode at 256K, single slot. This is an estimate; local MI210 empirical evaluation is deferred to Stage 4.

The regime matches: we serve long context at np=1 on an A3B MoE whose batch-1 kernels leave most of the 104 CUs and much of the ~1.6 TB/s HBM2e idle, which is where the paper sees its gain. The side-stream window in Qwen4 is wider than in DSA: three GDN layers plus MoE lie between QSA layers, compared with one attention+FFN in DSA. The flip side is that the reused selection comes from 4 layers back, so the cross-layer overlap premise is unverified for our architecture.

On the implementation side, the fork already has concurrent-event fork/join with graph capture (`ggml_backend_cuda_graph_optimize`, `GGML_CUDA_GRAPH_OPT=1`, single device). Its branch detector only accepts local fan-outs where every node between fork and join belongs to a branch, so a cross-layer join needs a dedicated pass. That is engineering scope, not a blocker. MLI uses no FP8 MFMA and runs the existing HIP top-k unchanged, so the CDNA2 datatype gap does not apply.

The fused attention+scan kernel was a win only with many index heads per rank (DSV3.2: 64). With 4 indexer heads, Qwen4 is further from that than GLM-5 is, so the deferred-stream form is the one to try.

**EPYC 9655:** our CPU DSA ports (deepseek32/glm-dsa/DS41) apply the selection as a mask over dense attention, and decode is DRAM-bound (539 GB/s at 96 threads). The paper itself shows the gain disappearing once bandwidth saturates, so a core-split overlap on Zen 5 is low-value → monitor.

**Colab:** the indexer-only distillation recipe is small. An MLI span-rule arm could be added to the existing COLAB-QSA-SOFTMAX-POOL-INDEXER-1 budget (2-6 G4-h), but only if the quality gate fails, because the paper shows distillation matters mainly at aggressive retention.

### Recommendations (actionable ledger)

- **w1l-A1 (immediate, 0 GPU):** QSA-MLI-XLAYER-OVERLAP-SCREEN-1. On the retained `qsa_topk_traces_20261212` (32K/130K, 10 layers × 64 steps), measure the Jaccard and recall@k of QSA layer j against j−1 and j−2 per step. Use the same-layer previous-step overlap as a reference. GO if the mean depth-1 Jaccard is ≥0.26 at both contexts.
- **w1l-A2 (queued, conditional):** QSA-MLI-STREAM-1 MI210 prototype. Behind an env flag, QSA layer j attends layer j−1's top-k while indexer j runs on a side HIP stream joined at QSA layer j+1, inside hipGraph capture. Gate it as a lossy arm: single-slot decode at 32K/256K/704K with base-first/base-last drift control, KLD against the A/A floor on PHOTON windows, and the INF-59 quality gate. KEEP at ≥+3% decode at 256K.
- **w1l-A3 (queued):** extend the QSA-GVR-TOPK-1 capture to also dump per-layer top-k at 256K/704K, so A1 can be repeated where the indexer share is largest.
- **w1l-A4 (knowledge):** MLI gains belong to the low-concurrency long-context regime. Any MLI row states np/ctx/metric with every number and is not judged at high slot counts.

### Expansion

`github:arjunkrishnak/dsa-multi-layer-indexer` (official code): **decision `skip`**, reason `concrete_technical_nontransfer`. It is an SGLang/CUDA overlay with an NVIDIA fused DSA kernel for 8×H200 TP8. The paper fully specifies the schedule, the override flags and the distillation recipe, and the gating step A1 is a trace-only screen. Recheck if A1 returns GO and A2 needs reference join/lifetime handling, or if a DSA model is served on the GPU path.
