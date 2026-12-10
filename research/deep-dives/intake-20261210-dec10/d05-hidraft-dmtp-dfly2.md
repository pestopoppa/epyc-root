# d05: HiDraft (intake-3825/3826), DMTP (intake-3843), vs DFly2 (intake-2988/2999)

lane_head: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969` · 2026-12-10

## Bottom line

- **HiDraft** targets our exact drafter shape (both local DFlash2 GGUFs have `sliding_window=2048`) and needs no training. There is **no code**. Probe the acceptance ceiling offline before building anything.
- **Host-DRAM offload is the least urgent part for us.** It buys concurrency capacity, not speed; selection is where the acceptance gain comes from.
- **DMTP** needs drafter fine-tuning for its gains. A released 120B checkpoint is built on the `incoai` Qwen3.8-Flash-Next DFlash2 drafter we hold; no Qwen4-35B-A3B one exists.

## Applicability

**MI210 64 GiB, PCIe Gen4 (INF-50).** All figures in this paragraph are derived estimates, not measurements. The paper's 0.31 GiB for 8 requests x 2K tokens gives about 20 KiB of drafter KV per token for its 27B drafter, so a 64-token page is about 1.2 MiB. A full refresh of about 24 far pages is about 30 MiB, roughly 1.2 ms at an assumed 25 GB/s. Our 27B DFlash2 cycle is about 39-41 ms (DF2-SINGLE-SYNC-RING-1), so PCIe bandwidth is unlikely to be the limit. At 128K, one request's full drafter KV is about 2.5 GiB, which can stay on the GPU if the target leaves room. The real cost is engineering: a page-score scan kernel, re-positioning (without it tau is 5.40 instead of 9.73), and paged drafter KV.

**Qwen3.8-27B.** The paper's strongest case (DFlash2 3.44x to 5.72x mean), but with NVFP4 on H100 and 15 drafted tokens; our drafter uses block 8. The gains concentrate in retrieval and long agentic sets.

**Qwen4-35B-A3B.** Only acceptance is reported (MRCR 256K, 3.37 to 4.55). Locally, MTP is already far ahead of DFlash2 on code, so a DFlash2 gain must also beat MTP.

**Zen 5 CPU.** There is no device tier to offload to. Only the selection idea applies, and the scan competes with verification for the same threads, so the overlap benefit is not available as described.

**Existing local evidence.** ASYMSPEC-LOSSLESS-SMOKE (windowed MTP draft KV, window 4096) lost 4.17 pp acceptance, which is the kind of loss HiDraft aims to repair. The FREELONG diagnostic's NO-GO does not apply (DA-D05-3).

**DMTP with the Qwen4 native MTP and the Colab backlog.** DMTP uses one MTP step for T1, then DFlash drafts T2..K from `[A, T1, MASK...]`. Draft-only training with target and MTP frozen is Colab-compatible in kind; the paper's GPU-hours were not found. It composes with block-16 and the selector in principle, but the layout must be fixed before a selector fit (DA-D05-6). Splicing at inference time alone is weak.

## HiDraft vs DFly2 (comparison only; 2988 is already in the KB)

| | HiDraft | DFly2 |
|---|---|---|
| Target | dense or hybrid; needs cached keys at one full-attention layer | natively sparse target with an indexer (DFly2/AngelSpec) |
| Drafter | existing, unchanged (needs RoPE) | newly trained per target |
| Drafter KV | kept for full context; unselected pages in host DRAM | none; reads target KV |
| Selection | exact attention scores at a middle layer, every step | target's indexer, shared |
| Local artifacts | no code | weights and AngelSpec repo; no MI210/CPU port |
| Lane | INF-50 (27B, Qwen4, Q38FN) | DS41 / INF-77 |

The two are not interchangeable. HiDraft is the candidate for our hybrid Qwen targets; DFly2 stays tied to sparse-attention targets. Neither paper benchmarks one against the other.

## Claim verification

| id | claim | status |
|---|---|---|
| intake-3825 | HiDraft is training-free and lossless: in each verification pass the target's attention picks the distant-context pages the drafter reads, with unselected drafter KV held in host DRAM. | Matches method s.3 |
| intake-3825 | Across eleven drafter-target pairs the authors report up to 2.6x faster decode than the sliding window, and mean DFlash2 speedup over the target rising from 2.82x to 4.04x. | Matches Table 1 / Fig. 6 (+163% max); author-reported, no replication |
| intake-3825 | For full-attention drafters at long context the authors report DSpark decoding 45% faster at 256K tokens. | Matches Fig. 7b; narrower than it reads |
| intake-3825 | In concurrent serving the authors report 2.2x more requests than GPU-resident selection at step latency close to the sliding window's. | Matches Table 2 / Fig. 8 (22/10, 40/18); H100 only |
| intake-3826 | The HiDraft repository states that code is not yet released. | Confirmed by clone |
| intake-3826 | The repository describes HiDraft as a training-free, lossless method that gives a sliding-window drafter distant context at window memory and drafting time. | Self-description; no code to verify |
| intake-3826 | The repository states that unselected drafter KV is offloaded to host DRAM and selected pages are fetched while verification runs. | Self-description; no code to verify |
| intake-3843 | DMTP has native MTP propose the first draft token and DFlash draft the rest in parallel, with MTP's hidden state added as a residual on the first token's embedding. | Matches s.4 |
| intake-3843 | The authors report up to 35.64% longer accepted length than DFlash2 on long-context workloads and 17.10%-23.75% higher serving throughput than DFlash. | Numbers match; baselines and scope narrower (see corrections) |
| intake-3843 | Off-the-shelf DFlash or DFlash2 checkpoints can be adapted by training only the draft layers, selector and residual adapter with target and MTP frozen. | Matches s.5.2; released card agrees |
| intake-3843 | Splicing MTP's first token into an unadapted DFlash gives only modest gains, and a slight drop on one workload. | Matches s.3.2 (Qwen3.7-Turbo) |

## intake-3825: corrections and details

Source: https://arxiv.org/abs/2612.14420v1 · read: FULL (11-page PDF text) · verdict: worth_investigating

- Correction: Abstract 'acceptance length falls by up to 43%' is the MRCR worst case measured against an 8K reference; RULER is 20-38% against 2K (Fig. 3).
- Correction: '45% faster' is one model and benchmark (Qwen3.8-Flash-Next DSpark, RULER, 256K) against full-attention DSpark, not against a sliding window; it is 18% at 64K and within 3% up to 16K.
- Correction: 'Our code is available' is not true at repo da801a4 (see intake-3826).
- Correction: 2.82x->4.04x is a mean over four H100/GB200 NVFP4 targets and eight datasets, batch 1, greedy; gains on SPEED-Bench and some agentic/thinking cells are small, with at least one -1% cell (Fig. 6).
- Method (PDF s.3): page score s_b = sum over last Q=8 committed-token queries and page tokens of attention weight at the middle full-attention layer, all heads; top pages fill budget B-R (B=2047, R=512, P=64); positions assigned by slot, drafter keys cached without RoPE and rotated in the kernel.
- Table 3 (Qwen3.8-27B DFlash2) tau: window 4.47, HiDraft 9.73, random pages 4.53, prefill-only selection 4.79, original positions 5.40, first-layer scoring 8.09, last-layer 9.74.
- Table 2 (Q3.8-Flash-Next DFlash2, LongProc) step ms N=1/8/18/24/32: window 9.9/18.7/28.1/32.5/39.1; HiDraft 9.9/18.9/29.0/34.0/41.8; no offload 9.8/18.9/28.6/OOM/OOM; no overlap 10.0/19.9/33.1/41.3/52.2.
- Table 1 window->HiDraft, 27B: MTP 2.43->2.92, DSpark 3.32->4.76, DFlash2 3.44->5.72. Flash-Next: 2.21->2.57, 2.22->3.52, 2.94->3.88. Inkling-2-Mini DSpark 1.74->2.49, DFlash2 2.21->3.12.
- Qwen4-35B-A3B appears only in Fig. 3/s.2.2 (acceptance, MRCR 256K tau 3.37->4.55); no speedup is reported for it.
- Platform is H100 / 2xH100 / 2xGB200 in SGLang; the paper states no PCIe generation or host CPU. GB200 CPU-GPU link is NVLink-C2C, so its offload result does not transfer to PCIe.
- Paper's 27B DFlash2 drafts d=15 per step; our local GGUF has dflash.block_size=8 with sliding_window=2048.

## intake-3826: corrections and details

Source: https://github.com/sharar-project/HiDraft · read: FULL (all repo files listed; README read) · verdict: monitor

- Correction: No implementation exists to port or reproduce at da801a4; the paper's 'code is available' statement is premature.
- Clone @da801a4 (2026-12-09, 'Polish README authors and show decode speedups') holds only README.md, paper/HiDraft.pdf and paper/decode-speedup.png. No source, licence file or configs.
- Bundled PDF is 467012 bytes vs 472165 for the arXiv PDF; text not compared (no PDF tool here).

## intake-3843: corrections and details

Source: https://arxiv.org/html/2611.37561v2 · read: PARTIAL (method, training, results, ablations, limitations, App. A-B, E-F excerpts) · verdict: worth_investigating

- Correction: 35.64% is one cell: from-scratch Qwen3.6-27B drafters trained on 3K-token math/code data with Agent excluded, evaluated on held-out Long-horizon; in-domain short-context margins over DFlash2 are about 1-3%.
- Correction: 17.10%-23.75% throughput is against DFlash (not DFlash2), Qwen3.6-35B-A3B, TP4, batch limit 32, target-only sampling. No DFlash2 throughput comparison was found in the sections read.
- Correction: 'Consistently outperforms' has stated exceptions: on Qwen3.8-Next, adapted DMTP trails native MTP on General (2.7944 vs 2.8158) and Search (3.1454 vs 3.2090); frozen-MTP DMTP starts slightly behind DFlash2 at T1 on some benchmarks (App. F).
- Not an inference-only change for the reported gains: input becomes [A, T1, MASK x (K-1)] and the drafter is trained or fine-tuned for it. Rank-256 zero-init adapter (27B) or concat-projection (120B).
- Extra MTP step costs 0.403-0.550 ms per round on 4 GPUs at batch 8 (+4.5-5.7%).
- Released card Piggy12/Qwen3.8-next-120b-dmtp: initialized from incoai/Qwen3.8-Flash-Next-DFlash2, 7000 fine-tune steps, BF16 616M params, Apache-2.0, needs a DMTP-aware runtime (sglang-dmtp). No Qwen4-35B-A3B checkpoint; card says smaller Qwen4 releases are coming.
- No training GPU-hours are stated in the text searched; do not assume a Colab cost.

## Derived actionables

| id | action | handoff | gate |
|---|---|---|---|
| DA-D05-1 | **HiDraft acceptance-ceiling probe on our 2048-window DFlash2 drafters, before any serving work.** Offline harness on dumped target features (reuse epyc-inference-research scripts/speculative/dflash2_ft/): tau for window vs selected+repositioned pages vs random pages, Qwen4-35B-A3B (attn_mix) and 27B, real agentic traces at 4k/32k/max served context. | speculative-decoding.md (INF-50) | Proceed only if tau at our served context rises >=15% over window on real traces (proposed threshold); otherwise close. |
| DA-D05-2 | **If DA-D05-1 passes: GPU-resident page selection first; defer host-DRAM tier.** Needs a HIP page-score scan at the middle full-attention layer, unrotated drafter keys or per-slot re-rotation, and a paged drafter-KV table. Paper: no-offload latency matches up to N=18 on H100, so at our low np the PCIe tier buys capacity only when drafter KV does not fit. | speculative-decoding.md (INF-50) | DA-D05-1 PASS; paired tok/s and greedy parity. |
| DA-D05-3 | **Annotate INF50-FREELONG-DISTANCE-DIAG-1: its NO-GO does not bound HiDraft.** Needle depths d4k..d32k all lie outside the drafter's 2048 window, so the -9.05% drop compares out-of-window points with each other and has no in-window baseline. | speculative-decoding.md (INF-50) | none |
| DA-D05-4 | **Offline check of released Q38FN DMTP checkpoint against incoai DFlash2.** Piggy12/Qwen3.8-next-120b-dmtp is adapted from the drafter we already hold. Needs HF/torch offline path or llama.cpp support for [A,T1] input plus the residual adapter. Measure per-position acceptance and net draft cost vs incumbent MTP and DFlash2. | speculative-decoding.md (INF-50) | Port only if accepted length beats the better of MTP/DFlash2 enough to pay one extra MTP step on Zen 5. |
| DA-D05-5 | **Qwen4-35B-A3B: log T1 acceptance of 1207 MTP vs DFlash2 on shared prefixes as the DMTP premise check.** No training. A raw splice arm is optional and expected to be weak per the paper. | speculative-decoding.md (INF-50) | Pursue DMTP training for Qwen4 only if MTP leads DFlash2 at T1, or for the shift effect after BLOCK16 results. |
| DA-D05-6 | **Record DMTP dual-anchor as a layout dependency of COLAB-DF2-BLOCK16-SWEEP-1 and COLAB-SELECTOR-FIT-1.** DMTP changes the block layout and the selector's positions (T2..K), so a selector fit on the standard layout may not carry over. Draft-only training is the same class as existing Colab jobs; cost unstated. | colab-training-program.md (INF-89) | Do not add a Colab arm before DA-D05-5. |
| DA-D05-7 | **Watch HiDraft code release and DMTP Qwen4 checkpoint release.** Repo is README+PDF only at da801a4. | speculative-decoding.md (INF-50) | re-check on re-encounter |

## Dive-surfaced sources

- https://sharar-project.github.io/blog/hidraft/ (intake-3826; not read)
- https://huggingface.co/Piggy12/Qwen3.8-next-120b-dmtp (intake-3843; card and config read (partial))
- https://huggingface.co/Piggy12/Qwen3.6-27B-DMTP (intake-3843; HTTP 200 on API; not read)
- https://github.com/Sylvan820/sglang-dmtp (intake-3843; not read)
- https://github.com/sgl-project/sglang/pull/50270 (intake-3843; not read)
- https://sylvan820.github.io/D-MTP/ (intake-3843; not read)
- https://arxiv.org/abs/2610.31098 (intake-3825; cited only)
- https://arxiv.org/abs/2607.21535 (intake-3825; cited only)
- https://arxiv.org/abs/2609.37029 (intake-3825; cited only)

## Artifact audit: clean

All claim anchors passed an exact-substring check against the extracted text. The HiDraft clone and downloaded model cards were only read, never executed.
