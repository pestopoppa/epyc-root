# w2c: Extreme low-bit reasoning failure modes + s1 budget forcing
Lane HEAD: 88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262

## Entries
- intake-3803 arXiv:2606.02011v1 (credibility 4/6, FULL). intake-3804 arXiv:2501.19393v3 (credibility 5/6, FULL).

## Per-claim table
| Claim | Statement | Anchor locators |
|---|---|---|
| intake-3803.1 | 2-bit (W2A16 GPTQ-style) Qwen3 8B/32B fail via path-finding failure (loop before any parseable answer) and commitment failure (answer found, never stops). | §1 Contributions |
| intake-3803.2 | Repetition-triggered loop rescue (commit to earlier answer, else rerun in FP16) lifts Qwen3-8B MATH-500 17.2%->74.2% and +FP16 plan lifts Qwen3-32B 65.0%->87.2%. | Abstract |
| intake-3803.3 | Detector: some 20-gram appears >=4 times within last 1024 tokens; beats DEER-style uncertainty detector 73 vs 69 on 32B/MATH-500 (single cell). | App. B; §7; §7 |
| intake-3803.4 | Short (4k/8k) budgets hide the failure; 2-bit accuracy stays flat with budget while length and commit gap grow. | §5 |
| intake-3803.5 | Regime taxonomy (accuracy delta x think-closed rate) predicts which model-benchmark pairs need planning/rescue/fallback; in collapse regime rescue mostly works via FP16 fallback. | §8; Limitations |
| intake-3804.1 | Budget forcing = decode-time intervention: max cap appends end-of-thinking delimiter (+ optional "Final Answer:"); min enforced by suppressing the delimiter and optionally appending "Wait". | §3.1 Budget forcing; §3.1 Budget forcing |
| intake-3804.2 | Delimiters are literal trained markers <|im_start|>think / <|im_start|>answer in s1-32B (SFT on 1K traces), not a generic template token. | §4.1 Training |
| intake-3804.3 | Wait-forcing extrapolates AIME24 50%->57% (4x) but flattens at ~6x. | Abstract |
| intake-3804.4 | Over-suppression induces repetitive loops (same pathology as low-bit non-termination). | §4.2 |
| intake-3804.5 | "Wait" beats "Alternatively"/"Hmm"/no string, but gaps are 1-2 questions on 30-item AIME24. | §5.2 |

## Corrections
- 3803: scope is GPTQ W2A16/W4A16 on Qwen3-8B/32B only; no 3-bit or IQ-quant data. Headline rescue gains are best-cell; regime IV needs FP16 fallback (speedup 1.09x/1.03x).
- 3804: Wait-string gaps are within noise on 30-item AIME24. Contrast with intake-3768 is from the lane brief, not re-read.

## Contrast for harness-program
s1 budget forcing is proactive/length-control (max: inject delimiter; min: suppress + "Wait"); 2606.02011 is reactive/pathology-control (n-gram loop -> commit or fallback). s1 itself reports repetitive loops from over-suppression, so min-side forcing is unsafe on already loop-prone low-bit models.

## Derived-Actionables Ledger
- W2C-A1 (intake-3803, risk low): Add shadow trace metrics (loop rate via 20-gram>=4x/1024tok, hit-limit, think-closed, commit gap) to harness eval output for IQ3_XXS/GSQ-RCO IQ3/IQ4_XS roles at 32K budget.
- W2C-A2 (intake-3803, risk medium): Offline-replay commit-on-loop rescue on existing real logs (answer-before-loop -> return; else escalate to higher-quant model) and report delta before any deploy.
- W2C-A3 (intake-3804, risk low): Port s1 max-cap: on token cap inject end-of-thinking delimiter (+"Final Answer:") and compare to Think-Budget + No-Rep (intake-3768) A/B on same prompts.
- W2C-A4 (intake-3804, risk low): Do not enable min-side Wait suppression on low-bit roles; if tested cap at <=2x and monitor loop rate.
- W2C-A5 (intake-3803, risk low): Fill the 3-bit gap: classify each model-benchmark pair into the paper regimes (acc delta, think-closed) for IQ3/IQ4 quants before assigning rescue.

## Dive-Surfaced Sources List
- DEER dynamic early exit (ref 33 in 2606.02011) (paper)
- TERMINATOR 2603.12529 (paper)
- GSQ 2604.18556 (paper)
- Quantization hurts reasoning 2504.04823 (paper)
- Li et al. 2505.11574 (paper)
- brain-lab-research/quantized-reasoning (repo)
- simplescaling/s1 (repo)

Artifact audit: clean
