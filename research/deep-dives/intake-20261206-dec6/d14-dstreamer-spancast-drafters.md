# d14-dstreamer-spancast-drafters (operator-brief item 22), dived 2026-12-06

Sources: arXiv 2612.04814v1 (DStreamer, Apple; full read) and 2612.05048v1 (Spancast, Fudan; partial read, see out/spancast.json not_read). Repo clones: apple-aiml-research/ml-dStreamer @7f46cfda, Hoyant-Su/Spancast @e57a57a (read for mechanism; not anchors). Lane: /home/user/epyc-intake-dec06 @ 5d731fe. Credibility: DStreamer 2, Spancast 1.

## Entry 1: DStreamer (key `dstreamer`)

### Claim table
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | In-model drafter, shares target KV, no draft KV cache | CONFIRMED, narrowed | Sec 4.1 (rank-256 adapters attend to target KV); Table 1(b): draft KV 0 vs EAGLE-3 2.14 and DFlash-4 4.28 GiB at batch128/ctx2048. Code: 8 adapter-owned layers with own q/k/v/o + MLP; they read target KV at layers 0,4,..,28 (Qwen3-4B); only a within-window mask KV is kept. Target weights untouched. |
| 1 | Single-pass drafting | CONFIRMED | 3 speculative tokens (4-slot window); no denoising steps at inference; 3-pass diffusion is only a slower reference (Fig 4). Code does two sequential passes per cycle: target verify first, then adapter (it needs the target KV of the current verify tokens). |
| 2 | Lossless | CONFIRMED | App G.1: draft accepted iff equal to the target's own sampled token; any proposal distribution is allowed. Verify path is pure base model (modeling.py docstring). |
| 3 | Training | CONFIRMED | 8,000 diffusion + 22,000 consistency-distillation steps, then 10,000 RL steps on 8xH100, batch 64/GPU, lr 3e-5. Reward = 0.5*hard (discounted prefix of tokens inside target top-1, gamma 0.9) + 0.5*soft (sum of target log-prob); 8 paths (1 greedy + 7 sampled from the same logits), group-normalised, path-level PPO-clip 0.2; reward uses last 1024 target tokens. tau 3.74 vs 3.45 (KL) vs 3.59 (CE init). Data: SimpleRL, Dolci-Think, Code Alpaca, NuminaMath. GPT-OSS-20B pipeline ~4.5 h on 1 H100 (diffusion+CD ~3 h, RL ~1.5 h). |
| 4 | 3.8x over AR vs DFlash/EAGLE-3 | PARTIAL | Qwen3-4B, one 80 GB H100, vLLM, BF16, FA3, CUDA graphs, max_num_seqs 64..1024, ~4B requests in flight, timing includes prefill. 3.8x is GSM8K at matched per-request rate, read off Fig 6 (no table); HumanEval/MBPP ~2.4-2.5x. DFlash and EAGLE-3 use released checkpoints with 3 draft tokens (DFlash best at 3 in their sweep; block 16 also shown). |
| 5 | Low-concurrency / DStreamer++ | CONFIRMED, narrowed | Nothing under concurrency 64. Limitations: "throughput-oriented rather than batch-1". DStreamer++: 1.93-2.15x on Qwen3-4B/8B/14B (4K/4K/8K ctx), 8xH100 FSDP2, 500 GRPO steps on DAPO-Math, 3 seeds; 2.15x is 14B/8K and beats ReSpec; overhead 3.8% of step time. |

### Numbers worth keeping (own results only)
- GPT-OSS-20B, H100, batch 128, AIME2025: L2048 speedup EAGLE-3 1.51, DFlash-4 1.56, DStreamer 2.33; L8192 1.74 / OOM / 2.65. tau DStreamer 2.98-3.19 (barely moves); gain grows with length because KV access dominates. Target KV 12.8 GiB at ctx 2048 vs draft KV 2.14-4.28.
- Acceptance-aligned RL applied to baselines: DFlash tau 3.58, EAGLE-3 3.05 (GSM8K), DStreamer higher. HumanEval tau 2.83 (RL+CD) vs 2.72 and 2.69/2.58 without RL.
- Limits: factorised proposal cannot capture within-window dependence; no batch-1; synchronous RLVR only.

### Performance principles
1. Draft from the target's cached KV rather than keeping a draft history: removes draft-cache bytes and a draft prefill.
2. Train a one-step drafter against the verification rule (prefix survival), not per-token CE/KL; gains show up at position 3, not position 1 (+19 vs +2 points survival).
3. Short windows (3 tokens) win at high concurrency because verify cost per accepted token matters more than depth.

### Hardware assessment
| Principle | MI210 | Zen 5 |
|---|---|---|
| Cross-attend to target KV | Works with change: plain attention; needs a llama.cpp/HIP implementation of the per-layer KV tap and a 4-slot mask window; adapter must be trained per target (only Qwen3-4B released). | Works with change for the same port; adapter GEMVs are small, but our CPU lane is bandwidth-bound on the target so drafting extra reads of target KV add traffic. |
| Acceptance-aligned RL | Training on one MI210 not shown; paper used 8xH100 for RL; a 4B-27B target reward pass is the cost. Needs the dflash2_ft trainer to add the reward. | N/A (training). |

### Answers to the operator's "Specifically" and the lane question
- Where it beats DFlash/EAGLE-3: concurrency 64-1024, H100, Qwen3-4B and GPT-OSS-20B only.
- Our regime (np 1-8): NOT-FOUND-IN-SOURCE; the authors say batch-1 is not optimised.
- Draft-KV cost in our lane: DFlash2 27B drafter has 5 layers, sliding_window 2048 on all (handoffs/active/kv-cache-program.md:111 @ 5d731fe), so its KV is bounded per slot rather than np x ctx. The only measured draft-KV figure is 768 MiB (q8_0 408 MiB, modelled) at -c 196608 (wiki/kv-cache.md:719-771 @ 5d731fe; 2026-09-24, before DFlash2 became canonical) against ~39-40 GiB server load; np 8 is blocked by the 10.7 GiB per-slot GDN state, not KV. A draft window test (ASYMSPEC) gave 0.9985x and -4.2 pp acceptance (speculative-decoding.md:21 @ 5d731fe). So shared-KV drafting addresses a cost that appears small for us. Qwen4's 53.21 GiB HBM at np=4@64k (progress/2026-12/2026-12-05-s1.md:131 @ 5d731fe) uses built-in MTP, not a separate draft cache.
- Adoption cost: need a trained adapter per target (we train none today; handoffs/active/speculative-decoding.md has dflash2_ft with 0 GPU-h, line 194 @ 5d731fe, so a trainer exists but no run). Released: code, Qwen3-4B adapter (apple/dStreamer), vLLM patch (NVIDIA, CUDA 13), MLX port. No Qwen3.8/Qwen4 weights.
- Smallest decision-changing probe with no training: log draft KV bytes and draft-step time share for Qwen3.8-27B + DFlash2 at np=4/8 x 64k (needs a run on the host).

### Actionables ledger
| Action | Disposition |
|---|---|
| Draft-KV byte share + draft-step time share at np=4/8 x 32k/64k, MI210 | task |
| Add path-level acceptance reward as optional stage to dflash2_ft if a retrain is funded | monitor |

### Surfaced sources
github.com/apple-aiml-research/ml-dStreamer (read, decline further); huggingface.co/apple/dStreamer (Qwen3-4B only, decline).

SOURCE-QUARANTINE
url: https://arxiv.org/abs/2612.04814v1
retrieved: 2026-12-06T10:04:57Z
sha256: d3af82aafd48
We focus on throughput-oriented rather than batch-1 decoding. Our serving experiments target high-concurrency and long-generation regimes, where proposal cost and state overhead become increasingly important. We do not optimize DStreamer specifically for minimum batch-1 latency.
END SOURCE-QUARANTINE

## Entry 2: Spancast (key `spancast`)

### Claim table
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | Architecture | CONFIRMED | d=768, 6-layer prefix encoder (12 heads) + shared parallel decoder (16 heads, 2 shared cells, R0=4, Rpath=2, R1=2); GSC: G=96 (prefix) / 64 (decoder) groups of d_g=32, per-group gate, state renormalised to unit RMS while gated output z stays free; cross-group bilinear mix. Null-Key Attention: per-head learned null logit psi over keys, zero value vector, so attention mass can leave the prefix; continuous-phase RoPE; pointer-generator copy head. 98.6M params (73.4M backbone + 25.2M tied embeddings), 197 MB bf16, 32,768-token draft BPE vocabulary. The drafter keeps its own prefix-encoder cache and a shared memory (K_mem/V_mem). |
| 1 | Masked parallel tree decoding | CONFIRMED, narrowed | Stage 0: flat K=32 span; Stage 1: causal scoring pass for path probabilities; Stage 2: top-B (B=16) branch alternatives, masked suffix completion, two levels; tree budget 127 nodes; greedy verification. Drafter 2.25 ms with CUDA graphs, 12.6 ms without, ~flat in K. But cycle time Qwen3-8B 9.91 ms vs AR 6.60 (1.50x), SuffixTree 8.90. |
| 2 | Zero-shot, no per-target training | CONFIRMED | One drafter, 72k steps, 2.36B tokens, 4xH100 2.8 h (11.2 GPU-h), trained on The Stack, CommitPackFT, OpenCoder, OpenCodeInterpreter, SWE-smith, SWE-Gym, CodeAct, UltraChat; evaluated on 17 targets. Table 2 mean tau 6.20 (InternLM3-8B) to 10.31 (Gemma-3-27B). No "drop" is measured versus a per-target version; the only comparison to target-coupled drafters is on Qwen3-8B. |
| 3 | Beats learned and retrieval baselines, lowers ITL | PARTIAL | See table. |
| 4 | Limits | CONFIRMED | 2,048-token training window; tau 1.48 at 2-4k and 1.15 at >=4k; 5,592-token case tau 1.12, ITL 10.96 vs AR 9.12 ms; batch 1, greedy only. |

### Qwen3-8B, tau (ITL ms/tok), Table 1 (13 columns; AR ITL 6.4-7.1)
| Method | Edits | CanItEdit | HumanEval+ | MBPP+ | LiveCode | Agent | QA | MT-Bench | 13-col mean tau (computed) |
|---|---|---|---|---|---|---|---|---|---|
| Spancast 98.6M | 6.06 (1.85) | 12.31 (1.01) | 10.17 (1.13) | 7.78 (1.37) | 6.29 (1.61) | 4.04 (3.65) | 3.23 (3.58) | 3.01 (3.42) | 6.43 |
| DFlash 1.05B | 4.94 (1.79) | 9.72 (0.83) | 9.12 (1.00) | 6.68 (1.26) | 6.92 (1.21) | 4.77 (1.94) | 3.58 (2.60) | 4.17 (2.56) | 6.05 |
| EAGLE-3 400M | 2.30 | 2.89 | 2.74 | 2.42 | 2.34 | 2.34 | 2.01 | 2.11 | 2.38 |
| SuffixTree | 3.17 | 6.93 | 3.80 | 2.53 | 2.27 | 2.32 | 1.77 | 1.60 | 2.87 |
| SAM Decoding | 2.92 | 5.84 | 3.56 | 2.48 | 2.31 | 2.21 | 1.67 | 1.51 | 2.66 |
| Prompt Lookup | 2.26 | 4.36 | 2.03 | 1.39 | 1.53 | 1.59 | 1.31 | 1.19 | 1.89 |
Means are my arithmetic over the 13 Table 1 columns (MultiPL-E aggregated); the paper's own 18-benchmark Qwen3-8B means (Table 2) are Spancast 6.98 (1.90 ms/tok vs AR 6.61), SuffixTree 2.96 (3.59), SAM 2.76 (3.77), Prompt Lookup 1.94 (4.58), Lookahead 2.32 (4.44), TLI 4.28 (3.78). Mean ITL over the 13 columns: Spancast 2.14, DFlash 1.67 (computed). Spancast wins tau on 8 of 13 columns (paper text); DFlash wins Agent, QA, LiveCodeBench, StackEval, MT-Bench.
By copy coverage (Table 9 B2, Qwen3-8B): novel 3.90 vs DFlash 4.14; mixed 5.59 vs 5.46; copy-rich 8.86 vs 7.76; edit-heavy 13.24 vs 9.82 (SuffixTree 7.40, EAGLE-3 5.25).
Code vs prose: coding suites tau 8.55, general QA 3.55 (Table 12, Qwen3-8B); 17-model: coding core 10.14, MultiPL-E 8.72, general QA 4.20 (Table 3).

Ablations (17-model mean tau): full 7.80; flat span only 4.45; no stage-1 scoring 6.92; level-1 branching only 7.13; B=4 6.91, B=8 7.46; no GSC 7.31; no recurrence 7.06; no Null-Key 7.65; all Transformer blocks 7.48. Matched 100M backbones tree tau: Spancast 8.70, RWKV-7 8.56, Mamba-2 8.36, Transformer 8.30.

### Hardware assessment
| Principle | MI210 | Zen 5 |
|---|---|---|
| Constant-depth tree draft, 127-node verify | Works with change: Triton kernels may build on ROCm; the tree-verify attention would map onto the fork's tree path (needs a read on the host). Verify cost at 127 nodes is flat on H100 (1.10x); MI210 unmeasured. | Verify of 127 nodes on CPU is not free (bandwidth-bound on weights, but compute grows); unmeasured. |
| 98.6M recurrent drafter on spare cores | Not applicable (drafter would sit on GPU). | Plausible: 197 MB bf16, but ~10 sequential stack passes at K=32 plus branch passes; no CPU number exists. |
| Text-only interface (no target features) | Works: target-agnostic, no per-target training. | Works. |

### Answers
- Per-target training: not needed; but trained once on <=2k windows, so long agent contexts fail (drop is to tau 1.15-1.48 beyond 2k). Training code unreleased (README Phase 3 open); weights released.
- ITL: lowest among target-agnostic methods; not lowest on Qwen3-8B (DFlash is).
- For our regime (np 4-8, 32k-128k contexts): untested and the table says it would not work as released.
- Relation to lane: closed copy path (SPEC-COPY-PROBE-1 FUTILITY_LOSS -3.61% for DFlash2, speculative-decoding.md:124 @ 5d731fe) and ASYMSPEC futility. Spancast's gains are concentrated on copy-heavy edit prompts, the same regime as that probe.

### Actionables ledger
| Action | Disposition |
|---|---|
| Zero-shot tau probe of released weights on our code prompts at <=2k, GPU host | monitor |
| No port / no retraining track | decline |

### Surfaced sources
github.com/Hoyant-Su/Spancast (read); huggingface.co/Hoyant-Su/Spancast (weights; only if the probe is approved).

SOURCE-QUARANTINE
url: https://arxiv.org/abs/2612.05048v1
retrieved: 2026-12-06T10:04:59Z
sha256: 65ed7a26be53
Limitations. Prompts beyond the 2,048-token training window trigger rotary extrapolation and degrade acceptance, plain-text portability trails larger target-coupled drafters on low-reuse open QA, and our evaluation focuses on single-stream greedy decoding (batch size 1, temperature 0).
END SOURCE-QUARANTINE

Adversarial pass: two web searches; no independent replication or criticism of either paper found (provisional). Not a corroboration: the Hugging Face model card for DStreamer restates the paper.

Artifact audit: clean
