# d04: Adaptive-Looped-Qwen4 and self-rewriting weights

- lane_head: `c887004f4e4e6382a29effad82190f434dd7ee1f` · date: 2026-12-11
- Sources: intake-3879 (HF model card, README blob `79d705a5`), intake-3880 (arXiv 2611.21885v3, 02 Dec 2026). Both from disk.

**Bottom line.** Leave the looped sidecar parked: its default gear gains 1-2 problems per suite and the card reports no speed. From the self-rewriting paper, take the winning edit rather than the method. It adds 0.5 to one bias per linear-attention layer, and we can test that locally.

## Claim Verification Table

### intake-3879

| # | Claim | Verdict and evidence | Locator |
|---|---|---|---|
| 0 | A 23.9 MB, 11.75M-parameter sidecar (entry blender at L12, mixers at L15/19/23/27) re-runs frozen-base layers L12..27 up to 3 passes. | CONFIRMED as card-stated. The HF listing shows two files: the .safetensors the launch commands load is 24,908,232 B; the 23,923,168 B file is the _pt variant. | Overview |
| 1 | Adaptive gear exits per token at L27 on a zero-parameter hyper-connection disagreement score, with 1.000 lm_head evaluations per token. | CONFIRMED as card-stated mechanism (thresholds 2.536153 / 2.607781). No ablation against a random or fixed-depth exit at equal mean depth, so the score is not shown to select the right tokens. | Overview, Adaptive Fast Gear |
| 2 | Cache stays at the stock 40 layers instead of 72 because only pass-1 KV, indexer and GDN state are committed (commit_p1). | CONFIRMED as card-stated. The -66.7% is against a naive 3-pass loop, not against stock (1.00x). | Overview, Max-Depth Gear |
| 3 | LiveCodeBench v6 dev60 is 37/60 stock, 38/60 in the default adaptive gear and 41/60 (68.33%) only at fixed T=3. | PARTIAL: numbers right, attribution wrong. 68.33% is not the adaptive gear, whose gain is 1 problem. T=3 is +4 problems, unpaired z=0.77, p~0.44 (our calculation). | Benchmark table 1 |
| 4 | AIME 2024 at the 8k cap is 73.33% stock, 81.11% adaptive and 77.78% at T=3. | CONFIRMED numbers. avg@3 on 30 problems: about 66 vs 73 of 90, unpaired z=1.24, p~0.21 before correcting for repeated problems (our calculation). More depth scores lower than less. | Benchmark table 1 |
| 5 | BigCodeBench-Hard regresses: 36/148 stock to 33/148 (22.30%) adaptive, with no token saving. | CONFIRMED. The card calls it within 2-task noise; the adaptive gap is 3 tasks. By the card's own yardstick the +1-problem adaptive LCB gain is noise too. | Benchmark table 1 |
| 6 | Both launch recipes disable prefix/radix caching and need trust-remote-code; the card gives no reason and does not mention MTP, drafters or any speed. | CONFIRMED for the flags; reason, drafter/MTP compatibility, and tok/s or latency are NOT-FOUND-IN-SOURCE. | Quick Start |
| 7 | On general workloads 45.1% of tokens exit at T=1, 18.1% at T=2 and 36.8% run T=3. | CONFIRMED; reproduces mean T 1.92. AIME mean T is inconsistent inside the card (2.05 in the table, 2.12 in section 3). | Section 3 |

Significance figures above are our unpaired two-proportion estimates; the card publishes no per-problem outcomes. The card also says decoding is "greedy/matched" while scoring AIME as avg@3, and does not say whether the `dev60`/`dev100` slices were used for calibration.

### intake-3880

| # | Claim | Verdict and evidence | Locator |
|---|---|---|---|
| 0 | Best edits gain 6.6 points (57.2% to 63.8%) and 4.0 points on 490 unseen problems, from 2 of 8 second-protocol sessions; 5 of 8 withdrew. | CONFIRMED (pre-fixed paired test, p<1e-5; survives a correction for 8 sessions). Edits replace each other and every session restarts from base, so nothing compounds. | §3.6, Table 13 |
| 1 | The +6.6 edit is not a hidden-state contrast: it adds 0.5 to one bias in all 48 linear-attention layers. | OVERTURNED versus the batch premise. Contrast edits gave +4.0 (session 2) and +1.1 (first protocol). A related bias edit, +3.0 in 7 layers (session 1), was null at +0.5. | §E.9, Table 13 row 8 |
| 2 | The first-protocol hidden-state-contrast edit gains only 1.1 points (57.2% to 58.3%, p=0.038; p=0.045 without repeats). | CONFIRMED; marginal. | §D.3, Table 8 |
| 3 | Repair restores 33.0% against a 58.5% base (56%) on text; the 83% figure is image tasks only. | OVERTURNED as a general claim of >80%. Damage was synthetic (8 rows at 200x sigma) and the editor ran undamaged. Fixing only the named matrix reaches 55.0%, so the model's other 19 clips cost 22 points. | §E.3 |
| 4 | Smaller models fail: 2B makes no edit, 4B breaks itself and withdraws, 9B submits an edit that drops 47.5% to 0.0%. | CONFIRMED, but one analysed session per size. | §E.4 |
| 5 | Cost is 3.0 hours per second-protocol session on a single GPU; GPU model and VRAM are not stated. | PARTIAL: hours confirmed, GPU and VRAM NOT-FOUND-IN-SOURCE. The held-out evaluation is extra and uncosted. | §E.9, §1 |
| 6 | The gain is mostly fewer token-limit cut-offs: 33.6% of base answers against 26.1% for session 8. | CONFIRMED. Cut-offs fell 7.5 points while accuracy rose 6.6, so headroom depends on the served model's own cut-off rate. | §E.9 |
| 7 | Held-out data is 490 problems from the same 1,000-problem DeepScaleR split; self-edited models were not tested for collateral damage. | CONFIRMED gap: no KLD, code, instruction-following, long-context or image result for any self-edit (the image suites tested only the repair). A faster-decay edit is exactly what could hurt long-context recall. | §D.3 |

- **v3 changes:** NOT-FOUND. The HTML has no changelog and v1/v2 are not on disk.
- **"No harness":** overstated. The framework supplies the direction-removal helper, paired tests and the final check.

## Hardware Principles Extraction

| | MI210 | EPYC 9655 |
|---|---|---|
| Loop cost | Layer work rises 1.8x at T=3 and about 1.37x at mean T 1.92 (derived). Earlier per-pass-cache loops measured 2.06-2.2x slower on H100 (intake-3594, intake-3596). | Same extra weight reads per token, on a bandwidth-bound decode |
| Break-even | T=3 needs about 44% fewer tokens; the card's best is 21.4% | Same |
| Early exit | Tokens in one batch exit at different depths, so a batch runs to its deepest token unless compacted | Easier at batch 1 |
| FP8 | Not needed: the sidecar sits on any base quant; only the recipes assume FP8 | Same |
| Bias edit (3880) | Same compute graph, no speed cost | Same |

Running a 27B session in BF16 needs about 54 GB for weights alone (derived), so it is tight on one 64 GB MI210.

## Local EPYC Grounding

**Loop port into `qwen4exp` (`fdfabc802`)**
- `src/models/qwen4exp.cpp:L465-L533 @ fdfabc8`: a static loop over layers. Fixed T=3 means re-running L12..27 with the sidecar's entry blender and four mixers. Per-token exit needs a graph split and a read-back at L27, which static ggml graphs do not offer.
- `src/models/qwen4exp.cpp:L543-L544 @ fdfabc8`: the MTP head reads the post-loop hidden state. It would run unmodified, but acceptance was trained on the unlooped state and must be re-measured.
- `src/models/qwen4exp.cpp:L468-L471 @ fdfabc8`: DFlash2 taps layer inputs by index, so taps inside L12..27 become ambiguous between passes.
- **Cost estimate (ours, not exact; plugin source unread):** 2-4 engineer-days for fixed T=3, against the earlier 3-5, because `commit_p1` needs no per-pass state slots or extra rollback. Adaptive exit adds 2-3 days.
- **Open question before any port:** within a multi-token batch, do later passes see pass-1 or same-pass state? If the latter, results depend on batch size, which would break speculative verification and could explain the disabled prefix cache (hypothesis).

**Bias edit**
- `src/models/qwen4exp.cpp:L1479-L1482 @ fdfabc8` and `src/models/qwen35.cpp:L759-L763 @ fdfabc8`: the gate is `softplus(alpha + ssm_dt) * ssm_a`, with `ssm_a` negative (`conversion/qwen.py @ fdfabc8`). Raising `ssm_dt` makes state decay faster, matching the paper. Mapping its "time-step bias" to `ssm_dt` is our inference.
- GGUF headers on disk: Qwen3.8-27B-Q8_0 has 48 `ssm_dt.bias` tensors (F32, 48 values each), the same layer count as the paper. Qwen4-35B-A3B has 30 (32 values each).

**Existing decisions**
- `handoffs/active/speculative-decoding.md:L314-L315 @ c887004`: the looped port is `PARK`; 94.4% of the parent's LCB wins were relief from length cut-offs.
- `research/deep-dives/intake-20261206-dec6/d11-looped-qwen4-and-rebuttal.md:L9 @ c887004`: the parent family's gain was not shown.
- `handoffs/active/eval-tower-program.md:L353 @ c887004`: adoption needs n>=400 paired plus a rerun arm. The card meets neither.
- `handoffs/active/colab-training-program.md:L17-L22 @ c887004`: one GPU, 24 h cap, no long runs on the retiring 27B.

## Derived-Actionables Ledger

| ID | Posture | Owner | Action | Reason |
|---|---|---|---|---|
| D04-A1 | actionable | `handoffs/active/model-evaluation-queue.md` | GDN time-step-bias probe. Stage 0: count length-cut and looping answers in existing Qwen3.8-27B and Qwen4-35B-A3B traces; stop if under 5%. Stage 1: copy the GGUF with ssm_dt.bias +0.5 (48 or 30 F32 tensors), run >=400 paired math/code items with a stock rerun arm plus long-context recall and DFlash2/MTP acceptance. Adopt only at exact McNemar p<0.05 with no recall or acceptance loss; look at N/2. | Largest effect in the paper, a weight-only patch with no kernel change or training. Transfer from Qwen3.5-27B is unproven. |
| D04-A2 | monitor | `handoffs/active/speculative-decoding.md` | Under M3, note that commit_p1 drops the (T-1)*(12 GDN + 4 QSA) state slots; leave the existing evidence threshold unchanged. | Cheaper port, but the evidence does not meet the threshold. |
| D04-A3 | decline | `handoffs/active/colab-training-program.md` | Do not queue self-rewriting sessions on Colab. | Feasible in hours (eight sessions = 24 h, before evaluation) but 2 of 8 succeed, the 27B base is retiring under the no-throwaway rule, and D04-A1 tests the result locally. |
| D04-A4 | decline | `handoffs/active/speculative-decoding.md` | Do not build the hyper-connection disagreement score as a difficulty or routing signal. | No ablation shows it beats a fixed depth. |
| D04-A5 | decline | `handoffs/active/model-evaluation-queue.md` | Do not add a max/median weight scan for GGUF corruption. | SHA-256 manifests already catch it. |

## Dive-Surfaced Sources List

| URL | Bearing | Settles | Recommendation |
|---|---|---|---|
| https://rikiyat.github.io/blog/weight-space-programming/ | intake-3880 | Whether a stronger editor model finds loop-fixing edits more reliably than self-editing. | decline: Already indexed as intake-3156; no new ingest. |
| https://huggingface.co/sliderforthewin/Looped-Qwen4-35B-A3B | intake-3879 | Parent sidecar geometry. | decline: Already indexed as intake-3595. |
| https://huggingface.co/rapid-mlx/Adaptive-Looped-Qwen4-35B-A3B-4bit-MLX | intake-3879 | MLX packaging only. | decline: Apple-only build of the same sidecar. |

Artifact audit: clean
