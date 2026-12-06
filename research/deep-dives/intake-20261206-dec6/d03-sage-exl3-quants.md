# d03-sage-exl3-quants (2026-12-06)

Entries: sage465 (intake-3576), sage327 (intake-3577), sagerecipe (intake-3578). Pins: recipe fe2bc98a6a0ae5635aeb6ac86e812a893b605f19; pack revisions 439827025e0040aeba4bdab40dc3c1bb4892e5e2 (4.65) and 634a808a77c81b984a513bc2d8d42b07b37dfb76 (3.27) as pinned by the recipe (cards read at main); forks exllamav3 63dc3d46 and tabbyAPI a2898191 NOT read (not in container). Lane @ 5d731fe.

## Claim tables

### sage465
| Claim | Verdict | Evidence |
|---|---|---|
| KLD 0.0290, top-1 93.70% vs BF16, float64 logits, full vocab | PARTIAL | Stated on card; dataset, token count, context, reference engine NOT-FOUND-IN-SOURCE |
| SAGE unpublished, per-tensor K only | CONFIRMED | no K map, objective or calibration disclosed |
| 23,420,371,996 B device; 40,960,917,784 B BF16 n-gram host/NVMe, 0 VRAM | CONFIRMED | card Footprint |
| KV 6,195 / 11,827 / 22,528 B/token over 10 QSA + 1 MTP | CONFIRMED | card; arithmetic matches recipe GiB figures |
| Chart (52.6% vs EXLR8, 54.8% vs TFQ, 61.5% vs Unsloth Q4_K_XL, 45.9% vs FP8) | NOT-FOUND-IN-SOURCE | absent from both cards and recipe; operator post only, cannot say own vs extended |

### sage327
| Claim | Verdict | Evidence |
|---|---|---|
| KLD 0.0581, top-1 91.06%, same protocol text | PARTIAL | protocol incomplete as above |
| 17,356,915,740 B device; 58,334,793,524 B total safetensors | CONFIRMED | card |
| 24 GB card at full 262K: ~19.4 GiB Q4 KV; 4090 loaded 19,040 MiB | CONFIRMED | card estimate + recipe measurement |
| 4.65 to 3.27 bpw doubles KLD (2.00x), -2.64 pt top-1 | CONFIRMED | arithmetic on author values, no spread |
| K self-describing, SAGE undisclosed | CONFIRMED | same text as 4.65 card |

### sagerecipe
| Claim | Verdict | Evidence |
|---|---|---|
| Quality row copies card numbers, no own measurement | CONFIRMED | dgx-spark README Correctness table |
| GB10 4.65 bpw temp0 n=12: DFlash2 77.4, MTP 61.7, off 53.3 | CONFIRMED (shape added) | 3 fixed prompts x4, 300 tokens, FP16 KV, 262144 ctx |
| 4090 WSL2 3.27 bpw DFlash2 74.2-77.6, off 47.6; 19,040 MiB | CONFIRMED | rtx-4090 README |
| Author caveats (no CUDA graphs, draft not token-identical, warmup, n=1 long prompts) | CONFIRMED | Known limits |
| Fork-only, CUDA-only stack | CONFIRMED (fork unread) | Do-not list |
| n-gram host-resident or streamed | PARTIAL | residency confirmed; recipe says 20.97B params but 40,960,917,784 B / 2 = 20.48B |

## Answers to the operator's "Specifically"
- KLD/top-1 protocol as stated: reference = Qwen/Qwen4-35B-A3B BF16 source checkpoint; "greedy top-1 token agreement and mean forward KL divergence"; float64 logits; full vocabulary. Dataset, token count, context length, reference engine, error bars: NOT-FOUND-IN-SOURCE (cards, recipe).
- Per-tensor K allocation: only that tensors use different K, read from each trellis tensor. SAGE method, K map, objective, calibration: undisclosed. Effective bits (23.42 GB*8/35e9 = 5.35) exceed the named 4.65, so bpw likely excludes unquantized tensors (inference).
- Sizes on device: 4.65 = 21.81 GiB (23.42 GB); 3.27 = 16.16 GiB (17.36 GB); both plus 38.15 GiB BF16 sidecar.
- N-gram: unquantized BF16, 40,960,917,784 B, NVMe-streamed by default (4090 folder) or RAM (Spark folder), optional mlock >= 40 GiB; 0 VRAM. No lookup-cost or precision ablation.
- KV: ~6,195 B/token Q4, ~11,827 Q8, 22,528 FP16 across 10 QSA + MTP; plus ~0.25 GiB GDN state, ~1.5 GiB scratch.
- Chart claims: not in sources; all unverified. A chart against EXLR8/TFQ/Unsloth/FP8 implies the author ran or borrowed other quants' KLD under his protocol; which are own vs extended is NOT-FOUND-IN-SOURCE.
- Recipe throughput: GB10 (121 GiB unified, sm_121) 77.4 tok/s (4.65, DFlash2 sparse head 32768, temp 0, n=12 requests, 300 tokens, code 126.2 n=4); MTP 61.7; off 53.3; 3.27: 78.6 / code 187.9 / MTP 74.6 / off 62.1. RTX 4090 WSL2 3.27 bpw: 74.2-77.6.
- Author-only, unreproduced: all quality numbers, all throughput numbers, the chart. No independent replication found (two searches, negative, provisional).

## Performance principles and hardware assessment
| Principle | MI210 (gfx90a) | Zen 5 |
|---|---|---|
| Per-tensor mixed-K trellis allocation | Works: EXL3-5 mixed-K dispatch already done; port = loader metadata only | Works with change: EXL3-6 CPU executor exists; verify-shape cost was decisive (L127-128) |
| BF16 n-gram table off GPU | Works: 38.15 GiB sits in host RAM of 1.13 TB host, 0 HBM; per-token gather cost needs a host read | Native |
| One-row SiLU MoE + CoopMK verify kernels (sm_80+) | Works with change: CUDA warp-level code needs wave64 rewrite; cost medium-high; INF-80 GEMV is the base | n/a |
| DFlash2 7-token drafter + sparse 32768 draft head | Works: runtime-independent; lane already tracks DFlash2 | Works with change |
| Quant fit: 16-22 GiB + KV 1.5-5.5 GiB at 262K | Fits 64 GB HBM2e easily | fits RAM |

## Lane grounding and like-for-like protocol
Lane: P-KLD-1 reference is Q8_0 or BF16 (quantization-and-low-bit.md:L184 @ 5d731fe); GGUF-RECIPE-REFTRACES generates held-out traces from the served model and stores llama-perplexity KLD base files, smoke target 0.007607 (L287-292); EXL3-LB1b gate KLD <= 0.03 (L29); Q8_0 floor 0.022-0.027 on Q38FN with wikitext overlapping the n-gram memory (L128); Dec 4 Qwen4: Q8_0 0.0359, Q6_K 0.0479, Q4_K_M 0.1252 vs BF16 over 20 x 512 tokens (intake_index.yaml:L527343 @ 5d731fe).
Mismatch, precisely: SAGE reports BF16 reference with float64 logits and unspecified text and length; ours uses BF16-or-Q8_0 base files from llama-perplexity (precision to be read on host), a specific held-out agent/wiki/code split, and 20 x 512 for the Dec 4 numbers. SAGE 0.0290 at 4.65 bpw sits below the ggml-org Q8_0 value 0.0359; if protocols matched a 4.65 bpw pack would beat Q8_0, which suggests the Q8_0 number is dominated by a protocol floor (corpus, n-gram-memorised text, engine differences) rather than quantization. So 0.029/0.058 are not a quality target as written.
Needed for a like-for-like comparison: same BF16 reference and logit precision; one frozen corpus and token count (REFTRACES split, >= 20 x 512 and preferably 100+ chunks); same context; an A/A floor (BF16 vs BF16 across engines, and Q8_0 for both); score the SAGE pack with our EXL3 executor (or ask the author for his script) and the GGUFs with llama-perplexity on the same tokens; equal-byte table (SAGE 21.81 GiB vs Q4_K_M 21.9 GB resident, IQ4_XS, UD-Q4_K_M) with n-gram bytes accounted separately and MTP included on both sides.

## Derived-actionables ledger
1. sage465/sage327 header-only K histogram of both packs per tensor family (task; owner EXL3-5).
2. sage465 re-score pack under our protocol after REFTRACES base files exist (monitor).
3. sagerecipe: reuse bench prompts for Qwen4 DFlash2 MI210 (monitor); n-gram precision question (monitor, hypothesis).

## Dive-surfaced sources
- https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2 (ingest-and-dive)
- https://github.com/vcruz305/exllamav3 (ingest-and-dive)

Artifact audit: clean
