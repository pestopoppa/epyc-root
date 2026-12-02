# S2-1C Deep Dive — Tenet GGUF / KV eviction / greedy-eval noise / QWER (2026-12-02)

lane_head: `6218fc00b7f128f711fd33eed1adbc17f949695a`. All anchors asserted verbatim against `sources/<slug>.extracted.txt`. Tenet code inspected at clone `90650c8`.

## intake-3301 — tenet-qwen36-gguf — PARTIAL

The layer-protection recipe is real and reproducible (see 3302), but the layer set 22-29 is selected by de-refusal 'surgical subspace' CKA/SCR on a Lancet-edited finetune, not by generic quant sensitivity. No GGUF-level eval exists: published scores are on the parent FP8 checkpoint and 'within measurement noise' is asserted, not shown. README is internally inconsistent on router precision (F16 in bullets, 'BF16/Q8_0' in prose). 'MTP sync' in this card is a weight-surgery edit, not a quantization step.

**Key claims / anchors**
- Recipe keeps surgical layers 22-25 at Q8_0 and 26-29 at Q6_K
  - > '**Selected surgical layers** (`selected_layers`): 22, 23, 24, 25, 26, 27, 28, 29 - **Protected `Q8_0` layers** (`q8_0_layers`): 22, 23, 24, 25 - **`Q6_K` layers** (`q6_k_layers`): 26, 27, 28, 29 - **Estimated average bit'
  - > '**Protected `Q8_0` layers** (`q8_0_layers`): 22, 23, 24, 25 - **`Q6_K` layers** (`q6_k_layers`): 26, 27, 28, 29 - **Estimated average bitrate** (`estimated_avg_'
- ffn_gate_inp and shared_expert always kept BF16 / Q8_0 (README body); recipe code actually emits ffn_gate_inp=F16 and shared-expert Q8_0
  - > '**MoE router freeze:** the routed-expert routing tensors (`ffn_gate_inp`) and `shared_expert` weights are always kept at BF16 / Q8_0 so the gate logits stay bit-identical to the surgery output — a uniform `llama-quantize` pass silently degrades them. Compared to a uniform quantization of the same av'
  - > '**MoE router protection (`ffn_gate_inp=F16`):** keeps expert routing weights unquantized instead of compressing gates uniformly. - **CKA-protected surgical laye'
- Quant ladder IQ4_XS 20.30 GB and Q4_K_M 22.34 GB for a Qwen3.6-35B-A3B finetune
  - > '`Tenet-Qwen3.6-35B-A3B-Abliterated-Unslop-v3-IQ4_XS.gguf` | IQ4_XS | 20.30 GB | | `Tenet-Qwen3.6-35B-A3B-Abliterated-Unslop-v3-Q4_K_M.gguf` | Q4_K_M | 22.34 GB | | `Tenet-Qwen3.6-35B-A3B-Abliterated-U'
- OpenEvals scores were measured on the parent FP8 checkpoint, not on the GGUF ladder
  - > 'Scores measured on the parent FP8 checkpoint (`mr-andrey-isachenko/Tenet-35B-A3B-Qwen3.6-Unslop-v3`); the CKA-quant ladder below retains these within measurement noise: | Benchmark | Score | | --- | --- | | IFEval (strict) | 0.83 | | IFEval (instruct'

**Applicability (MI210 gfx90a / EPYC 9655):** Low for direct reuse. Transferable idea only: hold ffn_gate_inp and shared-expert tensors at >=Q8_0/F16 in our Qwen3.6-35B-A3B Q4_K_M/IQ4_XS arms and A/B it via KLD against Q8_0 reference (INF-80 GGUF-RECIPE-REFTRACES) plus QUANT-LOOPCHK-1. Router tensors are tiny so cost is negligible; check what stock llama-quantize already does for ffn_gate_inp before claiming gain.

## intake-3302 — tenet-lab — PARTIAL

Code inspected at 90650c8. Verified: src/sml/hub/release.py build_cka_quant_recipe (boundary layers {0,N-1} + top ceil(50%) of selected layers by SCR -> Q8_0, rest of selected -> Q6_K, only attn_output/ssm_out/ffn_down tensors, _PROTECTED_TENSOR_PARAM_FRACTION=0.28, hard-coded BPW table Q8_0 8.50/Q6_K 6.56/Q4_K_M 4.85); quantization.py build_tensor_type_args emits '--tensor-type ffn_gate_inp\.weight=F16' plus ffn_down_shexp/shared_expert.*=Q8_0 for MoE. 'Selected layers' come from surgery, so the recipe is a protect-the-edit rule. MTP sync (looped.py synchronize_speculative_drafter_*) re-projects the abliteration edit into drafter weights; it is unrelated to quantizing the MTP head. Sole in-repo quant evidence evaluate_cka_gguf_kl_vs_uniform is a fake-quant proxy on random token ids (n_prompts=4, seq_len=32, groupwise RTN, not llama.cpp k-quants); no real GGUF KLD/PPL numbers.

**Key claims / anchors**
- tenet emits cka_quant_recipe.json plus quantize_tenet.sh (FP16 MoE router gates, CKA-Q8_0/Q6_K layer protection for llama-quantize)
  - > '`cka_quant_recipe.json` + rank-dynamic `./quantize_tenet.sh` (`FP16` MoE router gates + `CKA-Q8_0`/`Q6_K` surgical layer protection for `llama-quantize`); - `strata.toml` (`VRAM-hot` / `NVMe-cold` expert tiering passport for MoE checkpoints) + ready-'
- Speculative MTP drafter heads co-projected for -57.5% KL when present
  - > 'speculative `MTP` drafter heads co-projected `-57.5%` KL when present); - `lancet_recipe.json` + `lancet_basis.safetenso'
- README advertises expert-tiering passport (strata.toml) and rank-dynamic quantize script alongside the recipe (code shows protection limited to attn_output/ffn_down; see summary)
  - > '`strata.toml` (`VRAM-hot` / `NVMe-cold` expert tiering passport for MoE checkpoints) + ready-to-publish Hugging Face `README.md` model card (`--push-to-hub your'
- Tenet v3 reports MMLU-Pro 74.60% (+10.71 vs naive) and MATH 82.40% (+6.40 vs naive)
  - > '**`74.60%` (`+10.71` vs naive)** | **`82.40%` (`+6.40` vs naive)** | **`94.31%`** | **`82.81%`** | E'

**Applicability (MI210 gfx90a / EPYC 9655):** Reusable pattern: --tensor-type regex overrides per layer/tensor class in llama-quantize. A sensitivity-ranked (KLD-per-layer) variant of the same mechanism fits GGUF-RECIPE-SCORER/REFTRACES; Tenet's own layer-selection logic does not apply. Do not install tenet-lab on the host; read-only reuse of the arg-generation pattern.

## intake-3304 — kv-eviction-agents — CONFIRMED-WITH-SCOPE

Headline numbers match the text. Scope catches: (a) '1/8 cache' is 1,024 entries of an 8,192-token window on recorded SWE-agent sessions with 1.5-14B Qwen2.5/Llama-3.1 dense models (no hybrid/SSM, no Qwen3.x); (b) the '10-22 pt' range spans both budgets (1/8: +18.8..+21.7; 1/4: +10.4..+16.2) and is valid-call rate, while same-command agreement only rises 2-7 pts; (c) 'no memory cost' holds only under prefix caching (vLLM) — without it the paper itself reports 45% fewer sessions; (d) StreamingLLM is the exception, losing 6-17 pts own-fact recall on Qwen2.5-7B/14B; (e) Qwen2.5-14B ran only 3 recall policies; KVzip only in next-command test. 'Six policies' = recall test; seven in next-command test.

**Key claims / anchors**
- At an eighth of the cache, StreamingLLM/H2O/SnapKV/TOVA keep at most 14% of the shared prefix (~154 of 1,136 entries)
  - > 'H2O, SnapKV and TOVA keep at most 14% of it on every model, or about 154 of its 1,136 entries (Fig. 3 ). Knorm and KeyDiff, which score each entry from its key vector alone, keep about a third of it. '
- With prefix kept, valid-call rate improves 10 to 22 points on three models (Table II: +19.1/+21.7/+18.8 at 1/8, +12.7/+16.2/+10.4 at 1/4)
  - > 'Keeping the prefix makes the agent’s next command a valid call 10 to 22 points more often on the three models, with every 95% interval above zero (Table II and Appendix E ). Same-command agreement ris'
  - > 'Qwen2.5-1.5B 78.6 29.1 50.6 6.0 17.4 gain +19.1 +12.7 +4.8 +6.9 Qwen2.5-7B 74.0 24.9 41.0 9.6 15.9 gain +21.7 +16.2 +2.4 +4.4 Llama-3.1-8B 79.3 46.8 69.5 11.2 22.4 gain +18.8 +10.4 +2.4 +4.1 Keeping the prefix makes the agent’s ne'
- Prefix kept: signature recall 98-100% except Knorm on Qwen2.5-7B (79-90%); own-history gain significant in 27 of 34 combos
  - > 'the model recalls 98% to 100% of the signature questions under every policy, budget and model, except Knorm on Qwen2.5-7B, which recalls 79% to 90% of them. Keeping the prefix also never significantly'
  - > 'Over the 34 combinations of model, policy and budget for these policies, the gain is significant in 27 (Appendix D ). Pa'
- Prefix-sharing makes keep free: 734 vs 139 sessions on A100 (Qwen2.5-7B); without prefix caching 45% fewer sessions
  - > 'or 734 whole sessions, at b = 1,024 b=1{,}024 for any policy, with or without the prefix kept, against 139 with the full cache. On every model, a GPU holds about five times as many sessions as with the full cache at an e'
  - > 'A GPU then holds 45% fewer sessions at an eighth of the window, 407 against 734 for Qwen2.5-7B, and 32% fewer at a quarter. Without prefix caching, th'

**Applicability (MI210 gfx90a / EPYC 9655):** Ours: PFXC-A4 found --cache-reuse unsupported on hybrid memory (get_can_shift false) so llama.cpp prefix reuse on Qwen3.6 hybrid is not the vLLM-style shared-prefix regime; the paper's free-pinning argument does not transfer there as-is. The qualitative rule (pin system prompt/tool docs out of eviction; score eviction in serving-engine memory accounting) is a cheap design constraint for any KV-compaction row. Relation to intake-3244 (TRACE) and intake-3041 is complementary: this is an eviction-policy exemption rule, they address reuse/recompute.

## intake-3306 — greedy-eval-noise — CONFIRMED-WITH-SCOPE

Numbers match the text but the 32.0%/91.7% headline is from an explicitly exploratory, non-preregistered Study A on a 1.7B model through a concurrency-96 HTTP server, one rerun pair with an intervening pass, and confounded; the preregistered Study B (offline engine) is the load-bearing evidence, and it shows 0-0.013% warm-restart flips on 3 of 4 GPUs. Most 'noise' is dynamic batching (4.7-6.1% at concurrency 96, 0 at concurrency 1). All Blackwell + vLLM; no AMD, no llama.cpp, no CPU. Greedy + vLLM batch-invariant mode is not our stack.

**Key claims / anchors**
- Exploratory Study A (HTTP server, GB300): identical greedy rerun reproduced 32.0% of MMLU-Pro outputs byte for byte; verdicts agreed on 91.7%
  - > 'an identical greedy rerun in the same server process reproduced 32.0 % 32.0\\% of MMLU-Pro outputs byte for byte; verdicts agreed on 91.7 % 91.7\\% , a rerun standard error of about 0.4 0.4 points at n = 6,016 n=6{,}016 but 1.9 1.9 '
- Preregistered Study B: warm restarts flipped 0-0.013% on GB300/RTX PRO 6000/GB10 but 2.7% on RTX 5080; cross-GPU 3.8-5.0%; shuffled order 3.7-4.6%; empty compile cache up to 4.7%
  - > 'warm restarts in the same request order flipped 0 0 – 0.013 % 0.013\\% of graded answers on a GB300, an RTX PRO 6000 and a GB10, but 2.7 % 2.7\\% on a consumer RTX 5080. Moving between GPUs flipped 3.8 3.8 – 5.0 % 5.0\\% (confirmatory pair: excess 3.9 3.9 points, 95% CI 2.9 2.9 – 5.'
  - > 'Moving between GPUs flipped 3.8 3.8 – 5.0 % 5.0\\% (confirmatory pair: excess 3.9'
  - > 'shuffling the request order ( 3.7 3.7 – 4.6 % 4.6\\% ) or compiling from an empty cache (up to 4.7 % 4.7\\% ) flipped comparable amounts. Batch-invariant mode mad'
- Batch-invariant mode gave byte-identity within and across RTX PRO 6000/GB10/RTX 5080 (one kernel table) but GB300 still depended on compile-cache state
  - > 'Batch-invariant mode made the RTX PRO 6000, GB10 and RTX 5080, which share one tuned-kernel table, byte-identical within and across devices, but GB300 outputs still depended on compile-cache state and'
- Serving-path screen: fresh HTTP servers at concurrency 96 disagreed on 4.7-6.1% of answers; offline engine and concurrency one reproduced every text
  - > 'fresh HTTP servers at concurrency 96 96 disagreed on 4.7 4.7 – 6.1 % 6.1\\% of graded answers, while the offline engine, and the same server at concurrency one, reproduced every text. A floor measured on one device, in one order, f'

**Applicability (MI210 gfx90a / EPYC 9655):** Mostly validation of our ABBA design: same-device A/A floor must be measured per device and does not bound cross-device deltas, so MI210 vs EPYC numbers must never be compared against a single-device floor. Use concurrency-1 / fixed slot for KLD and correctness gates (already our practice for P-KLD-1); report floor with n (SE 0.4 pts at n=6,016 but 1.9 at n=250). Check that scorers re-seed any RNG (the IFEval global-random bug).

## intake-3307 — qwer-3bit-gptq — CONFIRMED-WITH-SCOPE

All headline numbers match. Scope: 4B dense, one benchmark, 30 problems (wide CI), A100 + vLLM, GPTQ W3 with self-generated calibration; the accuracy drop at 32,768-token cap with truncation counted wrong (so truncation partly drives it). The KL-only 6.7/7.3% is a ~7% modest token-KL reduction on holdout windows, explicitly not shown to recover accuracy. Value is methodological: accuracy loss, not length inflation, drives cost-per-correct at 3-bit; and a preregistered gate that actually rejected a design.

**Key claims / anchors**
- 3-bit GPTQ Qwen3-4B-Thinking on AIME: 77.5% -> 55.0%, -22.5 pts (95% CI -35.0 to -10.8)
  - > 'accuracy falls from 77.5% to 55.0%, a drop of 22.5 points (95% bootstrap interval 10.8 to 35.0), while mean output length changes by only + 3.1 % +3.1\\% , with an interval that con'
- Mean output length +3.1% (interval contains zero) but tokens per correct answer +45%
  - > 'mean output length changes by only + 3.1 % +3.1\\% , with an interval that contains zero. The cost per correct answer still rises by 45% in tokens, almost entirely because fewer problems are solved. We then test whether reweighting'
- First closed-loop token-weighting design failed the pre-specified holdout gate; weights concentrated on about 3% of calibration tokens
  - > 'The first design did not pass a pre-specified holdout test, and we show that its weights were concentrated on about 3% of the calibration tokens. A single retry that weights tokens'
- Retry with KL-only weights reduced holdout KL vs GPTQ by 6.7% and 7.3% (BF16 / GPTQ traces); uniform weights gave no reduction; AIME recovery untested
  - > 'reduced the holdout KL against GPTQ by 6.7% and 7.3% on traces of unseen problems from the full-precision and quantized models, whereas mixed traces with uniform weights gave no reduction. Whether this smaller divergence recovers '
  - > 'Whether this smaller divergence recovers AIME accuracy has not been tested. This is a single-model, single-benchmark study, which we report as a diagn'

**Applicability (MI210 gfx90a / EPYC 9655):** Supports QUANT-LOOPCHK-1's premise only partially: here low-bit damage was wrong answers, not loops/length (+3.1%, CI spans 0), so loop/cut-off counters alone could under-detect damage — keep KLD (P-KLD-1) and a task-accuracy reasoning check as co-gates for 3-bit arms. Closed-loop KL-weighted Hessian is a GPTQ/EXL3 calibration idea relevant to EXL3-LB1b tracks; do not adopt before AIME-style recovery is shown.

## Existing-entry update

- intake-3041: Re-encountered via intake-3304 (arXiv 2612.00909v1 cites/relates to prefix and suffix-KV reuse work). intake-3041 (2611.34147v1, suffix-KV reuse) is unchanged at v1; no new evidence changes its disposition. Note for cross-reference: 3304 shows prefix-exempt eviction is free only under shared-prefix caching; suffix-KV reuse remains separate and, per PFXC-A4, llama.cpp cache-reuse is disabled on our hybrid Qwen3.6 memory.

## Derived actionables

- **S1C-1** (intake-3301/3302) → S1/inference (INF-80), queue-low-priority: Add a router/shared-expert precision A/B to GGUF-RECIPE-REFTRACES: Qwen3.6-35B-A3B IQ4_XS/Q4_K_M with ffn_gate_inp and shexp tensors forced to F16/Q8_0 via --tensor-type vs stock quantize, scored by P-KLD-1 against Q8_0 reference + QUANT-LOOPCHK-1. First confirm via gguf-dump what stock quantize already assigns those tensors. _Why:_ Cheap (tiny tensors), mechanism verified in tenet code, but zero published GGUF-level evidence; only our own KLD can settle it.
- **S1C-2** (intake-3302) → S1/inference (GGUF-RECIPE-SCORER), reject-as-adopted; note-pattern: Do not adopt Tenet layer selection (22-29) or install tenet-lab; if a layer-sensitivity recipe is wanted, derive layers from per-layer KLD on our reference traces and reuse only the --tensor-type override pattern. _Why:_ Selection is tied to de-refusal surgery SCR; the in-repo KL proxy is random-token fake-quant (4 prompts x 32 tokens).
- **S1C-3** (intake-3304) → S3/backlog (KV compaction track), note-only: Add 'pin system prompt/tool docs from eviction; account memory with shared prefix counted once' as a design constraint note in any KV-compaction handoff row; do not schedule experiments (PFXC-A4: no cache-reuse on hybrid). _Why:_ Results are on 1.5-14B dense models under vLLM prefix caching; transfer to llama.cpp hybrid Qwen3.6 is unproven.
- **S1C-4** (intake-3306) → S1/measurement hygiene, queue-low-priority: Audit ABBA/KLD receipts: each states device, concurrency/slot count, and an A/A same-device floor with n; add a rule that MI210-vs-EPYC comparisons are not judged against a single-device floor; verify scorers do not use global RNG. _Why:_ Preregistered Study B: same-device floor 0-0.013% but cross-GPU 3.8-5.0%; most noise from batching (concurrency 96 vs 1).
- **S1C-5** (intake-3307) → S1/inference (INF-80), note-only: Add a note under QUANT-LOOPCHK-1 that loop/cut-off counters can miss wrong-answer damage at 3-bit (length +3.1%, accuracy -22.5 pts); require KLD plus a small reasoning-accuracy check for 3-bit arms. _Why:_ Single 4B/AIME study but mechanism is plausible and gate is free to add.

## Dive-surfaced sources (URLs observed in fetched texts only)

- https://github.com/skytinstone/QWER — QWER (code for 3-bit GPTQ closed-loop token weighting): Whether KL-weighted Hessian calibration is reproducible and what weighting code looks like → low-priority read; do not run on MI210
- https://github.com/hriday1231/agent-kv-eviction — agent-kv-eviction (paper code): Exact windows/prefix-exemption implementation and whether policies can be ported to llama.cpp → low-priority read
- https://docs.vllm.ai/en/latest/features/batch_invariance/ — vLLM batch invariance docs: What deterministic-batching guarantees exist and their kernel-table dependence → background read only; our stack is llama.cpp
- https://arxiv.org/abs/2605.08755 — arXiv:2605.08755 (cited reference [3] in QWER; title not read): Unknown from fetched text beyond being a cited reference; calibration-data related per QWER context → triage by title before any read
