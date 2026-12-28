> **INTERNAL STAGING ONLY — EXTERNAL SUBMISSION HELD PENDING OPERATOR TEXT SIGN-OFF.**
> **AI-assisted disclosure (mandatory, retain in every external version):** drafting and benchmark automation were AI-assisted (Claude, Codex); a human operator governs, verifies and holds final authorship review.

# Claim ledger: "Optimizing Low-Batch LLM Decoding on an AMD Instinct MI210 (CDNA2)"

Upgraded 2026-12-21. Part 0 below is the sentence-to-receipt map used by `first-mi210-article-draft.md`. Parts A-E (retained verbatim from the 2026-12-04 audit) hold the detail it points to. No `[PENDING LINK]` placeholders remain in this file; items needing external action are marked `EXTERNAL-OPEN`.

Verification scope (honest): receipts below were read from the v11-era JSON/manifests on 2026-12-04. The v13.1 lineage (`production-consolidated-v13.1@b50185a54`, `llama.cpp-experimental`; runbook `docs/guides/kernel-performance-runbook.md` L5, L12) post-dates them; **no v13.1 MI210 receipt for these claims was re-opened in this pass** and the SHA is not resolvable inside this worktree. v13.1 numbers therefore appear nowhere as evidence; they are a re-measurement gate (row R1).

Path roots (under `/workspace`): W3435 = `repos/epyc-inference-research/data/c26-campaign-20261130/WAVES34-35AB-C27R20-MI210.json`; BWPROBE = `repos/epyc-inference-research/data/mi210-achievable-bandwidth/20260803T124401Z/receipt.json`; W21 = `.../c26-campaign-20261130/S1-WAVE21-GPU-BW-ABBA-MI210.json`; GATE = `.../V11-UNIFIED-32A68F07A-PROMOTION-GATE.json`; EIR = `repos/epyc-inference-research`.

## Part 0. Sentence / figure to receipt map
Columns: claim -> receipt -> model + recipe + SHA -> protocol ID and reps -> units and uncertainty -> caveats. Protocol ID is `none` for every row: no source receipt carries one, so each is an OBSERVATION under the claim rule.

| # | Claim (article sentence / figure) | Receipt path | Model, recipe, SHA | Protocol, reps | Units, uncertainty | Caveats |
|---|---|---|---|---|---|---|
| C-1 | Sustained MI210 copy bandwidth is 1433 GB/s, 87.5% of datasheet (Fig 1) | BWPROBE (+`SHA256SUMS`) | STREAM-style probe, 2^26 doubles/array, ROCm 6.2.0-66, gfx90a | none (grade OBSERVATION); 10 warmup + 50 timed | GB/s; best 1433.34, median 1412.52, p20 1404.54, p80 1420.06 | Probe, not a model kernel; dated 2026-08-03 |
| C-2 | Per-head KV layout lifts 27B decode at 128k depth from 18.83 to 30.455 t/s (Fig 2) | W3435 `wave34_kv_head_major.bench_27b_128k` | Qwen3.8-27B Q8_0, `LLAMA_KV_HEAD_MAJOR=1`, `48b191b4c` | none; ABBA n=2/arm | t/s, tg32@d131072; arms 18.95/18.71 vs 30.09/30.82; +61.7% (no CI possible at n=2) | Opt-in; slower at d32768 (35.33/35.06 vs 37.65/35.48); 64k default arm unstable; ngl/ub/fa unrecorded |
| C-3 | Layout change is numerically neutral | RKA handoff `handoffs/active/rocm-kernel-authoring.md` ~L272 | same as C-2 | none; 16 chunks | mean KLD 0.000000, same-top-p 100.000% | Quality read from handoff narrative, not a stored JSON |
| C-4 | Attention kernel reaches 1215.3 GB/s at d128k, nq=1 (Fig 3) | W3435 `wave35ab_gate.stage0_verify_bench.lines[]` | 27B head geometry, Q8_0 K/V, `48b191b4c` | none; reps unrecorded | us and GB/s physical; 234.7 us; 74.2% of 1638, 84.8% of 1433.34 | Op level only; end-to-end ABBA for the related waves moved +0.62% at d64k |
| C-5 | Wave 10-21 package vs C27-r6: 27B tg64 30.3 to 34.9 | W21 `b27_bench_abba.summary` | `339922d77` vs `dad79160d`, Q8_0 | none; ABBA 4 samples | t/s, per-arm std 0.42-0.53; +15.18% | Fork-to-fork, not upstream |
| C-6 | K=Q8_0/V=Q4_0 PPL 7.4592 to 7.4719, KLD 0.001482 | W3435 `stage1_kld`; RATPKG `artifacts/operator/v11-ratification-package-20261203-32a68f07a.json` | 27B, `-ctk q8_0 -ctv q4_0`, `48b191b4c` | none; 16-chunk WikiText-2 | PPL, KLD, same-top-p 98.064% | Not bit-exact; no end-to-end t/s receipt; VRAM -23.5% is handoff-only (do not state) |
| C-7 | v10 to v11 27B d0: pp512 842.54 to 1253.59, tg64 32.84 to 36.57 | GATE `gpu.v10_27b_d0.rows`, `gpu.v11_27b_d0_default.rows` | `ffc1bac82` vs `32a68f07a` | none; n unrecorded (likely 1) | t/s | **Not usable as a headline**: no reps; v11 tg64 below ancestors (38.45/38.97) |
| C-8 | No unmodified-upstream baseline exists on this MI210 | Part B search log | n/a | n/a | n/a | Re-measurement R2 closes it |
| R1 | v13.1 re-run of C-2, C-4 under `P-GPU-1` with n>=5 | **none yet** | `b50185a54` | to be assigned | to be measured | Required before any v13.1 claim; `EXTERNAL-OPEN` = none (internal work) |
| R2 | Upstream llama.cpp (pinned b-number) same cells, n>=5 | **none yet** | upstream build, ROCm 6.2 limits builds (needs >=6.3 for clean HIP) | `P-GPU-1` | to be measured | Blocked by ROCm 6.3 on a non-production host |
| X-1 | Independent technical review | none | n/a | n/a | n/a | `EXTERNAL-OPEN`: not requested |
| X-2 | AMD legal clearance for performance claims (ROCm Blogs) | none | n/a | n/a | n/a | `EXTERNAL-OPEN`: needs AMD-side sponsor; without it relative claims are dropped |
| X-3 | Public repo/branch for code listing and licence check | none | n/a | n/a | n/a | `EXTERNAL-OPEN`: operator action |

Rules for the article: any row with `none` protocol is written as "observation, ABBA n=2/arm". Rows C-7, R1, R2 may not be quoted as results. Denominator named for every percentage. Everything in Part E remains forbidden.

---
## Retained detail (2026-12-04 audit)

Built 2026-12-04, read-only audit. Evidence only, no prose. Production = `production-consolidated-v11`
`32a68f07a` (b10944), GPU lineage `C27-r20-GPU` `48b191b4c` (b10902). Host: EPYC 9655 + MI210 gfx90a, ROCm 6.2.

Path abbreviations (all absolute roots under /workspace):
- GATE   = repos/epyc-inference-research/data/c26-campaign-20261130/V11-UNIFIED-32A68F07A-PROMOTION-GATE.json
- W3435  = repos/epyc-inference-research/data/c26-campaign-20261130/WAVES34-35AB-C27R20-MI210.json
- W21    = repos/epyc-inference-research/data/c26-campaign-20261130/S1-WAVE21-GPU-BW-ABBA-MI210.json
- W24    = repos/epyc-inference-research/data/c26-campaign-20261130/S1-WAVE24-GPU-BW-ABBA-MI210.json
- RATPKG = artifacts/operator/v11-ratification-package-20261203-32a68f07a.json
- BASE   = artifacts/operator/production-baseline.32a68f07a.json
- MANIF  = docs/reference/kernel-manifests/llama-v11-manifest.md
- RKA    = handoffs/active/rocm-kernel-authoring.md
- CAT    = repos/epyc-web/data/catalog.json
- BWPROBE= repos/epyc-inference-research/data/mi210-achievable-bandwidth/20260803T124401Z/{receipt.json,raw_result.json}

## Headline caveat that applies to EVERY row below

No GPU receipt in sources 1-3 carries a protocol id (`P-GPU-1`, `P-SERVE-1`, `P-BENCH-*`): grep for those ids returns 0
hits in MANIF, RATPKG, GATE, W3435, W21 and CAT. Under MEASUREMENT_POLICY.md "the claim rule" a number with no protocol
citation is an OBSERVATION: usable for hypotheses, never for keep/revert/deploy/promote decisions. Most A/B receipts are
ABBA with 2 samples per arm (A1,B1,B2,A2), below the policy's reps >= 5 for >= 5% claims. Instrument class is `bench`
(llama-bench-style p512_n0_d0 cells) unless stated; a bench number is not a serving number (INSTRUMENT-CLASS-1) and a
cross-class comparison is refused. The article must say "observation, ABBA n=2/arm" or re-measure.

---------------------------------------------------------------------------------------------------------------------

## A. Candidate claims (strongest first)

### A1. Per-head contiguous KV cache (`LLAMA_KV_HEAD_MAJOR=1`) lifts 27B decode at 128k context by +61.7% — VERIFIED-IN-SOURCE
- Number: tg32 @ d=131072 `18.95, 18.71` t/s (hm0, arms A1,A2) vs `30.09, 30.82` t/s (hm1, arms B1,B2); means 18.83 -> 30.455 (+61.7%, arithmetic checked: 30.455/18.83 = 1.617). With `GGML_HIP_I8PC=1` added: `32.31` t/s (+71.6% vs hm0 per RKA).
- Shape: Qwen3.8-27B Q8_0, llama-bench-style `p0_n32_d131072` (decode 32 tokens at 131072 context depth), no speculative decoding, tg metric t/s, ABBA n=2 per arm, I8PC=0 for the 61.7% figure; commit `48b191b4c`; 2026-12-03T01:31Z. Model path, ngl, ub, fa flags not recorded in the receipt.
- Source: W3435 key `wave34_kv_head_major.bench_27b_128k.{A1_hm0,B1_hm1,B2_hm1,A2_hm0}.rows.p0_n32_d131072`; narrative RKA line ~272 ("Wave 34 ... `18.83 -> 30.46 t/s` (`+61.7%` ABBA)"); I8PC figure `bench_d128k_tg32_hm1_i8pc1_tps: 32.31` in BASE.
- Protocol id: none. Instrument class bench.
- Caveats recorded next to it: opt-in (default 0); quality `Mean KLD 0.000000`, `Same top p 100.000%` (16 chunks, RKA); same receipt shows hm1 is NOT a win at shorter depth: d=32768 tg32 `35.33/35.06` (hm1) vs `37.65/35.48` (hm0); d=65536 hm0 arms disagree wildly (`30.69` vs `23.12`) so the +22.1% (`26.91 -> 32.87`) claimed at 64k rests on an unstable A arm. Claim only the 128k cell, or re-measure 64k.
- Mechanism: per-head contiguous `[D, kv_size, H_kv]` layout makes long-context KV reads contiguous (see D3).

### A2. v10 -> v11 on 27B Q8_0 at d0: prefill pp512 842.54 -> 1253.59 t/s, decode tg64 32.84 -> 36.57 (default) / 40.51 (I8PC=1) — VERIFIED-IN-SOURCE for numbers, INCOMPLETE for shape
- Numbers: pp512 `842.54` -> `1253.59` (default) / `1253.64` (I8PC=1); pp2048 `835.63` -> `1258.79` / `1259.12`; tg64 `32.84` -> `36.57` / `40.51`. (Derived by me: pp512 +48.8%, tg64 +11.4% default, +23.4% I8PC=1; not stored in the receipt.)
- Shape: 27B d0 bench cells `p512_n0_d0`, `p2048_n0_d0`, `p0_n64_d0`; one row per arm (`rc:0`), n/reps NOT recorded (likely 1); no speculative decoding; 2026-12-03T09:10:21Z; v10 = `ffc1bac82` b10303, v11 = `32a68f07a` b10944. Model path for GPU rows is not in the receipt (RATPKG scope says Qwen3.8-27B-Q8_0.gguf; file on disk is 29,047,086,048 bytes). ngl/ub/fa not recorded.
- Source: GATE keys `gpu.v10_27b_d0.rows`, `gpu.v11_27b_d0_default.rows`, `gpu.v11_27b_d0_i8pc1.rows`; mirrored in RATPKG `gates.speed_vs_v10.gpu_27b_d0`.
- Protocol id: none. Instrument class bench.
- Missing: n, model path, llama-bench flags, thermal/clock state. The gate is a "lean" promotion check, not a measurement campaign.
- Caveat: v11 tg64 `36.57` is BELOW its own ancestors measured earlier (C27-r10 27B bench tg64 `38.45`, C27-r11 `38.97` bit-exact, per CAT levers). Cause not explained in any source (different day/host state or a merge effect). Do not present 36.57 as the peak.

### A3. Measured MI210 HBM ceiling and where kernels sit against it — VERIFIED-IN-SOURCE (probe), see section C
- Numbers: STREAM-style probe on gfx90a: copy best `1433.34` GB/s (median `1412.52`), mul best `1428.16`, add best `1377.82`, triad best `1371.06` (median `1362.07`); datasheet `1638.0` GB/s; `achievable_fraction_of_spec: 0.8751`.
- Shape: 2^26 doubles/array = 536,870,912 B/array (64x the 8 MiB L2), 10 warmup + 50 timed iterations, ROCm 6.2.0-66, device `gfx90a:sramecc+:xnack-`, 2026-08-03T12:44:01Z, correctness max_abs_error 0.0.
- Source: BWPROBE `receipt.json` keys `raw.kernels.copy.best_GBps`, `denominators.*`; `SHA256SUMS` alongside.
- Protocol id: none; receipt grade says `"grade": "OBSERVATION", "protocol": null`.
- Caveat in the receipt itself: "Every MI210 roofline percentage this project holds was computed against 1638 GB/s. Against the measured achievable figure of 1433.3 GB/s they all scale by 1.143x." The public catalog still states its ceiling as 1,638 (see C).

### A4. Long-context verify/decode attention kernel reaches 1,215.3 GB/s physical at 27B d=128k nq=1 (Q8_0/Q8_0 KV) — VERIFIED-IN-SOURCE (op level, not end-to-end)
- Numbers: `27B_d128k_nq1 Q8/Q8: 234.7 us, phys 1215.3 GB/s`; nq=4 `285.5 us, 998.9 GB/s`; nq=8 `324.7 us, 878.4 GB/s`; `27B_d64k_nq1 130.0 us, 1097.0 GB/s`; 35B d128k nq1 `126.9 us, 1124.2 GB/s`. RKA/CAT quote `1,216.8 GB/s (74.3% HBM2e)` for the same nq=1 cell from an earlier run (Wave 33, +7.7%); both values exist, they are different runs.
- Shape: op-level microbenchmark `BENCH ... kv=131072 nq=N`, Q8_0 K and V, 27B head geometry (hd256, GQA), single kernel, not a decode loop; 2026-12-03T02:38Z, commit `48b191b4c`; reps not recorded.
- Source: W3435 key `wave35ab_gate.stage0_verify_bench.lines[]`; RKA lines ~269-274.
- Percent: 1215.3/1638.0 = 74.2% (spec) or 84.8% (against measured 1433.34, my arithmetic).
- Context for the before: VATTN-ROOFLINE-2 measured kv32k OFF `210-273`, RF1 `254-356` GB/s against a 650-1200 design prediction (RKA line 233); census r2 `gv_fattn_kernel` `224.4 GB/s (13.7% peak)` in a verify step (RKA line 285). Wave 35A: nq=8 `808.6 -> 878.4 GB/s` (+8.6% vs C27-r19), 0 spills across 17 kernels.
- Caveat: kernel-level GB/s is bytes-moved / kernel time; it does not by itself prove end-to-end gain (the e2e ABBA for Waves 32B+33: 27B tg32@d64k `33.28 -> 33.49` = +0.62%, RKA line 269).

### A5. Wave 10-21 package vs C27-r6: 27B decode +15-18%, 27B+DFlash2 np=4 +37-39%, 35B-A3B tg64 +42-50% — VERIFIED-IN-SOURCE, fork-to-fork
- Numbers (W21, baseline `339922d77` C27-r6 vs candidate `dad79160d` C27-r7-GPU, 2026-12-02T08:25Z): 27B bench tg64 `30.3 -> 34.9` (+15.18%), pp512 `983.02 -> 1246.42` (+26.8%), pp2048 `1300.96 -> 1535.49` (+18.03%); served pure np1 sum `31.32 -> 36.96` (+18.01%, `bit_exact: true`); 27B+DFlash2 np1 `77.16 -> 82.6` (+7.04%), np4 sum `140.56 -> 193.13` (+37.4%, bit_exact true); 35B-A3B bench tg64 `96.47 -> 144.31` (+49.6%); MTP np1 sum `123.52 -> 148.09` (+19.89%, `bit_exact: false`).
- Shape: ABBA, 4 samples (per-arm std in `b27_bench_abba.arms.*.std`, e.g. tg64 std 0.42-0.53), Q8_0 weights, DFlash2 for the DF2 rows, MTP for 35B served rows; model paths not in receipt; no ctx beyond short.
- Source: W21 keys `b27_bench_abba.summary`, `a3b_bench_abba.summary`, `served_27b_pure_np1_abba`, `served_27b_df2_abba`, `served_a3b_mtp_abba`; also CAT `levers[]` entries C27-r7-GPU and S1 Waves 10-20 (Wave 20: 27B tg64 `30.66 -> 35.95` +17.25%).
- Protocol id: none. Instrument class mixed (bench + serving, both labeled in W21).
- Caveat: C27-r6 is itself a heavily optimized fork state; this is not an upstream baseline.

### A6. Asymmetric KV (K=Q8_0, V=Q4_0) cuts KV VRAM by 23.5% — VERIFIED-IN-SOURCE (quality) / PUBLISHED+HANDOFF (VRAM)
- Numbers: `-23.5%` total KV VRAM (`-47.1%` V); 27B 16-chunk WikiText-2 `PPL 7.4592 -> 7.4719 (+0.0127)`, `Mean KLD 0.001482`, `Same top p 98.064%`, `EAR 97.28%`; 35B `PPL 7.3302 -> 7.3641`, `Mean KLD 0.006736`, `Same top p 96.716%`. Op level `27B d128k nq1 Q8/Q4: 187.9 us, phys 1160.5 GB/s, Q8eq 1517.6 GB/s`.
- Shape: opt-in `-ctk q8_0 -ctv q4_0` with `GGML_HIP_GV_Q4V=1`, `GGML_HIP_FA_CK_HD256_Q4V=1`; kernel microbenchmark + perplexity, commit `48b191b4c`.
- Source: W3435 `wave35ab_gate.stage0_verify_bench.lines[]` (phys/Q8eq), `stage1_kld`; RKA line ~275; RATPKG `gates.quality_and_kld.s1_gpu_receipts` ("W35B Q8/Q4 KLD 0.001482 / 98.06% Same top p").
- Caveat: `Q8eq` is Q8-equivalent bytes (the Q4 V bytes counted as if Q8), not physical bandwidth; physical is 1160.5 GB/s. 1517.6 GB/s exceeds the measured 1433.34 GB/s achievable ceiling, so the "92.6% HBM2e" figure must not appear. No end-to-end tok/s receipt for this config was found.

### A7. 27B Q8_0 + DFlash2 on MI210, served np=1/2/4 x context matrix (v11) — PUBLISHED-ONLY, INCOMPLETE
- Numbers (CAT `scoreboard[id=gpu-qwen38-27b].ctx_np_matrix`): np=1 `132.3` (code) / `113.8` (general) short, `175.4` d32k, `136.7` d64k, `107.5` d128k; np=2 sum `138.6 / 201.0 / 191.0 / 177.3`; np=4 sum `180.5 / 292.9 / 274.9 / 218.1`; prefill `pp 1165.7 (d8k) / 1184.8 / 1120.6 / 906.7` t/s.
- Shape stated in CAT: Q8_0, DFlash2, `LLAMA_KV_HEAD_MAJOR=1 GGML_HIP_I8PC=1`, "steady-state overlap window" (SSE) with unified KV, `/tokenize` sizing, 36/36 cells; 2026-12-03. Not stated: n per cell, prompt text, spec-decode acceptance rate, DFlash n_max, -ub, threads. The 175.4 d8k=d32k pair and short-code > short-general show the numbers are prompt-sensitive.
- Source: CAT; progress/2026-12/2026-12-03.md lines 76 and 87 (narrative only). The raw per-cell receipt was NOT found under repos/epyc-inference-research/data (the sibling `cpu-showcase-matrix/` exists for CPU only).
- Protocol id: none. Instrument class serving-like, unprotocolled.
- Disagreements: RATPKG and GATE give DFlash2 np=1 `92.28` t/s (`dflash2_n_pred: 128`, an llguidance smoke test; and "verified 92.28 t/s np=1 + dev_inject=1"). BASE labels `served_dflash2_np1_default_tps: 92.28` and `served_dflash2_np1_hm1_i8pc1_tps: 132.30` as if it were a default-vs-env A/B (+43%); the two are different prompts/harnesses, and measured I8PC effects on DF2 np1 elsewhere are small (C27-r8: `87.23`-`87.67` vs `~85.7`, +3.63%; C27-r10: `91.52` vs `90.08`, +2.66%). Never quote 92.28 -> 132.30 as an env gain.

### A8. 35B-A3B Q8_0 + draft-mtp on MI210: np=1 151.1-151.6 t/s, np=4 340.3 sum, np=8 394.1 sum — PUBLISHED-ONLY (public) with VERIFIED earlier-champion receipts
- Numbers (CAT `gpu-qwen36-35b-a3b`): np=1 short `151.1` sum (`141.0` agg), d32k `151.6`, d64k `121.3`, d128k `125.1`; np=4 `340.3` sum (`270.0` agg); np=8 `394.1` sum (`295.4` agg); pp `2638.1 / 3022.7 / 2678.3 / 2170.1`.
- Shape: Qwen3.6-35B-A3B-MTP-Q8_0, native draft-mtp, D=3 p_min=0.00 (per CAT lever C27-r5), unified KV, SSE overlap window, 2026-12-03; n not stated.
- Verified neighbours: C27-r10 (`932491382`) 0-env bit-exact `0xd330eaa7d413`: bench tg64 `152.95` (ABBA `a1..a2` `152.96,152.5,153.4,151.63` in W24 `bench_abba.35B-A3B.tg64`), served np1 `149.90`, np4 `335.56` sum / `266.16` agg (CAT lever text; W24).
- Caveat: sum = sum of per-request server decode rates, agg = wall-clock aggregate; the article must name which. Concurrency np=8 sum 394.1 vs agg 295.4 differ by 33%.

### A9. Launch-count reduction: 35B-A3B kernels per token 1251 -> 854 (-31.7%), GPU time 159.36 -> 132.68 ms (-16.74%) — VERIFIED-IN-SOURCE (as quoted; underlying rocprofv3 file not opened)
- Source: CAT `levers[S1 Waves 10-20 (159cd237e)].impact`, "per 159cd237e commit message"; also Wave 24: `quantize_q8_1*` calls `4,180 -> 676` (-3,504 launches, -15.03 ms, +7.55% GPU time, Ink2 model), `argmax 44.05 -> 13.76 us (3.20x, bit-exact)`; Wave 23 "-40 launches/tok" (23-op MoE+shexp mega-fusion).
- Shape: rocprofv3 trace, 35B-A3B tg16; n not stated. Caveat: the 31.7% is from a commit message, not a stored JSON found by me.

### A10. Long-context prefill: 27B pp2048 at d=131072 is 2.22x (gate) / 2.42x (fold gate) vs C7r — VERIFIED-IN-SOURCE (manifest), fork-to-fork
- Numbers (MANIF V11-129, H18 CK FMHA hd256 + q8_0 KV dequant to f16): op FA `3.30x @32k`, `3.73x @128k`; 27B pp2048 d0 `1.018`, d32768 `1.368`, d131072 `2.223` (row `c8-h18-gate-20261107`); fold5 gate `1.564` @d32768, `2.422` @d131072. Quality: KLD `3.0e-3` vs C7r, top-1 `99.48%`; the KLD bar (<5e-3) "was set after 3.0e-3 was seen" (manifest disclosure).
- Also MANIF V11-125 GDN chunked prefill: op `3.45x` (27B T=2048) / `4.25x` (A3B), medians pp2048 `1.120`, pp8192 `1.124`; row verdict `C8GDN_NO_KEEP`, folded by operator decision. V11-130 H20: verdict `H20_NO_KEEP`, folded by operator decision.
- Caveat: ratios vs the C7r fork state; several of these rows failed pre-registered clauses and were folded by operator decision; do not describe them as "gate-passed".

### A11. Whole-lineage first-to-last on 27B Q8_0 (see B): 28.69 t/s (2026-07-02, fork v6 + one build fix) vs 36.57 / 40.51 (v11) — INCOMPLETE
- See section B pair B1. Different model version (Qwen3.6-27B vs Qwen3.8-27B), contended host, tg128 vs tg64.

### A12. v9 -> v10 27B GPU serving, np=1/2/4/8 at ctx 65536: 61.32/85.76/136.06/169.63 -> 80.87/108.75/168.64/184.48 — VERIFIED-IN-SOURCE, NOT kernel-isolated
- Source: repos/epyc-inference-research/data/kernel-v9-candidate/promotion-plan-20260921/README.md lines 28-36; published as CAT `records[v10-mi210-qwen38-dflash2]`.
- Shape: "ctx 65536, 3 launches/point, unit=process, residency proven"; sum of per-request decode rates (CAT: "not wall-clock aggregate throughput"); Qwen3.8-27B-Q8_0.
- Caveat: recipe-to-recipe, "v9 on MTP self-draft vs champion on DFlash2" (README line 25-26): the ratios (1.319/1.268/1.239/1.088) mix kernel and speculation recipe. Never attribute them to kernels.

---------------------------------------------------------------------------------------------------------------------

## B. The baseline question

Answer: NO measurement of unmodified upstream llama.cpp on this MI210 was found. Every comparison is fork-version to fork-version (or fork to the fork's own earliest HIP build). The article cannot state an "upstream vs ours" headline from this evidence; it can state "v10 -> v11" and "first fork build -> v11" with the caveats below.

Searched: MANIF, RATPKG, BASE, RKA, kernel-champion handoff (grep for stock/unmodified/vanilla/mainline/upstream baseline), mi210-serving-program, gpu-drafter-mi200-investigation, progress/2026-07-02-mi210.md. `upstream` hits are pulls of upstream fixes INTO the fork (MANIF V11-142 b12421 bundle, V11-049, V11-114/115/117-119) and a read-only poller of other people's gfx1151/gfx1201 numbers (RKA line 203, `C24-UPSTREAM-HIP-CANARY-1`), none measured on this MI210.

Pairs that exist:

| id | before | after | shape | verdict |
|---|---|---|---|---|
| B1 | 2026-07-02 first MI210 build: fork `production-consolidated-v6` + `0ebf1b4d7` fp8 guard fix (merged as `a30214db1`), `-DGGML_HIP=ON -DAMDGPU_TARGETS=gfx90a -DGGML_HIP_ROCWMMA_FATTN=ON -DGGML_HIP_MMQ_MFMA=ON`; Qwen3.6-27B-Q8_0 (26.7 GiB), `-ngl 99`: pp512 `856.1`, tg128 `28.69` t/s, "Eff. BW 766 GB/s", "47%" of ~1.64 TB/s, VRAM 28.9 GB. Source progress/2026-07/2026-07-02-mi210.md line 27 and handoffs/archived/gpu-drafter-mi200-investigation.md line 507. | v11 Qwen3.8-27B-Q8_0 d0: pp512 `1253.59`, tg64 `36.57` (default) / `40.51` (I8PC=1) (GATE) | Different model version (file 29,047,086,048 B vs 26.7 GiB), tg128 vs tg64, host contended (28-process CPU stack at ~106 load; decode variance +/-0.01 t/s), n not recorded, labelled "first-pass OBSERVATIONS". Closest thing to a pre-optimization fork state; not unmodified upstream and not the same model. |
| B2 | v10 `ffc1bac82`: pp512 `842.54`, pp2048 `835.63`, tg64 `32.84` | v11: `1253.59`, `1258.79`, `36.57`/`40.51` | GATE, same-day, same host, same instrument; n unrecorded | fork-to-fork |
| B3 | C27-r6 `339922d77` (2026-12-01): 27B tg64 `30.3`, pp512 `983.02`, served np1 `31.32` | C27-r7 `dad79160d`: `34.9`, `1246.42`, `36.96` | W21 ABBA n=2/arm | fork-to-fork; note v10 pp512 `842.54` -> r6 `983.02` -> v11 `1253.59` chains three different days |
| B4 | v9 + MTP np1..8 `61.32/85.76/136.06/169.63` | v10 + DFlash2 `80.87/108.75/168.64/184.48` | ctx 65536, 3 launches, unit=process | fork-to-fork AND recipe change |
| B5 | v10 pure 27B np1 served `38.2` median (240 depth-8 production requests; source artifacts/np_context_kvu_study_20260924/m3_depth_production.md via CAT records) | not paired with a v11 number | production traffic, not a benchmark | no v11 counterpart |

Engine comparator (not a baseline, a different engine): 2026-07 Qwen3-8B fp16, llama.cpp-HIP `62.45` t/s per-stream (62% roofline) vs vLLM 0.10.1 ROCm `~69` t/s (69%); batched 32-way `909.8` vs `1129` tok/s; observation, contended host, ROCm 6.4.1 image (progress/2026-07/2026-07-02-mi210.md lines 82-87). The same file concludes the 47% (Q8) / 33% (Q4_K) ceiling was a quantized-dequant effect, not CDNA2 immaturity.

To make a true upstream headline the work needed is a measurement, not a search: build upstream llama.cpp (a pinned b-number) with the same ROCm 6.2 / gfx90a flags, run the identical Qwen3.8-27B-Q8_0 bench cells (p512, p2048, tg64, tg32@d131072) with n>=5, and put the fork result beside it. Upstream bucket data for gfx90a is not in the poller's coverage.

---------------------------------------------------------------------------------------------------------------------

## C. Memory bandwidth / roofline evidence for the MI210

### C1. Theoretical figure used
- `1638.0` GB/s ("datasheet_peak_GBps" in BWPROBE; "1,638 GB/s HBM2e nameplate" in CAT `hardware_envelope.gpu.effective_bandwidth.ceiling_gbs`; `1638.0 GB/s peak` in RKA Q8-W8-LIMITER-1). mclk 1600 MHz (`rocm_smi_clocks.mclk_mhz` in the C27-r20 serving config). CAT also shows a rounded `bandwidth_gbs: 1600` and label "~1,600 GB/s". Two values are in use (1600 vs 1638); percentages in handoffs and CAT use 1638.

### C2. Measured (probe, a real kernel on real hardware)
- BWPROBE (2026-08-03, OBSERVATION, protocol null): copy best `1433.34` / median `1412.52` / p20 `1404.54` / p80 `1420.06` GB/s; mul best `1428.16`; add best `1377.82`; triad best `1371.06` / median `1362.07`. Fraction of spec `0.8751`. Array size 536,870,912 B, 10 warmup, 50 timed. SHA256SUMS present. Statement in receipt: roofline percentages scale by 1.143x against 1433.3.
- DISAGREEMENT: CAT states "~1,500-1,600 GB/s practical stream" (`ceiling_label`). No receipt supports 1,500-1,600; the only measured sustained figure found is 1433.34 (best) / 1412.52 (median). Several published kernel figures exceed 1433 (1,518, 1,330, 1,293, 1,217 GB/s listed in CAT). A kernel reading 1,330 GB/s is 92.8% of measured achievable, 81.2% of spec; the article must state the denominator.
- H2D/D2H probe exists at repos/epyc-inference-research/data/mi210-h2d-d2h/20260803T131500Z (not opened; PCIe, not HBM).

### C3. Measured kernel-level (op) figures, each against 1638.0 unless noted
| figure | shape | source | % spec (as written) | % measured 1433.34 (my arithmetic) |
|---|---|---|---|---|
| 1215.3 GB/s phys | 27B d128k nq1 FA Q8/Q8, 234.7 us | W3435 stage0 lines | 74.2 | 84.8 |
| 1216.8 GB/s | same cell, earlier run (Wave 33) | RKA ~269 | "74.3% HBM2e" | 84.9 |
| 998.9 / 878.4 GB/s | nq4 / nq8 same | W3435 | 61.0 / 53.6 | 69.7 / 61.3 |
| 1124.2 GB/s phys | 35B d128k nq1 | W3435 | 68.6 | 78.4 |
| 1160.5 GB/s phys (1517.6 Q8eq) | 27B d128k nq1 Q8/Q4 | W3435 | 70.9 phys; "92.6%" is Q8eq | 81.0 phys |
| 856.1 GB/s | `q8wv_mul_mat` w8 median, C27-r4 | RKA line 261 (Q8-W8-LIMITER-1) | 52.3 | 59.7 |
| 1196.3 GB/s | `mul_mat_vec_q` ncols=1 nwarps=1 (verify step) | RKA line 286 (census r2) | 73.0 | 83.5 |
| 751.2 / 747.3 GB/s | `q8wv_mul_mat` / `mul_mat_vec_q` ncols=4 | RKA lines 283-284 | 45.9 / 45.6 | 52.4 / 52.1 |
| 224.4 GB/s | `gv_fattn_kernel` in verify step (pre-RF7 census) | RKA line 285 | 13.7 | 15.7 |
- `1,330 GB/s (SwiGLU) / 1,293 GB/s (lm_head)` "81.2%": PUBLISHED-ONLY. I could not locate a receipt (grep over handoffs, c26-campaign JSONs, S1-WAVE25, C27-R11 manifest found no match). Do not quote without finding the source.

### C4. Modeled / derived, NOT physical measurement
- CAT `tiers[]` "27B Q8_0 end-to-end decode (v11): 1,118 GB/s bit-exact, 1,200 GB/s I8PC=1, 73%". These are active-bytes x t/s: `bandwidth_profile.active_bytes` = "~28.7 GB / tok dense Q8_0". 28.7 x 38.97 = 1,118 and 28.7 x 41.82 = 1,200, and 38.97 / 41.82 are the C27-r11 numbers (CAT lever C27-r11), not the v11 gate numbers. With the v11 gate rates (36.57, 40.51) the same arithmetic gives about 1,050 and 1,163 GB/s. The label "(v11)" in the catalog is therefore inconsistent with its own derivation.
- CAT `bandwidth_profile.roofline_pct` for the 35B card "67% physical HBM2e MoE ops" and `realized_bw` "1,050-1,200 GB/s MoE op-level via mega-fusion": op-level, receipt not located.
- Active-byte arithmetic for the 2026-07 baseline: "Eff. BW 766 GB/s, 47%" = 26.7 GiB x 28.69 t/s (derived, not a counter).

### C5. "Apparent" / "equivalent" throughput from speculative decoding (NOT physical bandwidth; do not call it bandwidth)
- CAT 27B card: "`~3.8 TB/s eq @ 132.3 t/s (short) - ~5.0 TB/s eq @ 175.4 t/s (d8k-d32k)`" (28.7 GB x tok/s; 28.7 x 132.3 = 3.80 TB/s, 28.7 x 175.4 = 5.03 TB/s: arithmetic checked). These exceed the 1638 GB/s datasheet 2.3-3.1x by construction (multiple tokens verified per weight read).
- CAT 35B card: "`~500 GB/s eq @ 151.6 t/s (np=1) - ~1.3 TB/s eq @ 394.1 sum (np=8)`".
- CAT `spec_callout`: "Speculative apparent throughput (v11)". `apparent_bw` for the plain-decode Inkling/VL cards (`~220-245 GB/s e2e @ 122.3 t/s`) is a derived number too.
- `Q8eq` GB/s in the Wave 35B rows is a third, different "equivalent" (Q4 V bytes counted as Q8).
- Public-site risk: tier `pct: 93` for "1,518 GB/s Q8/Q4 eq (93%)" mixes a Q8-equivalent figure with the physical ceiling; it implies 1518 > measured ceiling 1433.

---------------------------------------------------------------------------------------------------------------------

## D. Kernel mechanisms credited by the evidence (3-5)

1. Per-head contiguous KV layout plus wave-per-chunk streaming attention for long context (`LLAMA_KV_HEAD_MAJOR=1`, RF7 wave-independent split-K streaming `gv7*`, Wave 33 `GGML_HIP_VATTN_RF7_WG1=1` one workgroup per CU for n_kv >= 16384). Credited with 27B tg32@128k `18.83 -> 30.455` t/s and attention `224.4 -> 1215.3` GB/s at nq=1. Source: A1, A4; RKA lines 233, 269-272; falsified alternatives listed (coop NT=2 `555 GB/s`, LDS-coop `-24.7%`) at RKA line 270.
2. Multi-token (GQA-packed) verify attention for speculative decoding: n_q=1 and DFlash2 multi-sequence verify routed through one GQA-packed MFMA kernel (`GGML_HIP_GV_MULTISEQ`, `GGML_CUDA_FA_GQA_VERIFY_MIN_NQ`, prefetch overlap `GGML_HIP_GV_PREFETCH_LATE`, AGPR-tuple pin TRIM-1/TRIM-2: `gv7_rows_mt_kernel<3>` 189 -> 0 spills). Credited: np4 DFlash2 aggregate `1.166x @32k`, `1.252x @128k` (MANIF V11-126), tg@d131072 `1.251x` for n_q=1 (V11-127), `808.6 -> 878.4 GB/s` nq=8 (RKA 274).
3. Quantized GEMV/GEMM rewrite for Q8_0 on gfx90a: M=1 `q8m1_gemv`, multicolumn `Q8_MF` / `q8wv` GEMV streaming each weight row once for several columns, int8 MFMA path `GGML_HIP_I8PC=1` (opt-in, non-bit-exact: 16c PPL `7.4581` vs `7.4645`, EAR 99.15-99.54%), rocBLAS Tensile override MT160x256x64 for the 27B down GEMM (V11-136: pp2048@d0 `1.163x`, op `2.03x`). Credited: 27B tg64 `32.84 -> 40.51` (v10 -> v11 I8PC=1), pp512 `+48.8%` (derived).
4. Launch-overhead removal by fusion for small-batch decode: 23-op MoE + shared-expert mega-fusion, flat-grid BF16 pairs, zero-LDS norm+RoPE, fused add_rms_norm_mul 5120, DPP/wave64 multi-WG argmax (`44.05 -> 13.76 us`), fused FWHT set_rows, capture-scoped q8_1 producer cache (`quantize_q8_1*` calls `4,180 -> 676`), fused GDN decode/conv (H15). Credited: 35B-A3B kernels/tok `1251 -> 854`, tg64 `96.47 -> 144.31`. Source: A9, A5, CAT levers.
5. Chunked gated-delta-net (WY) prefill and CK-tile hd256 FMHA for long-context prefill (V11-125, V11-129): op `3.45x`/`4.25x` and `3.73x @128k`; whole-model pp2048@d131072 `2.22x-2.42x`. Both rows were folded by operator decision despite failed/missed pre-registered clauses (see A10).

---------------------------------------------------------------------------------------------------------------------

## E. Must NOT be claimed

1. An "X-times faster than upstream llama.cpp on MI210" headline: no upstream measurement exists (section B).
2. `92.28 -> 132.30` t/s as an I8PC/HEAD_MAJOR effect (BASE labels): different prompts; true env effect on DF2 np1 is small (+2.66% to +3.63% in C27-r8/r10 receipts).
3. Any `~3.8 TB/s` / `~5.0 TB/s` / `~500 GB/s eq` / "1.3 TB/s eq" or `Q8eq` GB/s as memory bandwidth or as "percent of roofline". They are apparent/equivalent throughput.
4. "93% of HBM peak" for `1,517.6 GB/s Q8eq`, and any % computed against 1638 without saying so. The measured achievable ceiling is 1433.34 GB/s (copy, best), median 1412.52; catalog text "~1,500-1,600 GB/s practical stream" has no receipt.
5. `1,330 / 1,293 GB/s` and `81.2%`: no receipt located.
6. The 61.7% / 71.6% KV head-major gain at 32k-64k contexts: at d32768 hm1 is slower in the same receipt, and the 64k A arm is unstable (`30.69` vs `23.12`). Only the 128k cell (n=2/arm) is supportable. Also it is opt-in (default off).
7. Pre-2026-11-29 CPU bandwidth/decode/NUMA numbers (E22 era reset; `instrument_eras.yaml` E22 and CLAUDE.md). The CPU numbers in RATPKG `baselines` are post-E22, but v10 CPU rows in the gate (e.g. Q38FN v10 tg64 `0.83` t/s vs v11 `31.37`, an unexplained collapse in the receipt; CPU is out of scope for a MI210 article) are not a fair kernel comparison. The E22 scope is `cpu_bench`; GPU decode is HBM-resident and was recorded as host-insulated (2026-07 note), but hybrid / DFlash2-selector-on-CPU numbers are not.
8. v9->v10 ratios (`1.319` etc.) as kernel gains: recipe changed MTP -> DFlash2 (A12).
9. v10-era public records tagged `observed` / `n=1` (CAT `v10-mi210-qwen36-matrix` "104.8 tok/s best observed per-request cell ... n=1", `v10-qwen38-kv-unified-matrix`): single-sample, retire from the article.
10. Retired / superseded champions as "current": C27-r10 (`932491382`, 27B DF2 np1 `90.08`, np4 `186.54` sum), C27-r11 (`38.97`/`41.82`) are lineage steps already folded; v11 is `32a68f07a`. "v11 candidate" `fork/experimental/v12-unified-20261204` @ `96dc34adc` (handoff status line) exists post-v11 and is not production.
12. Quality claims without caveats: I8PC is non-bit-exact; H18 KLD bar was set after the value was seen; V11-124 failed the paired PPL sub-check and was accepted by operator; V11-125/130/135 were folded despite NO_KEEP / missed bars.
13. Any per-slot / sum / aggregate mixing: "sum" = sum of per-request decode rates, "agg" = wall-clock aggregate (np=4 27B `180.5` sum vs `128.8` agg; 35B np=8 `394.1` vs `295.4`).
14. "n=10 / n=4 gates": MEASUREMENT_POLICY says n=10 cannot gate, ABBA 2/arm is below reps >= 5 for >= 5% claims; none of these receipts name a protocol, so every number is an observation until re-run under `bench_canonical.sh`.
15. v11 GPU decode `36.57` (tg64) as the peak: C27-r10/r11 measured 38.45/38.97 on the same lineage; unexplained 5-6% gap.

---------------------------------------------------------------------------------------------------------------------

## Biggest evidence gaps (for the author)
1. No unmodified-upstream measurement on this MI210 (B).
2. No protocol id and n unrecorded or n=2/arm on every headline receipt; the published np x ctx matrices (A7, A8) have no raw per-cell receipt that I could find.
3. Published roofline text ("practical stream 1,500-1,600 GB/s", "1,118/1,200 GB/s v11") disagrees with the measured 1433.34 GB/s probe and with its own derivation.

## 2026-12-28 internal staging refresh (AMD-UP-5)
- **Route check (read-only, 2026-12-28 13:33 UTC):** https://raw.githubusercontent.com/ROCm/rocm-blogs/release/README.md returned HTTP 200. It carries a scheduled-migration notice (archive window 2026-08-07, already past) pointing to an AMD Confluence page for submission process and metadata. The destination and the frontmatter field set are therefore **still unverified**; recheck before any submission. No AMD contact or posting was made.
- **Receipts (all verified to exist in git on 2026-12-28):** stack v14@3be46ad2a (epyc-llama); EIR@44ca23fab (n=5/arm C-2/C-4/C-6, G1 179/179); EIR@8a760c730 (Wave 39 P-UPSTREAM-CPU-1, CPU, 3-rep ABC/CBA/ABC vs upstream 0a59041a3); EIR@651d3eb9d (Wave 40 P-UPSTREAM-GPU-1, 22/22 cells, ROCm 6.4.1 upstream arm vs ROCm 6.2.0 arms); EIR@4c4245c55 (AMD-UP-4 Q8_0 SET_ROWS, n=8/arm, no protocol id).
- **Scope:** Wave 39/40 are observations on this host and fork, not AMD-validated claims. EIR@90c836be1 (DM-LoRA v5 vs v4, :8198) is orchestrator routing context only and is excluded from every article and MI350P claim.
- **Held:** AMD legal clearance (X-2), human independent review and operator text sign-off remain open. Nothing here is submitted.
