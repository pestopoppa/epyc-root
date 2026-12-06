# w3b-gatesight-code-gating-eviction: GateSight code (gatesightrepo) and The Gating Mechanism of KV Cache Eviction (gatingkv)

Dive date 2026-12-06. Lane head 5d731fe. JSON: out/gatesightrepo.json, out/gatingkv.json. Extends w2d (paper-level GateSight claims not repeated).

## Entry 1: GateSight code, hideinsewer/GateSight @ 328b5e31ebedb103ea747bbadc576bf9e71c6e46 (MIT)

Read: file tree, README, LICENSE, plugin/qwen38_27b scorer.py and the GDN-hook part of worker_patch.py, npz members and meta. Not read: page-release, fork/snapshot code, Flash-Next plugin, training and eval scripts.

### Claim table
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | Ships estimators for Qwen3.8-27B (64 MLPs) and Flash-Next (24 MLPs) only; MIT incl. artifacts | CONFIRMED, narrows | README table, license section |
| 1 | Format is numpy npz, float32 mu/sd/W1/b1/W2/b2 per (layer, kv head), meta window 6, signals beta/g/vnorm; 14.3 MB | CONFIRMED | scorer.py _load_scorer; npz read |
| 2 | Code path: fp16 (48, n, 48, 3) signal buffer from the fused GDN hook; batched MLPs; per-head argsort top-k after protected prefix | CONFIRMED | worker_patch.py _stash_features; scorer.py |
| 3 | CUDA-bound only in the vLLM plugin; scorer portable | PARTIAL (FLOP figure is my arithmetic) | README Environment; KVC_SCORER_CPU |
| 4 | Decode-time compaction every 128 steps shipped; estimator overlap with LOO labels modest (0.38 at top-10%) | PARTIAL | README AIME; npz meta (binary, not anchorable) |

### What ships
configs/qwen38_27b: mlp_scorers_umax.npz (385 members), gate_heads.json (24 query-head gate means x 16 layers), tri_stats.npz (baseline). configs/qwen38_flash_next: block_scorer.npz (24 MLPs, 146 members, QSA block pooling), gate table npz, tri stats. No Qwen4-35B-A3B, no Qwen3.6. Training scripts reproduce the labelling (rollouts + LOO) and training.

### Scoring path and port inputs
1. Per GDN layer at prefill, per token and value head: beta (write gate), g (log decay), ||v||. Stored fp16, shape (48 GDN layers, n, 48 heads, 3) = 13.8 KB/token, about 3.6 GB at 262K (my arithmetic). Recurrent state is never read, only these three scalars, which the GDN op already has.
2. Per attention layer, the 6 preceding GDN layers give 864 inputs (432 for the first). Clip beta to [0,1], g to <=0, vnorm to >=0, standardize with mu/sd, 864->64 GELU ->1 sigmoid, per KV head.
3. Per (layer, kv head): protect a prefix, keep top-(budget-prot) by score. Layer budgets from the gate table (flat/lpow/pyramid options).
4. Per-layer cost: 4 heads x 864x64x2 = 0.44 MFLOP per token per layer, about 6.8 MFLOP per token for 16 layers; 262K tokens about 1.8 TFLOP (estimate).

Hook relative to the lane's EA compaction: it replaces the score vector that llama_kv_compress ranks (src/llama-kv-compress.cpp:L326-L334 ranks every position from n_sink on score alone, per S8-c text at long-context-program.md, triattention track @ 5d731fe); it needs the keep set per layer (and per KV head if the API allows; GateSight pins head-uniform counts only for page release, the scorer itself is per-head). The 10 attention layers of Qwen4 means only 10 MLP groups and 10x fewer slots to compact, but a new estimator.

### MI210 and Zen 5
| Principle | MI210 | Zen 5 |
|---|---|---|
| Score from beta/g/||v|| GDN already computes | works with change: export three tensors from the HIP gated-delta-net graph (host read) | works; export plus numpy/torch CPU MLP, seconds-class |
| Portable npz estimator, small MLPs | works (batched matmul, trivial) | works |
| vLLM plugin: page release, fork, eager, no prefix cache | blocked as software (CUDA-13 vLLM 0.28); not a hardware limit; replace by llama_kv_compress | n/a |
| BF16-trained estimator on Q8_0 model signals | unmeasured drift, sub-probe | same |

CUDA-bound as a real constraint: none found; all CUDA items are the serving plugin. The genuine technical risks are signal drift under Q8_0 and head-ragged keep lists in llama_kv_compress.

### Operator questions
Smallest replay deciding GateSight vs deployed EA on hybrids: see GS-REPLAY below (lane: long-context-program.md:L207-L212 and EA-POOL-SCREEN @ 5d731fe). Qwen4 (10 of 40): the shipped estimator does not apply; Flash-Next (12 QSA of 48) is the only evaluated Qwen4-class model and its recipe is the template.

## Entry 2: The Gating Mechanism of KV Cache Eviction, arXiv 2611.07605v1 (IndexMem++)

Read in full (text). Dense Qwen3 only.

### Claim table
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | Learned in-softmax retention gate, reverse-KL distillation, frozen backbone; Qwen3-0.6B/4B/8B only; no hybrid, no EA; no code | CONFIRMED, narrows | Sec 4.1, intro, ethics |
| 1 | Qwen3-8B 8K 75%: RULER 90.14 vs 93.86 full; LongBench 46.03 vs 47.39 | CONFIRMED | abstract, Tables 5, 7; 16K/75% is 80.93 vs 92.96 |
| 2 | History access (conv, recurrent, prefix attention) moves a token-local scorer by -0.78/+1.16/-0.97; LM-loss gate collapses | CONFIRMED | Sec 3.1-3.2 |
| 3 | Math: AIME25 0.600/0.450 at K=2048/1024 vs full 0.700, above TriAttention/KVzap | CONFIRMED (2/8 rollouts) | Table 8 |
| 4 | Ragged paged decode; 28% throughput drop 8K to 256K; centroid slots +0.49 (8B) | PARTIAL | Sec 4.5, Table 4, App C |

### Does it change the GateSight design?
Not the mechanism; three cheap inclusions. (1) Its token-local-MLP-suffices result is a dense-model finding, so it suggests a control: GateSight's win may owe as much to layer budgets and distillation-style targets as to GDN signals; the replay should include a training-free control (key-norm or KeyDiff, already in GateSight's baselines) and random. (2) Its mass-based per-head allocator needs no training and can be applied to EA scores. (3) Its teacher-forced-KL-versus-full metric matches the lane's own EA-POOL-SCREEN trigger and screens keep sets before 60-item runs. Hardware: MI210 works (plain PyTorch gate, ragged paging is the same plumbing issue); Zen 5 inference-only pieces work; gate training on a hybrid is the real cost.

## Single replay design: GS-REPLAY (owner long-context-program.md#track-attention-matching-kv-compaction)
Stage A (CPU or MI210, no eviction, zero llama.cpp changes): HF bf16 forward on 3 saved prefixes (8K-32K), hooks for beta/g/||v||; shipped 27B npz via scorer_scores_serial; for each attention layer compare GateSight vs EA scores vs key-norm vs random by top-10%/20% overlap and Spearman, plus retained-attention-mass per head (the gatingkv allocator curve) to see how concentrated the true demand is. If GateSight is no better than key-norm overlap with the EA/mass target, stop.
Stage B (host, needs a run): inject keep lists into llama_kv_compress at keep 0.8 and 0.5 on AM-PORT-2B 60 items, arms GateSight(gate budgets), GateSight(flat), EA with uniform and with mass-based head budgets, KL vs FULL first; KEEP iff within 3 items of FULL. Qwen4: only if KEEP, then train the 10-layer estimator.

## Ledger
1. GS-REPLAY (task). 2. Qwen4-35B-A3B estimator (monitor). 3. EA mass-based head budgets (folded into 1).

## Dive-surfaced sources
- https://arxiv.org/pdf/2605.25475 (IndexMem; decline).

## SOURCE-QUARANTINE excerpts
None longer than a sentence quoted verbatim; quotes are in the JSON anchors (gatesightrepo-* sha256 prefixes: readme 076dc5ade0cf, scorer 185fb7c40d4c, worker abe9a2c8d5d7; gatingkv b5d4a106f0df).

Artifact audit: clean
