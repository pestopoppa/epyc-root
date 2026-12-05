# W2-D deep dive: PHOTON 475x critique, Retrieval-Aware Distillation, Hybrid Associative Memories

Lane head `d6f22d3` · 2026-12-05 · JSON: `/mnt/raid0/llm/tmp/dive-dec05-2026/wave2_shards/wave2d.json`
Scratch: `/mnt/raid0/llm/tmp/dive-w2d/` (`compute.py` and `compute.out` for the FLOP estimates, `patch.py` and `build.py` for anchor checking and JSON assembly).

| Entry | Read | Verdict | Relevance | Credibility |
|---|---|---|---|---|
| intake-3555 future-stack-reviews.com, PHOTON 475x critique | FULL | worth_investigating (monitor) | medium | 2 |
| intake-3557 arXiv 2602.11374, Retrieval-Aware Distillation | PARTIAL (Sec 1-6, App A.1-A.2; App A.3-A.4 not read) | worth_investigating | medium | 4 (ICML 2026 per search) |
| intake-3558 arXiv 2603.22325, Hybrid Associative Memories (HAM) | PARTIAL (Sec 1-5, 8, App A.2; kernels and App B-E not read) | worth_investigating (knowledge only) | medium | 2 |

All anchors pass `check_quote.py` (found and numeric_ok): 3555 has 12, 3557 has 12, 3558 has 11.

## intake-3555: what the critique settles

- **Metric.** 475 is TPM: throughput divided by per-sample KV-cache GiB. It is not a wall-clock or per-GPU speedup. It comes from one cell, 1.2B decode-heavy (128 in, 2048 out), where TPM goes from 2.56 to 1216.67 K tok/s/GiB. That cell is a 43.8x throughput ratio times a 10.83x smaller per-sample KV. The range over the six main cells is about 286x to 475x. The ratio is 417x at 600M, 423x at 900M and 475x at 1.2B.
- **Not disclosed.** Batch, concurrency, precision, kernels and GPU count for the throughput table. Hardware is an NVIDIA DGX H200. KV counts per sample only, with no weights, activations or allocator.
- **Real part.** The ACL camera-ready adds single-batch latency of 42,264.81 ms against 9,278.10 ms (4.56x). The critique notes the table's definition is unclear (first-token delay or total time).
- **Quality cost at 1.2B.** The three-task mean is 58.83 for vanilla against 52.08 for PHOTON (-6.74 points). WikiText perplexity is 19.68 against 23.79.
- **Nine-query claim.** The evidence is only in the ACL camera-ready (Sec 3.3, Table 5), not in the arXiv version the announcement links. It uses best-of-N by highest likelihood, not majority vote. All strategies beat vanilla on ARC-Easy. None reaches vanilla on SciQ; the closest is 2.50 points short.
- **Baselines.** Only vanilla 32-head MHA and Block Transformer. There is no GQA, MLA, quantised KV, sliding window, paging or prefix-cache comparison. The 2.4B experiment is a modified setup (Qwen3 backbone against a LLaMA baseline, different corpus and context) and gives 214x.
- **Release and publication.** Named in the text as ACL 2026, Volume 1 Long Papers, pp. 38365-38383. We did not open the ACL page. No code, weights, API, licence or price was located as of 27 July 2026. This is a dated search, not proof of absence.
- **Independence.** It is an independent critique, not a restatement: the reviewer read the paper, the Fujitsu English and Japanese pages and the ACL checklist, and computed the ratios itself. Limits: Tier C (document-only, nothing run), a commercial newsletter, a single reviewer, and no hardware access. The search found one blog (lilting.ch) reading the same tables. Fujitsu, Gigazine and others are restatements.
- **Date mismatch.** The critique is dated 2026-07-26/27 and covers the June announcement. It predates the 2026-12-04 press release, so it cannot support or refute the December numbers.
- **What it implies for December.**
  - The December claim as briefed (conversion of existing open-weight 118B and 594B models, 11.4x and 9.3x) is a different experiment from the one critiqued (600M-1.2B trained models).
  - The critique's own disclosure list is the checklist: batch, concurrency, precision, peak total memory, a same-backbone comparison at 7B or above against a GQA or MLA baseline, released code or weights, and power.
  - The briefed numbers (4 of 8 B300, 15:1, 90% KV hit rate, 1M contexts, the 35B A3B geomean) should be read against that list. They give batch-like conditions, which is more than June gave, but they are NOT-FOUND-IN-SOURCE here and unverified.

## intake-3557: Retrieval-Aware Distillation (Bick, Xing, Gu)

- **Method.**
  - Ablate each attention head of the pretrained teacher on a synthetic KV-retrieval probe and rank the heads. Keep the top k heads unchanged (Q, K, V and output projection) and replace all other heads with DiscreteMamba2.
  - Layers become heterogeneous: some are pure SSM, others run attention and SSM in parallel. A parameter-free LayerNorm adapter aligns the two outputs.
  - Training is MOHAWK without matrix orientation (the retained heads are copied), then hidden-state alignment, then logit KD.
- **Existing pretrained model, no scratch training: YES, but small.** It converts Llama-3.2-1B-Instruct and Qwen2.5-1.5B-Instruct. The cost is 12B tokens on one 8x H100 node at packed length 2048 (App A.1).
- **Retrieval retention.** 10 heads (2% of 512) give retrieval-group coverage 95.0 (Table 3). SWDE is 71.1 against 78.6 for the teacher, and KV-Ret 99.0 against 99.3. The prior distillation baselines need at least 25% of heads. The step from "recovers over 95%" to "95.0 coverage" is borderline.
- **Which layers and why.** It works at head level, not layer level. Retained heads are the Gather-and-Aggregate heads. With k=20 in a 1B model, three heads each in layers 0, 8 and 10, two each in layers 4, 5 and 7, and one each in layers 1, 3, 6, 9 and 11. The rest of the model is SSM.
- **KV cut.** Computed (not measured) memory at L=4096 is 11.0 MB for the hybrid against 134.2 MB for the teacher (x12.2) and 35.8 MB for a 25% layer-wise hybrid. Reducing d_state from 64 to 8 costs little. d_state 4 degrades retrieval.
- **Long-context retrieval: NOT measured.** The text contains no NIAH, needle or RULER. Sequences are 2048 in training and the memory table stops at 4K. The authors say they evaluate only below 3B and use a single synthetic probe, so multi-hop retrieval may differ. KV sharing is not enforced. The paper is ICML 2026 (PMLR v306) per search.
- **Feasibility on one MI210 + EPYC.**
  - A 12B-token run at 6NT is about 8.6e19 FLOPs for a 1B-class student, or roughly 14 days at an assumed 40% of 181 TFLOPS BF16 (vendor-spec recall). The same recipe on a 27B model is roughly 311 days. The teacher forward pass is extra and not counted.
  - So a local conversion of a production model is out. A 1B-class conversion is possible but is not a role we serve.
  - What transfers cheaply is the scoring idea. Our hybrids already keep KV in only 16 global layers (`handoffs/active/long-context-program.md:L217 @ d6f22d3`). A head-ablation ranking over those layers' KV heads could set per-head keep ratios for Expected Attention. That is a training-free adjunct to `EA-POOL-SCREEN` (`long-context-program.md:L207-L214 @ d6f22d3`), not a distillation.

## intake-3558: Hybrid Associative Memories (Zyphra)

- **Mechanism.** One layer holds a GDN state and a sparse KV cache that share Q, K, V projections. A router (cosine surprise, learned threshold, or learned MLP router) writes into KV only the tokens the RNN predicts poorly. A per-layer threshold sets the KV fraction. The code uses FlexAttention with a BlockMask and fla kernels.
- **Conversion path: NO.** All models are trained from scratch at 800M for 50B tokens at 16,384 context on 32 GPUs. The text contains zero "distill". Training needs 0.3511 zFLOPs, about 56 days on one MI210 by our estimate for the 800M model alone. The only mention of pretrained models is related-work text on post-hoc KV compression.
- **Retrieval at 50% KV (16K max).**
  - RULER multikey-2 at 4K/8K/16K: learned router 67/45/19 against Transformer 28/37/14.
  - Single-3 (long needle) at 16K: 22 against 92. The authors concede all HAM variants struggle here.
  - Zero-shot average is 49.1, the highest in the table, per the authors.
  - MK3 and variable tracking were dropped as uniformly low.
  - The authors caveat large variance at this scale.
- **Which layers keep KV and why.** All 24 layers keep a per-layer router. KV allocation is learned per token and per layer, not a fixed attention-layer pattern.
- **Relation to our handoffs.** Same family as Ark (intake-3530, jointly trained dual memory). It adds a second data point that exact long-needle recall is the weak spot of routed-KV designs. Our `long-context-program.md#track-attention-matching-kv-compaction` (L204-L220 @ d6f22d3) already has the training-free alternatives (Expected Attention, AM-PORT-4). `kv-cache-program.md#track-kv-prefix-fork-and-paged-attention` (L82 @ d6f22d3) is about prefix and checkpoint reuse and is unaffected.

## Performance principles x hardware

| Principle | MI210 gfx90a | EPYC 9655 Zen 5 |
|---|---|---|
| PHOTON: global context at chunk level plus bounded local window, so KV per generated token falls | Real only with a converted model. HBM-bound decode and slot count (64 GB) benefit. No kernels exist. | DDR5 bandwidth-bound decode gains directly from fewer KV bytes. Fujitsu MONAKA / SVE2 behaviour: NOT-FOUND-IN-SOURCE. |
| Head-level retained attention (3557) | Ragged few-heads-per-layer KV needs split-KV over uneven heads per layer; wave64 lanes are wasted unless heads are packed. | A handful of KV heads per layer is cache-friendly. |
| Router-gated sparse KV plus GDN state (3558) | Dynamic sparse KV needs a FlexAttention-like block mask. A hipified Triton or fla path is unverified. | A per-token gather. No source evidence. |
| Head-ablation probe as a scoring prior (3557) | ~16 layers x KV heads of ablations at short length; modest GPU hours. | n/a |

## Operator-claim check

| Claim | Status | Evidence |
|---|---|---|
| 475x is a throughput-per-KV-memory ratio, not wall-clock | CONFIRMED | 3555: 1216.67/2.56 = 475.26 |
| What is (not) released | CONFIRMED (as of 27 Jul 2026 only) | 3555: none located |
| Paper / ACL publication exists | CONFIRMED (named in text, ACL page not opened) | 3555: ACL 2026 Vol 1 Long Papers, pp. 38365-38383 |
| Reviewer independent, not restatement | PARTIAL | independent, document-only (Tier C), no hands-on |
| 11.4x Laguna S 2.1 118B, 9.3x Inkling 2 Small 594B, ~1M ctx, 4 of 8 B300 | NOT-FOUND-IN-SOURCE | critique predates 2026-12-04 |
| 15:1 input/output, 90% KV hit rate | NOT-FOUND-IN-SOURCE | |
| PHOTON 35B A3B 56.5% vs 37.6% Gemma 4 26B A4B, 26 Fujitsu-run benchmarks | NOT-FOUND-IN-SOURCE | critique covers 600M-2.4B only |
| Conversion of open-weight transformers | NOT-FOUND-IN-SOURCE | critique's PHOTON models are trained; it asks for a same-backbone >=7B comparison |
| MONAKA SVE2 CPU evaluation | NOT-FOUND-IN-SOURCE | only NVIDIA DGX H200 mentioned |

## Per-claim verdicts

| Entry · claim | Status | Note |
|---|---|---|
| 3555 · 0-3, 4-8 | CONFIRMED | All are the reviewer's readings. Claim 3 is a dated snapshot, narrowed. Claim 6 (absence of GQA/MLA comparison) is the reviewer's negative and was not verified by us. |
| 3557 · 0 | PARTIAL | Coverage is 95.0 and SWDE is 90% of teacher. |
| 3557 · 1-7 | CONFIRMED | The memory figures (claim 3) are computed, not measured. |
| 3558 · 0, 1, 3-6 | CONFIRMED | Claim 1 includes the absence of any conversion experiment. |
| 3558 · 2 | PARTIAL | MK2 win is confirmed. The long-needle result goes the other way (claim 7, CONFIRMED). |

## Derived actionables

| ID | Action | Disposition | Owner |
|---|---|---|---|
| D5-W2D-01 | Watch intake-3532: when the December release is fetchable, check it against the critique's disclosures 1-4 (batch, concurrency, precision, same-backbone GQA/MLA baseline) | monitor | `handoffs/active/kv-cache-program.md#track-kv-prefix-fork-and-paged-attention` |
| D5-W2D-02 | Cite the "TPM is not a serving number" caveat as a measurement-shape note | knowledge_only | same |
| D5-W2D-03 | After the `EA-POOL-SCREEN` verdict: head-ablation retrieval probe over the 27B's 16 global layers as a per-head keep-ratio prior for Expected Attention (training-free) | monitor | `handoffs/active/long-context-program.md#track-triattention-kv-selection` |
| D5-W2D-04 | No local conversion by the retrieval-aware recipe (about 14 days for a 1B student, about 311 days for 27B, one MI210) | knowledge_only | `handoffs/active/model-evaluation-queue.md` |
| D5-W2D-05 | HAM: knowledge only, filed beside Ark. Revisit only if a >=7B checkpoint or conversion recipe appears | knowledge_only | `handoffs/active/long-context-program.md#track-attention-matching-kv-compaction` |

## Dive-surfaced sources

| Source | Bears on | What it settles | Recommend |
|---|---|---|---|
| arXiv 2504.18574 (Gather-and-Aggregate; seen in the reference lists) | 3557 | The origin of the probe; whether such heads exist in GDN hybrids | ingest-and-dive |
| https://www.zyphra.com/post/ham (search result) | 3558 | HAM release status (code or weights) | ingest-and-dive |
| https://global.fujitsu/en-global/technology/research/article/topics/202606-photon-architecture | 3555 | The primary text for the 475x definition (429 to our fetcher) | ingest-and-dive (retry) |
| https://lilting.ch/en/articles/fujitsu-photon-llm-kv-cache-multi-query; arXiv 2511.17127 (ZAYA1); the ICML PMLR page | 3555, 3558, 3557 | Blog restatement; AMD training stack, off-lane; venue confirmation | decline |

## Adversarial pass
- PHOTON: 1 search. No independent reproduction. Fujitsu, Gigazine and others restate. lilting.ch reads the same tables.
- Retrieval-Aware Distillation: 1 search. ICML 2026 (PMLR v306). No replication above 1.5B.
- HAM: 1 search. Only arXiv and Zyphra pages. No criticism, replication or conversion work found.

Artifact audit: clean
