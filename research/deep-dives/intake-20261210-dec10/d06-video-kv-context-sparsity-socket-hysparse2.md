# d06: video-KV, context sparsity, SOCKET, HySparse2 (intake-3827/3840/3847/3848)

lane_head: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969` · 2026-12-10 · Stage-2 dive

## Verdicts
| intake | verdict |
|---|---|
| 3827 video-memory-ctf @69ed321 | Not applicable. A puzzle artifact with no codec code, method or license. **No-go** as a cold-KV tier codec. |
| 3840 context sparsity v2 | Corroborates that sparse decode is promising; serving knowledge only. |
| 3847 SOCKET v3 | Monitor; one optional low-priority offline arm. |
| 3848 HySparse2 | Knowledge only: requires pretraining. |

## 3827: what is actually in the repo
All three files inspected (README.md, decoy.json = clean-session prompt, secret_memory.mp4); sampled issues 1/5/10/14/20 of 20 hold hashes only.
- **Container:** AV1 profile 1, 8-bit 4:4:4, 512x256, 107 frames, then a zip of 8 npy arrays appended to the mp4.
- **KV-to-image mapping (decoded, partly inferred):** x = 512 channels, y = token. 321 planes = 320 data + 1 flat padding plane = 10 layers x 2 tensors x 16 planes x 256 rows, so 4096 tokens per tensor. The plane-to-tensor order and which group is K or V are not established.
- **Sidecar, per group:** per-channel offset and range (fp16, 10x512), channel permutation (u16, valid permutations of 0..511), **4 FP16 sink tokens** (10x4x512). So quantization is per-channel min/range to 8-bit, with reordering before AV1.
- **Channel order:** not sorted by range or offset (|Spearman| <= 0.05 after permutation). In one group 47-69% of consecutive pairs are (c, c+256); the other only 2-4%. The ordering rule is unknown.
- **Ratio:** 5.14x against FP16 (3.11 bits/element), 2.6x against an int8 KV. Error against the original is unmeasurable.
- **Decode observation:** libdav1d, 4 cores (20-23), slice threads, n=5 median 0.353 s (0.335-0.470) = 0.24 GB/s FP16-equivalent. Host load average was ~17, so this is not a benchmark.
- **License:** none (no LICENSE file; API `license: null`).
- **Brief figures NOT FOUND:** 12.78x / 1.25 bpe / 0.89 bpe, 1992 JPEG 6.80x / 268 ms / 10-10 / 6-6, INT4 3.76x, INT2 6.40x. Searched the page, repo, sampled issues, grep of Strata and the playbook repo, one web search. Their source needs identifying before anyone cites them.

### Cold-tier viability on Zen 5
- A codec beats raw transfer only if decode output D > B*r/(r-1) for link B and ratio r. At r=5.14 and MI210 H2D ~28.9 GB/s (HSF-4), D must exceed ~36 GB/s. Naive 24x core scaling of the observation gives ~6 GB/s (estimate), and decode would take the whole CPU.
- libjpeg-turbo and SVT-AV1 were not run. SVT-AV1 is an encoder; decode would be dav1d.
- Disk tier: possible only where the link is slower than decode output; not shown.
- Against INF-59: a codec must fully decode before attention and cuts no bytes read at attention time. Semantic page-mean INT4 (Screen 2 GO, 16/16 layers, offline, gated on KVQ-CAUSAL-LEAK-GATE-1 and page-indirection cost) and Lux pooling are the better-evidenced paths. They are compaction methods, so this is not a like-for-like ratio comparison.

## 3840: kernel and selection cost
- **Kernel:** weighted attention over a supplied per-query, per-query-head token index list plus weights; no block structure forced; H100, fp16, Hq=32, Hkv=8, D=128, page size 16, NHD, 128K. The paper gives no further internals.

| H100, GQA, speedup over FlashInfer at 50x | B=1 | B=16 |
|---|---|---|
| indices given (Table 1) | 5.57x | 10.54x |
| with Double Sparsity indexer (Table 2) | 1.46x | 2.46x |

- Selection is ~74% of sparse decode time at B=1, 50x (derived from rounded cells). Break-even with indexer: GQA 10x, MHA 2x.
- Accuracy uses oracle top-k with 64 sinks in the saturation study. Deterministic top-k fails on small standard models; hybrids tolerate sparsity better.

## 3847: SOCKET
- **Keys (prefill):** L random-hyperplane tables of P planes; store a bucket id per table and the value norm.
- **Query:** u = tanh(Wq)/sqrt(d); p_l(r) = softmax_r(u.c_r / tau) over the 2^P hypercube corners (my note: this factorizes into per-plane sigmoids).
- **Score:** s_j = ||v_j|| * sum_l p_l(b_jl); take top-k, then exact softmax over those.
- **Cost:** O(T*L) lookups per query head; the paper's (P=10, L=60) is 600 bits/token, ~15% extra memory; scoring 0.387 ms (Table 3, custom CUDA).
- **Code structure** (SOCKET @27eaf1e): CUDA/Triton soft-hash scorer over all T (GQA-4 variant) -> radix top-M -> sink + window + selected list with dedup -> Triton sparse attention.
- **Theory:** bounds apply to a sampling estimator on an angular-kernel surrogate, not to the deterministic top-k that runs.

## Does either beat QSA/LSA + Lux?
No evidence either way: neither paper compares against D-LSA or Lux, and neither runs on gfx90a or CPU. Context: S2 Screen 1 dropped LoD 3-tier, and Lux chronological pooling beat every arm at 3,648 KiB/qhead, including QSA/LSA top-k. SOCKET's one distinct property is that it needs no per-model PCA map or distillation (relevant to A3B); it is untested on hybrids such as Qwen3.8-27B.

## 3848: HySparse2
**Pretraining from scratch is required** (new self/cross-decoder backbone, learned bridge projections, ~500B pretrain + ~100B post-train tokens). No training-free serving path is described. The transferable idea, forcing the recent window into token-level top-k instead of a separate SWA branch, is itself an architecture choice evaluated only in pretrained models.

## Hardware principles matrix
Unmeasured assessments unless a cell cites a number above.
| technique | MI210 gfx90a | Zen 5 EPYC |
|---|---|---|
| AV1/JPEG KV tier | host-side decode starves H2D; no-go | decode compute-bound; no-go for DRAM tier |
| 3840 irregular sparse FA | CUDA kernel, needs HIP port; our H12 sparse FA covers the role; at B=1 selection dominates | row-gather applicable; DRAM traffic falls with k, selector cost unmeasured |
| SOCKET scorer | port of scorer + radix select; branch-light gathers | T*L gathers per query head, likely latency-bound; unmeasured |
| HySparse2 | model-dependent; no weights to adopt identified | same |

## Claim verification
All anchors are exact substrings of the extracted texts (asserted in the generator).
| claim | status |
|---|---|
| 3827: mp4 holds a compressed KV cache | structure consistent (sinks, 10-layer tensors); not restored into a model |
| 3827: 4K-token session | 4096 + 4 rows per tensor: consistent |
| 3827: brief's codec benchmarks | not found |
| 3840: up to 10x at 50x | narrowed: batch 16, indices given |
| 3840: robust to 50x sparsity | author-reported, oracle selector; not reproduced |
| 3847: 1.5x over FlashAttention | author-reported, narrow setup; not reproduced |
| 3848: 2.69 vs 6.72 vs 12.09 GB | author accounting; not reproduced |

## Derived-actionables ledger
| id | action | priority |
|---|---|---|
| D06-A1 | SOCKET arm in the offline 27B KV frontier harness at matched bytes vs LSA top-k and Lux; DROP if it does not match LSA at 32K | low, optional |
| D06-A2 | Record codec-tier NO-GO; open no box | none |

No handoff or index files were edited.

## Dive-surfaced sources
- https://github.com/skylight-org/sparse-attention-hub @00e0fbc (Apache-2.0): inventory + license
- https://github.com/amarka8/SOCKET @27eaf1e (none found): README, CUDA scorer, Triton kernel outline
- https://github.com/alesha-pro/Strata @8ae16c8 (MIT (GitHub metadata)): grep only; no codec found
- https://github.com/alesha-pro/inference-optimization-playbook @ead3842 (MIT (GitHub metadata)): grep only; no codec result
- https://arxiv.org/abs/2511.01815: search snippet only (KVTC)
- https://arxiv.org/pdf/2407.00467: search snippet only (VcLLM)
- https://github.com/aifeifei798/flashcodec-kv: search snippet only

Artifact audit: clean (all three repo files accounted for; downloaded repos were read, not executed; only the mp4 was parsed/decoded with our own scripts under `python -I`; scratch venv and clones are under /mnt/raid0/llm/tmp/dive-20261210/).
