# W3B: TERMINATOR + quantized-reasoning + simplescaling/s1

Lane HEAD: `88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262`

## Verdicts
- **intake-3812** (w3_04_terminator): monitor — Terminator is a trained per-model probe, not a drop-in training-free stopper. For our archived trace census only its 'first-answer-arrival' metric (a commit-gap style statistic) is reusable; treat the probe itself as monitor-only.
- **intake-3813** (w3_05_qreason_repo): adopt-patterns — Reuse the metric DEFINITIONS (commit_gap, loop_onset_tokens, verification_spiral) as spec for our census; do not vendor code until the license is confirmed.
- **intake-3814** (w3_06_s1_repo): adopt-pattern — s1 offers the canonical budget-forcing recipe (cap + 'Wait' append) under Apache-2.0; usable as a reference for bounded CAL48 A/B arms, but it is a forcing/extension tool, not a detector.

## Focus 1: TERMINATOR training-free?
No. The exit decision is a trained probe (1 transformer layer copied from the LRM's last block + binary head, 2 epochs, class-weighted BCE) on labels from an LRM extract/identify/verify pipeline. Only training-free signal is Token-Confidence, unreliable per-sample. Offline census can reuse the *label concept* (first answer arrival) only.

## Focus 2: repos
- quantized-reasoning: license NOT verifiable from fetched page; metrics defined in README, implementations in quantlab/ unread.
- s1: Apache-2.0; budget forcing = cap thinking tokens + append 'Wait'; vLLM snippet; compute_sample_stats.py.

## Per-claim table
| Entry | Claim | Locator | Quote | Status |
|---|---|---|---|---|
| intake-3812 | 1 | abstract | Terminator achieves significant reductions in CoT lengths of 14 % 14\% – 55 % 55\% on average across four chal | verified verbatim |
| intake-3812 | 2 | Sec 4.2 | Our approach entails training a small classification model 𝜽 \boldsymbol{\theta} on the LRM’s final-layer hidd | verified verbatim |
| intake-3812 | 2 | App C.4 | The pipeline for obtaining the position of 𝒂 ^ \hat{\boldsymbol{a}} on those CoTs takes roughly one week on 8  | verified verbatim |
| intake-3812 | 3 | Sec 2.3 | Token-Confidence is the average (negative) log-probability across the Top- K K probabilities (we set K = 20 K= | verified verbatim |
| intake-3812 | 3 | Fig 2 caption | On the other hand, this phenomenon is not readily observable in the single-sample case. | verified verbatim |
| intake-3812 | 4 | App B.5 | Our proposed strategy for early-exiting based on Terminator ’s predictions uses majority voting over a window  | verified verbatim |
| intake-3812 | 4 | App C.5 | our vLLM integration is an out-of-tree prototype in which the termination decision runs outside CUDA graph cap | verified verbatim |
| intake-3812 | 4 | App A.1 | Each base model also requires its own probe. | verified verbatim |
| intake-3813 | 1 | README Metrics | commit_gap Tokens generated after the first answer-like candidate. | verified verbatim |
| intake-3813 | 1 | README Metrics | loop_onset_tokens Approximate token index where a loop begins. | verified verbatim |
| intake-3813 | 2 | README Main idea | A single solution is represented as a Trace . | verified verbatim |
| intake-3813 | 3 | README About | Stars 0 stars Watchers 0 watching Forks 0 forks | verified verbatim |
| intake-3813 | 3 | README Install | The reported runs used a single 8×B200 machine with Python 3.11, CUDA 12.9, vLLM 0.21.0 | verified verbatim |
| intake-3813 | 4 | README Quick start | traces.jsonl judgements.jsonl metrics.jsonl timing.jsonl summary.json errors.jsonl | verified verbatim |
| intake-3814 | 1 | README sidebar | Apache-2.0 license | verified verbatim |
| intake-3814 | 2 | README vLLM budget forcing | MAX_TOKENS_THINKING = 32000 | verified verbatim |
| intake-3814 | 2 | README vLLM budget forcing | ignore_str = "Wait" | verified verbatim |
| intake-3814 | 3 | README Known Issues | vLLM throws ValueError: Token id XXXXX is out of vocabulary | verified verbatim |
| intake-3814 | 4 | README Evaluation | python eval/compute_sample_stats.py path_to_samples_file.jsonl | verified verbatim |

## Derived-Actionables Ledger
- **W3B-A1** (intake-3812, medium): In the D05-A1/W2C-A1 census, compute a 'first-answer-arrival' position per archived trace (earliest answer-bearing span vs final boxed answer) as an offline hindsight-optimal-length statistic; reporting-only, no probe.
- **W3B-A2** (intake-3812, low): Do NOT train a Terminator probe now (needs 1-layer copy per model + ~1,416 GPU-h labelling); keep as monitor. Re-open only if the census shows commit_gap is a large share of tokens.
- **W3B-A3** (intake-3813, medium): Adopt commit_gap / loop_onset_tokens / verification_spiral definitions as census columns; check whether trace archives hold enough text to compute them (Token-Confidence needs top-20 logprobs, likely absent).
- **W3B-A4** (intake-3813, medium): Verify LICENSE and read quantlab/metrics source for loop detector thresholds before reuse; fetch not done in this dive.
- **W3B-A5** (intake-3814, medium): For bounded CAL48 A/B, define a budget-forcing arm (thinking cap + 'Wait' append x1) following s1's recipe, re-templated for our model; Apache-2.0 allows reference.

## Dive-Surfaced Sources List
- https://arxiv.org/abs/2606.02011 — paper behind quantized-reasoning repo; 2-bit/NVFP4 reasoning failure modes
- https://arxiv.org/abs/2501.19393 — budget forcing source paper
- https://terminator-llm.github.io — check for released code/probes
- arxiv: Thought Calibration (Wu et al.) — linear-probe stopping with calibrated risk; Terminator baseline
- arxiv: DEER (Yang et al.) — training-free chunk-confidence early exit; closest training-free analogue
- arxiv: Dynasor — training-free probe-by-injection consistency exit

Artifact audit: clean
