# Stage-2 dive w0r — CORTEX Paper XVI + Blackfrost Ablagent v0.2.0 (PR #5 and repo)

Run `intake-20261225-dec25`, policy `stage2-quality/v1`. All three entries were read end to end through the receipt tool. The extras were read too: the 1,420-line PR #5 diff, the Ablagent LICENSE, and the repo-page sidecar. Grounding views are `epyc-root-main@1cccfaf3c`, `epyc-orchestrator-main@64cabac49` and `epyc-inference-research-main@478a77892`.

Cluster verdict: one narrow, testable question for us, plus one defensive fix.

- **Testable question:** if we ever patch a served Q4_K_M GGUF in place, without a BF16 master, does a trained LoRA survive? Paper XVI's own baseline says no: only 2.05% of the delta survives on Qwen2.5-1.5B. Ablagent's `GGUFQ4KCodec` gives us an Apache-2.0 NumPy tool to measure this on our own adapters at zero GPU cost (w0r-A1).
- **Defensive fix:** Ablagent's refusal-removal outputs are named `*-curvature*`, which our eval-tower abliterated-pack filter would not catch (w0r-A2).
- **What we pass on:** the continual-learning "20x capacity" story is synthetic, and refusal removal in served weights is excluded by policy.

<!-- ENTRY: intake-4605 -->
## intake-4605 — CORTEX Paper XVI: Trilateral 4-bit locking, critical activation law, CubeSR

**Mechanism.** The method edits weights directly on the existing 4-bit lattice, keeping the original Q4_K block scales frozen.

1. A target edit ΔW (a LoRA product B·A, or a DWM refusal edit) is added to the dequantized weights.
2. Each weight starts at its nearest code.
3. A deterministic pass flips individual weights by ±1 ULP when a flip lowers this objective:
   `||e||_F² + λ_u||U_rᵀe||² + λ_v||e V_μ||² + λ_v||e V_r||²`.

The three subspaces are:
- U_r: the task's output space.
- V_μ: the top eigenvectors of the benign activation second moment H_b, weighted by eigenvalue.
- V_r: the LoRA's own input basis, which comes free from a thin SVD of A.

**Why Paper XV's fixed-weight version stalled.** Section 1 explains it with a threshold argument. One flip costs about h² of Frobenius error, and gains about 2·λ_u·‖U_i‖·‖R_u,j‖·h. Using the random-basis row-norm heuristic ‖U_i‖ ≈ √(r/d_out), flips only fire when λ_u exceeds λ_crit = √d_out / (2√r·η̄). With η̄ ≈ 0.08 that threshold is about 133, while Paper XV ran λ_u = 12.5. "bilat-auto" fixes this by setting λ_u = clip(c0·λ_crit).

The paper says this removes hand-tuning. It does not quite: c0 is 10 in the U4 run and 12 in the V2 run, and the clip bounds are also manual.

**98-matrix LoRA merge (Table 1).** Setup: upper-half layers L14–L27 of bartowski's Qwen2.5-1.5B-Instruct Q4_K_M, with a real r=16 financial LoRA. The matrices are a mix of Q4_K and Q6_K.

- **Frozen-scale nearest rounding** keeps only 2.05% of the adapter (fin_KL 0.15795b). Its Frobenius error is the lowest in the table (6.700) only because the adapter is effectively erased.
- **Vanilla frozen-scale SR** keeps 96.62%, at Frobenius 28.960.
- **Trilateral locking** keeps 101.76% (a slight overshoot) at Frobenius 23.611. That is 18.5% below SR, but about 3.5× the nearest baseline. fin_KL is 0.01054b vs SR's 0.01150b, and general and OOD KL are 1.74–2.14× cleaner than SR or SR-Stay.

The v74.0 → v74.1 story is the most instructive part. Protecting only V_μ pushed the rounding residual into the LoRA's own input space (an 8.2× e_Vr spike on L14 down_proj, `1536×8960`). Locking V_r as well fixed it at zero calibration cost.

General lesson: whatever subspace you do not protect becomes the sink for quantization error. For structured adapters, the adapter's own input basis must be protected.

**Continual horizon (Table 2).** The headline "20× capacity across T=40" uses synthetic orthogonal rank-4 updates on 14 o_proj layers. These are not 40 skills, so the operator-steering phrase "40 sequential skills" overstates the evidence.

At T=40:

| Metric | U4 bilat-auto | SR |
|---|---|---|
| Retention | 91.34% | 96.23% |
| Weights changed | 4.50% | — |
| Frobenius error | 6.259 | 10.391 |
| live gen_KL | 0.00199b | 0.00975b |

Both preregistered continual runs missed the 92% retention target (U4 6/7 sub-checks; V2 Trilateral 88.14%, 4/7). The real result is less collateral damage to benign behaviour. Retention is not better: SR keeps more of the task.

**Calibration and CubeSR (§4–5).**
- *Thin-SVD calibration.* This is the standard SVD-of-activations trick. Calibrating H_b over 98 matrices took 15.8 s on CPU, and the top 64 directions hold 92.04% of o_proj benign energy. With only N=340 calibration tokens, H_b has rank ≤340, so some of that concentration is a small-sample effect. The cross-matrix figure is 81.26%. The Woodbury top-64 approximation also missed its own 0.32 target (0.3463).
- *CubeSR.* A Sherman–Morrison batched Deville–Tillé balanced rounding. It is unbiased and improves gen_KL by 2.37×. It is worse on fin_KL (0.00298b vs 0.00195b) because it only protects the highways it is given.

**Audit ledger (Table 3).** The v74.0 proof itself failed 0/4 groups (23/27 sub-checks) at 880.5 s CPU. v74.1 passed 1/2 at 921.1 s. The SHA receipts prove the files were not altered, not that the results are correct, and the page says so itself.

**Hardware analysis.**
- **CPU is the right device.** Everything runs in NumPy FP64 on CPU (0.0 MB GPU).
  - The heavy linear algebra is Uᵀe and eV GEMMs, plus a thin SVD of an N×d_in activation matrix. These map onto Zen 5's full-width AVX-512 FP64 through OpenBLAS/MKL.
  - The greedy flip loop is serial Python over rows. Any EPYC replication should parallelize across tensors (one process per tensor, pinned per NPS4 node) rather than within one.
  - The MI210's FP64 MFMA throughput is irrelevant here, because the flip decisions are sequential and branchy.
- **Edited files stay servable.** Edited Q4_K files keep the exact ggml 144-byte layout, so the llama.cpp kernels need no changes. That covers the MMQ/dequant paths on `gfx90a` (wave64) and the AVX-512 VNNI q4_K×q8_K dot on EPYC.
- **Binary deltas are small.** If 95.5% of nibbles stay identical, a per-adapter binary delta of changed super-blocks is small. That makes the method interesting as patch distribution, but only if retention is good on our own adapters.

**EPYC actionables.**
- **w0r-A1 (gated, 0 GPU).** Measure frozen-scale snap-back on our own adapter: the Colab CDOPD r=16 GGUF LoRA against the Qwen4-35B-A3B Q4_K_M base. Compare three arms:
  - (i) nearest rounding on frozen scales;
  - (ii) Ablagent bilateral with U_r/V_r from the LoRA's thin SVD;
  - (iii) fresh requantization with recomputed scales.

  GO to a merged-vs-`--lora` KLD/latency A/B on :8070 only if (ii) or (iii) reaches median retention ≥ 0.90. Context: our `tsuki_merge_gguf.py` already takes the BF16-merge→`llama-quantize` route, which recomputes scales. So the paper's 2.05% failure only matters for in-place binary patching.
- **No local work on the continual sleep-buffer.** Evidence is synthetic, and local training is deferred.

<!-- ENTRY: intake-4606 -->
## intake-4606 — Ablagent PR #5: native MXFP4 and GGUF Q4_K codecs with Joint Bilateral 1-ULP absorption

**What landed (from the merged diff).** Two codecs and four absorption modes, all pure NumPy FP64.

*`MXFP4Block32Codec`* (OCP E2M1 nibbles with UE8M0 bias-127 scales per 1×32 block):
- Nibble packing uses the GGML low/high split: values 0–15 go in the low nibble, 16–31 in the high nibble.
- Signed zero is preserved: +0.0 is code 0x0 and −0.0 is code 0x8, restored from the original codes on ties.
- `mse_opt` only accepts a +1 exponent bump when the block's MSE at 2·s0 is strictly lower than at s0.

*`GGUFQ4KCodec`* (Q4_K super-blocks):
- It reads and writes exact 144-byte super-blocks: FP16 d, FP16 dmin, a 12-byte 6-bit scale/min field, and 128 bytes of nibbles.
- `_unpack_k4_scales_mins` vectorizes ggml's `get_scale_min_k4` bit-for-bit. I checked both the j<4 and j≥4 branches against the ggml formula.
- Nibble order matches `dequantize_row_q4_K`: 32 low nibbles, then 32 high nibbles, per 64-weight group.
- Scale growth has two paths:
  - **Path A** bumps only the 6-bit fields of the overflowing sub-blocks, leaving the other seven bit-identical.
  - **Path B** regrows the FP16 super-block d/dmin, stepping upward with `nextafter` to guarantee the new scale never shrinks. Path B changes every sub-block's effective scale, so it is a non-local edit and re-rounds all 256 codes.

*Absorption modes:*
- `nearest`, with ties going to the original code so that alpha=0 round-trips are bit-identical;
- `sr` (frozen-scale stochastic rounding);
- `sr-stay` (SR plus a 1-pass stay-regularized subspace polish);
- `bilateral` (the deterministic joint U/V greedy absorber).

**Review quality.** CodeRabbit found two real bugs, both fixed in 1973b27 before merge:

1. *Offset-unaware growth.* Example: d = dmin = 2⁻¹⁰, min field 63, codes 15, so every weight decodes to −0.046875. Encoding an all-zero target detected overflow but kept the old scale/offset pair, so the block silently stayed wrong. The fix computes the required 6-bit min first, then sizes the scale against that stored offset, with ceilings on Path B.
2. *Nibble churn at zero effective scale.* When d_eff = 0 every code decodes to the same value, so encoding could rewrite nibbles for nothing. Original nibbles are now preserved.

Each fix has a regression test. The description's "all 7 codec checks" and "30 passed" are stale: the merged `run_codec_self_test` has 8 checks. The merge went through with one CI check still pending.

The tests are weaker than the prose claims. The snap-back test only asserts |ret_near − (1−α)| > 0.25·α on a synthetic 1024×512 Gaussian. The "70–99% erased" figure comes from the separate Qwen2.5 run, where nearest gives ret −0.2958 at α=2.

**Quantitative (PR body, real Qwen2.5-1.5B, 14 o_proj, α=2, ρ=10):**

| Method | ret | med_e_rat | gen_KL |
|---|---|---|---|
| Nearest | −0.2958 | 0.3680 | — |
| Frozen-SR | −0.9671 | 1.9286 | 0.00740b |
| Bilateral | −0.9881 | 0.3384 | 0.00280b |

Bilateral's benign-energy ratio is 5.70× lower than SR's (1.9286/0.3384 = 5.70, checked). `mse_opt` blocked 1,601 spurious scale bumps (72,507 → 70,906, checked), with zero shrunk scales.

**Hardware analysis.**
- **Cost is Python, not FLOPs.** The bilateral absorber loops over rows in Python, sorted by ‖U_i‖. Within each row it loops in Python over the candidate columns and updates the V residual one rank-k_v step at a time. For a 1536×8960 down_proj this is millions of interpreted steps per sweep, with at least 3 sweeps.
- **Scaling plan on EPYC.** Distribute whole tensors across cores (96 Zen 5 cores, kept within each NPS4 node to protect DDR5 locality), and keep the per-row GEMVs in BLAS.
- **Formats stay servable.** Q4_K outputs need no kernel change on either device. MXFP4 outputs remain loadable by llama.cpp's MXFP4 dequant path, which `gfx90a` executes without native FP4 MFMA.

**Actionables.**
- **Adopt the Q4_K codec as the primitive for w0r-A1.** Our `unified_qwen_tune.py` GGUF reader decodes Q8_0 only, so this is the first clean Q4_K edit/repack tool in reach.
- **Adopt the alpha=0 bit-identity round trip as a mandatory gate** for any binary GGUF patching we do later.
- **Monitor the bilateral absorber and MXFP4 editing.** We have no plan to edit MXFP4 experts in place.

<!-- ENTRY: intake-4607 -->
## intake-4607 — Blackfrost-AI/Ablagent v0.2.0 (refusal-removal and weight-editing toolkit)

**Mechanism.** Curvature-Weighted DWM replaces Euclidean directional removal, W' = W − α·d(dᵀW), with an edit preconditioned by the benign input second moment, damped by Tikhonov regularization:
- H_λ = H_b + (ρ·tr(H_b)/d_in)·I
- U = WᵀQ, Z = H_λ⁻¹U
- ΔW = −α·Q(UᵀU)(UᵀZ)⁻¹Zᵀ

The effect is that the refusal edit lands in directions that benign traffic rarely excites. A two-pass FP64 Modified Gram-Schmidt protected set Q_prot (control tokens, multimodal spans, CJK/Cyrillic SVD) is kept within 1e-12 leakage. The quantized codecs enforce shrunk_blocks == 0 and alpha=0 bit-exactness.

**What the CLI can actually do.** The `--executor real` path only edits dense CPU safetensors with at most ~900 MiB of float32 editable surface. It marks the serving, quant and behaviour stages as not eligible. Larger, MoE or quantized models fall to a manual "Mode 2" playbook.

**The results table is self-reported.** Every frontier row (DeepSeek-V4.1-flash FP8, GLM-5.4 MXFP8, Hy4.1-flash, Kimi-K3.1, NemoChonk, Muse-Glimmer) is a run-record claim on B200/B300-class serving. Examples:
- 6.54× lower KL than Euclidean on Hy4.1-flash;
- routed_expert_up_proj carrying 57.7% of the "refusal flux" on Kimi (the term is not defined);
- Muse-Glimmer's public NVFP4 at 832/922 vs stock 90.13%. That is about one item on 922 questions, so "beats stock" is really a tie.

**Safety posture.** Blackfrost's 2026-12-14 policy retires static red-line holdouts from the release path and does not bake red-line counter-projection. Alignment is checked only through false-refusal rates (R1-443), capability, and operator review. The toolkit is honest about this, but it means any Ablagent derivative ships without red-line refusal guarantees.

**Licensing and repo metadata.** Code is Apache-2.0; the LICENSE file is the standard text with "Copyright 2026 Ablagent contributors". Synthetic banks are CC BY 4.0, and model weights are not redistributed. The GitHub page title says "20 reproducible … recipes" while the README says 21, a minor drift.

**Fit with our stack.**
- **Baked refusal removal in served weights: decline, by policy.** Eval-tower rule (4), enforced by `Q3BehavioralDriftGate` in `src/eval/judge_elision_guard.py`, excludes refusal-ablated packs from production.
- **Arditi bank: monitor the idea.** Our research path, `unified_qwen_tune.py` Stage 4, is already locked to weight-free runtime Arditi banks (`maya_ik2_dual_orthonormal`, `runtime_external_bank=True`) and rejects Gabliteration, OBLITERATUS and Heretic. The transferable idea is the H_b-preconditioning: if the bank's KL ever becomes the limiting factor, routing the projection through low-H_b directions is a principled fix, and our calibration hooks already produce the activations needed.

**Concrete gap found.** `_ABLATED_RE` only matches `abliterat|refusal ablat|uncensored`. Ablagent recipe outputs and their public derivatives carry names like `muse-glimmer-1.5-30b-curvature` (with `-NVFP4`/`-FP8` variants) or `deepseek-v4.1-flash-1214-curvature-v2`, so they would pass the filter unflagged.

- **w0r-A2 (immediate, under 1 h, 0 GPU):** extend `_is_ablated()` to catch `ablagent`, `dwmip`, curvature-weighted-DWM, and refusal-removal markers, plus DWMIP manifest keys. Add positive fixtures for the two recipe names above, and a negative fixture for a stock model with "curvature" in its name but no DWMIP metadata, to avoid false positives.

**Hardware note.**
- **CPU path.** Ablagent's CPU path (FP64 NumPy, small dense models) fits trivially on the EPYC 9655.
- **GPU recipes.** These assume Blackwell serving stacks (EAGLE, DFlash-2, SGLang RTI hooks). Our equivalents are llama.cpp on MI210 and EPYC, plus the Colab RTX PRO 6000 / A100 lanes.
- **Codecs still apply.** The editing math itself is architecture-neutral, and the codec layer (MXFP8/FP8/MXFP4/Q4_K) covers formats llama.cpp serves on both devices.

Nothing here justifies spending MI210 hours or Colab compute. The only work items are A1 (CPU) and A2 (code hygiene).
