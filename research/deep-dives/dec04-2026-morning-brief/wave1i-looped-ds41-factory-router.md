# Wave 1I — Looped DeepSeek-V4.1 + Factory Router (Stage-2 deep dive, 2026-12-04)

lane_head `5c00afcea55ad5593770f39084647bcb210fd2de`. Repo audited: `jasontitus/dsv41-loop-eval @ 79fe76e`. Orchestrator compared: `src/routing/lrc1_routing_policy.py @ 2aefe1de`. All 19 claim anchors passed `check_quote` (found=true, numeric_ok=true).

| Entry | Verdict | Novelty / Relevance | Cred | One-line |
|---|---|---|---|---|
| intake-3445 Tiltas blog | worth_investigating | medium / medium | 2 | Token-efficiency signal is plausible. The accuracy gain (+3 problems on n=33, baseline on a different engine) is not significant. |
| intake-3446 HF card | worth_investigating | low / low | 3 | LoRA rank 16 on attention and shared experts, no LoRA on routed experts. CUDA-only and eager-only. Adapter `config.json` returned "Entry not found". |
| intake-3447 eval repo | adopt_patterns | low / low | 2 | Grader patterns are worth taking. The installers are unsafe; don't run them. |
| intake-3448 Factory Router | superseded | low / low | 1 | Vendor numbers with no method. intake-657 already harvested the patterns. |

## intake-3445: statistical power (the main finding)
- Stock FP scored 25/33, Wilson 95% CI [0.590, 0.872]. Looped 2-pass scored 28/33, CI [0.691, 0.933]. On the 13 hardest problems: 8/13 [0.355, 0.823] vs 11/13 [0.578, 0.957].
- The blog doesn't publish per-problem results, so the paired test can only be bounded. Even if all 3 net flips went one way with no reverse flips, exact McNemar gives p = 0.25. Not significant.
- The arms don't rise with more passes or with LoopCD: 2p 28, 2p+CD 27, 3p 27, 3p+CD 25/32. That pattern fits noise from one sample per problem at temperature 1.0.
- The baseline comparison is confounded:
  - Stock FP ran on **DeepInfra**.
  - The looped arms ran on the author's own vLLM with FP8 MLA KV at concurrency 33.
  - Checkpoints were chosen on the same test set: **R5-A@300 for FP, R5-A@250 for the Mac numbers**.
- The 1.75-bit Mac result (19→25/33) has a best-case p of 0.031. It inherits the checkpoint-selection problem, and the installer doesn't ship the tested config: `install_mac.sh` defaults to **@300 with ω=0.3**, not the benchmarked **@250**.
- The token claim holds arithmetically: 12,436×52 = 646.7k vs 16,979×40 = 679.2k layer-passes, about 4.8% fewer. It is still a cross-engine comparison.
- Confirmed in code:
  - **Pass 0 is bit-exact with stock:** zero-gate short-circuit plus parity tests and the Gate-0 check (T=1 must equal T=2 with zeroed adapters).
  - **LoopCD math:** compute `pushed = mf + ω(mf − rf)` in fp32, rescale to the RMS of `mf`, apply once before L36.

## intake-3447 code audit (security)
1. Installs run `curl | bash`. The installer and the Sparks script also pipe `curl … astral.sh/uv/install.sh | sh`.
2. Release tarballs come from `releases/latest` with no checksum or signature check.
3. `install_mac.sh` runs `xattr -dr com.apple.quarantine` on a prebuilt binary, which bypasses Gatekeeper.
4. At install time it overwrites `run_friend_eval` and `lcb_eval.py` with whatever is on `main` (unpinned).
5. `lcb_eval.py` runs model-generated code under `sandbox-exec` **only on macOS**. On Linux/CUDA that code runs unsandboxed.
6. `lcb_eval.py:77` calls `pickle.loads` on LiveCodeBench private test cases. That's the standard LCB encoding, but it is code execution if the dataset is swapped.
7. The CUDA launcher binds `0.0.0.0` and passes `--trust-remote-code`.

I found no obfuscation or exfiltration.

Eval protocol: temperature 1.0, top_p 1.0, seed 42, effort high, 32,768-token cap, one sample per problem. Retries happen only on transport errors and are never scored as failures. Grading tolerances: 1e-6 on float tokens in stdout (integers compared exactly), 1e-5 for function-call outputs. Lenient score is reported separately from strict.

## Hardware applicability

| Aspect | EPYC 9655 (Zen 5, bandwidth-bound decode) | MI210 (gfx90a, wave64, 64 KB LDS, 64 GiB, no FP8/FP4 MFMA) |
|---|---|---|
| Fit of the 552B model | Fits in host DRAM. Our DS41 CPU lane exists. | **Does not fit.** Even the 1.75-bit build is about 121 GB. |
| Cost of a second pass (T=2) | Re-reads L24–35 weights each token, about 30% more bytes, so roughly up to 23% lower decode tok/s. Wall time per answer only breaks even if thinking tokens drop about 27%. Prefill also costs about 30% more. | Only relevant for models that fit, such as Looped Qwen3.8-27B (intake-3122). |
| Changing loop depth per request ("effort switch") | Not supported by the shipped plugin: `DSV41_LOOP_DEPTH` is one setting for the whole server process. | Same limitation. The plugin also requires `--enforce-eager`, which conflicts with our HIP graph capture. |
| LoopCD and workspace-entry math | Elementwise fp32 plus a rank-r matmul. Trivial with AVX-512. | One small wave64 kernel with no LDS pressure. |
| Porting effort | llama.cpp has no loop support. A port needs: the entry module, 8 LoRA sites per layer, per-pass 128-token sliding-window KV caches, and LoopCD. | The vLLM path is tied to NVIDIA attention classes (FlashMLA / SM120), so no ROCm path today. |

## intake-3448: Factory Router vs `lrc1_routing_policy.py`
- **63% savings:** the baseline is "frontier-model rates", so any shift to cheaper models saves money by construction. The docs give no quality metric. intake-657 (June 2026) recorded **~20-25%** for the same product, and the jump to 63% isn't explained.
- **99.9%+ reliability:** this measures availability through provider failover, not routing quality.
- **Our policy is stricter:**
  - Distillation stays blocked unless the era-fence and readiness preconditions are met.
  - Held-out splits are grouped by question id, so no question leaks between train and test.
  - Promotion requires strictly beating both the 81.0% baseline and every measured baseline arm on the same split.
  - Escalation roles are explicit in the role→model map.
- Factory gains independence from any one model *provider*. Ours spans local CPU and MI210 roles.

## Claim ledger

| Entry | # | Status |
|---|---|---|
| 3445 | 0 adapter design | CONFIRMED |
| 3445 | 1 +9.1 pts | PARTIAL (n=33, not significant) |
| 3445 | 2 −26.8% thinking tokens | PARTIAL (cross-engine) |
| 3445 | 3 1.75-bit rescue | PARTIAL (installer default ≠ benchmarked checkpoint) |
| 3445 | 4 pass-0 bit-exact | CONFIRMED |
| 3445 | 5 DeepInfra baseline confound | CONFIRMED |
| 3445 | 6 trained for ~$44 | CONFIRMED |
| 3446 | 0–4 | CONFIRMED |
| 3447 | 0–3 | CONFIRMED |
| 3448 | 0 63% savings | PARTIAL |
| 3448 | 1 99.9%+ reliability | PARTIAL |
| 3448 | 2–3 | CONFIRMED |

Overturned: none. Narrowed: 3445 claims 1, 2, 3 and 3448 claims 0, 1.

## Derived actionables

| ID | Action | Disposition |
|---|---|---|
| D4-W1I-01 | If we ever probe a looped 27B model: record each item under both T=1 and T=2, measure thinking-token and wall-time change, test accuracy with McNemar, and include an early futility check. | monitor |
| D4-W1I-02 | Knowledge note: changing loop depth per request needs engine work (per-sequence depth plus per-pass KV). | knowledge_only |
| D4-W1I-03 | Compare our LCB grader with float-token-only tolerance and strict/lenient dual scoring. | monitor |
| D4-W1I-04 | Don't run the dsv41-loop-eval installers or its Linux grader on our hosts. | knowledge_only |

## Sources surfaced by this dive

| Source | Settles | Recommend |
|---|---|---|
| arXiv:2610.02185 (Apple LoopCD) | Whether LoopCD's gains generalize beyond this adapter | ingest-and-dive |
| github.com/jasontitus/mlx-stq-trainer | SFT data provenance and LiveCodeBench contamination risk | ingest-and-dive |

Artifact audit: clean
