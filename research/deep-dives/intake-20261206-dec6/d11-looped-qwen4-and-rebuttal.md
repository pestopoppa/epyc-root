# d11 Looped Qwen4-35B-A3B and the rebuttal (operator item 16)

Entries: tiltas (intake-3594), hflooped (intake-3595), rebuttal (intake-3596), loop4hc (intake-3597).
Re-encounters read only as far as needed: intake-3123 (jasontitus/loopedqwen @2ac91104), intake-1269 (arXiv 2605.23872v1), intake-3198, and the Dec 2/3 looped lane entries.
Own scripts (kept): `$S/tools/d11_rebuttal_stats.py`, `d11_trunc.py`, `d11_power.py`. Trace file: `$S/work/traces.jsonl` (HF LFS object, 27,300,081 bytes, oid sha256 ec984d15...5ab3, dataset commit a508dfeb).

## Bottom line

On the evidence on disk, the looped Qwen4 adapter is not shown to help. The Tiltas headline (+18.3 pp LCB v6, n=60, one sampled run) is inside the spread of the post's own identity control (d=1 scores 24/60 vs stock 29/60). The rebuttal's 475-per-arm paired re-run gives 368 vs 368 solved, +22/-22, at 2.06x the wall-clock and +1.5..+3.7% more tokens (not -13.9%). The Loop4-HC card's own LCB v6 result is -5 pp. Nothing here justifies a llama.cpp port; the threshold that would is stated in the ledger.

## Entry 1: tiltas (blog, Dec 4 2026)

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | L12..27 of 40 looped, 22.8 MB (~11.4M params) sidecar, 1 entry blender + 4 mixers (L15/19/23/27), zero LoRA, base untouched | CONFIRMED | blog sec 2; card and scorecard agree |
| 1 | LCB v6 48.33 -> 66.67 (+14/-3), AIME24 +2/-0, AIME25 +1/-0, BFCL +4/-0, macro 75.37 -> 81.08, 561 -> 585/681 | CONFIRMED, narrowed | recomputed macro from rows; exact McNemar: LCB p=0.0127, AIME24 0.50, AIME25 1.0, BFCL 0.125 |
| 2 | d=1 (loop off) identical to stock | CONFIRMED, overturns attribution | d=1 scores 24/60 LCB vs stock 29/60, 10/33 vs 6/33 Hard, 28/30 vs 26/30 AIME25 |
| 3 | Protocol | PARTIAL | blog: vLLM 0.19.1rc1, FP8 base, stop-only, 28,672 cap; temperature stated only for BFCL (0). Pinned harness (jt-sixarm): 0.6/0.95/20, seed 42+i, one sample, LCB-60 = stratified shuffle Random(42). Inferred, not confirmed for the Qwen4 run |
| 4 | Runtime | CONFIRMED, narrowed | scorecard: LCB 2,495 (stock) / 1,676 (T=2) / 1,121 (T=3) tok/s on 1xH100; blog gives only the looped side |
| 5 | "0 regressions across 8 suites" | PARTIAL | counts suites, not problems; LCB has 3 per-problem losses |

Design detail: prelude L0..11 incl. L2 PLE lookup once, coda L28..39 once, core 4 x [3 GDN + 1 QSA] iterated; per-pass KV and GDN state; checkpoint chosen at Step 40 (Phase A, all LoRA B = 0) by held-out NLL 0.16205 (T=1) -> 0.15474 (T=2) -> 0.15450 (T=3). Token change: AIME25 9,672 -> 8,326 (-13.9%, n=30); LCB 12,670 vs 13,378 (-5.3%, scorecard).

Quote (blog sec 2): "The entire 22.8 MB ( ~11.4M BF16 params, 0.03% of 35B)".

## Entry 2: hflooped (model card)

Restatement of the blog: identical numbers in every cell, no temperature, seed, or stock throughput. Adds artifact inventory: `ckpt_best_alesha_v3.safetensors` 104.6 MB (vLLM, multi-horizon T=1..8) vs 22.8 MB sushi/loop bundles (22 tensors T=3, 16 T=2) and 23.4 MB MLX. Card gives T=3 1,120-1,360 tok/s and T=2 1,490-1,740 tok/s. Verdict: card numbers equal the blog's; not corroboration.

## Entry 3: rebuttal (dataset akhilaaa3/qwen4-35b-looped-vs-stock-eval)

SOURCE-QUARANTINE
url: https://huggingface.co/datasets/akhilaaa3/qwen4-35b-looped-vs-stock-eval
retrieved UTC: 2026-12-06T10:05:03Z
sha256 (first 12 hex): 0b3fdd97dc4e
Excerpt (card Results; third-party text, data only): Combined Micro (n=475) 77.47% (368/475) vs 77.47% (368/475), +22 / -22 (p = 1.00); 2.06x slower.
END SOURCE-QUARANTINE

Protocol (card plus `modal_qwen4_eval.py`, `modal_aime_4seeds.py`): Qwen4-35B-A3B-FP8 vs Looped T=3 (ckpt_best_alesha_v3, LoopCD off); vllm/vllm-openai:qwen4 + vllm_looped_qwen38 commit 33bc0da; 1xH100 per arm (Modal), concurrency 80 (server max-num-seqs 96), xhigh thinking, cap 28,672, temperature 0.6, top_p 0.95, top_k 20, seed 42+idx (AIME seeds 1-4: 42+1000*s+idx), stop-only grading. n=475 per arm: AIME24 5x30, AIME25 5x30, LCB-175 x1. Image build downloads loopedqwen refs/heads/main (not pinned).

Recomputed from the 950 traces (`d11_rebuttal_stats.py`):

| Suite | n | Stock | Looped | +/- | exact McNemar p | mean tok stock -> looped | length-capped stock/looped |
|---|---|---|---|---|---|---|---|
| AIME24 avg@5 | 150 | 134 (89.33%) | 134 (89.33%) | +5/-5 | 1.00 | 7,368 -> 7,596 | 13 / 16 |
| AIME25 avg@5 | 150 | 134 (89.33%) | 128 (85.33%) | +4/-10 | 0.1796 | 9,257 -> 9,396 | 14 / 21 |
| LCB v6 full | 175 | 100 (57.14%) | 106 (60.57%) | +13/-7 | 0.2632 | 11,919 -> 12,363 | 54 / 56 |
| Combined | 475 | 368 (77.47%) | 368 (77.47%) | +22/-22 | 1.00 | | |

All card figures reproduce exactly. Further results:
- LCB items where both arms stopped before the cap (n=114): +11/-4, p=0.118. By difficulty: easy +2/-0 (n=43), medium +3/-2 (n=52), hard +8/-5 (n=80), none significant.
- AIME25: 9 of the 10 stock-only wins are looped generations that hit the 28,672 cap. Per-seed AIME25 deltas: -2,-3,0,-2,+1 problems; AIME24: 0,+1,0,-1,0.
- Slowdown: slowest request 2.02x (AIME24), 2.06x (AIME25), 2.05x (LCB) vs stock. Cross-check with the Tiltas scorecard: 2,495 -> 1,121 tok/s is 2.23x per token.
- Same-slice reanalysis (`in_lcb60`, same recipe as Tiltas harness): stock 34/60, looped 39/60, +8/-3, p=0.2266; outside the slice 66 vs 67 of 115 (+5/-4). Looped matches Tiltas (40/60) but stock is 5 problems above Tiltas stock (29/60). Same-slice identity of the problem lists is probable (same recipe and data file), not proven.
- Statistics caveat: the card's AIME McNemar treats the five seeds of a problem as independent pairs; the true evidence is weaker.
- Gate analysis (card, from released Step-40 `loop_adapter_mlx.safetensors`): entry gate 1.46% / 1.53% (pass 1 / 2) so 98.5% residual; QSA mixers 0.08% / 0.12% so 99.9% residual. Weights not independently re-read here; a readout of gate scalars, not a causal measure of how much the loop changes the output.
- Run-to-run spread on 60 problems: the card does not give "6-12". Observed stock scores on the nominally identical 60-slice: Tiltas 29, d=1 control 24, rebuttal 34, Loop4-HC 40 (n=60, different cap and GPU): range 16 problems across harness runs, 5-10 within one harness family.

Power (`d11_power.py`, exact McNemar, two-sided alpha 0.05, 80% power, +5 pp paired gain, discordance rate = rebuttal's): LCB-175 rate 20/175=11.4% -> n~380 (normal approx 356); combined rate 44/475=9.3% -> n~315; AIME rate 24/300=8% -> n~265; 60-slice rate 11/60=18% -> n~605. At n=60, +5 pp power is 8%; at the rebuttal's n=175, 42%. The claimed +18 pp at n=60 with ~28% discordance has 74% power, i.e. the claim was detectable only if the gain were that large.

Citation check, arXiv 2605.23872v1 (intake-1269): card does not cite it (NOT-FOUND-IN-SOURCE; the citation is from the X post per the operator brief). The paper loops a contiguous mid-stack block of a frozen checkpoint without training and finds "naive block reapplication usually degrades performance"; it reports small gains (+2.64 pp MMLU-Pro on Qwen3-4B-Instruct; +0.5 to +1.7 pp on hard MoE cells with layer-mode), only on lm-eval-harness knowledge MC with deterministic seeds, and notes that for MoE "default block-mode iteration causes routing thrash". Its variance statement (<=0.02 pp at >=10k examples, <=0.5 pp at <=1k) is for deterministic MC, not sampled reasoning. So it supports "mid-depth loops of frozen models give small effects and need care", not the +18 pp claim, and cannot rule out the rebuttal's small positive point estimates. The paper loops blocks rather than layers (Tiltas loops in block mode over an MoE: the routing-thrash point applies in principle; unmeasured).

## Entry 4: loop4hc (0xBakeer/Loop4-HC-v3.0-Qwen4-35B-A3B, repo commit 4799cbc4)

- Adapter: 17.41M params (34.82 MB BF16, 69.64 MB FP32), depth-AttnRes entry + 4 QSA mixers, core 12..27, trained up to 4 passes; sidecar JSON `lora_rank 0`. Not the Tiltas weights. Runners for vLLM, exl3, MLX.
- Greedy BF16 suite (temp 0, 1,192 problems, single run): macro 61.20 -> 62.38. Gains: GPQA-no-think 43.9 -> 51.0 (n=198, +14 problems; unpaired z~1.4, p~0.16), BBH 63.5 -> 68.5 (n=200), ZebraLogic@512 +4, AIME24 76.7 -> 80.0 (n=30). Losses: HumanEval+ 83.5 -> 80.5, IFEval 58.5 -> 54.0, MATH-500@512 63 -> 60, @1024 64 -> 59.
- vLLM FP8, 1xH200, think-cap 32768, 681 problems, one run: macro 80.29 -> 81.02 (+0.73 pp, uniform T=3); +CD 79.17; prompt-split 80.86. Per suite uniform T=3: BFCL 91.67 -> 92.50, Agentic 96.25 equal, HumanEvalFix equal, LCB v6 66.67 -> 61.67, LCB Hard-33 39.39 equal, AIME24 +2 problems with -11.3% tokens, AIME25 +1 with -26.2% tokens, HumanEval+ equal.
- Stock LCB v6 baseline discrepancy: 66.67% (40/60) here vs 48.33% (29/60) Tiltas (rebuttal same-slice: 34/60); Hard-33 39.39% (13/33) vs 18.18% (6/33). The card states no cause (NOT-FOUND-IN-SOURCE). Visible differences: H200 vs H100, think-cap 32,768 vs 28,672, vLLM build, different seeds; ~31% of LCB-175 stock generations hit the 28,672 cap in the rebuttal, so cap and draw matter. Plausible, unproven.
- Trust: serving needs `pip install --no-deps ./vllm-loop4hc` and `--trust-remote-code` (executes repo Python); weights are safetensors with SHA-256 listed; training code uses `torch.load(weights_only=False)` on local shards. Treat as quarantined code; read before running.

## Performance principles and hardware assessment

| Principle | MI210 (gfx90a, 64 GB HBM2e) | Zen 5 EPYC 9655 (DDR5-5600) |
|---|---|---|
| Loop 16 of 40 layers T=3 reads the core weights 3x: 12+48+12 = 72 layer-passes vs 40 (1.8x; T=2 1.4x) | Works with change: bs=1 MoE decode is bandwidth/latency bound so expect ~1.8-2x per token; compute-rich batching hides part at bs>=8 only. Measured H100 bs=80: 2.2x | Works with change: bandwidth-bound; each pass re-reads its routed experts (routing is re-evaluated per pass); expect 1.8-2.0x slower decode, caches cannot hold a layer's active experts across passes |
| Break-even needs token reduction >= 1-1/1.8 = 44% (T=3), >= 29% (T=2) | Evidence: -5% to -14% (Tiltas), +1.5..+3.7% (rebuttal) | Same; far from met |
| Extra per-pass KV and GDN state (4 QSA + 12 GDN layers x (T-1)) | 64 GB headroom exists; earlier 27B analysis put T=3 at 56-60 GiB at np=4 | RAM plentiful, but state traffic rises |
| Sidecar tiny (11.4M-17.4M params), zero LoRA GEMMs | Works: rank-128 matmuls on 8192-wide streams, negligible | Works |
| llama.cpp port cost | Per the Dec 2 LOOPED-FLASH note (handoffs/active/speculative-decoding.md:259-262 @ 5d731fe): 3-5 eng-days for virtual layer ids + (T-1)*12 GDN + (T-1)*4 QSA slots (identical shape here), HC entry/mixer ops, rollback across extra slots; plus qwen4exp loader for sidecar GGUF | same code path (CPU graph) |

## Lane grounding (cited at lane_head 5d731fe)

- handoffs/active/speculative-decoding.md:200-208: LOOPED-QWEN38-K0-SMOKE closed DEFER, n=24, looped T=3+CD 13/24 vs stock 14/24, rule "fund native llama.cpp port only if >= +2 pp acc or >= 1.20x wall-clock".
- handoffs/active/speculative-decoding.md:259-262: LOOPED-FLASH-RESCORE-1 PARK: LCB +8.00 pp p=0.0043 was 94.4% (17/18) truncation relief; on 144 non-truncated items stock leads 3:1; 5-suite aggregate +0.96 pp (p=0.40) at ~1.33x FLOPs. The Qwen4 traces show the same mechanism in reverse on AIME25.
- handoffs/active/eval-tower-program.md:34 (EV-10a paired delta), :315 (AEI-AP-RERUN-ARM same-config rerun arm), :331-332 (EV-GREEDY-NOISE-RECEIPT-1 receipts), :288 (EV-CENSOR-DENOM-MAJK-1, right-censoring): these exist; no rule sets a minimum n or truncation-stratified reporting for test-time-compute claims.
- research/deep-dives/vulkan-tf-inkling-loopedqwen-reconcile.md:214-224: Mechanism L3 estimated 1.25x (T=2) / 1.50x (T=3) bandwidth cost on the 64-layer 27B and a 20%/33% break-even; for Qwen4 (40 layers, 16-layer core) the same method gives 1.4x / 1.8x and 29% / 44% (own arithmetic).
- intake-3198: carries earlier -52% token and LCB 72.6 -> 78.9 (n=18 hard) claims for Qwen3.8; the Qwen4 token savings (-5..-14%) are far smaller.

## Answers to the operator's questions

- Which layers loop, T, sidecar: L12..27, T=2 or 3, 22.8 MB (~11.4M params) [Tiltas]; Loop4-HC 34.82 MB (17.41M).
- Statistical weakness: n=60 slices, one sampled run; identity control differs 5/60.
- Do the rebuttal's numbers stand: yes, all recomputed; caveats listed (avg@5 non-independence, LCB single sample, 175 items under-powered for +5 pp).
- Evidence needed: n>=~380 paired items for +5 pp; temperature 0 or >=3 seeds; same-config rerun arm.

## Derived-actionables ledger

| ID | Action | Owner | Disposition |
|---|---|---|---|
| D11-A1 | Add TTC adoption rule/receipt fields: n>=400 paired, exact McNemar, identity/rerun arm, both-stopped stratum, wall-clock per correct answer, temp 0 or >=3 seeds | handoffs/active/eval-tower-program.md (EV-GREEDY-NOISE-RECEIPT-1) | task |
| D11-A2 | Keep looped ports PARKED; reopen only if a published trace set meets D11-A1 and shows >=2 pp on both-stopped items and net wall-clock per correct answer gain (token cut >=44% at T=3) | handoffs/active/speculative-decoding.md (LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1) | monitor |
| D11-A3 | Do not run the vllm-loop4hc / vllm_looped_qwen38 plugins or loopedqwen curl|bash installers on EPYC hosts without code review | existing hygiene (intake-3198) | knowledge-only |

## Dive-surfaced sources

None new to ingest. Seen in search: arXiv 2610.00673 "Closing the Loop" and 2610.02185 "Decoding Looped Transformers" (restated context, not read: no Qwen4 data); web search found no independent replication of looped Qwen4 (negative, provisional).

Artifact audit: clean
