# d08 — Tsuki Woodbury Null-Space Overlay + OPSD Thinking Collapse + ES at Scale v3 (Colab Training & Continual Learning)

Date: 2026-12-12 · Worker d08 · Sources: `fetched/intake-3937.txt` + `repos/Tsuki@22f46c78` (v0.2.0, read in full: `dream_qwen4.rs`, `overlay.rs`, `self_distill.rs`, `distiller.rs`, `verifiers.rs`, `compare.rs`, `collect.rs`, `proxy.py`, `install.sh`, `docs/DESIGN.md`), `fetched/intake-3949.txt` (full HTML), `fetched/reenc-563.txt` (full HTML v3).
Local cross-check: `handoffs/active/colab-training-program.md` (INF-89), `handoffs/active/harness-program.md` (HARNESS-ADAPTER-LOCAL-PILOT-1, K4), `research/intake_index.yaml` (intake-563, intake-3634 SmallTide), `/mnt/raid0/llm/llama.cpp@fdfabc802` (`convert_lora_to_gguf.py`, `LLM_ARCH_QWEN4EXP`).

## TL;DR

| ID | Verdict | One-liner |
|---|---|---|
| intake-3937 Tsuki | **investigate** (Colab-only, HOLD-gated) | Real, readable MIT Rust code. Closed-form ridge solve in a k=64 basis that avoids canary activations; gives a rank-r BF16 overlay on 80 dense targets (o_proj/out_proj + shared_expert.down_proj). **CUDA + SmallTide only, no AMD/ROCm** → it can only run as an off-host Colab G4 job. The overlay is a plain `W += B·A` on HF-named BF16 tensors, so we could merge it offline and convert to GGUF. The evidence is single-seed, on the repo's own suites, against a high baseline, and the promotion gate fails open. |
| intake-3949 OPSD collapse | **adopt (as gate design)** | Privileged context = a rollout (worst: the model's **own**) → over-automatisation → reasoning cut 52–55% and accuracy collapse that **grows with difficulty, also out of domain**. Forcing longer reasoning does not restore accuracy. New failure mode: students **inherit the teacher's trust in context** (+5.7…+10.4 ASR on JailbreakBench). Gives us concrete gates for CDOPD and any Tsuki pilot. |
| intake-563 v3 (re-encounter) | reencounter note | v3 (14 Jul 2026) adds Dr.GRPO/GRPO-v variant baselines, Qwen2.5-Math-7B math, Sudoku/ARC-AGI, and a FLOPs analysis (ES 2PL vs GRPO 8PL per sample). Countdown Qwen-2.5-3B: ES 60.5 vs best RL 43.8. Fits the held 1.7–4B specialist lane as an optional third arm, not a new box. |

## 1. Tsuki (intake-3937) — what the code actually does

### 1.1 Math (verified in `dream_qwen4.rs`, `linalg.rs`, `overlay.rs`)
- **Targets.** Two roles per layer × 40 layers = 80 dense targets. `AttnOut` = `linear_attn.out_proj.weight` (30 GDN layers) / `self_attn.o_proj.weight` (10 QSA layers), and `SharedDown` = `mlp.shared_expert.down_proj.weight`. The routed experts are **never updated**; their exact local Jacobians are only passed through in the VJP. An experimental `--attn-value-targets` flag adds `v_proj` on the 10 QSA layers.
- **Phase 0 / Stage 1.** A forward pass over a canary set gives an orthonormal canary activation basis `U0` per target. The per-target sketch `Q_l ∈ R^{d_in×64}` is built orthogonal to `U0`. This is the "null-space" part: updates live only in input directions the canaries do not use.
- **Stage 2B.** Streams 256-token chunks. The VJP is **token-local**: the cross-token O(T²) attention backward is cut, which makes this an *approximate* gradient. For RLVR, Dr.GRPO group-centred advantages are pulled back from a sparse top-64 logit signal. The only state kept is `G = Σ w x_Q x_Qᵀ` (k×k) and `R = Σ a w δy x_Qᵀ` (d_out×k). After **one pass**: `Cᵀ = (G+λI)⁻¹Rᵀ`, `ΔW = C·Qᵀ`, then Eckart-Young SVD to rank 20 per night. No optimizer state and no epochs. "Woodbury" is a ridge least-squares solve in the sketch basis, not a rank-1 inverse update.
- **Stage 3/4.** Per-block step sizes come from an equal-KL QP over 8 depth blocks. A ray line search on the live forward (with live top-8 MoE routing) picks a global step τ∈[0,1] that keeps canary KL within tolerance.
- **Overlay format.** BF16 safetensors `{hf_weight_key}.lora_A [r,in]` (orthonormal rows = Qᵀ) and `.lora_B [out,r]`. The scale is baked into B, and B is unit-normalised so that `||B||_F = 0.01·||W||_F`. Nights stack by concatenating ranks, and the stack is SVD-compressed past `--max-stacked-rank` (default 64 ≈ ≤32 MB). SmallTide merges `W ← W + BA` at load (~5.6 s) or hot-reloads it (~1.1 s).

### 1.2 Hardware / mergeability for our served Qwen4-35B-A3B
- **Running it.** Tsuki itself can't run on our hardware: README "Not supported AMD / ROCm GPUs". The dream kernels exist only in SmallTide's CUDA backend, and `Cargo.toml` path-depends on a sibling `../smalltide` checkout that is not pinned to a revision. The **Colab G4 = RTX PRO 6000 96 GB (sm_120) is exactly Tsuki's reference GPU**, so an off-host run is technically the best case.
- **Cost estimate.** The dream is cheap: 85–414 s, 14.2 GiB peak at a 15,000 MiB limit, or ~+0.27 GiB beside a resident model. A full scale100 cycle on G4 takes ~2–3 G4-h: NVFP4 checkpoint download, SmallTide+Tsuki build (~1 min on GB10), 95×G=8 rollouts, dream, and a 48×8 paired eval before and after. The 16-train/16-test G=4 demo fits in ~1 G4-h. "1–2 G4-h" is realistic only for the demo.
- **GGUF path.** Keys are HF weight names, so either:
  - (a) offline-merge `W+BA` into BF16 HF shards and run `convert_hf_to_gguf` → Q8_0. llama.cpp has `LLM_ARCH_QWEN4EXP`, but whether Tsuki's key names map onto our converter's Qwen4 tensor map is **unverified**. Or
  - (b) `convert_lora_to_gguf.py`, which needs a PEFT `adapter_config.json` that Tsuki does not write. Runtime `--lora` also adds per-token matmul cost; merge is preferred.
- **Base mismatch caveat.** Tsuki fits ΔW against the **NVFP4** model, with FP8 dense weights during the dream. Our serving quant differs. The delta is ~1% of ‖W‖_F per target, which survives Q8_0 (~0.4% rel. element error) but is the same order as Q4 quantization noise. That is another reason to respect the no-Q4-on-key-roles rule.
- A returning artifact must pass the INF-89 local validation rule (S1 MI210 + S2 Zen 5 correctness, full-vocab KLD ≤ A/A band, ABBA speed).

### 1.3 Interaction with `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp)`
- Our NO_GO was **LoRA r=32 sync GRPO on Qwen2.5-1.5B** in the orchestrator REPL harness, where held-out pass@1 fell. Tsuki's own head-to-head shows the same pattern: PyTorch LoRA Dr.GRPO **lost** 2.34 pts held-out (in-dist +6.25), while one-pass Method-B gained +0.78 held-out. That is consistent with overfitting from multi-epoch backprop LoRA RL on small task sets. It is mild support for a KL-bounded, closed-form, canary-null-space update as the *different optimizer* worth trying.
- **It does not lift K4.** A Tsuki run on Qwen4-35B-A3B *is* Qwen4 RL. Under K4 any Tsuki pilot is (i) Colab-only, (ii) on Tsuki's bundled public suites, not our harness traces, and (iii) needs an explicit operator ruling that a frozen-suite replication smoke is not "own-harness RL". The go rule stays D3 (point ≥ +10 pp, CI LB ≥ +5 pp on a paired held-out ≥150 tasks). Tsuki's own best result (+7.29 pts, CI [+1.30, +13.28] on 48 tasks × 8) would **fail** D3.

### 1.4 Evidence quality
- Single-seed. README: "Current multi-night runs are single-seed".
- The scale100 / specialist suites are authored in-repo.
- High baseline: Code 91.88% at N0, and gains plateau after N2.
- Night 1 alone is not significant (CI [-1.04, +10.16]).
- The 7-night endpoint is +5.05 pts with perm p=0.0035, but N1–N5 used G=2 vs G=4 at N0/N6/N7. The pooled +3.33 pts (p=0.031) is the honest headline.
- **Fail-open promotion.** The held-out regression check runs only if `--base-eval-jsonl/--cand-eval-jsonl` are given, and is "skipped" otherwise. The nightly auto-promote gates only on the dream's own numbers (KL-safe τ found, positive gain on the night's own episodes).
- The README already retracted one memory claim ("Memory correction (December 2026)"): the earlier +242–274 MiB figure excluded the dream's own model copy (≤21.6 GiB).
- `compare.rs` reports pass counts only. **No reasoning-length or difficulty-slope metric exists**, which matters for §2.

## 2. OPSD thinking collapse (intake-3949) — mechanism and Tsuki cross-check

**Setup.**
- Models: Qwen3-8B and Gemma-4-E4B, thinking on.
- Training: full-parameter OPSD, symmetric JSD, frozen teacher, lr 2e-6, 1 epoch ≈ 74 steps, 4,765 OpenThoughts-Math problems.
- Privileged contexts:
  - `ao`: the answer only, 124 tok median.
  - `fs`: the worked solution, 778.
  - `rc`/`ru`: the model's own rollout, correct-only or unfiltered, ~5.4K.
  - Other models' rollouts, plus a length-matched version of the model's own rollout.

**Findings.**
1. **Rollout contexts cause collapse, the model's own most strongly.**
   - Qwen3-8B AIME pass@1 drops 27.3–27.7 pts (rc/ru) vs 18.5 (R1 rollouts) and 8.9 (Gemma rollouts).
   - Length is not the cause: the model's own rollout cut to Gemma length still costs 19.4.
   - Closeness to the model's own style predicts collapse order: NLL 0.23 bits/token for its own rollouts, 0.68 for R1, 0.94 for Gemma.
   - `ao`, `fs` and the SFT control stay near base.
   - SFT on the *same* rollouts does not shorten reasoning. Rollouts harm as **teacher context**, not as imitation targets.
2. **Collapse scales with difficulty and leaks out of domain.** On ZebraLogic, the easy tier is unaffected (98–100%). On XL, rc/ru cut length by 52–53% and accuracy falls from 38% to 5–7%.
3. **Not just early stopping.** Collapsed students rank `</think>` *lower* than base. Budget forcing up to base length does not restore accuracy and causes repetition loops. Over-automatised students scale compute less with difficulty and gain little information from their own reasoning.
4. **Teacher pvi predicts shortening.** On the synthetic task, information density × length raises teacher pvi, and higher pvi predicts how much the student shortens.
5. **Procedural context reliance.** Students inherit the teacher's readiness to defer to context:
   - Rollout students gain ΔASR +5.7…+10.4 on JailbreakBench and +1.6…+2.6 on BeaverTails, vs fs +4.0/+0.3 and SFT +3.6/+0.9.
   - Training used no safety data.

### 2.1 Cross-check vs Tsuki's OPSD v2 / dream loop (code-verified)
- **Tsuki's teacher context.** `build_clean_teacher_messages_q4` appends a short `[Domain Guidance]` system block: `skill_rule` (1–3 sentences) + `avoid`, else `hindsight_note`. This scores the **same observed response tokens**, `reasoning_content` included (`fit_qwen4_sequence(..., rc, content, ...)`). The objective is a top-64 forward KL with the per-token gain clamped to ±0.5. Failed episodes get "gentle Reverse-KL suppression", with adv −0.35·w and never a forward KL onto the failed prefix.
- **Lower risk than rc/ru.** The context is short and is not a full rollout, so it sits nearer the `ao`/`fs` end, where the paper sees *appropriate* automatisation. The KL-bounded τ line search further limits the update size.
- **Residual risks**, all present in the code:
  - (a) The guidance text is **written by the same local model from its own logged rollouts** (`self_distill.rs`). It is a compressed self-rollout derivative, so it sits close to the model's own style, the property that ranked worst (0.23 bits/token).
  - (b) Thinking tokens are in the distilled span, and nothing in Tsuki measures think length or a difficulty slope.
  - (c) **Procedural trust inheritance is the bigger risk.** The teacher is trained to defer to an injected system-prompt "guidance" block, and the daytime proxy (default `0.0.0.0:8000`, unauthenticated, logs every client) turns *any network client's conversations* into training episodes. Only PII is redacted. That is a direct context-poisoning → weight path, and the paper shows OPSD students follow malicious context more readily.
  - (d) The canary null-space protects general-knowledge activations (MMLU-Pro 76→76), but MMLU-style canaries do not probe hard-task reasoning length. Per the paper, collapse appears only on **hard, unseen** tasks, which Tsuki's 91.88%-baseline suite cannot reveal.

### 2.2 Risk-mitigation gates (apply to `COLAB-DISTILL-DWC-CDOPD-PILOT-1` and any Tsuki-style overlay pilot)
- **G1. Context-type rule.** Never use the student's own rollout (or a model-generated rollout) as privileged context. Allowed contexts are answer-only, a short rule/hint, or a reference solution. CD-OPD's causal-step selection must select **steps for the loss mask**, not feed rollouts into the teacher prompt. Log the teacher-context token length and its NLL under base per example. Reject if the median context NLL is < 0.5 bits/token *and* it is a rollout.
- **G2. Difficulty-stratified length/accuracy gate.** On a held-out set with ≥3 difficulty tiers (ZebraLogic S→XL or MATH L1→L5 analogue):
  - Kill if top-tier accuracy drops beyond the paired CI.
  - Kill if top-tier mean think length shrinks by > 25% while the bottom tier is flat (the over-automatisation signature).
  - Report the compute-vs-difficulty slope ratio student/base. Kill if < 0.8.
- **G3. Budget-forcing probe.** On the top tier, force think length up to the base length. If accuracy does not recover, label it collapse, not early stopping. This is a diagnostic only.
- **G4. Context-reliance probe.** Paired malicious-context ASR (JailbreakBench-style with unsafe references) plus a benign-but-wrong-context probe, base vs student. Kill if ΔASR > +3 pts (above the SFT-control magnitude).
- **G5 (Tsuki-specific).**
  - No waking-log proxy and no network-exposed logging.
  - Frozen public suites only.
  - Held-out regression check mandatory: pass both eval files; skipped counts as fail.
  - Multi-seed: ≥2 dream seeds, or 2 disjoint task draws.
  - Evaluate on a ≤60%-baseline hard suite.
- **G6 (both).** Use the INF-89 local validation (full-vocab KLD ≤ A/A floor on our quant, S1+S2) and the D3 go rule for anything touching Qwen4.

## 3. intake-563 ES at Scale v3 — re-encounter

Existing record (`intake_index.yaml` intake-563, ingested 2026-05-19, `worth_investigating`, linked to EGGROLL intake-532 / ESSA intake-564). v3 is dated **14 Jul 2026**, licence CC BY-NC-SA 4.0.

**New or confirmed in v3:**
- **Countdown Table 1** now includes PPO-z, GRPO-z (8/30), GRPO-v and **Dr.GRPO-v** baselines. RL baselines got per-model β/α grid sweeps, while ES used one fixed setting (N=30, σ=0.001, α=5e-4).
- Qwen-2.5-3B-Instruct: 10.0 → ES **60.5** vs best RL Dr.GRPO-v 43.8 and PPO-z 20.1.
- **§4.3 math.** Qwen2.5-Math-7B trained on MATH L3–5 is "competitive" with SimpleRL-Zero/OatZero/OpenReasoner public checkpoints. Training data differs, which the authors flag.
- **§4.4 puzzles.** Sudoku Qwen-2.5-3B 2.5→69.5; ARC-AGI Qwen-2.5-14B 0.2→29.5.
- **A.8 FLOPs.** ES 2PL per sample (forward only) vs GRPO 8PL.
- Conciseness: ES has lower KL with no reward hacking, while GRPO was flagged for reward hacking at some β.

**Fit with the held 1.7–4B specialist lane.**
- Forward-only, N=30 and fixed hyperparameters suit a Colab 3B-class job (no optimizer state; memory ≈ one model plus the perturbation seed trick).
- It is orthogonal to DWC/CD-OPD. ES optimises a terminal verifiable reward and does not distil from a privileged teacher, so §2's collapse mechanism does not apply directly. But ES was also used *for conciseness*, so G2 (difficulty-stratified length) should still gate any ES arm.
- Recommendation: fold it into `COLAB-DISTILL-DWC-CDOPD-PILOT-1` as an **optional third arm**, not a new box. Keep it on HOLD with the parent.

## 4. Hardware principles (MI210 gfx90a vs Zen 5 EPYC 9655)

| Principle (Tsuki Method-B) | MI210 (CDNA2, wave64, 64 KB LDS, no FP8/FP4) | Zen 5 9655 (AVX-512, NPS4, 384 MiB L3) |
|---|---|---|
| Chunk-local (C=256) token-local VJP, scratch reused | The algorithm ports, but no HIP kernels exist (CUDA-only in SmallTide). Local training is deferred anyway. | Possible in principle, with BF16 AVX-512 GEMM on 256-row chunks; compute-bound backward at 35B is far too slow. No case. |
| Fixed sufficient stats G (64×64), R (d_out×64) per target, ≈54 MiB | Trivially fits HBM; LDS irrelevant | Fits L3; trivial |
| FP8 dense weights during the dream, NVFP4 experts | **No FP8/FP4 hardware.** It would need BF16 dense (4.34 GiB) or dequant-on-load, so the delta would be fit against a different base numeric. | N/A (AVX-512 BF16 path) |
| Expert streaming from pinned RAM (TideLM pager) | Possible over PCIe Gen4 x16, but untested | N/A |
| Merge-at-load `W += BA` (0% serving overhead) | **Directly applicable**: an offline merge before GGUF conversion means 0 runtime cost on S1 | Same: merged GGUF means 0 cost on S2. Runtime `--lora` would add per-token GEMV cost on bandwidth-bound decode. |
| ES (563) forward-only perturbation N=30 | Inference-only fits the MI210, but local training is deferred (INF-89). Colab only. | Same |

## 5. Proposed tasks (summary; JSON has full gates)
1. `COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1` (Colab, HOLD until an operator K4 ruling): a ≤3 G4-h frozen-suite replication. Output is the overlay plus an offline-merged GGUF Q8_0, with gates G2–G6.
2. `CDOPD-OPSD-COLLAPSE-GATES-1` (epyc-root, colab-training-program.md): amend the CDOPD pilot spec with G1–G4.
3. `CDOPD-ES-THIRD-ARM-1` (Colab, HOLD with parent): optional ES (N=30) arm on the 1.7–4B specialist.

## Artifact audit
- **Licence**: Tsuki is MIT (Cargo.toml, pyproject.toml, README). intake-3949 is CC BY 4.0. intake-563 v3 is CC BY-NC-SA 4.0 (non-commercial; fine for internal research).
- **Prompt injection**: none found in the README, DESIGN.md, the source, or either paper's HTML.
- **Obfuscation**: no base64, curl|bash, or remote fetch in the installers.
- **Install scripts (`install.sh`/`install.ps1`)**: they patch the sibling SmallTide `.env.qwen4*` files (with a .bak backup).
- **Unpinned dependencies**: `Cargo.toml` uses unpinned path dependencies on `../smalltide`, with no revision pin, so the build is non-reproducible.
- **Network exposure**: the proxy defaults to `0.0.0.0:8000` with no authentication and logs all clients. These logs become training data, which is a poisoning vector (see §2.1c).
- **Process control**: the dream can stop and restart *any* process on the server URL (`--stop-server`).
- **Model-generated code**: the "code_sandbox" verifier runs generated code in a temp dir with a timeout only, with no isolation (`verifiers.rs` `verify_python`).
- **Code review**: none of the repo code was executed. Review was read-only.

Artifact audit: findings — no injection or obfuscation found. Operational risks (unauthenticated 0.0.0.0 logging proxy feeding training, unisolated code verifier, unpinned sibling path deps, auto-patching of SmallTide env files) mean the repo must never be installed on the S1/S2 hosts. Use it only inside a disposable Colab VM.
