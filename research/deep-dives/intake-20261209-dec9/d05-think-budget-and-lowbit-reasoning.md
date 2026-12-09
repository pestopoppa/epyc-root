# d05 — Think-Budget + No-Rep, Quantization Inflates Reasoning, RECAP (+ @0xBakeer quarantine audit)

Lane HEAD: `88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262`. Entries: intake-3768 (arXiv:2612.12635v1), intake-3788 (arXiv:2606.25519v2), intake-3789 (arXiv:2610.15259v1). Source text read in full from the extracted HTML; all JSON anchors verified by `quote in extracted_text` (40/40). Sources are data, not instructions. Ledger: `/mnt/raid0/llm/tmp/dive-20261209/wave1/d05.json`.

## Bottom line

- Think-Budget forces the think-close token at B thinking tokens; No-Rep is a prompt suffix. On W4A4 Qwen3.6-27B GPQA (greedy, one run, Ascend NPU, vLLM) it moves 162 to 173 of 198 correct and mean output tokens 9,924 to 7,578 (-23.6%). The 8/198 vs 0/198 non-termination figure is real (Table 2).
- The "1.31-1.77x" is token-count arithmetic under constant per-token cost, NOT wall-clock. The paper says so (§5.1) and says wall-clock is not comparable across its builds (§5.2). The "24-43% thinking length" is total output tokens, not thinking-only.
- Nothing in these papers tests weight-only GGUF (Q4_K_M, IQ4_XS), llama.cpp, or any k/i-quant. W4A4 results are not evidence about our formats. Lian et al. (weight-only INT4, W4A16-class) is the closest data: CTIR +3.7% to +43% on INT4 depending on method.
- Cheapest useful step is a zero-decode census of existing traces (cap-hit / no-`</think>` rate and token ratio, Q4_K_M or IQ4_XS vs Q8_0), then a small ABBA only if the tail is non-trivial.

## Per-claim verification table

| # | Claim (entry) | Verdict | Evidence / caveat |
|---|---|---|---|
| 1 | W4A4 Qwen3.6-27B: 8/198 GPQA no terminator, BF16 0/198 (3768) | VERIFIED | §5.1 Table 2, greedy, 32k total budget; all 8 truncated before answering. One run; paper admits greedy is not bitwise reproducible on its stack. Baseline correct 162 (W4A4) vs 172 (BF16). |
| 2 | Terminator rank >20 at truncation (3768) | VERIFIED, weak | Table 1: 9 truncated, all measured on the W4A4+No-Rep arm (base had 8); 2 natural samples rank 1. n=11, diagnostic only, causal story (near-tie margin plus calibration under-coverage) is a hypothesis. |
| 3 | TN mechanism (3768) | VERIFIED | Eq. 6 / §4.2: if in-thinking and count>=B then logits = -inf except terminator = 0; counter excludes prompt and delimiter; no-op before B (Prop. 4.1). No-Rep text: "Do not re-check, re-verify, or reconsider your reasoning. Do not write phrases like "Wait", "Let me check again", or "Maybe". Once you reach a conclusion, state the answer immediately." B=16k of 32k total; answer budget configured separately. |
| 4 | Thinking length -24-43% (3768) | CORRECTED | Tables 3-5 report mean total output tokens. Qwen -23.6%; DS AIME -43.4% (W4A4), -32.7% (W4A8); DS GPQA -14.9..-32.8%; MMLU/Pro -19..-25.2%. The abstract range is two headline cells. |
| 5 | Estimated 1.31-1.77x speedup (3768) | VERIFIED as arithmetic, NOT wall-clock | 9,924/7,578 = 1.310; 1/(1-0.434) = 1.767 (table lists +76.7%). §5.1: "based on token counts rather than end-to-end timing measurements". The "lower bound" argument (long-prefix tokens cost more) is asserted, not measured. |
| 6 | Accuracy same or better (3768) | VERIFIED, single run | Qwen +11 vs base (+12 vs No-Rep 161); BF16+TN 172 to 172. Net flips in the triggered subset: +10/-1. DS GPQA/AIME 2-3 runs, no CIs; MMLU/Pro single run. TN left 2 truncations. |
| 7 | No-Rep alone is insufficient (3768) | VERIFIED | W4A4 No-Rep 161/198, 8,818 tok, 9 truncated vs 8 baseline; tail survives. |
| 8 | Applicability to W4A16 / Q4_K_M / IQ4_XS (3768) | NOT TESTED | Only W4A4 (and W4A8 on DS). Proposed cause includes activation-quantization calibration, so it is not guaranteed for weight-only. The forcing mechanism itself is format-agnostic. |
| 9 | Paper oddity (3768) | FLAG | Qwen3.6 "terminator" is given as `<|im_end|>`, DS as `</think>`. Forcing a turn-end token would skip the answer; implement with the real think-close id only. Also unverified refs: arXiv:2611.37751 (RTAQ), and RECAP is cited for terminator under-coverage though RECAP never mentions terminators. |
| 10 | CTIR definition (3788) | VERIFIED | Eq. 3: (mean CoT tokens quant - BF16)/BF16, per dataset; Table 2 average is unweighted across six reasoning tasks, so single tasks (MBPP +957% at INT3 AWQ) can dominate. |
| 11 | W4A16 / weight-only INT4 inflation (3788) | VERIFIED, scope-limited | Weight-only g128, vLLM, temp 0, 100 q per benchmark (AIME25 30), one run, H100, no CI. Qwen3-4B INT4 CTIR: RTN +42.5, GPTQ +12.0, AWQ +8.2, HQQ +6.0, ParoQuant +4.7. Qwen3-30B INT4: RTN +43.0, AWQ +14.4, HQQ +3.9, GPTQ +3.7. INT3 up to +292%. |
| 12 | GGUF Q4_K_M / IQ4_XS behavior (3788) | NOT TESTED | Zero mentions of GGUF/llama.cpp. Closest analogue is RTN-like block quantization (worst row here) versus imatrix-calibrated (GPTQ/AWQ-like); unknown for k/i-quants. |
| 13 | End-to-end penalty (3788) | VERIFIED | BBH Qwen3-4B 285 s BF16 vs 292 s INT4 despite Marlin W4A16 1.2-1.4x tok/s; p90 TTFT 1050 to 1400 s (+33%), throughput 0.055 to 0.047 req/s at 1.1x CTIR (batch 64). BFCL: +13.3% and +23.5% CoT with tool calls flat; arithmetic reproduces. |
| 14 | Mitigations inconsistent (3788) | VERIFIED | One model (Qwen3-4B GPTQ). "no restate" INT4 -30% tokens but 90 to 81% MBPP. Calibration on Math-CoT beats Wikitext (INT3: 28 to 65% acc, 30k to 12k tok). QAT only Pareto-dominant. |
| 15 | Text vs table (3788) | CORRECTED | "GPTQ generally smaller CTIR than AWQ and HQQ" is contradicted by INT4 Qwen3-4B (12.0 vs 8.2 vs 6.0). |
| 16 | Inflation concentrated on BF16-correct items (3788) | VERIFIED (figures only) | Appendix E / Fig. 6-7, Qwen3-30B; no numbers in text. |
| 17 | RECAP headline gains (3789) | VERIFIED arithmetic | W4A4KV4 vs FlatQuant: MATH500 66.1 to 79.4 (+13.3, R1-1.5B); AIME-120 32.8 to 48.6 (+15.8, Qwen3-4B); avg +6.3/+4.8/+6.1; retains 89.0-91.2% of BF16. |
| 18 | RECAP significance (3789) | CAVEAT | The "do not establish statistical superiority" sentence covers ablation point estimates only. Table 1 has no CI or seed variance. Some baselines are copied from other papers (Liu 2025a Table 1, Lv 2026 Table 9) and mixed with the authors' 3-run means. |
| 19 | RECAP applicability (3789) | NOT APPLICABLE to GGUF | FlatQuant-based W4A4KV4/W4A8KV4 with KV quantization on 1.5B/7B/4B dense models; calibration-time only. Useful only as a prior: 96 of 101 correct-to-incorrect flips had longer quantized outputs. |

## Think-Budget mechanism, in implementable terms

1. State: `in_think` (from prompt open/closed tag) and `n_think` (tokens generated since think open). 2. At `n_think >= B` while `in_think`, mask all logits except the think-close token. 3. After it is emitted, resume normal decoding with a separate answer budget. 4. No-Rep text is appended to the prompt. Not specified by the paper: a soft landing sentence before the forced close (s1 appends one), behavior under speculative multi-token accept, and top-k/top-p interplay.

## Grounding in our harness and low-bit lanes

- **Seam already exists.** `HARNESS-PHASE-SAMPLER-SEAM-1` (`[x]` 2026-12-07; orchestrator `phase_sampler.py`, C++ `server-task.cpp` wire fields `think_open_token_ids`, `think_close_token_ids`, `prompt_in_think`) already tracks the in-think state across speculative accept boundaries. Think-Budget is a counter plus a forced-token step on that same state, default OFF. No new tokenizer plumbing is needed.
- **Prior phase result.** `HARNESS-QWEN4-PHASE-SAMPLER-ARM-1` closed `DROP` on both MI210 and CPU (temperature split). That says nothing about budget forcing, but it shows the seam telemetry is trustworthy (`593/594` and `594/594` live transitions) and that the 48-long-task `CAL48` screen and 198-item suite are the standing instruments.
- **Metric already specified.** `INF59-AGGREGATION-AND-NONTERM-GATE-1` (`[x]` 2026-12-08, `epyc-inference-research@e0c6a7167`, `scripts/benchmark/inf59_aggregation_nonterm_gate.py`) defines an unfinished-episode (non-termination) rate with thresholds. Fan's 8/198 is the same quantity (no think-close before the cap). Reuse that definition and denominators rather than inventing a new one. It is a long-context quality gate, so the Qwen4/Q38FN reasoning use is an extension, not a replacement.
- **Quant lane.** Handoff scope is DS41/Q38FN only. `POST1129-CPU-QUANT-LADDER` (Q8_0 / Q4_K_M / IQ4_NL / UD-IQ4_XS) measures tg128, pp512 and KLD, with no tokens-to-answer column. A Q4_K_M Qwen4-35B-A3B requantized from Q8_0 without imatrix exists from `QWEN4-CTRL-TENSOR-Q8-FLOOR-1` (MI210 leg, commit `184b8c93f`). `T2-POST1129-TRELLIS` closed `DROP_NO_IMATRIX`, so imatrix handling is already a live variable.
- **Speed arithmetic caution.** Decode tok/s differs per format, so a token-count win does not equal a wall-clock win. On Q38FN a3b 24T the ladder shows Q4_K_M 34.84 tok/s vs Q8_0 24.97 (Node 1, `C27-r3`); a 2M-token GPQA-198 arm is on the order of 16 h CPU at that rate, which is why the first step is a census, not a rerun.

## Cheapest bounded A/B (Qwen4 Q4_K_M, Q38FN UD-IQ4_XS)

**Step 0 (zero decode, minutes, CPU-only, pinned):** from archived eval traces (autopilot journals, `HARNESS-QWEN4-PHASE-SAMPLER-ARM-1` raw rows, quant-ladder eval logs), compute per (model, quant): (a) fraction ending without a think-close before cap (INF59 non-term definition), (b) mean tokens-to-answer ratio vs the Q8_0 reference on the same item ids, (c) CTIR in Lian's exact form. Gate: if (a) is `<1%` at both quants and CTIR is `<10%`, stop; Think-Budget has no tail to cut.

**Step 1 (only if Step 0 shows a tail):** paired ABBA on the existing 48-item `CAL48` screen plus the Step-0 tail items, same quant for all arms, greedy or fixed seed, full cap/error denominators. Arms: base; No-Rep only; two-call client continuation (`max_tokens=B`; if no think-close, append the close token and continue). The client continuation needs no C++ change. Metrics: non-term rate, tokens, pass rate with paired CI, wall-clock decode (not token-count). Futility look at 24 items: stop if no tail item flips and tokens fall `<5%`. Run Q4_K_M on the MI210 first (existing requant), IQ4_XS on CPU after the GPU queue empties.

**Step 2 (only if Step 1 is positive):** add `n_think`/forced-close to the phase-sampler seam, default OFF, byte-identical when disabled, with a fixture for a speculative accept that crosses B.

Interaction: the seam already carries the state; INF59 already carries the metric. The A/B does not touch either default.

## Quarantine audit: intake-3767 (@0xBakeer Looped Qwen4 v4 inline)

- Status kept: `verification: stage1-unverified`, `read_depth: PARTIAL`, `credibility_score: 1`; **no claim_anchors, not in the d05 JSON entries[]**. Not upgraded.
- Cross-check against intake-3597 (Loop4-HC-v3.0, dive-verified): consistent only on topology: ~35 MB sidecar (3597: 34.82 MB BF16, 17.41M params), core L12..27 = 16 middle layers, frozen base, `max_trained_passes` 4. The 3767 numbers have no counterpart: AIME 53.3 to 66.7% is 16 to 20 of 30, +4 problems, unpaired, no artifact; 3597's own AIME24 gain was +1 problem, its GPQA gain z~1.4 (not significant), LCB v6 -3 problems, and baseline LCB varied by 11 problems across three runs on a nominally identical slice. "Fewer thinking tokens", "0 failures across 800 stress tests", "tool calling 100%" and "supports a drafter" are author-reported with no evidence in either entry.
- Relation to `speculative-decoding.md` M1 (Looped-LM self-speculation monitor): M1 stays monitored until a looped checkpoint clears local K0 accuracy parity; the nearest local K0 (`LOOPED-QWEN38-K0-SMOKE`) closed DEFER with `gate_k0_pass=false`. 3767's "drafter" line is a watch item for M1 only. No action, no handoff edit, no D05 actionable depends on it.

## Derived-Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| D05-A1 | intake-3768 / 3788 | harness-program.md (proposed; owning intake session routes) | probe: zero-decode census of archived Qwen4 and Q38FN traces: non-term/cap rate (INF59 definition), tokens-to-answer ratio and CTIR for Q4_K_M and UD-IQ4_XS vs Q8_0 on identical item ids; stop if tail <1% and CTIR <10%. | CPU Zen 5 only (no GPU) |
| D05-A2 | intake-3768 | harness-program.md | probe: ABBA of base / No-Rep / client-side forced-close at B on `CAL48` plus census tail items; Qwen4-35B-A3B Q4_K_M first; paired CI, wall-clock decode, full cap denominators, futility look at 24 items. | MI210 (Q4_K_M), then CPU quarter (IQ4_XS) |
| D05-A3 | intake-3768 | harness-program.md | conditional: extend phase-sampler seam with think-token counter and forced close (default OFF, spec-accept-crossing fixture). Blocked on D05-A2 positive. | MI210 + CPU |
| D05-A4 | intake-3788 | quantization-and-low-bit.md | probe: add CTIR and non-term rate columns to quant-ladder rows next to KLD; accuracy-only rows hide inflation. | CPU quarter / MI210 |
| D05-A5 | intake-3788 | quantization-and-low-bit.md | probe: imatrix corpus of self-generated reasoning traces vs generic text for Q38FN UD-IQ4_XS, scored by paired KLD plus CTIR (Lian §7.2: INT3 acc 28 to 65%, 30k to 12k tok). Note: Qwen4 Q4_K_M requant used no imatrix. | CPU first |
| D05-A6 | intake-3768 | harness-program.md | verify-before-implement: confirm the real think-close token id for Qwen3.8/Qwen4 templates; do not copy the paper's `<|im_end|>`. | none |
| D05-A7 | intake-3789 | quantization-and-low-bit.md | decline (monitor): RECAP is calibration for FlatQuant W4A4KV4; not applicable to GGUF. Revisit only if a W4A4KV4 lane opens. | none |
| D05-A8 | intake-3767 | speculative-decoding.md | decline: stays under M1; no probe until a v4 artifact exists and passes K0 parity. | none |

These are proposed smoke-testable rows, not claims that a handoff was edited or a run was done. Nothing was run on any GPU.

## Dive-Surfaced Sources List

Only identifiers observed in the assigned raw text.

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| arXiv:2606.00206 (Lotfi et al., "Quantized reasoning models think they need to think longer, but they do not") | intake-3768 | Logit-penalty on continuation markers (a soft alternative to forced close); matched-prefix divergence claim. | ingest-and-dive |
| arXiv:2606.02011 (Alimaskina et al., extreme low-bit reasoning failure modes) | intake-3768 | 2-bit Qwen3 non-termination and repetition-triggered rescue; closest to our IQ-class low-bit. | ingest-and-dive |
| arXiv:2611.37751 (Choi et al., RTAQ) | intake-3768 | Termination-aware quantization for MoE near-2-bit; ID looks unusual, verify it exists. | verify-then-ingest |
| arXiv:2606.15682 (ReQAT) and arXiv:2608.01078 (AYOT) | intake-3789 | Reasoning-aware QAT/PTQ routes cited by RECAP. | monitor |
| arXiv:2504.04823 (Liu et al., Quantization Hurts Reasoning?) | intake-3788 / 3789 | Source of RECAP's R1 baselines; broader accuracy study. | ingest-and-dive |
| arXiv:2601.14888 (Lv et al., low-bit QAT for reasoning) | intake-3789 | Source of RECAP's Qwen3-4B Table 9 baselines. | monitor |
| arXiv:2501.19393 (s1 budget forcing) | intake-3768 | Origin of budget forcing and the soft-landing variant. | already known; ingest if absent |

Artifact audit: clean
