# Research Intake Stage-3 Plan — Dec 11, 2026 Morning Brief (`intake-3874..intake-3907`)

- **Session:** `dec11-2026-morning-brief` | **Lane HEAD:** `c887004f4e4e6382a29effad82190f434dd7ee1f` | **Orchestrator Ref:** `963f0f3c` | **Live Champion:** `production-consolidated-v12` (`fdfabc802` / `b11498`)
- **Corpus:** 23 submitted sources (`18` new external `intake-3874..3891`, `2` quarantined inline `intake-3892..3893`, `3` KB re-encounters `intake-116`, `intake-2547`, `intake-3348`) + `14` Stage-2b expansions across **3 waves** (`11` Wave 2 `intake-3894..3904`, `3` Wave 3 `intake-3905..3907`; `+1` Wave-2 KB re-encounter `intake-660`) = **34 new entries** (`31` `dive-verified`, `3` `stage1-unverified`).
- **Verification Gates:** `validate_intake.py --check-anchors --write-marks` **exit 0** (`182/182` new anchors `found: True`); `validate_intake.sh` **exit 0** (`3,903` index entries); independent `haiku` per-claim second-reader audit: **`90` yes / `85` partial / `7` no** (all `7` `no` items excluded from plan proof; zero `stage1-unverified` numbers cited).
- **Subagent Model Breakdown (per SKILL.md):** `3` Claude Opus (`d01`, `d04`, `w2a`), `5` Claude Sonnet (`d03`, `d05`, `d07`, `w2c`, `w3a`), `6` Claude Haiku (`d08` + `5` second-reader audit slices), `2` Codex `gpt-6.1-sol` (`d02`, `w2b`), `3` Codex `gpt-6.1-terra` (`d06`, `w2d`, `w3b`) = **19 workers total** across 3 Stage-2 waves + audit.

## Work packets

| Packet | Owner Handoff | Boxes | Core Decision / Deliverable |
|---|---|---|---|
| P1 | `handoffs/active/kernel-champion-and-promotion.md`, `handoffs/active/kv-cache-program.md` | `QSA-TOPK-ORDER-REPEAT-1`, `CPU-QSA-ELIDE-ASYM-1`, `KPF-42-PREFILL-DENSE-SHARE-1` | Settle MI210 QSA greedy repeatability (`top-k.cu` race) & pair-overlap, fix CPU asymmetric-KV QSA mask elision, and profile KPF-42 multi-row prefill dense share. |
| P2 | `handoffs/active/eval-tower-program.md` | `EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1` | **HIGH-PRIORITY BUGFIX:** Close live `skill_efficacy_paired_ab.py` null false-admission gap (fail-closed McNemar/noise-floor + best-ever ratchet + ASSAY fired-item deltas + null simulation). |
| P3 | `handoffs/active/stack-lifecycle-program.md` | `SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1` | **HIGH-PRIORITY SECURITY FIX:** Add `st_ctime_ns` to GGUF stat fingerprint (`artifact_integrity.py`) and clean `--base` control/role row diff to `gguf_security_gate.py`. |
| P4 | `handoffs/active/autokernel-akx-program.md` | `AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1` | Offline AKX receipt & edge-canary hardening (frozen precision/tolerance/shape-coverage contract, strict `fast_p` denominator, zero `op-ak-hold` lift, zero CC BY-NC code). |
| P5 | `handoffs/active/long-context-program.md`, `handoffs/active/colab-training-program.md` | `INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1`, `COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1` | Offline HGCA/Async-Attention latency-budget control + Apache-2.0 BellowsKV equal-byte screen vs live PHOTON, plus opt-in logit-distillation arm inside existing `1–2 G4-h` PHOTON smoke (`0` extra Colab spend). |
| P6 | `handoffs/active/model-evaluation-queue.md` | `MEQ-GDN-SSMDT-BIAS-PROBE-1` | Local zero-training Stage-0/Stage-1 test of `intake-3880`'s overturned scalar `ssm_dt.bias +0.5` edit (skipping 24+ GPU-h Colab self-rewriting). |
| P7 | `handoffs/active/harness-program.md` | `UFH14-TOOLS-AA-POWER-GATE-1` | Wire empirical A/A discordance + exact McNemar power gating into `ufh14_tools1_ab_driver.py` (pre-gate to open `UFH14-TOOLS-1`); repair `intake-3348` char-split `reported_results`. |

## Running `INF-89` Colab Ultra 20x Training Backlog Status

- **ZERO new Colab training jobs added today (`M1`).**
- **PiedPiperKV (`intake-3881`):** Transferred its frozen-model logit-distillation objective into the **already-approved `1–2 G4-h`** `COLAB-PHOTON-KV-COMPRESSOR-27B-1` smoke (`COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1`, local MI210 C3 E2E plumbing already proven `EIR@5d61facb9`). Full cross-layer / FSQ training stays monitor-only (`ASzecsenyi/transformer-fsq` `intake-3906` is empty).
- **Self-Rewriting Weights (`intake-3880`):** **DECLINED on Colab (`K3`).** Primary-source dive overturned hidden-state contrast: the winning `+6.6 pp` edit was adding `+0.5` to scalar `ssm_dt.bias` across all 48 linear-attention layers (`2/8` sessions won). Tested cheaply locally by `MEQ-GDN-SSMDT-BIAS-PROBE-1` (`P6`).
- **Async Attention (`intake-3877`, 266.5B tokens on 128 B200s) & Nemotron-Cascade (`intake-3887`, multi-node H100):** Exceed single-GPU Colab; kept monitor-only (`M1`). Qwen4 own-harness RL stays **BLOCKED** (`HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`).

## Hardware Principles Synthesis (MI210 `gfx90a` CDNA2 vs Zen 5 EPYC AVX-512 NPS4)

- **Warp specialization & EP skew (Weave `3874`):** Intra-workgroup role splitting assumes per-warp register scaling (Hopper `setmaxnreg`) and EP8/EP16 skew; CDNA2 `gfx90a` allocates one uniform VGPR budget per workgroup (so mixed roles pay max VGPRs), local stack runs zero EP, and EP2 with `k=8` leaves negligible routing skew -> **DECLINED (`K1`)**.
- **QSA row lists & repeat-order reductions (`#33007` `3875`, `#33992` `3895`, `#33600` `3896`, `#33976` `3897`):** Upstream `#33007` skips HIP; our `qsa-sparse.cu` (`W25D`/`W29B`/`W32X`) already beats mask-scan on MI210, **but** exposed three concrete local catches: (1) race-ordered `top-k.cu:549,573` decode list (`P1`), (2) CPU mask elision skipped for asymmetric `q8_0/q4_0` at `ggml-cpu.c:4531` (`P1`), and (3) resync hazards (`src[5]` collision + `#33976` moving `MappedHost` `LLAMA_PLE_PINNED` back to 1-thread CPU, `M2`). RDNA3/4 WMMA `#33992` excludes CDNA2 MFMA; only multi-row unified-KV prefill fallback remains to measure (`KPF-42-PREFILL-DENSE-SHARE-1`).
- **LDS bank-conflict stride parity (`#34262` `3876`):** True rule is **multiple-of-32** (not power-of-two) for 128-bit accesses across 32 x 4B LDS banks on `gfx90a`/`gfx950`. Only `DKQ=112` hits worst-case conflict; zero served models on disk use `112` (`64/96/128/192/256/512/576` already conflict-free) -> **DECLINED (`K1`)**.
- **Heterogeneous GPU/CPU split attention (Async Attention `3877`, HGCA `3900`):** Zen 5 `539.3 GB/s` DDR5-5600 + 2x MI210 makes synchronous split attention viable ONLY when KV exceeds 64 GiB HBM or H2D copy-back exceeds TPOT; modeled offline first (`P5`) before any runtime port (`M4`).
- **Kernel-gen contracts (Auto-KForge `3884`, AMMO `3885/3886`, precision-search `3904`, KernelBench `3907`):** `gfx90a` lacks FP8/FP4 and is excluded from upstream KernelBench's allowlist (`gfx942/950` only); pre-frozen precision contracts, strict `fast_p` denominators, and E22 NUMA-local CPU / wave64 LDS disclosure transfer directly into AKX (`P4`).

## Per-Claim Second-Reader Entailment Audit (`haiku`, `182` Anchors)

- **Totals:** `90` yes · `85` partial · `7` no across all `182` verified anchors (`5` independent `haiku` slices).
- **All `no` items (disclosed & strictly excluded from affirmative Stage-3 proof):**
  - `intake-3887` claim `2` (anchor `3`): Quote shows IFEval dropping 45.5 to 20.8, a degradation, contradicting the claim.
  - `intake-3889` claim `5` (anchor `5`): Quote lists nine prompts only; says nothing about metric tables.
  - `intake-3891` claim `4` (anchor `2`): Quote gives 46.8%/58.0% accuracies after training; says nothing on frozen-reader sufficiency.
  - `intake-3891` claim `3` (anchor `4`): Quote says the 4B encoder is slower than text at short context.
  - `intake-3891` claim `4` (anchor `5`): Quote says frozen-reader reconstruction stalls and accuracy stays near 20%.
  - `intake-3898` claim `5` (anchor `5`): Quote describes evaluation recipe only; says nothing about superiority claims.
  - `intake-3903` claim `4` (anchor `4`): Quote only defines notation c_i; no flip-rate priors shown.

## Minimum-Rigor Six-Control Matrix, Dependencies & Safe Concurrency

| Packet | Box | Class | Rigor Controls (Frozen Input / Baseline / Per-Item / Holdout / Denominator / Stop Rule) | Safe Concurrency |
|---|---|---|---|---|
| P1 | `QSA-TOPK-ORDER-REPEAT-1` | `[inference]` | Frozen 32k/130k prompts; v12/v13 baseline; 5x greedy tokens+logprobs; both lengths; all 5/5 counted; stop on 5/5 exact or <=1% sort cost & <=1.6 union ratio. | S1 reserved MI210 slice |
| P1 | `CPU-QSA-ELIDE-ASYM-1` | `[non-inference]` | Deterministic conformance: bit-exact q8_0/q4_0 elided vs materialized mask unit fixture (holdout inapplicable). | Parallel CPU build cores |
| P1 | `KPF-42-PREFILL-DENSE-SHARE-1` | `[inference]` | Frozen KPF-42 4x16k/4x80k shapes; v12 unified baseline; trace+rocprofv3 per-node CSV; 1-3 neighbours; complete node denominator; close if <3%. | S1 MI210 slice (gated on `KPF-42`) |
| P2 | `EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1` | `[non-inference]` | Deterministic unit + Monte Carlo A/A simulation across (n, tau, d); fail-closed missing/NaN/unconfirmed; verify false-admission <= alpha. | Parallel S3/CPU (`epyc-orchestrator`) |
| P3 | `SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1` | `[non-inference]` | Deterministic security fixtures: 2-byte restored-mtime tamper test + synthetic control-row scale diff vs clean copy (0 FP). | Parallel S3/CPU (`epyc-orchestrator` + `epyc-root`) |
| P4 | `AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1` | `[non-inference]` | Deterministic contract fixtures: frozen hash/tolerance, >=5 seeded + edge/mutant inputs, strict fast_p denominator, matched-precision BOUND-AUDIT. | Parallel S3/CPU (`epyc-root`) |
| P5 | `INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1` | `[non-inference]` | Frozen saved 32K 27B captures; full-KV + PHOTON C0-C3 baseline; per-layer KL + byte table; held-out causal suffixes; complete failure count; >=30% KL win on >=12/16 layers else DROP. | Parallel S3/CPU (`EIR`, `OPENBLAS_NUM_THREADS=1`) |
| P5 | `COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1` | `[non-inference]` | Deterministic offline Colab-prep packaging tests + 20-step ceiling & C0/C3/full-KV + nontermination denominator schema checks. | Parallel S3/CPU (`EIR`, inside `COLAB-PHOTON`) |
| P6 | `MEQ-GDN-SSMDT-BIAS-PROBE-1` | `[inference]` | Stage 0 frozen existing traces (<5% stop); Stage 1 copied GGUF vs stock rerun, >=400 paired items, N/2 checkpoint, recall + MTP/DFlash2 parity, exact McNemar p<0.05. | Stage 0 parallel offline; Stage 1 S1/S2 slice only if >=5% |
| P7 | `UFH14-TOOLS-AA-POWER-GATE-1` | `[non-inference]` | Deterministic unit tests across discordance d in {0.05,0.10,0.20}; fail-closed refusal when n < exact McNemar 80%-power floor. | Parallel S3/CPU (`EIR`) |

## Proposed Handoff Boxes & Compiled Brief Specs (Stage 4 applies via `handoff_box.py add --brief`)

### `QSA-TOPK-ORDER-REPEAT-1` (`P1` -> `handoffs/active/kernel-champion-and-promotion.md` :: `c22-signed-experimental-checks`)
- [ ] **QSA-TOPK-ORDER-REPEAT-1** [inference] On MI210 (v12 fdfabc802 and s1-v13-unified), run 5 identical greedy requests (200 tokens, n_probs=1) on Qwen4-35B-A3B Q8_0 (np=1) at 32k and 130k prompts (fused QSA path logged) to test whether cross-workgroup atomicAdd race ordering in ggml/src/ggml-cuda/top-k.cu:549,573 breaks greedy repeatability; if any diff occurs, sort decode top-k rows by cell and ABBA-gate at <=1% decode cost, and dump 32k/130k top_k indices to measure adjacent-token union ratio (/2051) gating two-token W32X at <=1.6.
      · done when: JSON receipt under epyc-inference-research/data/ reports 5/5 greedy match or sorted-row ABBA verdict (<=1% decode cost, 0 KLD drift) plus 32k/130k median adjacent-token top_k union ratio (/2051) with GO/DROP for two-token W32X.
      · gate: none
      · inputs: `research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md`
- **Brief `--where`:** `llama.cpp:ggml/src/ggml-cuda/top-k.cu`, `llama.cpp:ggml/src/ggml-cuda/qsa-sparse-w32x.cuh`
- **Brief `--approach`:** Capture 5x greedy logprobs at 32k/130k on MI210 verifying fused QSA engagement (2026-12-07 audit used 2,247 tok below fused threshold). Stop if 5/5 bit-exact; otherwise sort decode top-k cell indices before reduction and verify <=1% ABBA cost. Reuse the same 32k/130k top_k dump to compute median pair union/2051 (<=1.6 gate for filling W32X's 8 unused MFMA columns).
- **Brief `--acceptance`:** JSON receipt under epyc-inference-research/data/ reports 5/5 greedy match or sorted-row ABBA verdict (<=1% decode cost, 0 KLD drift) plus 32k/130k median adjacent-token top_k union ratio (/2051) with GO/DROP for two-token W32X.
- **Brief `--non-goal`:** Do not cherry-pick upstream llama.cpp #33007 wholesale or mutate frozen v12 champion binaries.
- **Stop / Sufficiency:** model Qwen4-35B-A3B Q8_0 | build v12 fdfabc802 + s1-v13-unified | metric greedy bit-exact repeatability (5/5) + decode tok/s + median union/2051 | stop on 5/5 exact match at both lengths; keep sort only if decode overhead <=1%; drop two-token W32X if union ratio >1.6.

### `CPU-QSA-ELIDE-ASYM-1` (`P1` -> `handoffs/active/kv-cache-program.md` :: `kv-prefix-fork-and-paged-attention`)
- [ ] **CPU-QSA-ELIDE-ASYM-1** [non-inference] On an experimental CPU branch off fdfabc802, relax ggml_cpu_qsa_mask_elide_setup (ggml/src/ggml-cpu/ggml-cpu.c:4531) to permit v->type != k->type wherever sparse CPU flash attention (ggml/src/ggml-cpu/ops.cpp:17718-17720) already accepts asymmetric KV (e.g. q8_0 K / q4_0 V), and add a bit-exact q8_0/q4_0 elision unit test avoiding unread O(n_kv) mask materialization per layer.
      · done when: Experimental CPU branch compiles cleanly and unit test confirms bit-exact output parity for q8_0/q4_0 QSA mask elision with zero mask materialization overhead.
      · gate: none
      · inputs: `research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md`
- **Brief `--where`:** `llama.cpp:ggml/src/ggml-cpu/ggml-cpu.c`, `llama.cpp:ggml/src/ggml-cpu/ops.cpp`
- **Brief `--approach`:** Inspect ggml_cpu_qsa_mask_elide_setup type equality check against sparse FA type acceptance in ops.cpp:17718-17720; allow matching supported asymmetric pairs (q8_0/q4_0) and add a deterministic unit check proving elided vs materialized outputs are bit-exact.
- **Brief `--acceptance`:** Experimental CPU branch compiles cleanly and unit test confirms bit-exact output parity for q8_0/q4_0 QSA mask elision with zero mask materialization overhead.
- **Brief `--non-goal`:** Do not modify frozen production v12 binaries or touch HIP/GPU QSA kernels.
- **Stop / Sufficiency:** Deterministic conformance: keep only if asymmetric q8_0/q4_0 elision is bit-exact against materialized mask across edge/causal cases.

### `KPF-42-PREFILL-DENSE-SHARE-1` (`P1` -> `handoffs/active/kv-cache-program.md` :: `kv-prefix-fork-and-paged-attention`)
- [ ] **KPF-42-PREFILL-DENSE-SHARE-1** [inference] Under KPF-42 on MI210 v12 (Qwen3.8-27B Q8_0, q8_0 KV, unified, np=4, 4x16k and 4x80k with 1-3 parked neighbours), capture one GGML_CUDA_FA_ROWS_TRACE=1 pass and one rocprofv3 pass reporting the prefill kernel-time share of FLASH_ATTN_EXT nodes forced dense by the r7 parity rule; close if <3%, else file a compile-time CDNA2 MFMA kv_rows prefill arm.
      · done when: JSON trace + rocprofv3 receipt reports exact dense-fallback prefill kernel-time share on 4x16k and 4x80k (1-3 parked neighbours) and records CLOSE (<3%) or MFMA-PREFILL-ARM (>=3%).
      · gate: KPF-42
      · inputs: `research/deep-dives/intake-20261211-dec11/w2a-llamacpp-hip-kvrows-ple.md`
- **Brief `--where`:** `llama.cpp:ggml/src/ggml-cuda/fattn-vec-kvrows-plan.h`, `llama.cpp:ggml/src/ggml-cuda/fattn-mma-f16.cuh`
- **Brief `--approach`:** Single-row decode and GQA verify already use in-place kv_rows (gather share 0.13%). Multi-row prefill is the only regime falling back to dense scan; profile exact prefill share before writing any CDNA2 MFMA kv_rows kernel.
- **Brief `--acceptance`:** JSON trace + rocprofv3 receipt reports exact dense-fallback prefill kernel-time share on 4x16k and 4x80k (1-3 parked neighbours) and records CLOSE (<3%) or MFMA-PREFILL-ARM (>=3%).
- **Brief `--non-goal`:** Do not cherry-pick RDNA3/4 WMMA PR #33992 (20/20 hunks fail; gfx90a excluded).
- **Stop / Sufficiency:** model Qwen3.8-27B Q8_0 | build v12 fdfabc802 | metric dense-fallback FLASH_ATTN_EXT prefill share | stop and close if <3%; escalate to MFMA kv_rows prefill arm only if >=3%.

### `EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1` (`P2` -> `handoffs/active/eval-tower-program.md` :: `fable5-window2-findings-01-optimizer-integrity`)
- [ ] **EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1** [non-inference] Harden scripts/autopilot/skill_efficacy_paired_ab.py (@963f0f3c) to close its live null false-admission gap: (1) require paired exact McNemar (paired_stats.mcnemar_from_vectors) or target_delta > measured aa_noise_floor (fail-closed, not warning-only) and fail closed when aa_noise_floor or confirmation is absent in live admission mode; (2) add a best-ever score ratchet across sequential admissions preventing cumulative <=tau drift; (3) record per-item artifact activation (fired bit) reporting fired-item paired deltas plus a null-simulated futility early stop; and (4) add an A/A null-simulation unit test verifying false-admission rate <= alpha.
      · done when: Targeted pytest on skill_efficacy_paired_ab + new null-simulation/ratchet/fired-delta tests passes with ruff clean, proving fail-closed rejection when target_delta <= aa_noise_floor or unconfirmed and simulated A/A false-admission <= predeclared alpha.
      · gate: none
      · inputs: `research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md` `research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md`
- **Brief `--where`:** `epyc-orchestrator:scripts/autopilot/skill_efficacy_paired_ab.py`, `epyc-orchestrator:scripts/autopilot/paired_stats.py`
- **Brief `--approach`:** Today target_gain_within_aa_noise_floor is warning-only and require_confirmation/aa_noise_floor default off, allowing up to ~45% unconfirmed / ~20% confirmed null admission. Enforce fail-closed target significance/noise-floor margin, add best-ever partition ratchet (RRSI), track per-item activation (ASSAY fired-state counterfactuals without adopting ASSAY's uncalibrated P_adm>=0.9 or SSR's vacuous 0.82 bound), and verify false-admission via A/A simulation.
- **Brief `--acceptance`:** Targeted pytest on skill_efficacy_paired_ab + new null-simulation/ratchet/fired-delta tests passes with ruff clean, proving fail-closed rejection when target_delta <= aa_noise_floor or unconfirmed and simulated A/A false-admission <= predeclared alpha.
- **Brief `--non-goal`:** Do not adopt ASSAY P_adm>=0.9 (6/11 null false admissions), SSR racing bounds, or launch a live harness evolution loop.
- **Stop / Sufficiency:** Deterministic unit + Monte Carlo null-simulation conformance: false-admission rate must stay <= alpha across tested (n, tau, discordance) cells.

### `SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1` (`P3` -> `handoffs/active/stack-lifecycle-program.md` :: `model-artifact-integrity`)
- [ ] **SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1** [non-inference] Harden GGUF supply-chain integrity against 2-byte in-place Q6_K control-boundary tampering: (1) add st_ctime_ns to the stat fingerprint in epyc-orchestrator src/registry/artifact_integrity.py (with a unit test patching 2 bytes in-place and restoring mtime via os.utime to prove re-hash catches tampering); and (2) extend epyc-root scripts/utils/gguf_security_gate.py --base (clean stdlib+numpy reimplementation, zero AGPL code copied) to diff control/role token rows of output.weight and token_embd.weight against a trusted base GGUF.
      · done when: Targeted pytest on test_artifact_integrity.py (incl. same-size restored-mtime tamper test) and gguf_security_gate.py synthetic 2-byte control-row diff fixture passes with ruff clean.
      · gate: none
      · inputs: `research/deep-dives/intake-20261211-dec11/d03-lexotomy-obliteratus.md`
- **Brief `--where`:** `epyc-orchestrator:src/registry/artifact_integrity.py`, `epyc-root:scripts/utils/gguf_security_gate.py`
- **Brief `--approach`:** Close the verified stat-cache gap (size, mtime_ns, inode ignores st_ctime_ns, so in-place 2-byte patch + mtime restore skips re-hash) and extend Rule 7 (--base diff) in gguf_security_gate.py to compare control/role rows (<think>, </think>, role/tool boundaries) of output.weight and token_embd.weight against a base GGUF without adopting base-free heuristics or AGPL code.
- **Brief `--acceptance`:** Targeted pytest on test_artifact_integrity.py (incl. same-size restored-mtime tamper test) and gguf_security_gate.py synthetic 2-byte control-row diff fixture passes with ruff clean.
- **Brief `--non-goal`:** Do not bake weight edits into production GGUFs, do not adopt OBLITERATUS's base-free heuristic auditor as a gate, and do not copy AGPL code. Note: dispatch-stack-lifecycle-program hold is launch_only:true (explicit owning-session execution permitted).
- **Stop / Sufficiency:** Deterministic security fixtures: synthetic 2-byte mtime-restored patch must trigger re-hash failure and synthetic control-row scale edit must be flagged by --base diff with 0 false positives on clean copies.

### `AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1` (`P4` -> `handoffs/active/autokernel-akx-program.md` :: `autokernel-cross-workload-keep-gate`)
- [ ] **AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1** [non-inference] Run an offline contract audit of retained AKX receipts and extend CPU/HIP canary fixtures (keeping op-ak-hold intact, zero autonomous loop launch, zero CC BY-NC ammo code copied): freeze reference, numeric class, tolerance, and >=5 seeded plus edge-case inputs (near-zero, cancellation, extremes, tails, precision mutants, stream/input-mutation checks) by hash before selection; bind matched-baseline precision, byte/residency disclosure, attempted-variant failure counts, and strict fast_p denominator (no 1.0 failure floor) into receipts; keep BOUND-AUDIT/AKX-SOLSCORE descriptive-only and flag precision/workload shifts across served gfx90a and Zen 5 shapes.
      · done when: Offline audit receipt + deterministic contract/canary fixture tests pass (rejecting altered tolerances, missing precision/residency witnesses, or 1.0-floored denominators) with zero loop launch.
      · gate: none
      · inputs: `research/deep-dives/intake-20261211-dec11/d06-autokforge-and-ammo.md` `research/deep-dives/intake-20261211-dec11/w2d-precision-search-kernelbench.md` `research/deep-dives/intake-20261211-dec11/w3b-kernelbench-repo.md`
- **Brief `--where`:** `epyc-root:handoffs/active/autokernel-akx-program.md`, `epyc-root:scripts/kernel/champion.py`
- **Brief `--approach`:** Combine Auto-KForge capability/correctness/coverage (3884), AMMO last-mile serving gap concepts (3885/3886, concepts only due to CC BY-NC 4.0), precision-search-kernelbench tolerance-gaming exposure (3904), and KernelBench v0.1+ MIT harness gaps (3907, gfx90a excluded from allowlist) into a single offline AKX receipt-schema and edge-canary hardening pass.
- **Brief `--acceptance`:** Offline audit receipt + deterministic contract/canary fixture tests pass (rejecting altered tolerances, missing precision/residency witnesses, or 1.0-floored denominators) with zero loop launch.
- **Brief `--non-goal`:** Do not lift op-ak-hold, do not launch autonomous kernel search, do not copy CC BY-NC ammo code, and do not add hardware GPU benchmarks here.
- **Stop / Sufficiency:** Deterministic offline contract fixtures: reject loosened tolerances, missing matched-baseline witnesses, and 1.0-floored failure counts.

### `INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1` (`P5` -> `handoffs/active/long-context-program.md` :: `attention-matching-kv-compaction`)
- [ ] **INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1** [non-inference] Run two zero-training offline screens on existing saved Qwen3.8-27B/Qwen4 Q/K/V captures: (1) HGCA/Async-Attention synchronous split GPU/CPU attention merge + per-head sparse selection error and a Zen 5 DDR5-5600 (539 GB/s) + 2x MI210 PCIe latency-budget model checking whether host sparse search fits 1-token slack without retraining; and (2) cross-layer consensus byte screen using Apache-2.0 BellowsKV fit.py complex per-band pre-RoPE regression (rotary dims only, explicit q_norm/k_norm placement, GDN layers exact) vs per-layer maps and PHOTON C0/C1/C2/C3 at equal physical bytes (incl. maps/scales) on held-out causal suffixes; advance only at >=30% held-out output-KL reduction vs equal-byte PHOTON on >=12/16 attention layers, else DROP.
      · done when: Offline JSON receipt under epyc-inference-research/data/ files (a) Zen 5/MI210 split-attention latency-budget + merge-parity verdict and (b) held-out equal-physical-byte BellowsKV-vs-PHOTON KL table across all 16 full-attention layers with GO/DROP verdict.
      · gate: none
      · inputs: `research/deep-dives/intake-20261211-dec11/d02-async-attn-and-piedpiperkv.md` `research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md` `research/deep-dives/intake-20261211-dec11/w3a-bellowskv-fsq-repos.md`
- **Brief `--where`:** `epyc-root:handoffs/active/long-context-program.md`
- **Brief `--approach`:** Reuse existing saved 32K Qwen3.8-27B full-attention captures (zero new GPU runs, zero Colab spend). Separate architectural retraining (Async Attention 266.5B tokens) from synchronous split-attention scheduling (HGCA), and isolate whether cross-layer consensus beats our already-live PHOTON C0-C3 path at matched physical bytes on hybrid global-attention layers separated by GDN.
- **Brief `--acceptance`:** Offline JSON receipt under epyc-inference-research/data/ files (a) Zen 5/MI210 split-attention latency-budget + merge-parity verdict and (b) held-out equal-physical-byte BellowsKV-vs-PHOTON KL table across all 16 full-attention layers with GO/DROP verdict.
- **Brief `--non-goal`:** Do not port BellowsKV Triton/FlashMLA runtime (2-4 eng-wks), do not train Async Attention, and do not modify frozen production kernels.
- **Stop / Sufficiency:** Holdout causal-suffix screen on frozen captures (complete failure/error denominator): DROP cross-layer sharing if <30% KL reduction vs equal-byte PHOTON on >=12/16 layers; keep HGCA runtime port monitor-only unless HBM capacity or copy-back exceeds TPOT target.

### `COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1` (`P5` -> `handoffs/active/colab-training-program.md` :: `colab-immediate-month1`)
- [ ] **COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1** [non-inference] Prepare an opt-in frozen-model logit-distillation loss arm (PiedPiperKV healing objective) inside the existing COLAB-PHOTON-KV-COMPRESSOR-27B-1 1-2 G4-h smoke package (zero extra Colab jobs or GPU-hours added; preserves 24h checkpoint/resume, C0/C3 + full-KV controls, actual-byte accounting incl. maps/scales/scratch, multi-doc/generated-answer/nontermination denominators, and 20-step OOM/time stop rule); keep full training held for Qwen4-27B and full FSQ training monitor-only.
      · done when: Updated Colab prep script + unit smoke tests pass offline validating logit-distillation loss arm, checkpoint/resume, actual-byte accounting, and 20-step ceiling within the existing 1-2 G4-h smoke envelope.
      · gate: COLAB-PHOTON-KV-COMPRESSOR-27B-1
      · inputs: `research/deep-dives/intake-20261211-dec11/d02-async-attn-and-piedpiperkv.md` `research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md`
- **Brief `--where`:** `epyc-root:handoffs/active/colab-training-program.md`
- **Brief `--approach`:** Local PHOTON C3 E2E plumbing on MI210 already passed (EIR@5d61facb9). Adding an opt-in logit-distillation objective tests PiedPiperKV's healing insight directly on our already-wired PHOTON runtime inside the approved 1-2 G4-h smoke without adding a new Colab job or incompatible cross-layer runtime.
- **Brief `--acceptance`:** Updated Colab prep script + unit smoke tests pass offline validating logit-distillation loss arm, checkpoint/resume, actual-byte accounting, and 20-step ceiling within the existing 1-2 G4-h smoke envelope.
- **Brief `--non-goal`:** Do not queue a new paid Colab job, do not lift the Qwen4-27B full-run hold, and do not reimplement empty transformer-fsq on Colab.
- **Stop / Sufficiency:** Offline packaging conformance + 20-step Colab smoke ceiling; promotion requires local MI210/Zen 5 full-vocab KLD <=0.02 nats, retrieval drop <=2 pp, and decode >=1.05x at 32k/64k.

### `MEQ-GDN-SSMDT-BIAS-PROBE-1` (`P6` -> `handoffs/active/model-evaluation-queue.md` :: `model-evaluation-queue`)
- [ ] **MEQ-GDN-SSMDT-BIAS-PROBE-1** [inference] Run a two-stage zero-training GDN time-step-bias probe testing intake-3880's overturned winning edit locally (skipping Colab self-rewriting): Stage 0 (offline, 0 GPU) counts length-truncated and looping answers in existing Qwen3.8-27B and Qwen4-35B-A3B traces and stops immediately if <5%; Stage 1 (only if >=5%) patches a copied GGUF (ssm_dt.bias +0.5 across the 48 or 30 F32 GDN tensors, production pins untouched) and runs >=400 paired math/code items (N/2 checkpoint) + stock rerun arm + long-context recall + DFlash2/MTP acceptance, adopting only at exact McNemar p<0.05 with zero recall/acceptance loss.
      · done when: Stage 0 truncation/looping trace count receipt filed (<5% -> STOP/DROP); if >=5%, Stage 1 paired >=400-item receipt files exact McNemar p-value, long-context recall, and DFlash2/MTP acceptance with KEEP/DROP verdict.
      · gate: none
      · inputs: `research/deep-dives/intake-20261211-dec11/d04-looped-qwen4-and-self-rewrite.md`
- **Brief `--where`:** `epyc-root:handoffs/active/model-evaluation-queue.md`
- **Brief `--approach`:** d04 overturned intake-3880's hidden-state-contrast headline: the 57.2%->63.8% win came from adding +0.5 to scalar ssm_dt.bias across all 48 linear-attention layers. Gate cheaply with Stage-0 offline trace audit (<5% truncation/looping -> immediate stop) before spending any MI210 inference on a copied GGUF.
- **Brief `--acceptance`:** Stage 0 truncation/looping trace count receipt filed (<5% -> STOP/DROP); if >=5%, Stage 1 paired >=400-item receipt files exact McNemar p-value, long-context recall, and DFlash2/MTP acceptance with KEEP/DROP verdict.
- **Brief `--non-goal`:** Do not queue 24+ GPU-h self-rewriting sessions on Colab and never mutate pinned production GGUF files in place.
- **Stop / Sufficiency:** Stage 0 offline stop if truncation/loop rate <5%; Stage 1 model Qwen4-35B-A3B / Qwen3.8-27B | build v12 | N>=400 paired items with N/2 checkpoint | adopt only at exact McNemar p<0.05 with 0 recall/MTP/DFlash2 regression.

### `UFH14-TOOLS-AA-POWER-GATE-1` (`P7` -> `handoffs/active/harness-program.md` :: `agentic-serving-harness-fixes`)
- [ ] **UFH14-TOOLS-AA-POWER-GATE-1** [non-inference] Extend epyc-inference-research scripts/benchmark/ufh14_tools1_ab_driver.py (pre-gate to open UFH14-TOOLS-1 live A/B) to measure empirical per-task discordance d from >=2 identical-arm A/A reruns and enforce exact McNemar sample-size sufficiency (80% power, alpha=0.05; e.g. n>=80 for 10 pp or n>=340 for 5 pp at d=0.10) before emitting any GO/DROP verdict, preventing underpowered small-sample tool-surface claims.
      · done when: Targeted pytest on test_ufh14_tools1_ab_driver.py + ruff passes, proving driver refuses GO/DROP when n is below measured-discordance McNemar power floor.
      · gate: none
      · inputs: `research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md` `research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md`
- **Brief `--where`:** `epyc-inference-research:scripts/benchmark/ufh14_tools1_ab_driver.py`
- **Brief `--approach`:** HARNESS-QWEN4-PROPERTY-ARMS-1 already closed today (<=20 pp, 100% tool validity), and UFH14-TOOLS-1 already has ufh14_tools1_ab_driver.py landed. Grounded in intake-3903 (2.2-6.0 pp run-to-run spread) and intake-3348 (Freehand), wire an A/A discordance estimator + exact McNemar power floor directly into the existing A/B driver (reusing paired_stats logic, zero numbers cited from quarantined intake-3893).
- **Brief `--acceptance`:** Targeted pytest on test_ufh14_tools1_ab_driver.py + ruff passes, proving driver refuses GO/DROP when n is below measured-discordance McNemar power floor.
- **Brief `--non-goal`:** Do not add a new bash-only tool arm from unverified inline intake-3893, and do not hardcode vLLM/API 2-6 pp constants into local gates.
- **Stop / Sufficiency:** Deterministic unit tests verify power calculation across d in {0.05, 0.10, 0.20} and fail-closed refusal on underpowered runs.

## Monitors & Closures

| Packet | Owner Handoff | Posture | Summary & Trigger / Basis |
|---|---|---|---|
| M1 | `handoffs/active/colab-training-program.md` | monitor | INF-89 Colab governance: ZERO new Colab training jobs added. Keep Async Attention (3877, 266.5B adapted tokens on 128 B200s), Nemotron-Cascade RL (3887/3888, multi-node H100; reuse 0%/100% dynamic filtering + per-stage regression table only if own-harness RL unblocks), and Transformer-FSQ (3899/3906, linked repo empty, billions-token recovery) monitor-only; Qwen4 own-harness RL stays BLOCKED (-8.00 pp). |
| M2 | `handoffs/active/kernel-champion-and-promotion.md` | monitor | Upstream llama.cpp resync guards (trigger ONLY at next rebase past d521ac5/c1d3746): (a) QSA-SRC5-RESYNC-GUARD preventing src[5] row-list vs top_k dense-FA fallthrough (3875); (b) INTERNAL-OPS-RESYNC-1 taking #33000+#33600 together ahead of MappedHost GET_ROWS (3896); (c) PLE-PINNED-RESYNC-GUARD excluding MappedHost buffers from #33976's use_direct_ple check so LLAMA_PLE_PINNED stays on GPU (3897); and (d) re-check GGML_HIP_QSA_SPARSE_MIN_RATIO at {2,4,8} for n_kv=4k..16k at next QSA bench (3875). |
| M3 | `handoffs/active/speculative-decoding.md` | monitor | Looped-LM sidecar monitor under speculative-decoding.md M3: note rapid-mlx/Adaptive-Looped-Qwen4-35B-A3B (3879, commit_p1 1.00x KV cuts estimated fixed T=3 port to ~2-4 eng-days; intake-2547 re-encounter), but default adaptive gets 38/60 vs 37/60 stock on LiveCodeBench, AIME 8k gain is not significant (p~0.21), BigCodeBench-Hard drops 3 tasks, and speed/drafter compatibility are undisclosed. Keep parked until statistically significant held-out lift, speed, and MTP compatibility are evidenced. |
| M4 | `handoffs/active/long-context-program.md` | monitor | Long-context & budget monitors (unfired triggers only): (a) Activation Contexts (3891, gradient refinement over AM non-uniform fit 81.5 vs 75.3 LongHealth — revisit ONLY after AM-PORT-4 returns KEEP); (b) Lexotomy soft exit-bias vs ORCHESTRATOR_QWEN4_REASONING_BUDGET with Think-OFF arm (3894 — revisit ONLY if budget truncation demonstrably costs accuracy); (c) HGCA experimental HIP/AVX-512 heterogeneous attention port (3900 — trigger ONLY when per-request KV+weights exceeds 64 GiB HBM or H2D copy-back exceeds TPOT target); (d) BellowsKV/FSQ serving reader (3898/3905 — trigger ONLY if offline matched-byte screen clears >=30% KL win). |
| M5 | `handoffs/active/eval-tower-program.md` | monitor | Harness-evolution & repository monitors: (a) ymeng3/assay (3883, README-only — watch for code + license); (b) ASSAY prefix-replay branching (3882 — requires restorable environment snapshots); (c) RRSI proposer rules & protected-parent successive halving (3901/3902 — trigger ONLY if a multi-candidate harness evolution loop is unparked); (d) QwenLM/Qwen-SVG (3890, README+PDF only — revisit ONLY if code/weights/license + quantitative evals appear). |
| K1 | `handoffs/active/kernel-champion-and-promotion.md` | decline / knowledge-only | Declined / knowledge-only kernel items: do not port Weave (3874, EP8/EP16 MoE-layer-only, 1.08x E2E SM90, no EP locally, gfx90a cannot size VGPRs per wave role); do not port PR #34262 (3876, multiple-of-32 stride affects DKQ=112 only, zero served models on disk use 112); do not cherry-pick PR #33992 (3895, RDNA3/4 WMMA only, 20/20 hunks fail) or PR #33976 RAM PLE cache (3897, LLAMA_PLE_PINNED already within 0.2% of HBM); retain @DamiBenveniste tiles (3892, stage1-unverified) as textbook background only. |
| K2 | `handoffs/active/eval-tower-program.md` | decline / knowledge-only | Declined statistical & anecdotal harness rules: do not adopt ASSAY P_adm>=0.9 admission (3882, admits 6/11 null edits with no alpha control); do not adopt SSR racing as admission test (3902, near-vacuous 0.82 bound); do not copy vLLM/API 2-6 pp randomness figures into local thresholds (3903); do not file a bash-only arm from quarantined stage1-unverified @vinrambone thread (3893, zero inline numbers cited; repair intake-3348 char-split reported_results in index hygiene). |
| K3 | `handoffs/active/stack-lifecycle-program.md` | decline / knowledge-only | Declined weight-modification & Colab self-rewrite proposals: do not bake control-token row edits into production GGUFs or adopt OBLITERATUS base-free heuristic auditor as a gate (3878/3894, breaks pins, runtime controls exist, false positives + white-box evasion); do not build HC disagreement routing (3879, no ablation beats fixed depth); do not add max/median corruption scan (3880, redundant with SHA-256) or queue 24+ GPU-h Colab self-rewriting sessions (3880, 2/8 win, retiring 27B base, scalar edit tested locally). |
| K4 | `handoffs/active/context-and-token-economy.md` | decline / knowledge-only | Declined premature ports & incompatible compaction: do not add an Activation Contexts arm to compaction A/B (3891, frozen reader input embeddings stall near 20%, text summary matches solve rate 70.5 vs 69.5); do not port BellowsKV Triton/FlashMLA runtime now (3905, 2-4 eng-wks with no hybrid quality proof); do not copy CC BY-NC 4.0 amazon-science/ammo code (3886); do not depend on empty ASzecsenyi/transformer-fsq repo (3906). |
| K5 | `handoffs/active/colab-training-program.md` | decline / knowledge-only | Declined / knowledge-only out-of-scope items: do not replicate Nemotron-Cascade multi-node H100 RL (3887/3888, exceeds single Colab GPU, no total GPU-hours or Code RL dataset disclosed); do not pursue Qwen-SVG / CodeAudio as voice or image serving candidates (3889/3890, zero quantitative benchmarks/baselines, no model/code/weights/license; local voice lane uses neural codecs). |

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D11-01 | research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md | On MI210 (v12 fdfabc802 and s1-v13-unified), run 5 identical greedy requests (200 tokens, n_probs=1) on Qwen4-35B-A3B Q8_0 (np=1) at 32k and 130k prompts (fused QSA path logged) to test whether cross-workgroup atomicAdd race ordering in ggml/src/ggml-cuda/top-k.cu:549,573 breaks greedy repeatability; if any diff occurs, sort decode top-k rows by cell and ABBA-gate at <=1% decode cost, and dump 32k/130k top_k indices to measure adjacent-token union ratio (/2051) gating two-token W32X at <=1.6. | P1 / QSA-TOPK-ORDER-REPEAT-1 |
| D11-02 | research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md | On an experimental CPU branch off fdfabc802, relax ggml_cpu_qsa_mask_elide_setup (ggml/src/ggml-cpu/ggml-cpu.c:4531) to permit v->type != k->type wherever sparse CPU flash attention (ggml/src/ggml-cpu/ops.cpp:17718-17720) already accepts asymmetric KV (e.g. q8_0 K / q4_0 V), and add a bit-exact q8_0/q4_0 elision unit test avoiding unread O(n_kv) mask materialization per layer. | P1 / CPU-QSA-ELIDE-ASYM-1 |
| D11-03 | research/deep-dives/intake-20261211-dec11/w2a-llamacpp-hip-kvrows-ple.md | Under KPF-42 on MI210 v12 (Qwen3.8-27B Q8_0, q8_0 KV, unified, np=4, 4x16k and 4x80k with 1-3 parked neighbours), capture one GGML_CUDA_FA_ROWS_TRACE=1 pass and one rocprofv3 pass reporting the prefill kernel-time share of FLASH_ATTN_EXT nodes forced dense by the r7 parity rule; close if <3%, else file a compile-time CDNA2 MFMA kv_rows prefill arm. | P1 / KPF-42-PREFILL-DENSE-SHARE-1 |
| D11-04 | research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md, research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md | Harden scripts/autopilot/skill_efficacy_paired_ab.py (@963f0f3c) to close its live null false-admission gap: (1) require paired exact McNemar (paired_stats.mcnemar_from_vectors) or target_delta > measured aa_noise_floor (fail-closed, not warning-only) and fail closed when aa_noise_floor or confirmation is absent in live admission mode; (2) add a best-ever score ratchet across sequential admissions preventing cumulative <=tau drift; (3) record per-item artifact activation (fired bit) reporting fired-item paired deltas plus a null-simulated futility early stop; and (4) add an A/A null-simulation unit test verifying false-admission rate <= alpha. | P2 / EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1 |
| D11-05 | research/deep-dives/intake-20261211-dec11/d03-lexotomy-obliteratus.md | Harden GGUF supply-chain integrity against 2-byte in-place Q6_K control-boundary tampering: (1) add st_ctime_ns to the stat fingerprint in epyc-orchestrator src/registry/artifact_integrity.py (with a unit test patching 2 bytes in-place and restoring mtime via os.utime to prove re-hash catches tampering); and (2) extend epyc-root scripts/utils/gguf_security_gate.py --base (clean stdlib+numpy reimplementation, zero AGPL code copied) to diff control/role token rows of output.weight and token_embd.weight against a trusted base GGUF. | P3 / SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1 |
| D11-06 | research/deep-dives/intake-20261211-dec11/d06-autokforge-and-ammo.md, research/deep-dives/intake-20261211-dec11/w2d-precision-search-kernelbench.md, research/deep-dives/intake-20261211-dec11/w3b-kernelbench-repo.md | Run an offline contract audit of retained AKX receipts and extend CPU/HIP canary fixtures (keeping op-ak-hold intact, zero autonomous loop launch, zero CC BY-NC ammo code copied): freeze reference, numeric class, tolerance, and >=5 seeded plus edge-case inputs (near-zero, cancellation, extremes, tails, precision mutants, stream/input-mutation checks) by hash before selection; bind matched-baseline precision, byte/residency disclosure, attempted-variant failure counts, and strict fast_p denominator (no 1.0 failure floor) into receipts; keep BOUND-AUDIT/AKX-SOLSCORE descriptive-only and flag precision/workload shifts across served gfx90a and Zen 5 shapes. | P4 / AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1 |
| D11-07 | research/deep-dives/intake-20261211-dec11/d02-async-attn-and-piedpiperkv.md, research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md, research/deep-dives/intake-20261211-dec11/w3a-bellowskv-fsq-repos.md | Run two zero-training offline screens on existing saved Qwen3.8-27B/Qwen4 Q/K/V captures: (1) HGCA/Async-Attention synchronous split GPU/CPU attention merge + per-head sparse selection error and a Zen 5 DDR5-5600 (539 GB/s) + 2x MI210 PCIe latency-budget model checking whether host sparse search fits 1-token slack without retraining; and (2) cross-layer consensus byte screen using Apache-2.0 BellowsKV fit.py complex per-band pre-RoPE regression (rotary dims only, explicit q_norm/k_norm placement, GDN layers exact) vs per-layer maps and PHOTON C0/C1/C2/C3 at equal physical bytes (incl. maps/scales) on held-out causal suffixes; advance only at >=30% held-out output-KL reduction vs equal-byte PHOTON on >=12/16 attention layers, else DROP. | P5 / INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1 |
| D11-08 | research/deep-dives/intake-20261211-dec11/d02-async-attn-and-piedpiperkv.md, research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md | Prepare an opt-in frozen-model logit-distillation loss arm (PiedPiperKV healing objective) inside the existing COLAB-PHOTON-KV-COMPRESSOR-27B-1 1-2 G4-h smoke package (zero extra Colab jobs or GPU-hours added; preserves 24h checkpoint/resume, C0/C3 + full-KV controls, actual-byte accounting incl. maps/scales/scratch, multi-doc/generated-answer/nontermination denominators, and 20-step OOM/time stop rule); keep full training held for Qwen4-27B and full FSQ training monitor-only. | P5 / COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1 |
| D11-09 | research/deep-dives/intake-20261211-dec11/d04-looped-qwen4-and-self-rewrite.md | Run a two-stage zero-training GDN time-step-bias probe testing intake-3880's overturned winning edit locally (skipping Colab self-rewriting): Stage 0 (offline, 0 GPU) counts length-truncated and looping answers in existing Qwen3.8-27B and Qwen4-35B-A3B traces and stops immediately if <5%; Stage 1 (only if >=5%) patches a copied GGUF (ssm_dt.bias +0.5 across the 48 or 30 F32 GDN tensors, production pins untouched) and runs >=400 paired math/code items (N/2 checkpoint) + stock rerun arm + long-context recall + DFlash2/MTP acceptance, adopting only at exact McNemar p<0.05 with zero recall/acceptance loss. | P6 / MEQ-GDN-SSMDT-BIAS-PROBE-1 |
| D11-10 | research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md, research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md | Extend epyc-inference-research scripts/benchmark/ufh14_tools1_ab_driver.py (pre-gate to open UFH14-TOOLS-1 live A/B) to measure empirical per-task discordance d from >=2 identical-arm A/A reruns and enforce exact McNemar sample-size sufficiency (80% power, alpha=0.05; e.g. n>=80 for 10 pp or n>=340 for 5 pp at d=0.10) before emitting any GO/DROP verdict, preventing underpowered small-sample tool-surface claims. | P7 / UFH14-TOOLS-AA-POWER-GATE-1 |
| D11-11 | research/deep-dives/intake-20261211-dec11/d02-async-attn-and-piedpiperkv.md, research/deep-dives/intake-20261211-dec11/d07-nemotron-cascade-and-activation-contexts.md, research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md, research/deep-dives/intake-20261211-dec11/w3a-bellowskv-fsq-repos.md | INF-89 Colab governance: ZERO new Colab training jobs added. Keep Async Attention (3877, 266.5B adapted tokens on 128 B200s), Nemotron-Cascade RL (3887/3888, multi-node H100; reuse 0%/100% dynamic filtering + per-stage regression table only if own-harness RL unblocks), and Transformer-FSQ (3899/3906, linked repo empty, billions-token recovery) monitor-only; Qwen4 own-harness RL stays BLOCKED (-8.00 pp). | M1 |
| D11-12 | research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md, research/deep-dives/intake-20261211-dec11/w2a-llamacpp-hip-kvrows-ple.md | Upstream llama.cpp resync guards (trigger ONLY at next rebase past d521ac5/c1d3746): (a) QSA-SRC5-RESYNC-GUARD preventing src[5] row-list vs top_k dense-FA fallthrough (3875); (b) INTERNAL-OPS-RESYNC-1 taking #33000+#33600 together ahead of MappedHost GET_ROWS (3896); (c) PLE-PINNED-RESYNC-GUARD excluding MappedHost buffers from #33976's use_direct_ple check so LLAMA_PLE_PINNED stays on GPU (3897); and (d) re-check GGML_HIP_QSA_SPARSE_MIN_RATIO at {2,4,8} for n_kv=4k..16k at next QSA bench (3875). | M2 |
| D11-13 | research/deep-dives/intake-20261211-dec11/d04-looped-qwen4-and-self-rewrite.md | Looped-LM sidecar monitor under speculative-decoding.md M3: note rapid-mlx/Adaptive-Looped-Qwen4-35B-A3B (3879, commit_p1 1.00x KV cuts estimated fixed T=3 port to ~2-4 eng-days; intake-2547 re-encounter), but default adaptive gets 38/60 vs 37/60 stock on LiveCodeBench, AIME 8k gain is not significant (p~0.21), BigCodeBench-Hard drops 3 tasks, and speed/drafter compatibility are undisclosed. Keep parked until statistically significant held-out lift, speed, and MTP compatibility are evidenced. | M3 |
| D11-14 | research/deep-dives/intake-20261211-dec11/d03-lexotomy-obliteratus.md, research/deep-dives/intake-20261211-dec11/d07-nemotron-cascade-and-activation-contexts.md, research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md | Long-context & budget monitors (unfired triggers only): (a) Activation Contexts (3891, gradient refinement over AM non-uniform fit 81.5 vs 75.3 LongHealth — revisit ONLY after AM-PORT-4 returns KEEP); (b) Lexotomy soft exit-bias vs ORCHESTRATOR_QWEN4_REASONING_BUDGET with Think-OFF arm (3894 — revisit ONLY if budget truncation demonstrably costs accuracy); (c) HGCA experimental HIP/AVX-512 heterogeneous attention port (3900 — trigger ONLY when per-request KV+weights exceeds 64 GiB HBM or H2D copy-back exceeds TPOT target); (d) BellowsKV/FSQ serving reader (3898/3905 — trigger ONLY if offline matched-byte screen clears >=30% KL win). | M4 |
| D11-15 | research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md, research/deep-dives/intake-20261211-dec11/d08-qwen-svg.md, research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md | Harness-evolution & repository monitors: (a) ymeng3/assay (3883, README-only — watch for code + license); (b) ASSAY prefix-replay branching (3882 — requires restorable environment snapshots); (c) RRSI proposer rules & protected-parent successive halving (3901/3902 — trigger ONLY if a multi-candidate harness evolution loop is unparked); (d) QwenLM/Qwen-SVG (3890, README+PDF only — revisit ONLY if code/weights/license + quantitative evals appear). | M5 |
| D11-16 | research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md, research/deep-dives/intake-20261211-dec11/w2a-llamacpp-hip-kvrows-ple.md | Declined / knowledge-only kernel items: do not port Weave (3874, EP8/EP16 MoE-layer-only, 1.08x E2E SM90, no EP locally, gfx90a cannot size VGPRs per wave role); do not port PR #34262 (3876, multiple-of-32 stride affects DKQ=112 only, zero served models on disk use 112); do not cherry-pick PR #33992 (3895, RDNA3/4 WMMA only, 20/20 hunks fail) or PR #33976 RAM PLE cache (3897, LLAMA_PLE_PINNED already within 0.2% of HBM); retain @DamiBenveniste tiles (3892, stage1-unverified) as textbook background only. | K1 |
| D11-17 | research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md, research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md | Declined statistical & anecdotal harness rules: do not adopt ASSAY P_adm>=0.9 admission (3882, admits 6/11 null edits with no alpha control); do not adopt SSR racing as admission test (3902, near-vacuous 0.82 bound); do not copy vLLM/API 2-6 pp randomness figures into local thresholds (3903); do not file a bash-only arm from quarantined stage1-unverified @vinrambone thread (3893, zero inline numbers cited; repair intake-3348 char-split reported_results in index hygiene). | K2 |
| D11-18 | research/deep-dives/intake-20261211-dec11/d03-lexotomy-obliteratus.md, research/deep-dives/intake-20261211-dec11/d04-looped-qwen4-and-self-rewrite.md | Declined weight-modification & Colab self-rewrite proposals: do not bake control-token row edits into production GGUFs or adopt OBLITERATUS base-free heuristic auditor as a gate (3878/3894, breaks pins, runtime controls exist, false positives + white-box evasion); do not build HC disagreement routing (3879, no ablation beats fixed depth); do not add max/median corruption scan (3880, redundant with SHA-256) or queue 24+ GPU-h Colab self-rewriting sessions (3880, 2/8 win, retiring 27B base, scalar edit tested locally). | K3 |
| D11-19 | research/deep-dives/intake-20261211-dec11/d06-autokforge-and-ammo.md, research/deep-dives/intake-20261211-dec11/d07-nemotron-cascade-and-activation-contexts.md, research/deep-dives/intake-20261211-dec11/w3a-bellowskv-fsq-repos.md | Declined premature ports & incompatible compaction: do not add an Activation Contexts arm to compaction A/B (3891, frozen reader input embeddings stall near 20%, text summary matches solve rate 70.5 vs 69.5); do not port BellowsKV Triton/FlashMLA runtime now (3905, 2-4 eng-wks with no hybrid quality proof); do not copy CC BY-NC 4.0 amazon-science/ammo code (3886); do not depend on empty ASzecsenyi/transformer-fsq repo (3906). | K4 |
| D11-20 | research/deep-dives/intake-20261211-dec11/d07-nemotron-cascade-and-activation-contexts.md, research/deep-dives/intake-20261211-dec11/d08-qwen-svg.md | Declined / knowledge-only out-of-scope items: do not replicate Nemotron-Cascade multi-node H100 RL (3887/3888, exceeds single Colab GPU, no total GPU-hours or Code RL dataset disclosed); do not pursue Qwen-SVG / CodeAudio as voice or image serving candidates (3889/3890, zero quantitative benchmarks/baselines, no model/code/weights/license; local voice lane uses neural codecs). | K5 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-3874",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 declines Weave: EP8/EP16 wins are MoE-layer-only (1.08x E2E SM90), local stack runs no EP, and gfx90a lacks per-wave VGPR sizing."
      ]
    },
    {
      "id": "intake-3875",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md",
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 files QSA-TOPK-ORDER-REPEAT-1 (MI210 repeatability + pair-overlap) and CPU-QSA-ELIDE-ASYM-1 (asymmetric KV elision); M2 records src[5] resync guard."
      ]
    },
    {
      "id": "intake-3876",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 declines PR #34262: multiple-of-32 stride conflict hits DKQ=112 only; zero served models on disk use DKQ=112."
      ]
    },
    {
      "id": "intake-3877",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1 builds the Zen 5/MI210 offline split-attention latency-budget control; M1 keeps 266.5B-token async CPT monitor-only."
      ]
    },
    {
      "id": "intake-3878",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "PDF-only GitHub wrapper stays stage1-unverified; machine-anchored companion paper.tex (intake-3894) drives P3 / SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1 and K3."
      ]
    },
    {
      "id": "intake-3879",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 records rapid-mlx/Adaptive-Looped-Qwen4-35B-A3B under speculative-decoding M3 parity gate (1.00x KV lowers port cost, but adaptive 38/60 vs 37/60 stock misses threshold); K3 declines HC disagreement routing."
      ]
    },
    {
      "id": "intake-3880",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / MEQ-GDN-SSMDT-BIAS-PROBE-1 tests the overturned scalar +0.5 ssm_dt.bias edit locally at zero training cost; K3 declines Colab self-rewriting sessions."
      ]
    },
    {
      "id": "intake-3881",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md",
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 files INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1 (cross-layer byte screen) and COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1 (opt-in logit-distillation arm inside existing 1-2 G4-h smoke)."
      ]
    },
    {
      "id": "intake-3882",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1 adopts fired-item counterfactual deltas + null-calibrated futility stop; K2 declines P_adm>=0.9 (6/11 null false admissions); M5 monitors prefix-replay."
      ]
    },
    {
      "id": "intake-3883",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M5 watches ymeng3/assay for code and license release (HEAD 40679631 contains README only)."
      ]
    },
    {
      "id": "intake-3884",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1 incorporates Auto-KForge capability/correctness/shape-coverage audit without launching retired autonomous loops."
      ]
    },
    {
      "id": "intake-3885",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1 incorporates AMMO last-mile matched-baseline and end-to-end serving witness checks."
      ]
    },
    {
      "id": "intake-3886",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4 prohibits copying CC BY-NC 4.0 amazon-science/ammo code while P4 independently adapts its NVIDIA/vLLM deployment-validation concepts."
      ]
    },
    {
      "id": "intake-3887",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 retains 0%/100% dynamic filtering and per-stage regression tables for future unblocked RL; K5 declines multi-node H100 Cascade RL replication."
      ]
    },
    {
      "id": "intake-3888",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 retains Nemotron-Cascade project page as release-inventory context (no Code RL dataset or license disclosed in fetched text)."
      ]
    },
    {
      "id": "intake-3889",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 declines Qwen-SVG / CodeAudio: zero quantitative metrics/baselines, unnamed generator, no code/weights; local voice lane uses neural codecs."
      ]
    },
    {
      "id": "intake-3890",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M5 re-checks QwenLM/Qwen-SVG only if LICENSE, code, or weights appear with quantitative benchmarks (HEAD bb976b0 is README+PDF only)."
      ]
    },
    {
      "id": "intake-3891",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 records Activation Contexts gradient refinement next to Attention Matching pending AM-PORT-4 KEEP; K4 declines compaction A/B arm (input embeddings stall near 20%)."
      ]
    },
    {
      "id": "intake-3892",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 retains quarantined stage1-unverified @DamiBenveniste tile diagram as textbook background only (zero measurements, zero citations in plan)."
      ]
    },
    {
      "id": "intake-3893",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2 retains quarantined stage1-unverified @vinrambone n=8 custom-harness thread as non-citable operator context (zero inline numbers cited; P7 grounds UFH14-TOOLS-1 sizing in intake-3903/3348)."
      ]
    },
    {
      "id": "intake-3894",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/stack-lifecycle-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1 fixes st_ctime_ns stat-cache gap and adds --base control-row diff; M4 monitors soft exit-bias; K3 declines weight-baked edits and base-free heuristic gate."
      ]
    },
    {
      "id": "intake-3895",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / KPF-42-PREFILL-DENSE-SHARE-1 measures MI210 multi-row prefill dense-fallback share on KPF-42 shapes; K1 declines cherry-picking RDNA3/4 PR #33992."
      ]
    },
    {
      "id": "intake-3896",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 records INTERNAL-OPS-RESYNC-1 (#33000+#33600 ahead of MappedHost GET_ROWS) for the next upstream llama.cpp rebase."
      ]
    },
    {
      "id": "intake-3897",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 records PLE-PINNED-RESYNC-GUARD preventing #33976 from moving MappedHost LLAMA_PLE_PINNED gather to CPU at next resync; K1 declines RAM PLE cache port."
      ]
    },
    {
      "id": "intake-3898",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1 screens cross-layer pre-RoPE consensus vs equal-byte PHOTON on saved Qwen captures; M4 gates any runtime reader."
      ]
    },
    {
      "id": "intake-3899",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 keeps Transformer-FSQ multi-billion-token recovery training monitor-only (linked repo intake-3906 is empty; P5 tests equal-byte latent sharing offline first)."
      ]
    },
    {
      "id": "intake-3900",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1 implements HGCA synchronous split-attention merge & bandwidth control; M4 gates any experimental heterogeneous runtime port."
      ]
    },
    {
      "id": "intake-3901",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1 ports RRSI fail-closed A/A noise-floor margin and best-ever score ratchet; M5 monitors proposer-side rules."
      ]
    },
    {
      "id": "intake-3902",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 adds null-simulated A/A false-admission calibration; K2 declines SSR racing (near-vacuous 0.82 bound); M5 monitors protected-parent halving."
      ]
    },
    {
      "id": "intake-3903",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / UFH14-TOOLS-AA-POWER-GATE-1 wires empirical A/A discordance + exact McNemar power gating into ufh14_tools1_ab_driver.py; K2 declines copying vLLM 2-6 pp constants."
      ]
    },
    {
      "id": "intake-3904",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1 freezes numeric tolerance contracts and blocks 1.0 failure-floor speedup inflation exposed by precision-search-kernelbench."
      ]
    },
    {
      "id": "intake-3905",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1 reuses Apache-2.0 BellowsKV fit.py complex per-band pre-RoPE regression; K4 declines porting Triton/FlashMLA runtime now."
      ]
    },
    {
      "id": "intake-3906",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4 declines ASzecsenyi/transformer-fsq (confirmed empty repository at HEAD: 0 commits, no code, no license); M1 logs reimplementation cost."
      ]
    },
    {
      "id": "intake-3907",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1 adopts >=5 seeded/edge-case inputs, strict fast_p denominator, and stream/mutation canaries from MIT KernelBench."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Ensure MI210 QSA greedy repeatability, measure two-token W32X & KPF-42 prefill ceilings, and eliminate redundant CPU asymmetric-KV QSA mask builds without mutating frozen v12 fdfabc802.",
      "implementation_ref": "epyc-llama@fdfabc802: ggml/src/ggml-cuda/top-k.cu:549,573, qsa-sparse-w32x.cuh:16,229, fattn-vec-kvrows-plan.h, ggml/src/ggml-cpu/ggml-cpu.c:4531",
      "gap": "MI210 decode top-k writes cells in atomicAdd race order (untested at >=32k), CPU QSA mask elision skips asymmetric q8_0/q4_0 KV despite sparse FA accepting it, and KPF-42 multi-row prefill dense fallback is unprofiled.",
      "operational_change": "File bounded MI210 repeatability + pair-overlap probe (QSA-TOPK-ORDER-REPEAT-1), CPU asymmetric-KV elision fix (CPU-QSA-ELIDE-ASYM-1), and KPF-42 prefill dense-share profile (KPF-42-PREFILL-DENSE-SHARE-1).",
      "benefit_direction": "positive (determinism + CPU prefill/decode efficiency + bounded MFMA go/no-go)",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Non-inference CPU elision runs immediately on experimental branch; MI210 probes run on reserved GPU slice on v12/s1-v13-unified without modifying production binaries.",
      "closure_basis": "Filed three bounded tasks covering every confirmed local QSA/kv_rows gap; deferred upstream resync guards to M2."
    },
    "P2": {
      "project_objective": "Close live null false-admission gap in EVL-14 admission gate (skill_efficacy_paired_ab.py) and isolate fired-item edit effects.",
      "implementation_ref": "epyc-orchestrator@963f0f3c: scripts/autopilot/skill_efficacy_paired_ab.py:323-372 & scripts/autopilot/paired_stats.py",
      "gap": "Any strictly positive target delta currently passes admission (target_gain_within_aa_noise_floor is warning-only, require_confirmation defaults False, no best-ever ratchet), giving up to ~45% unconfirmed null admission, and unfired items dilute paired deltas.",
      "operational_change": "Enforce fail-closed McNemar/noise-floor target threshold, mandatory live confirmation/floor, best-ever partition ratchet, per-item fired bit + null-simulated futility stop, and A/A simulation unit tests.",
      "benefit_direction": "positive (eliminates high false-admission noise and cumulative <=tau drift)",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Pure non-inference Python + pytest + ruff on epyc-orchestrator; immediate dispatchable with zero GPU contention.",
      "closure_basis": "Filed EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1; rejected uncalibrated ASSAY P_adm>=0.9 and SSR racing in K2."
    },
    "P3": {
      "project_objective": "Close launch-time GGUF stat-cache tamper bypass and detect upstream control-boundary token-row edits.",
      "implementation_ref": "epyc-orchestrator@963f0f3c: src/registry/artifact_integrity.py:10-13; epyc-root@c887004: scripts/utils/gguf_security_gate.py",
      "gap": "artifact_integrity.py stat fingerprint (size, mtime_ns, inode) omits st_ctime_ns, so an in-place same-size 2-byte Q6_K scale patch with restored mtime skips re-hashing; gguf_security_gate --base diffs templates but not control/role weight rows.",
      "operational_change": "Add st_ctime_ns to artifact_integrity.py fingerprint with restored-mtime tamper test, and add clean stdlib+numpy control/role row diff to gguf_security_gate.py --base (zero AGPL copy).",
      "benefit_direction": "positive (closes verified supply-chain tamper vector with near-zero launch cost)",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Pure non-inference Python + pytest + ruff; dispatch-stack-lifecycle-program hold is launch_only:true so explicit owning-session execution is permitted.",
      "closure_basis": "Filed SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1; declined weight-baked edits and base-free heuristic gates in K3."
    },
    "P4": {
      "project_objective": "Prevent tolerance/precision gaming, missing matched-baseline witnesses, and 1.0-floored speedup inflation in AKX kernel receipts.",
      "implementation_ref": "epyc-root@c887004: handoffs/active/autokernel-akx-program.md:21-60 & scripts/kernel/champion.py",
      "gap": "Retained AKX receipts and canaries need frozen pre-selection precision/tolerance/shape-coverage witnesses, >=5 seeded + adversarial edge/mutation inputs, strict fast_p denominators, and matched-precision BOUND-AUDIT flags.",
      "operational_change": "Audit retained AKX receipts offline and harden contract/canary fixtures across gfx90a and Zen 5 without lifting op-ak-hold or copying CC BY-NC ammo code.",
      "benefit_direction": "positive (eliminates silent precision/tolerance confounding in kernel promotion)",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Pure offline non-inference audit & fixture tests; op-ak-hold stays intact (zero autonomous loop launch).",
      "closure_basis": "Filed AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1."
    },
    "P5": {
      "project_objective": "Screen cross-layer consensus KV compression & synchronous GPU/CPU split attention offline at equal physical bytes, and equip the existing 1-2 G4-h PHOTON smoke with an opt-in logit-distillation arm.",
      "implementation_ref": "epyc-root@c887004: handoffs/active/long-context-program.md & colab-training-program.md:46-53 (live PHOTON C0-C3 E2E proof EIR@5d61facb9)",
      "gap": "Cross-layer sharing across hybrid GDN-separated global attention layers is unscreened at equal physical bytes against live PHOTON, Zen 5/MI210 split-attention latency slack is unmodeled, and the existing 1-2 G4-h PHOTON smoke lacks a frozen-model logit-distillation comparison arm.",
      "operational_change": "File offline zero-training screen INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1 and zero-extra-budget prep COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1.",
      "benefit_direction": "positive (decides cross-layer sharing and split-attention feasibility at zero GPU/Colab training cost)",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Pure offline non-inference scripts/tests on saved captures and Colab prep packaging; zero new Colab training jobs added.",
      "closure_basis": "Filed INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1 and COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1; kept runtime ports and full FSQ training behind M1/M4."
    },
    "P6": {
      "project_objective": "Cheaply test whether intake-3880's overturned scalar ssm_dt.bias +0.5 edit improves local Qwen GDN truncation/reasoning without spending Colab GPU-hours on self-rewriting.",
      "implementation_ref": "epyc-root@c887004: handoffs/active/model-evaluation-queue.md (Qwen3.8-27B & Qwen4-35B-A3B GGUFs)",
      "gap": "Existing eval traces have not been audited for length-truncation/looping share, and scalar ssm_dt.bias +0.5 transfer from Qwen3.5-27B to Qwen3.8-27B/Qwen4-35B-A3B is untested.",
      "operational_change": "Run Stage-0 offline trace truncation count (<5% -> stop), followed only if >=5% by a copied-GGUF >=400-item paired McNemar + recall + MTP/DFlash2 probe.",
      "benefit_direction": "positive (captures largest verified effect from 2611.21885v3 at zero training cost with strict Stage-0 stop)",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Stage 0 is pure offline trace counting; Stage 1 runs only if Stage 0 >=5% on a copied non-production GGUF on reserved MI210 slice.",
      "closure_basis": "Filed MEQ-GDN-SSMDT-BIAS-PROBE-1; declined 24+ GPU-h Colab self-rewriting in K3."
    },
    "P7": {
      "project_objective": "Ensure open UFH14-TOOLS-1 tool-surface A/B runs enforce empirical A/A discordance calibration and exact McNemar power sufficiency.",
      "implementation_ref": "epyc-inference-research@07aed213a: scripts/benchmark/ufh14_tools1_ab_driver.py; epyc-root@c887004: handoffs/active/harness-program.md:390,721-726",
      "gap": "ufh14_tools1_ab_driver.py does not yet measure empirical A/A per-task discordance or block underpowered GO/DROP verdicts, risking noisy conclusions on small samples.",
      "operational_change": "Wire >=2-run A/A discordance measurement and exact McNemar power gating (80% power, alpha=0.05) into ufh14_tools1_ab_driver.py.",
      "benefit_direction": "positive (eliminates underpowered tool-surface verdicts without citing quarantined inline numbers)",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Pure non-inference Python + pytest + ruff on epyc-inference-research; zero GPU needed.",
      "closure_basis": "Filed UFH14-TOOLS-AA-POWER-GATE-1; declined anecdotal bash-only arm from quarantined intake-3893 in K2."
    },
    "M1": {
      "project_objective": "Retain grounded M1 posture without premature backlog bloat.",
      "implementation_ref": "epyc-root@c887004: handoffs/active/colab-training-program.md:29-56",
      "gap": "Evaluated against current EPYC stack (epyc-root@c887004: handoffs/active/colab-training-program.md:29-56); no immediate executable task beyond filed P1-P7 clears ROI or feasibility gates.",
      "operational_change": "INF-89 Colab governance: ZERO new Colab training jobs added. Keep Async Attention (3877, 266.5B adapted tokens on 128 B200s), Nemotron-Cascade RL (3887/3888, multi-node H100; reuse 0%/100% dynamic filtering + per-stage regression table only if own-harness RL unblocks), and Transformer-FSQ (3899/3906, linked repo empty, billions-token recovery) monitor-only; Qwen4 own-harness RL stays BLOCKED (-8.00 pp).",
      "benefit_direction": "neutral (avoids wasted compute/porting while preserving falsifiable triggers)",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Durable prose only; zero active checkboxes or Colab spend until explicit trigger fires.",
      "closure_basis": "No affordable single-GPU Colab training candidate cleared screening; P5 reuses the existing approved 1-2 G4-h PHOTON smoke and P6 tests self-rewriting's scalar bias edit locally with zero training."
    },
    "M2": {
      "project_objective": "Retain grounded M2 posture without premature backlog bloat.",
      "implementation_ref": "epyc-llama@fdfabc802: ggml/src/ggml-cuda/ggml-cuda.cu & qsa-sparse.cu",
      "gap": "Evaluated against current EPYC stack (epyc-llama@fdfabc802: ggml/src/ggml-cuda/ggml-cuda.cu & qsa-sparse.cu); no immediate executable task beyond filed P1-P7 clears ROI or feasibility gates.",
      "operational_change": "Upstream llama.cpp resync guards (trigger ONLY at next rebase past d521ac5/c1d3746): (a) QSA-SRC5-RESYNC-GUARD preventing src[5] row-list vs top_k dense-FA fallthrough (3875); (b) INTERNAL-OPS-RESYNC-1 taking #33000+#33600 together ahead of MappedHost GET_ROWS (3896); (c) PLE-PINNED-RESYNC-GUARD excluding MappedHost buffers from #33976's use_direct_ple check so LLAMA_PLE_PINNED stays on GPU (3897); and (d) re-check GGML_HIP_QSA_SPARSE_MIN_RATIO at {2,4,8} for n_kv=4k..16k at next QSA bench (3875).",
      "benefit_direction": "neutral (avoids wasted compute/porting while preserving falsifiable triggers)",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Durable prose only; zero active checkboxes or Colab spend until explicit trigger fires.",
      "closure_basis": "Dormant resync invariants: zero action needed while champion remains on v12 fdfabc802; fires automatically at the next upstream llama.cpp rebase."
    },
    "M3": {
      "project_objective": "Retain grounded M3 posture without premature backlog bloat.",
      "implementation_ref": "epyc-root@c887004: handoffs/active/speculative-decoding.md (M3 parity gate)",
      "gap": "Evaluated against current EPYC stack (epyc-root@c887004: handoffs/active/speculative-decoding.md (M3 parity gate)); no immediate executable task beyond filed P1-P7 clears ROI or feasibility gates.",
      "operational_change": "Looped-LM sidecar monitor under speculative-decoding.md M3: note rapid-mlx/Adaptive-Looped-Qwen4-35B-A3B (3879, commit_p1 1.00x KV cuts estimated fixed T=3 port to ~2-4 eng-days; intake-2547 re-encounter), but default adaptive gets 38/60 vs 37/60 stock on LiveCodeBench, AIME 8k gain is not significant (p~0.21), BigCodeBench-Hard drops 3 tasks, and speed/drafter compatibility are undisclosed. Keep parked until statistically significant held-out lift, speed, and MTP compatibility are evidenced.",
      "benefit_direction": "neutral (avoids wasted compute/porting while preserving falsifiable triggers)",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Durable prose only; zero active checkboxes or Colab spend until explicit trigger fires.",
      "closure_basis": "Cheaper 1.00x KV geometry lowers port estimate, but observed adaptive quality does not meet the M3 admission threshold."
    },
    "M4": {
      "project_objective": "Retain grounded M4 posture without premature backlog bloat.",
      "implementation_ref": "epyc-root@c887004: handoffs/active/long-context-program.md & context-and-token-economy.md",
      "gap": "Evaluated against current EPYC stack (epyc-root@c887004: handoffs/active/long-context-program.md & context-and-token-economy.md); no immediate executable task beyond filed P1-P7 clears ROI or feasibility gates.",
      "operational_change": "Long-context & budget monitors (unfired triggers only): (a) Activation Contexts (3891, gradient refinement over AM non-uniform fit 81.5 vs 75.3 LongHealth — revisit ONLY after AM-PORT-4 returns KEEP); (b) Lexotomy soft exit-bias vs ORCHESTRATOR_QWEN4_REASONING_BUDGET with Think-OFF arm (3894 — revisit ONLY if budget truncation demonstrably costs accuracy); (c) HGCA experimental HIP/AVX-512 heterogeneous attention port (3900 — trigger ONLY when per-request KV+weights exceeds 64 GiB HBM or H2D copy-back exceeds TPOT target); (d) BellowsKV/FSQ serving reader (3898/3905 — trigger ONLY if offline matched-byte screen clears >=30% KL win).",
      "benefit_direction": "neutral (avoids wasted compute/porting while preserving falsifiable triggers)",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Durable prose only; zero active checkboxes or Colab spend until explicit trigger fires.",
      "closure_basis": "Each broader runtime/serving port sits behind an explicit observable bottleneck or prerequisite gate; no immediate runtime task is warranted."
    },
    "M5": {
      "project_objective": "Retain grounded M5 posture without premature backlog bloat.",
      "implementation_ref": "epyc-root@c887004: handoffs/active/eval-tower-program.md & harness-program.md",
      "gap": "Evaluated against current EPYC stack (epyc-root@c887004: handoffs/active/eval-tower-program.md & harness-program.md); no immediate executable task beyond filed P1-P7 clears ROI or feasibility gates.",
      "operational_change": "Harness-evolution & repository monitors: (a) ymeng3/assay (3883, README-only — watch for code + license); (b) ASSAY prefix-replay branching (3882 — requires restorable environment snapshots); (c) RRSI proposer rules & protected-parent successive halving (3901/3902 — trigger ONLY if a multi-candidate harness evolution loop is unparked); (d) QwenLM/Qwen-SVG (3890, README+PDF only — revisit ONLY if code/weights/license + quantitative evals appear).",
      "benefit_direction": "neutral (avoids wasted compute/porting while preserving falsifiable triggers)",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Durable prose only; zero active checkboxes or Colab spend until explicit trigger fires.",
      "closure_basis": "No multi-candidate evolution loop or restorable prefix-replay runtime is queued, and both watched repos lack runnable code and licenses."
    },
    "K1": {
      "project_objective": "Retain grounded K1 posture without premature backlog bloat.",
      "implementation_ref": "epyc-llama@fdfabc802: ggml/src/ggml-cuda/fattn-tile.cuh & fattn-mma-f16.cuh",
      "gap": "Evaluated against current EPYC stack (epyc-llama@fdfabc802: ggml/src/ggml-cuda/fattn-tile.cuh & fattn-mma-f16.cuh); no immediate executable task beyond filed P1-P7 clears ROI or feasibility gates.",
      "operational_change": "Declined / knowledge-only kernel items: do not port Weave (3874, EP8/EP16 MoE-layer-only, 1.08x E2E SM90, no EP locally, gfx90a cannot size VGPRs per wave role); do not port PR #34262 (3876, multiple-of-32 stride affects DKQ=112 only, zero served models on disk use 112); do not cherry-pick PR #33992 (3895, RDNA3/4 WMMA only, 20/20 hunks fail) or PR #33976 RAM PLE cache (3897, LLAMA_PLE_PINNED already within 0.2% of HBM); retain @DamiBenveniste tiles (3892, stage1-unverified) as textbook background only.",
      "benefit_direction": "neutral (avoids wasted compute/porting while preserving falsifiable triggers)",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Durable prose only; zero active checkboxes or Colab spend until explicit trigger fires.",
      "closure_basis": "Each kernel item failed primary-source hardware/shape/overlap checks on MI210 gfx90a or is superseded by shipped LLAMA_PLE_PINNED."
    },
    "K2": {
      "project_objective": "Retain grounded K2 posture without premature backlog bloat.",
      "implementation_ref": "epyc-orchestrator@963f0f3c: scripts/autopilot/skill_efficacy_paired_ab.py",
      "gap": "Evaluated against current EPYC stack (epyc-orchestrator@963f0f3c: scripts/autopilot/skill_efficacy_paired_ab.py); no immediate executable task beyond filed P1-P7 clears ROI or feasibility gates.",
      "operational_change": "Declined statistical & anecdotal harness rules: do not adopt ASSAY P_adm>=0.9 admission (3882, admits 6/11 null edits with no alpha control); do not adopt SSR racing as admission test (3902, near-vacuous 0.82 bound); do not copy vLLM/API 2-6 pp randomness figures into local thresholds (3903); do not file a bash-only arm from quarantined stage1-unverified @vinrambone thread (3893, zero inline numbers cited; repair intake-3348 char-split reported_results in index hygiene).",
      "benefit_direction": "neutral (avoids wasted compute/porting while preserving falsifiable triggers)",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Durable prose only; zero active checkboxes or Colab spend until explicit trigger fires.",
      "closure_basis": "Uncalibrated rules inflate false admissions and quarantined small-sample inline threads cannot justify live arms under the unverified contract."
    },
    "K3": {
      "project_objective": "Retain grounded K3 posture without premature backlog bloat.",
      "implementation_ref": "epyc-orchestrator@963f0f3c: src/registry/artifact_integrity.py",
      "gap": "Evaluated against current EPYC stack (epyc-orchestrator@963f0f3c: src/registry/artifact_integrity.py); no immediate executable task beyond filed P1-P7 clears ROI or feasibility gates.",
      "operational_change": "Declined weight-modification & Colab self-rewrite proposals: do not bake control-token row edits into production GGUFs or adopt OBLITERATUS base-free heuristic auditor as a gate (3878/3894, breaks pins, runtime controls exist, false positives + white-box evasion); do not build HC disagreement routing (3879, no ablation beats fixed depth); do not add max/median corruption scan (3880, redundant with SHA-256) or queue 24+ GPU-h Colab self-rewriting sessions (3880, 2/8 win, retiring 27B base, scalar edit tested locally).",
      "benefit_direction": "neutral (avoids wasted compute/porting while preserving falsifiable triggers)",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Durable prose only; zero active checkboxes or Colab spend until explicit trigger fires.",
      "closure_basis": "Weight-baked patches violate artifact pinning, base-free heuristics are evadable, and Colab self-rewriting is dominated by a zero-training local bias probe."
    },
    "K4": {
      "project_objective": "Retain grounded K4 posture without premature backlog bloat.",
      "implementation_ref": "epyc-root@c887004: handoffs/active/context-and-token-economy.md & long-context-program.md",
      "gap": "Evaluated against current EPYC stack (epyc-root@c887004: handoffs/active/context-and-token-economy.md & long-context-program.md); no immediate executable task beyond filed P1-P7 clears ROI or feasibility gates.",
      "operational_change": "Declined premature ports & incompatible compaction: do not add an Activation Contexts arm to compaction A/B (3891, frozen reader input embeddings stall near 20%, text summary matches solve rate 70.5 vs 69.5); do not port BellowsKV Triton/FlashMLA runtime now (3905, 2-4 eng-wks with no hybrid quality proof); do not copy CC BY-NC 4.0 amazon-science/ammo code (3886); do not depend on empty ASzecsenyi/transformer-fsq repo (3906).",
      "benefit_direction": "neutral (avoids wasted compute/porting while preserving falsifiable triggers)",
      "owner": "handoffs/active/context-and-token-economy.md",
      "execution_conditions": "Durable prose only; zero active checkboxes or Colab spend until explicit trigger fires.",
      "closure_basis": "Premature runtime/compaction ports lack hybrid quality evidence, stall without trained KV writers, or carry non-commercial/empty-repo barriers."
    },
    "K5": {
      "project_objective": "Retain grounded K5 posture without premature backlog bloat.",
      "implementation_ref": "epyc-root@c887004: handoffs/active/colab-training-program.md & speech-and-multimodal.md",
      "gap": "Evaluated against current EPYC stack (epyc-root@c887004: handoffs/active/colab-training-program.md & speech-and-multimodal.md); no immediate executable task beyond filed P1-P7 clears ROI or feasibility gates.",
      "operational_change": "Declined / knowledge-only out-of-scope items: do not replicate Nemotron-Cascade multi-node H100 RL (3887/3888, exceeds single Colab GPU, no total GPU-hours or Code RL dataset disclosed); do not pursue Qwen-SVG / CodeAudio as voice or image serving candidates (3889/3890, zero quantitative benchmarks/baselines, no model/code/weights/license; local voice lane uses neural codecs).",
      "benefit_direction": "neutral (avoids wasted compute/porting while preserving falsifiable triggers)",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Durable prose only; zero active checkboxes or Colab spend until explicit trigger fires.",
      "closure_basis": "Multi-node H100 RL exceeds single-GPU Colab scope and Qwen-SVG ships no runnable artifacts or quantitative metrics."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "SCAN-D11-01",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md",
      "implementation_ref": "epyc-llama@fdfabc802: ggml/src/ggml-cuda/top-k.cu:549,573 & qsa-sparse-w32x.cuh:16,229",
      "mechanism": "Sorted QSA K/V row lists for greedy repeatability & shared adjacent-token query tile list (llama.cpp #33007, intake-3875)",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "On MI210 (v12 fdfabc802 and s1-v13-unified), run 5 identical greedy requests (200 tokens, n_probs=1) on Qwen4-35B-A3B Q8_0 (np=1) at 32k and 130k prompts (fused QSA path logged) to test whether cross-workgroup atomicAdd race ordering in ggml/src/ggml-cuda/top-k.cu:549,573 breaks greedy repeatability; if any diff occurs, sort decode top-k rows by cell and ABBA-gate at <=1% decode cost, and dump 32k/130k top_k indices to measure adjacent-token union ratio (/2051) gating two-token W32X at <=1.6.",
      "disposition": "actionable",
      "ledger_ids": [
        "D11-01"
      ],
      "basis": "Capture 5x greedy logprobs at 32k/130k on MI210 verifying fused QSA engagement (2026-12-07 audit used 2,247 tok below fused threshold). Stop if 5/5 bit-exact; otherwise sort decode top-k cell indices before reduction and verify <=1% ABBA cost. Reuse the same 32k/130k top_k dump to compute median pair union/2051 (<=1.6 gate for filling W32X's 8 unused MFMA columns)."
    },
    {
      "scan_id": "SCAN-D11-02",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md",
      "implementation_ref": "epyc-llama@fdfabc802: ggml/src/ggml-cpu/ggml-cpu.c:4531 & ggml/src/ggml-cpu/ops.cpp:17718-17720",
      "mechanism": "Avoiding O(n_kv) QSA mask rebuild on CPU for asymmetric quantized KV (surfaced during #33007 audit, intake-3875)",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "On an experimental CPU branch off fdfabc802, relax ggml_cpu_qsa_mask_elide_setup (ggml/src/ggml-cpu/ggml-cpu.c:4531) to permit v->type != k->type wherever sparse CPU flash attention (ggml/src/ggml-cpu/ops.cpp:17718-17720) already accepts asymmetric KV (e.g. q8_0 K / q4_0 V), and add a bit-exact q8_0/q4_0 elision unit test avoiding unread O(n_kv) mask materialization per layer.",
      "disposition": "actionable",
      "ledger_ids": [
        "D11-02"
      ],
      "basis": "Inspect ggml_cpu_qsa_mask_elide_setup type equality check against sparse FA type acceptance in ops.cpp:17718-17720; allow matching supported asymmetric pairs (q8_0/q4_0) and add a deterministic unit check proving elided vs materialized outputs are bit-exact."
    },
    {
      "scan_id": "SCAN-D11-03",
      "source_ref": "research/deep-dives/intake-20261211-dec11/w2a-llamacpp-hip-kvrows-ple.md",
      "implementation_ref": "epyc-llama@fdfabc802: ggml/src/ggml-cuda/fattn-vec-kvrows-plan.h & fattn-mma-f16.cuh",
      "mechanism": "Unified-KV multi-row prefill dense-fallback share check on gfx90a (from #33992 audit, intake-3895)",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "Under KPF-42 on MI210 v12 (Qwen3.8-27B Q8_0, q8_0 KV, unified, np=4, 4x16k and 4x80k with 1-3 parked neighbours), capture one GGML_CUDA_FA_ROWS_TRACE=1 pass and one rocprofv3 pass reporting the prefill kernel-time share of FLASH_ATTN_EXT nodes forced dense by the r7 parity rule; close if <3%, else file a compile-time CDNA2 MFMA kv_rows prefill arm.",
      "disposition": "actionable",
      "ledger_ids": [
        "D11-03"
      ],
      "basis": "Single-row decode and GQA verify already use in-place kv_rows (gather share 0.13%). Multi-row prefill is the only regime falling back to dense scan; profile exact prefill share before writing any CDNA2 MFMA kv_rows kernel."
    },
    {
      "scan_id": "SCAN-D11-04",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md, research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md",
      "implementation_ref": "epyc-orchestrator@963f0f3c: scripts/autopilot/skill_efficacy_paired_ab.py:323-372 & scripts/autopilot/paired_stats.py",
      "mechanism": "Noise-floor fail-closed admission, best-ever score ratchet (RRSI intake-3901), fired-item paired counterfactual deltas + calibrated futility stop (ASSAY intake-3882)",
      "consumer": "handoffs/active/eval-tower-program.md",
      "application": "Harden scripts/autopilot/skill_efficacy_paired_ab.py (@963f0f3c) to close its live null false-admission gap: (1) require paired exact McNemar (paired_stats.mcnemar_from_vectors) or target_delta > measured aa_noise_floor (fail-closed, not warning-only) and fail closed when aa_noise_floor or confirmation is absent in live admission mode; (2) add a best-ever score ratchet across sequential admissions preventing cumulative <=tau drift; (3) record per-item artifact activation (fired bit) reporting fired-item paired deltas plus a null-simulated futility early stop; and (4) add an A/A null-simulation unit test verifying false-admission rate <= alpha.",
      "disposition": "actionable",
      "ledger_ids": [
        "D11-04"
      ],
      "basis": "Today target_gain_within_aa_noise_floor is warning-only and require_confirmation/aa_noise_floor default off, allowing up to ~45% unconfirmed / ~20% confirmed null admission. Enforce fail-closed target significance/noise-floor margin, add best-ever partition ratchet (RRSI), track per-item activation (ASSAY fired-state counterfactuals without adopting ASSAY's uncalibrated P_adm>=0.9 or SSR's vacuous 0.82 bound), and verify false-admission via A/A simulation."
    },
    {
      "scan_id": "SCAN-D11-05",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d03-lexotomy-obliteratus.md",
      "implementation_ref": "epyc-orchestrator@963f0f3c: src/registry/artifact_integrity.py:10-13; epyc-root@c887004: scripts/utils/gguf_security_gate.py",
      "mechanism": "In-place 2-byte Q6_K control-token row scaling tamper detection (Control-Boundary Lexotomy paper.tex, intake-3894)",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "Harden GGUF supply-chain integrity against 2-byte in-place Q6_K control-boundary tampering: (1) add st_ctime_ns to the stat fingerprint in epyc-orchestrator src/registry/artifact_integrity.py (with a unit test patching 2 bytes in-place and restoring mtime via os.utime to prove re-hash catches tampering); and (2) extend epyc-root scripts/utils/gguf_security_gate.py --base (clean stdlib+numpy reimplementation, zero AGPL code copied) to diff control/role token rows of output.weight and token_embd.weight against a trusted base GGUF.",
      "disposition": "actionable",
      "ledger_ids": [
        "D11-05"
      ],
      "basis": "Close the verified stat-cache gap (size, mtime_ns, inode ignores st_ctime_ns, so in-place 2-byte patch + mtime restore skips re-hash) and extend Rule 7 (--base diff) in gguf_security_gate.py to compare control/role rows (<think>, </think>, role/tool boundaries) of output.weight and token_embd.weight against a base GGUF without adopting base-free heuristics or AGPL code."
    },
    {
      "scan_id": "SCAN-D11-06",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d06-autokforge-and-ammo.md, research/deep-dives/intake-20261211-dec11/w2d-precision-search-kernelbench.md, research/deep-dives/intake-20261211-dec11/w3b-kernelbench-repo.md",
      "implementation_ref": "epyc-root@c887004: handoffs/active/autokernel-akx-program.md:21-60 & scripts/kernel/champion.py",
      "mechanism": "Pre-frozen precision/tolerance/shape-coverage contract, strict fast_p denominator, and adversarial edge-case canaries (intake-3884, 3885, 3904, 3907)",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "Run an offline contract audit of retained AKX receipts and extend CPU/HIP canary fixtures (keeping op-ak-hold intact, zero autonomous loop launch, zero CC BY-NC ammo code copied): freeze reference, numeric class, tolerance, and >=5 seeded plus edge-case inputs (near-zero, cancellation, extremes, tails, precision mutants, stream/input-mutation checks) by hash before selection; bind matched-baseline precision, byte/residency disclosure, attempted-variant failure counts, and strict fast_p denominator (no 1.0 failure floor) into receipts; keep BOUND-AUDIT/AKX-SOLSCORE descriptive-only and flag precision/workload shifts across served gfx90a and Zen 5 shapes.",
      "disposition": "actionable",
      "ledger_ids": [
        "D11-06"
      ],
      "basis": "Combine Auto-KForge capability/correctness/coverage (3884), AMMO last-mile serving gap concepts (3885/3886, concepts only due to CC BY-NC 4.0), precision-search-kernelbench tolerance-gaming exposure (3904), and KernelBench v0.1+ MIT harness gaps (3907, gfx90a excluded from allowlist) into a single offline AKX receipt-schema and edge-canary hardening pass."
    },
    {
      "scan_id": "SCAN-D11-07",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d02-async-attn-and-piedpiperkv.md, research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md, research/deep-dives/intake-20261211-dec11/w3a-bellowskv-fsq-repos.md",
      "implementation_ref": "epyc-root@c887004: handoffs/active/long-context-program.md & colab-training-program.md:52-53 (live PHOTON C0-C3 capture kit)",
      "mechanism": "Synchronous GPU/CPU split-attention latency/accuracy control (HGCA intake-3900 / Async Attention intake-3877) + pre-RoPE cross-layer consensus byte screen (PiedPiperKV intake-3881 / BellowsKV intake-3898, 3905)",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Run two zero-training offline screens on existing saved Qwen3.8-27B/Qwen4 Q/K/V captures: (1) HGCA/Async-Attention synchronous split GPU/CPU attention merge + per-head sparse selection error and a Zen 5 DDR5-5600 (539 GB/s) + 2x MI210 PCIe latency-budget model checking whether host sparse search fits 1-token slack without retraining; and (2) cross-layer consensus byte screen using Apache-2.0 BellowsKV fit.py complex per-band pre-RoPE regression (rotary dims only, explicit q_norm/k_norm placement, GDN layers exact) vs per-layer maps and PHOTON C0/C1/C2/C3 at equal physical bytes (incl. maps/scales) on held-out causal suffixes; advance only at >=30% held-out output-KL reduction vs equal-byte PHOTON on >=12/16 attention layers, else DROP.",
      "disposition": "actionable",
      "ledger_ids": [
        "D11-07"
      ],
      "basis": "Reuse existing saved 32K Qwen3.8-27B full-attention captures (zero new GPU runs, zero Colab spend). Separate architectural retraining (Async Attention 266.5B tokens) from synchronous split-attention scheduling (HGCA), and isolate whether cross-layer consensus beats our already-live PHOTON C0-C3 path at matched physical bytes on hybrid global-attention layers separated by GDN."
    },
    {
      "scan_id": "SCAN-D11-08",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d02-async-attn-and-piedpiperkv.md, research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md",
      "implementation_ref": "epyc-root@c887004: handoffs/active/colab-training-program.md:46-53 (COLAB-PHOTON-KV-COMPRESSOR-27B-1, EIR@5d61facb9)",
      "mechanism": "Frozen-model logit-distillation healing objective transferred to existing PHOTON compressor smoke (PiedPiperKV intake-3881)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "Prepare an opt-in frozen-model logit-distillation loss arm (PiedPiperKV healing objective) inside the existing COLAB-PHOTON-KV-COMPRESSOR-27B-1 1-2 G4-h smoke package (zero extra Colab jobs or GPU-hours added; preserves 24h checkpoint/resume, C0/C3 + full-KV controls, actual-byte accounting incl. maps/scales/scratch, multi-doc/generated-answer/nontermination denominators, and 20-step OOM/time stop rule); keep full training held for Qwen4-27B and full FSQ training monitor-only.",
      "disposition": "actionable",
      "ledger_ids": [
        "D11-08"
      ],
      "basis": "Local PHOTON C3 E2E plumbing on MI210 already passed (EIR@5d61facb9). Adding an opt-in logit-distillation objective tests PiedPiperKV's healing insight directly on our already-wired PHOTON runtime inside the approved 1-2 G4-h smoke without adding a new Colab job or incompatible cross-layer runtime."
    },
    {
      "scan_id": "SCAN-D11-09",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d04-looped-qwen4-and-self-rewrite.md",
      "implementation_ref": "epyc-root@c887004: handoffs/active/model-evaluation-queue.md (Qwen3.8-27B / Qwen4-35B-A3B GDN GGUFs)",
      "mechanism": "Scalar +0.5 ssm_dt.bias edit on linear-attention (GDN) layers discovered by overturning intake-3880 (2611.21885v3)",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "Run a two-stage zero-training GDN time-step-bias probe testing intake-3880's overturned winning edit locally (skipping Colab self-rewriting): Stage 0 (offline, 0 GPU) counts length-truncated and looping answers in existing Qwen3.8-27B and Qwen4-35B-A3B traces and stops immediately if <5%; Stage 1 (only if >=5%) patches a copied GGUF (ssm_dt.bias +0.5 across the 48 or 30 F32 GDN tensors, production pins untouched) and runs >=400 paired math/code items (N/2 checkpoint) + stock rerun arm + long-context recall + DFlash2/MTP acceptance, adopting only at exact McNemar p<0.05 with zero recall/acceptance loss.",
      "disposition": "actionable",
      "ledger_ids": [
        "D11-09"
      ],
      "basis": "d04 overturned intake-3880's hidden-state-contrast headline: the 57.2%->63.8% win came from adding +0.5 to scalar ssm_dt.bias across all 48 linear-attention layers. Gate cheaply with Stage-0 offline trace audit (<5% truncation/looping -> immediate stop) before spending any MI210 inference on a copied GGUF."
    },
    {
      "scan_id": "SCAN-D11-10",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md, research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md",
      "implementation_ref": "epyc-inference-research@07aed213a: scripts/benchmark/ufh14_tools1_ab_driver.py; epyc-root@c887004: handoffs/active/harness-program.md:390,721-726",
      "mechanism": "Empirical A/A per-task discordance measurement & exact McNemar sample-size power gate (intake-3903, intake-3348)",
      "consumer": "handoffs/active/harness-program.md",
      "application": "Extend epyc-inference-research scripts/benchmark/ufh14_tools1_ab_driver.py (pre-gate to open UFH14-TOOLS-1 live A/B) to measure empirical per-task discordance d from >=2 identical-arm A/A reruns and enforce exact McNemar sample-size sufficiency (80% power, alpha=0.05; e.g. n>=80 for 10 pp or n>=340 for 5 pp at d=0.10) before emitting any GO/DROP verdict, preventing underpowered small-sample tool-surface claims.",
      "disposition": "actionable",
      "ledger_ids": [
        "D11-10"
      ],
      "basis": "HARNESS-QWEN4-PROPERTY-ARMS-1 already closed today (<=20 pp, 100% tool validity), and UFH14-TOOLS-1 already has ufh14_tools1_ab_driver.py landed. Grounded in intake-3903 (2.2-6.0 pp run-to-run spread) and intake-3348 (Freehand), wire an A/A discordance estimator + exact McNemar power floor directly into the existing A/B driver (reusing paired_stats logic, zero numbers cited from quarantined intake-3893)."
    },
    {
      "scan_id": "SCAN-D11-11",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d02-async-attn-and-piedpiperkv.md, research/deep-dives/intake-20261211-dec11/d07-nemotron-cascade-and-activation-contexts.md, research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md, research/deep-dives/intake-20261211-dec11/w3a-bellowskv-fsq-repos.md",
      "implementation_ref": "epyc-root@c887004: handoffs/active/colab-training-program.md:29-56",
      "mechanism": "INF-89 Colab governance: ZERO new Colab training jobs added. Keep Async Attention (3877, 266.5B adapted tokens on 128 B200s), Nemotron-Casca",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "INF-89 Colab governance: ZERO new Colab training jobs added. Keep Async Attention (3877, 266.5B adapted tokens on 128 B200s), Nemotron-Cascade RL (3887/3888, multi-node H100; reuse 0%/100% dynamic filtering + per-stage regression table only if own-harness RL unblocks), and Transformer-FSQ (3899/3906, linked repo empty, billions-token recovery) monitor-only; Qwen4 own-harness RL stays BLOCKED (-8.00 pp).",
      "disposition": "context-only",
      "ledger_ids": [
        "D11-11"
      ],
      "basis": "No affordable single-GPU Colab training candidate cleared screening; P5 reuses the existing approved 1-2 G4-h PHOTON smoke and P6 tests self-rewriting's scalar bias edit locally with zero training."
    },
    {
      "scan_id": "SCAN-D11-12",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md, research/deep-dives/intake-20261211-dec11/w2a-llamacpp-hip-kvrows-ple.md",
      "implementation_ref": "epyc-llama@fdfabc802: ggml/src/ggml-cuda/ggml-cuda.cu & qsa-sparse.cu",
      "mechanism": "Upstream llama.cpp resync guards (trigger ONLY at next rebase past d521ac5/c1d3746): (a) QSA-SRC5-RESYNC-GUARD preventing src[5] row-list vs",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Upstream llama.cpp resync guards (trigger ONLY at next rebase past d521ac5/c1d3746): (a) QSA-SRC5-RESYNC-GUARD preventing src[5] row-list vs top_k dense-FA fallthrough (3875); (b) INTERNAL-OPS-RESYNC-1 taking #33000+#33600 together ahead of MappedHost GET_ROWS (3896); (c) PLE-PINNED-RESYNC-GUARD excluding MappedHost buffers from #33976's use_direct_ple check so LLAMA_PLE_PINNED stays on GPU (3897); and (d) re-check GGML_HIP_QSA_SPARSE_MIN_RATIO at {2,4,8} for n_kv=4k..16k at next QSA bench (3875).",
      "disposition": "context-only",
      "ledger_ids": [
        "D11-12"
      ],
      "basis": "Dormant resync invariants: zero action needed while champion remains on v12 fdfabc802; fires automatically at the next upstream llama.cpp rebase."
    },
    {
      "scan_id": "SCAN-D11-13",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d04-looped-qwen4-and-self-rewrite.md",
      "implementation_ref": "epyc-root@c887004: handoffs/active/speculative-decoding.md (M3 parity gate)",
      "mechanism": "Looped-LM sidecar monitor under speculative-decoding.md M3: note rapid-mlx/Adaptive-Looped-Qwen4-35B-A3B (3879, commit_p1 1.00x KV cuts esti",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Looped-LM sidecar monitor under speculative-decoding.md M3: note rapid-mlx/Adaptive-Looped-Qwen4-35B-A3B (3879, commit_p1 1.00x KV cuts estimated fixed T=3 port to ~2-4 eng-days; intake-2547 re-encounter), but default adaptive gets 38/60 vs 37/60 stock on LiveCodeBench, AIME 8k gain is not significant (p~0.21), BigCodeBench-Hard drops 3 tasks, and speed/drafter compatibility are undisclosed. Keep parked until statistically significant held-out lift, speed, and MTP compatibility are evidenced.",
      "disposition": "context-only",
      "ledger_ids": [
        "D11-13"
      ],
      "basis": "Cheaper 1.00x KV geometry lowers port estimate, but observed adaptive quality does not meet the M3 admission threshold."
    },
    {
      "scan_id": "SCAN-D11-14",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d03-lexotomy-obliteratus.md, research/deep-dives/intake-20261211-dec11/d07-nemotron-cascade-and-activation-contexts.md, research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md",
      "implementation_ref": "epyc-root@c887004: handoffs/active/long-context-program.md & context-and-token-economy.md",
      "mechanism": "Long-context & budget monitors (unfired triggers only): (a) Activation Contexts (3891, gradient refinement over AM non-uniform fit 81.5 vs 7",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Long-context & budget monitors (unfired triggers only): (a) Activation Contexts (3891, gradient refinement over AM non-uniform fit 81.5 vs 75.3 LongHealth — revisit ONLY after AM-PORT-4 returns KEEP); (b) Lexotomy soft exit-bias vs ORCHESTRATOR_QWEN4_REASONING_BUDGET with Think-OFF arm (3894 — revisit ONLY if budget truncation demonstrably costs accuracy); (c) HGCA experimental HIP/AVX-512 heterogeneous attention port (3900 — trigger ONLY when per-request KV+weights exceeds 64 GiB HBM or H2D copy-back exceeds TPOT target); (d) BellowsKV/FSQ serving reader (3898/3905 — trigger ONLY if offline matched-byte screen clears >=30% KL win).",
      "disposition": "context-only",
      "ledger_ids": [
        "D11-14"
      ],
      "basis": "Each broader runtime/serving port sits behind an explicit observable bottleneck or prerequisite gate; no immediate runtime task is warranted."
    },
    {
      "scan_id": "SCAN-D11-15",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md, research/deep-dives/intake-20261211-dec11/d08-qwen-svg.md, research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md",
      "implementation_ref": "epyc-root@c887004: handoffs/active/eval-tower-program.md & harness-program.md",
      "mechanism": "Harness-evolution & repository monitors: (a) ymeng3/assay (3883, README-only — watch for code + license); (b) ASSAY prefix-replay branching ",
      "consumer": "handoffs/active/eval-tower-program.md",
      "application": "Harness-evolution & repository monitors: (a) ymeng3/assay (3883, README-only — watch for code + license); (b) ASSAY prefix-replay branching (3882 — requires restorable environment snapshots); (c) RRSI proposer rules & protected-parent successive halving (3901/3902 — trigger ONLY if a multi-candidate harness evolution loop is unparked); (d) QwenLM/Qwen-SVG (3890, README+PDF only — revisit ONLY if code/weights/license + quantitative evals appear).",
      "disposition": "context-only",
      "ledger_ids": [
        "D11-15"
      ],
      "basis": "No multi-candidate evolution loop or restorable prefix-replay runtime is queued, and both watched repos lack runnable code and licenses."
    },
    {
      "scan_id": "SCAN-D11-16",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md, research/deep-dives/intake-20261211-dec11/w2a-llamacpp-hip-kvrows-ple.md",
      "implementation_ref": "epyc-llama@fdfabc802: ggml/src/ggml-cuda/fattn-tile.cuh & fattn-mma-f16.cuh",
      "mechanism": "Declined / knowledge-only kernel items: do not port Weave (3874, EP8/EP16 MoE-layer-only, 1.08x E2E SM90, no EP locally, gfx90a cannot size ",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "Declined / knowledge-only kernel items: do not port Weave (3874, EP8/EP16 MoE-layer-only, 1.08x E2E SM90, no EP locally, gfx90a cannot size VGPRs per wave role); do not port PR #34262 (3876, multiple-of-32 stride affects DKQ=112 only, zero served models on disk use 112); do not cherry-pick PR #33992 (3895, RDNA3/4 WMMA only, 20/20 hunks fail) or PR #33976 RAM PLE cache (3897, LLAMA_PLE_PINNED already within 0.2% of HBM); retain @DamiBenveniste tiles (3892, stage1-unverified) as textbook background only.",
      "disposition": "declined",
      "ledger_ids": [
        "D11-16"
      ],
      "basis": "Each kernel item failed primary-source hardware/shape/overlap checks on MI210 gfx90a or is superseded by shipped LLAMA_PLE_PINNED."
    },
    {
      "scan_id": "SCAN-D11-17",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md, research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md",
      "implementation_ref": "epyc-orchestrator@963f0f3c: scripts/autopilot/skill_efficacy_paired_ab.py",
      "mechanism": "Declined statistical & anecdotal harness rules: do not adopt ASSAY P_adm>=0.9 admission (3882, admits 6/11 null edits with no alpha control)",
      "consumer": "handoffs/active/eval-tower-program.md",
      "application": "Declined statistical & anecdotal harness rules: do not adopt ASSAY P_adm>=0.9 admission (3882, admits 6/11 null edits with no alpha control); do not adopt SSR racing as admission test (3902, near-vacuous 0.82 bound); do not copy vLLM/API 2-6 pp randomness figures into local thresholds (3903); do not file a bash-only arm from quarantined stage1-unverified @vinrambone thread (3893, zero inline numbers cited; repair intake-3348 char-split reported_results in index hygiene).",
      "disposition": "declined",
      "ledger_ids": [
        "D11-17"
      ],
      "basis": "Uncalibrated rules inflate false admissions and quarantined small-sample inline threads cannot justify live arms under the unverified contract."
    },
    {
      "scan_id": "SCAN-D11-18",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d03-lexotomy-obliteratus.md, research/deep-dives/intake-20261211-dec11/d04-looped-qwen4-and-self-rewrite.md",
      "implementation_ref": "epyc-orchestrator@963f0f3c: src/registry/artifact_integrity.py",
      "mechanism": "Declined weight-modification & Colab self-rewrite proposals: do not bake control-token row edits into production GGUFs or adopt OBLITERATUS ",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "Declined weight-modification & Colab self-rewrite proposals: do not bake control-token row edits into production GGUFs or adopt OBLITERATUS base-free heuristic auditor as a gate (3878/3894, breaks pins, runtime controls exist, false positives + white-box evasion); do not build HC disagreement routing (3879, no ablation beats fixed depth); do not add max/median corruption scan (3880, redundant with SHA-256) or queue 24+ GPU-h Colab self-rewriting sessions (3880, 2/8 win, retiring 27B base, scalar edit tested locally).",
      "disposition": "declined",
      "ledger_ids": [
        "D11-18"
      ],
      "basis": "Weight-baked patches violate artifact pinning, base-free heuristics are evadable, and Colab self-rewriting is dominated by a zero-training local bias probe."
    },
    {
      "scan_id": "SCAN-D11-19",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d06-autokforge-and-ammo.md, research/deep-dives/intake-20261211-dec11/d07-nemotron-cascade-and-activation-contexts.md, research/deep-dives/intake-20261211-dec11/w3a-bellowskv-fsq-repos.md",
      "implementation_ref": "epyc-root@c887004: handoffs/active/context-and-token-economy.md & long-context-program.md",
      "mechanism": "Declined premature ports & incompatible compaction: do not add an Activation Contexts arm to compaction A/B (3891, frozen reader input embed",
      "consumer": "handoffs/active/context-and-token-economy.md",
      "application": "Declined premature ports & incompatible compaction: do not add an Activation Contexts arm to compaction A/B (3891, frozen reader input embeddings stall near 20%, text summary matches solve rate 70.5 vs 69.5); do not port BellowsKV Triton/FlashMLA runtime now (3905, 2-4 eng-wks with no hybrid quality proof); do not copy CC BY-NC 4.0 amazon-science/ammo code (3886); do not depend on empty ASzecsenyi/transformer-fsq repo (3906).",
      "disposition": "declined",
      "ledger_ids": [
        "D11-19"
      ],
      "basis": "Premature runtime/compaction ports lack hybrid quality evidence, stall without trained KV writers, or carry non-commercial/empty-repo barriers."
    },
    {
      "scan_id": "SCAN-D11-20",
      "source_ref": "research/deep-dives/intake-20261211-dec11/d07-nemotron-cascade-and-activation-contexts.md, research/deep-dives/intake-20261211-dec11/d08-qwen-svg.md",
      "implementation_ref": "epyc-root@c887004: handoffs/active/colab-training-program.md & speech-and-multimodal.md",
      "mechanism": "Declined / knowledge-only out-of-scope items: do not replicate Nemotron-Cascade multi-node H100 RL (3887/3888, exceeds single Colab GPU, no ",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "Declined / knowledge-only out-of-scope items: do not replicate Nemotron-Cascade multi-node H100 RL (3887/3888, exceeds single Colab GPU, no total GPU-hours or Code RL dataset disclosed); do not pursue Qwen-SVG / CodeAudio as voice or image serving candidates (3889/3890, zero quantitative benchmarks/baselines, no model/code/weights/license; local voice lane uses neural codecs).",
      "disposition": "declined",
      "ledger_ids": [
        "D11-20"
      ],
      "basis": "Multi-node H100 RL exceeds single-GPU Colab scope and Qwen-SVG ships no runnable artifacts or quantitative metrics."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "D11-01",
      "source": "research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md",
      "action": "On MI210 (v12 fdfabc802 and s1-v13-unified), run 5 identical greedy requests (200 tokens, n_probs=1) on Qwen4-35B-A3B Q8_0 (np=1) at 32k and 130k prompts (fused QSA path logged) to test whether cross-workgroup atomicAdd race ordering in ggml/src/ggml-cuda/top-k.cu:549,573 breaks greedy repeatability; if any diff occurs, sort decode top-k rows by cell and ABBA-gate at <=1% decode cost, and dump 32k/130k top_k indices to measure adjacent-token union ratio (/2051) gating two-token W32X at <=1.6.",
      "terminal_mapping": "P1 / QSA-TOPK-ORDER-REPEAT-1"
    },
    {
      "ledger_id": "D11-02",
      "source": "research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md",
      "action": "On an experimental CPU branch off fdfabc802, relax ggml_cpu_qsa_mask_elide_setup (ggml/src/ggml-cpu/ggml-cpu.c:4531) to permit v->type != k->type wherever sparse CPU flash attention (ggml/src/ggml-cpu/ops.cpp:17718-17720) already accepts asymmetric KV (e.g. q8_0 K / q4_0 V), and add a bit-exact q8_0/q4_0 elision unit test avoiding unread O(n_kv) mask materialization per layer.",
      "terminal_mapping": "P1 / CPU-QSA-ELIDE-ASYM-1"
    },
    {
      "ledger_id": "D11-03",
      "source": "research/deep-dives/intake-20261211-dec11/w2a-llamacpp-hip-kvrows-ple.md",
      "action": "Under KPF-42 on MI210 v12 (Qwen3.8-27B Q8_0, q8_0 KV, unified, np=4, 4x16k and 4x80k with 1-3 parked neighbours), capture one GGML_CUDA_FA_ROWS_TRACE=1 pass and one rocprofv3 pass reporting the prefill kernel-time share of FLASH_ATTN_EXT nodes forced dense by the r7 parity rule; close if <3%, else file a compile-time CDNA2 MFMA kv_rows prefill arm.",
      "terminal_mapping": "P1 / KPF-42-PREFILL-DENSE-SHARE-1"
    },
    {
      "ledger_id": "D11-04",
      "source": "research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md, research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md",
      "action": "Harden scripts/autopilot/skill_efficacy_paired_ab.py (@963f0f3c) to close its live null false-admission gap: (1) require paired exact McNemar (paired_stats.mcnemar_from_vectors) or target_delta > measured aa_noise_floor (fail-closed, not warning-only) and fail closed when aa_noise_floor or confirmation is absent in live admission mode; (2) add a best-ever score ratchet across sequential admissions preventing cumulative <=tau drift; (3) record per-item artifact activation (fired bit) reporting fired-item paired deltas plus a null-simulated futility early stop; and (4) add an A/A null-simulation unit test verifying false-admission rate <= alpha.",
      "terminal_mapping": "P2 / EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1"
    },
    {
      "ledger_id": "D11-05",
      "source": "research/deep-dives/intake-20261211-dec11/d03-lexotomy-obliteratus.md",
      "action": "Harden GGUF supply-chain integrity against 2-byte in-place Q6_K control-boundary tampering: (1) add st_ctime_ns to the stat fingerprint in epyc-orchestrator src/registry/artifact_integrity.py (with a unit test patching 2 bytes in-place and restoring mtime via os.utime to prove re-hash catches tampering); and (2) extend epyc-root scripts/utils/gguf_security_gate.py --base (clean stdlib+numpy reimplementation, zero AGPL code copied) to diff control/role token rows of output.weight and token_embd.weight against a trusted base GGUF.",
      "terminal_mapping": "P3 / SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1"
    },
    {
      "ledger_id": "D11-06",
      "source": "research/deep-dives/intake-20261211-dec11/d06-autokforge-and-ammo.md, research/deep-dives/intake-20261211-dec11/w2d-precision-search-kernelbench.md, research/deep-dives/intake-20261211-dec11/w3b-kernelbench-repo.md",
      "action": "Run an offline contract audit of retained AKX receipts and extend CPU/HIP canary fixtures (keeping op-ak-hold intact, zero autonomous loop launch, zero CC BY-NC ammo code copied): freeze reference, numeric class, tolerance, and >=5 seeded plus edge-case inputs (near-zero, cancellation, extremes, tails, precision mutants, stream/input-mutation checks) by hash before selection; bind matched-baseline precision, byte/residency disclosure, attempted-variant failure counts, and strict fast_p denominator (no 1.0 failure floor) into receipts; keep BOUND-AUDIT/AKX-SOLSCORE descriptive-only and flag precision/workload shifts across served gfx90a and Zen 5 shapes.",
      "terminal_mapping": "P4 / AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1"
    },
    {
      "ledger_id": "D11-07",
      "source": "research/deep-dives/intake-20261211-dec11/d02-async-attn-and-piedpiperkv.md, research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md, research/deep-dives/intake-20261211-dec11/w3a-bellowskv-fsq-repos.md",
      "action": "Run two zero-training offline screens on existing saved Qwen3.8-27B/Qwen4 Q/K/V captures: (1) HGCA/Async-Attention synchronous split GPU/CPU attention merge + per-head sparse selection error and a Zen 5 DDR5-5600 (539 GB/s) + 2x MI210 PCIe latency-budget model checking whether host sparse search fits 1-token slack without retraining; and (2) cross-layer consensus byte screen using Apache-2.0 BellowsKV fit.py complex per-band pre-RoPE regression (rotary dims only, explicit q_norm/k_norm placement, GDN layers exact) vs per-layer maps and PHOTON C0/C1/C2/C3 at equal physical bytes (incl. maps/scales) on held-out causal suffixes; advance only at >=30% held-out output-KL reduction vs equal-byte PHOTON on >=12/16 attention layers, else DROP.",
      "terminal_mapping": "P5 / INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1"
    },
    {
      "ledger_id": "D11-08",
      "source": "research/deep-dives/intake-20261211-dec11/d02-async-attn-and-piedpiperkv.md, research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md",
      "action": "Prepare an opt-in frozen-model logit-distillation loss arm (PiedPiperKV healing objective) inside the existing COLAB-PHOTON-KV-COMPRESSOR-27B-1 1-2 G4-h smoke package (zero extra Colab jobs or GPU-hours added; preserves 24h checkpoint/resume, C0/C3 + full-KV controls, actual-byte accounting incl. maps/scales/scratch, multi-doc/generated-answer/nontermination denominators, and 20-step OOM/time stop rule); keep full training held for Qwen4-27B and full FSQ training monitor-only.",
      "terminal_mapping": "P5 / COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1"
    },
    {
      "ledger_id": "D11-09",
      "source": "research/deep-dives/intake-20261211-dec11/d04-looped-qwen4-and-self-rewrite.md",
      "action": "Run a two-stage zero-training GDN time-step-bias probe testing intake-3880's overturned winning edit locally (skipping Colab self-rewriting): Stage 0 (offline, 0 GPU) counts length-truncated and looping answers in existing Qwen3.8-27B and Qwen4-35B-A3B traces and stops immediately if <5%; Stage 1 (only if >=5%) patches a copied GGUF (ssm_dt.bias +0.5 across the 48 or 30 F32 GDN tensors, production pins untouched) and runs >=400 paired math/code items (N/2 checkpoint) + stock rerun arm + long-context recall + DFlash2/MTP acceptance, adopting only at exact McNemar p<0.05 with zero recall/acceptance loss.",
      "terminal_mapping": "P6 / MEQ-GDN-SSMDT-BIAS-PROBE-1"
    },
    {
      "ledger_id": "D11-10",
      "source": "research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md, research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md",
      "action": "Extend epyc-inference-research scripts/benchmark/ufh14_tools1_ab_driver.py (pre-gate to open UFH14-TOOLS-1 live A/B) to measure empirical per-task discordance d from >=2 identical-arm A/A reruns and enforce exact McNemar sample-size sufficiency (80% power, alpha=0.05; e.g. n>=80 for 10 pp or n>=340 for 5 pp at d=0.10) before emitting any GO/DROP verdict, preventing underpowered small-sample tool-surface claims.",
      "terminal_mapping": "P7 / UFH14-TOOLS-AA-POWER-GATE-1"
    },
    {
      "ledger_id": "D11-11",
      "source": "research/deep-dives/intake-20261211-dec11/d02-async-attn-and-piedpiperkv.md, research/deep-dives/intake-20261211-dec11/d07-nemotron-cascade-and-activation-contexts.md, research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md, research/deep-dives/intake-20261211-dec11/w3a-bellowskv-fsq-repos.md",
      "action": "INF-89 Colab governance: ZERO new Colab training jobs added. Keep Async Attention (3877, 266.5B adapted tokens on 128 B200s), Nemotron-Cascade RL (3887/3888, multi-node H100; reuse 0%/100% dynamic filtering + per-stage regression table only if own-harness RL unblocks), and Transformer-FSQ (3899/3906, linked repo empty, billions-token recovery) monitor-only; Qwen4 own-harness RL stays BLOCKED (-8.00 pp).",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "D11-12",
      "source": "research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md, research/deep-dives/intake-20261211-dec11/w2a-llamacpp-hip-kvrows-ple.md",
      "action": "Upstream llama.cpp resync guards (trigger ONLY at next rebase past d521ac5/c1d3746): (a) QSA-SRC5-RESYNC-GUARD preventing src[5] row-list vs top_k dense-FA fallthrough (3875); (b) INTERNAL-OPS-RESYNC-1 taking #33000+#33600 together ahead of MappedHost GET_ROWS (3896); (c) PLE-PINNED-RESYNC-GUARD excluding MappedHost buffers from #33976's use_direct_ple check so LLAMA_PLE_PINNED stays on GPU (3897); and (d) re-check GGML_HIP_QSA_SPARSE_MIN_RATIO at {2,4,8} for n_kv=4k..16k at next QSA bench (3875).",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D11-13",
      "source": "research/deep-dives/intake-20261211-dec11/d04-looped-qwen4-and-self-rewrite.md",
      "action": "Looped-LM sidecar monitor under speculative-decoding.md M3: note rapid-mlx/Adaptive-Looped-Qwen4-35B-A3B (3879, commit_p1 1.00x KV cuts estimated fixed T=3 port to ~2-4 eng-days; intake-2547 re-encounter), but default adaptive gets 38/60 vs 37/60 stock on LiveCodeBench, AIME 8k gain is not significant (p~0.21), BigCodeBench-Hard drops 3 tasks, and speed/drafter compatibility are undisclosed. Keep parked until statistically significant held-out lift, speed, and MTP compatibility are evidenced.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D11-14",
      "source": "research/deep-dives/intake-20261211-dec11/d03-lexotomy-obliteratus.md, research/deep-dives/intake-20261211-dec11/d07-nemotron-cascade-and-activation-contexts.md, research/deep-dives/intake-20261211-dec11/w2b-bellowskv-fsq-hgca.md",
      "action": "Long-context & budget monitors (unfired triggers only): (a) Activation Contexts (3891, gradient refinement over AM non-uniform fit 81.5 vs 75.3 LongHealth — revisit ONLY after AM-PORT-4 returns KEEP); (b) Lexotomy soft exit-bias vs ORCHESTRATOR_QWEN4_REASONING_BUDGET with Think-OFF arm (3894 — revisit ONLY if budget truncation demonstrably costs accuracy); (c) HGCA experimental HIP/AVX-512 heterogeneous attention port (3900 — trigger ONLY when per-request KV+weights exceeds 64 GiB HBM or H2D copy-back exceeds TPOT target); (d) BellowsKV/FSQ serving reader (3898/3905 — trigger ONLY if offline matched-byte screen clears >=30% KL win).",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D11-15",
      "source": "research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md, research/deep-dives/intake-20261211-dec11/d08-qwen-svg.md, research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md",
      "action": "Harness-evolution & repository monitors: (a) ymeng3/assay (3883, README-only — watch for code + license); (b) ASSAY prefix-replay branching (3882 — requires restorable environment snapshots); (c) RRSI proposer rules & protected-parent successive halving (3901/3902 — trigger ONLY if a multi-candidate harness evolution loop is unparked); (d) QwenLM/Qwen-SVG (3890, README+PDF only — revisit ONLY if code/weights/license + quantitative evals appear).",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "D11-16",
      "source": "research/deep-dives/intake-20261211-dec11/d01-weave-and-llamacpp-qsa-fattn.md, research/deep-dives/intake-20261211-dec11/w2a-llamacpp-hip-kvrows-ple.md",
      "action": "Declined / knowledge-only kernel items: do not port Weave (3874, EP8/EP16 MoE-layer-only, 1.08x E2E SM90, no EP locally, gfx90a cannot size VGPRs per wave role); do not port PR #34262 (3876, multiple-of-32 stride affects DKQ=112 only, zero served models on disk use 112); do not cherry-pick PR #33992 (3895, RDNA3/4 WMMA only, 20/20 hunks fail) or PR #33976 RAM PLE cache (3897, LLAMA_PLE_PINNED already within 0.2% of HBM); retain @DamiBenveniste tiles (3892, stage1-unverified) as textbook background only.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D11-17",
      "source": "research/deep-dives/intake-20261211-dec11/d05-assay-and-freehand.md, research/deep-dives/intake-20261211-dec11/w2c-rrsi-racing-randomness.md",
      "action": "Declined statistical & anecdotal harness rules: do not adopt ASSAY P_adm>=0.9 admission (3882, admits 6/11 null edits with no alpha control); do not adopt SSR racing as admission test (3902, near-vacuous 0.82 bound); do not copy vLLM/API 2-6 pp randomness figures into local thresholds (3903); do not file a bash-only arm from quarantined stage1-unverified @vinrambone thread (3893, zero inline numbers cited; repair intake-3348 char-split reported_results in index hygiene).",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "D11-18",
      "source": "research/deep-dives/intake-20261211-dec11/d03-lexotomy-obliteratus.md, research/deep-dives/intake-20261211-dec11/d04-looped-qwen4-and-self-rewrite.md",
      "action": "Declined weight-modification & Colab self-rewrite proposals: do not bake control-token row edits into production GGUFs or adopt OBLITERATUS base-free heuristic auditor as a gate (3878/3894, breaks pins, runtime controls exist, false positives + white-box evasion); do not build HC disagreement routing (3879, no ablation beats fixed depth); do not add max/median corruption scan (3880, redundant with SHA-256) or queue 24+ GPU-h Colab self-rewriting sessions (3880, 2/8 win, retiring 27B base, scalar edit tested locally).",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D11-19",
      "source": "research/deep-dives/intake-20261211-dec11/d06-autokforge-and-ammo.md, research/deep-dives/intake-20261211-dec11/d07-nemotron-cascade-and-activation-contexts.md, research/deep-dives/intake-20261211-dec11/w3a-bellowskv-fsq-repos.md",
      "action": "Declined premature ports & incompatible compaction: do not add an Activation Contexts arm to compaction A/B (3891, frozen reader input embeddings stall near 20%, text summary matches solve rate 70.5 vs 69.5); do not port BellowsKV Triton/FlashMLA runtime now (3905, 2-4 eng-wks with no hybrid quality proof); do not copy CC BY-NC 4.0 amazon-science/ammo code (3886); do not depend on empty ASzecsenyi/transformer-fsq repo (3906).",
      "terminal_mapping": "K4"
    },
    {
      "ledger_id": "D11-20",
      "source": "research/deep-dives/intake-20261211-dec11/d07-nemotron-cascade-and-activation-contexts.md, research/deep-dives/intake-20261211-dec11/d08-qwen-svg.md",
      "action": "Declined / knowledge-only out-of-scope items: do not replicate Nemotron-Cascade multi-node H100 RL (3887/3888, exceeds single Colab GPU, no total GPU-hours or Code RL dataset disclosed); do not pursue Qwen-SVG / CodeAudio as voice or image serving candidates (3889/3890, zero quantitative benchmarks/baselines, no model/code/weights/license; local voice lane uses neural codecs).",
      "terminal_mapping": "K5"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "ts": "2026-12-11T09:24:59Z",
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Honored workflow rule: executed 3 Stage-2 waves (34 new entries: 20 submitted + 11 Wave-2 + 3 Wave-3; +4 KB re-encounters) reaching natural saturation below the 4-wave cap; verified outcomes mapped across P1..P7, M1..M5, K1..K5."
    },
    {
      "seq": 2,
      "stage": 1,
      "ts": "2026-12-11T09:24:59Z",
      "verbatim": "Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Honored hardware-principle extraction directive across MI210 (gfx90a CDNA2 wave64 64 KB LDS no FP8, 2x MI210 host) and Zen 5 EPYC 9655 (AVX-512, NPS4, 539 GB/s) for all kernel/low-level sources (3874-3876, 3884-3886, 3895-3897, 3900, 3904, 3907); outcomes grounded across P1, P4, P5, M2, K1."
    },
    {
      "seq": 3,
      "stage": 1,
      "ts": "2026-12-11T09:24:59Z",
      "verbatim": "Operator steering (context for Stage 1 ranking and Stage 3 grounding, not authorization to write handoffs): items 1-19 covering Weave (2611.27765), llama.cpp PRs #33007/#34262, @DamiBenveniste inline tiles, Async Attention (2612.13771), Control-Boundary Lexotomy + OBLITERATUS (intake-116), Adaptive-Looped-Qwen4-35B-A3B, Self-Rewriting Weights (2611.21885v3), Freehand (intake-3348) + @vinrambone inline bash-only Qwen4, PiedPiperKV (2612.15818), ASSAY (2612.17171 + repo), Auto-KForge (2612.15895) + AMMO (2612.15505 + repo), Nemotron-Cascade (2512.13607 + project page), How to Loop Your Transformer (intake-2547), Qwen-SVG (2612.15631 + repo), Activation Contexts (2612.15697), and INF-89 Colab training backlog.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Honored non-authorizing operator steering context: reconciled all 19 steering items (plus 4 KB re-encounters) against pinned lane_head c887004f4, epyc-orchestrator@963f0f3c, and frozen v12 champion fdfabc802 across P1..P7, M1..M5, K1..K5; zero handoffs mutated prior to operator approval."
    }
  ],
  "outcome_reviews": {
    "D11-01": {
      "required_outcome": "MI210 QSA decode repeatability at 32k/130k empirically settled (sorted fix gated <=1% if non-deterministic) and two-token W32X pair-overlap ceiling measured.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox QSA-TOPK-ORDER-REPEAT-1 in handoffs/active/kernel-champion-and-promotion.md (c22-signed-experimental-checks).",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "QSA-TOPK-ORDER-REPEAT-1",
          "task_text": "- [ ] **QSA-TOPK-ORDER-REPEAT-1** [inference] On MI210 (v12 fdfabc802 and s1-v13-unified), run 5 identical greedy requests (200 tokens, n_probs=1) on Qwen4-35B-A3B Q8_0 (np=1) at 32k and 130k prompts (fused QSA path logged) to test whether cross-workgroup atomicAdd race ordering in ggml/src/ggml-cuda/top-k.cu:549,573 breaks greedy repeatability; if any diff occurs, sort decode top-k rows by cell and ABBA-gate at <=1% decode cost, and dump 32k/130k top_k indices to measure adjacent-token union ratio (/2051) gating two-token W32X at <=1.6.",
          "acceptance": "JSON receipt under epyc-inference-research/data/ reports 5/5 greedy match or sorted-row ABBA verdict (<=1% decode cost, 0 KLD drift) plus 32k/130k median adjacent-token top_k union ratio (/2051) with GO/DROP for two-token W32X."
        }
      ]
    },
    "D11-02": {
      "required_outcome": "CPU QSA mask elision handles asymmetric q8_0/q4_0 KV bit-exactly without rebuilding unread O(n_kv) masks.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox CPU-QSA-ELIDE-ASYM-1 in handoffs/active/kv-cache-program.md (kv-prefix-fork-and-paged-attention).",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "CPU-QSA-ELIDE-ASYM-1",
          "task_text": "- [ ] **CPU-QSA-ELIDE-ASYM-1** [non-inference] On an experimental CPU branch off fdfabc802, relax ggml_cpu_qsa_mask_elide_setup (ggml/src/ggml-cpu/ggml-cpu.c:4531) to permit v->type != k->type wherever sparse CPU flash attention (ggml/src/ggml-cpu/ops.cpp:17718-17720) already accepts asymmetric KV (e.g. q8_0 K / q4_0 V), and add a bit-exact q8_0/q4_0 elision unit test avoiding unread O(n_kv) mask materialization per layer.",
          "acceptance": "Experimental CPU branch compiles cleanly and unit test confirms bit-exact output parity for q8_0/q4_0 QSA mask elision with zero mask materialization overhead."
        }
      ]
    },
    "D11-03": {
      "required_outcome": "Exact MI210 multi-row prefill dense-fallback cost measured on KPF-42 unified-KV shapes, deciding whether a CDNA2 MFMA kv_rows arm is justified.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox KPF-42-PREFILL-DENSE-SHARE-1 in handoffs/active/kv-cache-program.md (kv-prefix-fork-and-paged-attention).",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KPF-42-PREFILL-DENSE-SHARE-1",
          "task_text": "- [ ] **KPF-42-PREFILL-DENSE-SHARE-1** [inference] Under KPF-42 on MI210 v12 (Qwen3.8-27B Q8_0, q8_0 KV, unified, np=4, 4x16k and 4x80k with 1-3 parked neighbours), capture one GGML_CUDA_FA_ROWS_TRACE=1 pass and one rocprofv3 pass reporting the prefill kernel-time share of FLASH_ATTN_EXT nodes forced dense by the r7 parity rule; close if <3%, else file a compile-time CDNA2 MFMA kv_rows prefill arm.",
          "acceptance": "JSON trace + rocprofv3 receipt reports exact dense-fallback prefill kernel-time share on 4x16k and 4x80k (1-3 parked neighbours) and records CLOSE (<3%) or MFMA-PREFILL-ARM (>=3%)."
        }
      ]
    },
    "D11-04": {
      "required_outcome": "EVL-14 admission gate rejects null/within-noise target fluctuations fail-closed, ratchets against cumulative <=tau drift, and reports fired-item paired deltas.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1 in handoffs/active/eval-tower-program.md (fable5-window2-findings-01-optimizer-integrity).",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1",
          "task_text": "- [ ] **EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1** [non-inference] Harden scripts/autopilot/skill_efficacy_paired_ab.py (@963f0f3c) to close its live null false-admission gap: (1) require paired exact McNemar (paired_stats.mcnemar_from_vectors) or target_delta > measured aa_noise_floor (fail-closed, not warning-only) and fail closed when aa_noise_floor or confirmation is absent in live admission mode; (2) add a best-ever score ratchet across sequential admissions preventing cumulative <=tau drift; (3) record per-item artifact activation (fired bit) reporting fired-item paired deltas plus a null-simulated futility early stop; and (4) add an A/A null-simulation unit test verifying false-admission rate <= alpha.",
          "acceptance": "Targeted pytest on skill_efficacy_paired_ab + new null-simulation/ratchet/fired-delta tests passes with ruff clean, proving fail-closed rejection when target_delta <= aa_noise_floor or unconfirmed and simulated A/A false-admission <= predeclared alpha."
        }
      ]
    },
    "D11-05": {
      "required_outcome": "Launch-time GGUF stat cache detects same-size restored-mtime patches via st_ctime_ns, and gguf_security_gate --base detects upstream control/role row tampering against a trusted base.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1 in handoffs/active/stack-lifecycle-program.md (model-artifact-integrity).",
      "task_refs": [
        {
          "owner": "handoffs/active/stack-lifecycle-program.md",
          "task_id": "SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1",
          "task_text": "- [ ] **SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1** [non-inference] Harden GGUF supply-chain integrity against 2-byte in-place Q6_K control-boundary tampering: (1) add st_ctime_ns to the stat fingerprint in epyc-orchestrator src/registry/artifact_integrity.py (with a unit test patching 2 bytes in-place and restoring mtime via os.utime to prove re-hash catches tampering); and (2) extend epyc-root scripts/utils/gguf_security_gate.py --base (clean stdlib+numpy reimplementation, zero AGPL code copied) to diff control/role token rows of output.weight and token_embd.weight against a trusted base GGUF.",
          "acceptance": "Targeted pytest on test_artifact_integrity.py (incl. same-size restored-mtime tamper test) and gguf_security_gate.py synthetic 2-byte control-row diff fixture passes with ruff clean."
        }
      ]
    },
    "D11-06": {
      "required_outcome": "AKX receipts and offline canaries mechanically reject tolerance/precision gaming, missing matched-baseline witnesses, and inflated failure-floored speedups.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1 in handoffs/active/autokernel-akx-program.md (autokernel-cross-workload-keep-gate).",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1",
          "task_text": "- [ ] **AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1** [non-inference] Run an offline contract audit of retained AKX receipts and extend CPU/HIP canary fixtures (keeping op-ak-hold intact, zero autonomous loop launch, zero CC BY-NC ammo code copied): freeze reference, numeric class, tolerance, and >=5 seeded plus edge-case inputs (near-zero, cancellation, extremes, tails, precision mutants, stream/input-mutation checks) by hash before selection; bind matched-baseline precision, byte/residency disclosure, attempted-variant failure counts, and strict fast_p denominator (no 1.0 failure floor) into receipts; keep BOUND-AUDIT/AKX-SOLSCORE descriptive-only and flag precision/workload shifts across served gfx90a and Zen 5 shapes.",
          "acceptance": "Offline audit receipt + deterministic contract/canary fixture tests pass (rejecting altered tolerances, missing precision/residency witnesses, or 1.0-floored denominators) with zero loop launch."
        }
      ]
    },
    "D11-07": {
      "required_outcome": "Empirical offline GO/DROP verdict on cross-layer consensus vs equal-byte PHOTON and Zen 5/MI210 split-attention latency feasibility prior to any runtime port or extra training.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1 in handoffs/active/long-context-program.md (attention-matching-kv-compaction).",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1",
          "task_text": "- [ ] **INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1** [non-inference] Run two zero-training offline screens on existing saved Qwen3.8-27B/Qwen4 Q/K/V captures: (1) HGCA/Async-Attention synchronous split GPU/CPU attention merge + per-head sparse selection error and a Zen 5 DDR5-5600 (539 GB/s) + 2x MI210 PCIe latency-budget model checking whether host sparse search fits 1-token slack without retraining; and (2) cross-layer consensus byte screen using Apache-2.0 BellowsKV fit.py complex per-band pre-RoPE regression (rotary dims only, explicit q_norm/k_norm placement, GDN layers exact) vs per-layer maps and PHOTON C0/C1/C2/C3 at equal physical bytes (incl. maps/scales) on held-out causal suffixes; advance only at >=30% held-out output-KL reduction vs equal-byte PHOTON on >=12/16 attention layers, else DROP.",
          "acceptance": "Offline JSON receipt under epyc-inference-research/data/ files (a) Zen 5/MI210 split-attention latency-budget + merge-parity verdict and (b) held-out equal-physical-byte BellowsKV-vs-PHOTON KL table across all 16 full-attention layers with GO/DROP verdict."
        }
      ]
    },
    "D11-08": {
      "required_outcome": "Existing approved 1-2 G4-h PHOTON smoke can A/B attention-output loss vs frozen-model logit distillation with complete actual-byte and nontermination accounting.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1 in handoffs/active/colab-training-program.md (colab-immediate-month1).",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1",
          "task_text": "- [ ] **COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1** [non-inference] Prepare an opt-in frozen-model logit-distillation loss arm (PiedPiperKV healing objective) inside the existing COLAB-PHOTON-KV-COMPRESSOR-27B-1 1-2 G4-h smoke package (zero extra Colab jobs or GPU-hours added; preserves 24h checkpoint/resume, C0/C3 + full-KV controls, actual-byte accounting incl. maps/scales/scratch, multi-doc/generated-answer/nontermination denominators, and 20-step OOM/time stop rule); keep full training held for Qwen4-27B and full FSQ training monitor-only.",
          "acceptance": "Updated Colab prep script + unit smoke tests pass offline validating logit-distillation loss arm, checkpoint/resume, actual-byte accounting, and 20-step ceiling within the existing 1-2 G4-h smoke envelope."
        }
      ]
    },
    "D11-09": {
      "required_outcome": "Local zero-training Stage-0/Stage-1 decision on GDN ssm_dt.bias +0.5 with zero Colab spend.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox MEQ-GDN-SSMDT-BIAS-PROBE-1 in handoffs/active/model-evaluation-queue.md (model-evaluation-queue).",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "MEQ-GDN-SSMDT-BIAS-PROBE-1",
          "task_text": "- [ ] **MEQ-GDN-SSMDT-BIAS-PROBE-1** [inference] Run a two-stage zero-training GDN time-step-bias probe testing intake-3880's overturned winning edit locally (skipping Colab self-rewriting): Stage 0 (offline, 0 GPU) counts length-truncated and looping answers in existing Qwen3.8-27B and Qwen4-35B-A3B traces and stops immediately if <5%; Stage 1 (only if >=5%) patches a copied GGUF (ssm_dt.bias +0.5 across the 48 or 30 F32 GDN tensors, production pins untouched) and runs >=400 paired math/code items (N/2 checkpoint) + stock rerun arm + long-context recall + DFlash2/MTP acceptance, adopting only at exact McNemar p<0.05 with zero recall/acceptance loss.",
          "acceptance": "Stage 0 truncation/looping trace count receipt filed (<5% -> STOP/DROP); if >=5%, Stage 1 paired >=400-item receipt files exact McNemar p-value, long-context recall, and DFlash2/MTP acceptance with KEEP/DROP verdict."
        }
      ]
    },
    "D11-10": {
      "required_outcome": "UFH14-TOOLS-1 A/B driver enforces measured-discordance McNemar power before any tool-surface GO/DROP verdict.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox UFH14-TOOLS-AA-POWER-GATE-1 in handoffs/active/harness-program.md (agentic-serving-harness-fixes).",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "UFH14-TOOLS-AA-POWER-GATE-1",
          "task_text": "- [ ] **UFH14-TOOLS-AA-POWER-GATE-1** [non-inference] Extend epyc-inference-research scripts/benchmark/ufh14_tools1_ab_driver.py (pre-gate to open UFH14-TOOLS-1 live A/B) to measure empirical per-task discordance d from >=2 identical-arm A/A reruns and enforce exact McNemar sample-size sufficiency (80% power, alpha=0.05; e.g. n>=80 for 10 pp or n>=340 for 5 pp at d=0.10) before emitting any GO/DROP verdict, preventing underpowered small-sample tool-surface claims.",
          "acceptance": "Targeted pytest on test_ufh14_tools1_ab_driver.py + ruff passes, proving driver refuses GO/DROP when n is below measured-discordance McNemar power floor."
        }
      ]
    },
    "D11-11": {
      "required_outcome": "INF-89 Colab governance: ZERO new Colab training jobs added. Keep Async Attention (3877, 266.5B adapted tokens on 128 B200s), Nemotron-Cascade RL (3887/3888, multi-node H100; reuse 0%/100% dynamic filtering + per-stage regression table only if own-harness RL unblocks), and Transformer-FSQ (3899/3906, linked repo empty, billions-token recovery) monitor-only; Qwen4 own-harness RL stays BLOCKED (-8.00 pp).",
      "review_status": "closed-with-basis",
      "review_basis": "No affordable single-GPU Colab training candidate cleared screening; P5 reuses the existing approved 1-2 G4-h PHOTON smoke and P6 tests self-rewriting's scalar bias edit locally with zero training.",
      "task_refs": []
    },
    "D11-12": {
      "required_outcome": "Upstream llama.cpp resync guards (trigger ONLY at next rebase past d521ac5/c1d3746): (a) QSA-SRC5-RESYNC-GUARD preventing src[5] row-list vs top_k dense-FA fallthrough (3875); (b) INTERNAL-OPS-RESYNC-1 taking #33000+#33600 together ahead of MappedHost GET_ROWS (3896); (c) PLE-PINNED-RESYNC-GUARD excluding MappedHost buffers from #33976's use_direct_ple check so LLAMA_PLE_PINNED stays on GPU (3897); and (d) re-check GGML_HIP_QSA_SPARSE_MIN_RATIO at {2,4,8} for n_kv=4k..16k at next QSA bench (3875).",
      "review_status": "closed-with-basis",
      "review_basis": "Dormant resync invariants: zero action needed while champion remains on v12 fdfabc802; fires automatically at the next upstream llama.cpp rebase.",
      "task_refs": []
    },
    "D11-13": {
      "required_outcome": "Looped-LM sidecar monitor under speculative-decoding.md M3: note rapid-mlx/Adaptive-Looped-Qwen4-35B-A3B (3879, commit_p1 1.00x KV cuts estimated fixed T=3 port to ~2-4 eng-days; intake-2547 re-encounter), but default adaptive gets 38/60 vs 37/60 stock on LiveCodeBench, AIME 8k gain is not significant (p~0.21), BigCodeBench-Hard drops 3 tasks, and speed/drafter compatibility are undisclosed. Keep parked until statistically significant held-out lift, speed, and MTP compatibility are evidenced.",
      "review_status": "closed-with-basis",
      "review_basis": "Cheaper 1.00x KV geometry lowers port estimate, but observed adaptive quality does not meet the M3 admission threshold.",
      "task_refs": []
    },
    "D11-14": {
      "required_outcome": "Long-context & budget monitors (unfired triggers only): (a) Activation Contexts (3891, gradient refinement over AM non-uniform fit 81.5 vs 75.3 LongHealth — revisit ONLY after AM-PORT-4 returns KEEP); (b) Lexotomy soft exit-bias vs ORCHESTRATOR_QWEN4_REASONING_BUDGET with Think-OFF arm (3894 — revisit ONLY if budget truncation demonstrably costs accuracy); (c) HGCA experimental HIP/AVX-512 heterogeneous attention port (3900 — trigger ONLY when per-request KV+weights exceeds 64 GiB HBM or H2D copy-back exceeds TPOT target); (d) BellowsKV/FSQ serving reader (3898/3905 — trigger ONLY if offline matched-byte screen clears >=30% KL win).",
      "review_status": "closed-with-basis",
      "review_basis": "Each broader runtime/serving port sits behind an explicit observable bottleneck or prerequisite gate; no immediate runtime task is warranted.",
      "task_refs": []
    },
    "D11-15": {
      "required_outcome": "Harness-evolution & repository monitors: (a) ymeng3/assay (3883, README-only — watch for code + license); (b) ASSAY prefix-replay branching (3882 — requires restorable environment snapshots); (c) RRSI proposer rules & protected-parent successive halving (3901/3902 — trigger ONLY if a multi-candidate harness evolution loop is unparked); (d) QwenLM/Qwen-SVG (3890, README+PDF only — revisit ONLY if code/weights/license + quantitative evals appear).",
      "review_status": "closed-with-basis",
      "review_basis": "No multi-candidate evolution loop or restorable prefix-replay runtime is queued, and both watched repos lack runnable code and licenses.",
      "task_refs": []
    },
    "D11-16": {
      "required_outcome": "Declined / knowledge-only kernel items: do not port Weave (3874, EP8/EP16 MoE-layer-only, 1.08x E2E SM90, no EP locally, gfx90a cannot size VGPRs per wave role); do not port PR #34262 (3876, multiple-of-32 stride affects DKQ=112 only, zero served models on disk use 112); do not cherry-pick PR #33992 (3895, RDNA3/4 WMMA only, 20/20 hunks fail) or PR #33976 RAM PLE cache (3897, LLAMA_PLE_PINNED already within 0.2% of HBM); retain @DamiBenveniste tiles (3892, stage1-unverified) as textbook background only.",
      "review_status": "closed-with-basis",
      "review_basis": "Each kernel item failed primary-source hardware/shape/overlap checks on MI210 gfx90a or is superseded by shipped LLAMA_PLE_PINNED.",
      "task_refs": []
    },
    "D11-17": {
      "required_outcome": "Declined statistical & anecdotal harness rules: do not adopt ASSAY P_adm>=0.9 admission (3882, admits 6/11 null edits with no alpha control); do not adopt SSR racing as admission test (3902, near-vacuous 0.82 bound); do not copy vLLM/API 2-6 pp randomness figures into local thresholds (3903); do not file a bash-only arm from quarantined stage1-unverified @vinrambone thread (3893, zero inline numbers cited; repair intake-3348 char-split reported_results in index hygiene).",
      "review_status": "closed-with-basis",
      "review_basis": "Uncalibrated rules inflate false admissions and quarantined small-sample inline threads cannot justify live arms under the unverified contract.",
      "task_refs": []
    },
    "D11-18": {
      "required_outcome": "Declined weight-modification & Colab self-rewrite proposals: do not bake control-token row edits into production GGUFs or adopt OBLITERATUS base-free heuristic auditor as a gate (3878/3894, breaks pins, runtime controls exist, false positives + white-box evasion); do not build HC disagreement routing (3879, no ablation beats fixed depth); do not add max/median corruption scan (3880, redundant with SHA-256) or queue 24+ GPU-h Colab self-rewriting sessions (3880, 2/8 win, retiring 27B base, scalar edit tested locally).",
      "review_status": "closed-with-basis",
      "review_basis": "Weight-baked patches violate artifact pinning, base-free heuristics are evadable, and Colab self-rewriting is dominated by a zero-training local bias probe.",
      "task_refs": []
    },
    "D11-19": {
      "required_outcome": "Declined premature ports & incompatible compaction: do not add an Activation Contexts arm to compaction A/B (3891, frozen reader input embeddings stall near 20%, text summary matches solve rate 70.5 vs 69.5); do not port BellowsKV Triton/FlashMLA runtime now (3905, 2-4 eng-wks with no hybrid quality proof); do not copy CC BY-NC 4.0 amazon-science/ammo code (3886); do not depend on empty ASzecsenyi/transformer-fsq repo (3906).",
      "review_status": "closed-with-basis",
      "review_basis": "Premature runtime/compaction ports lack hybrid quality evidence, stall without trained KV writers, or carry non-commercial/empty-repo barriers.",
      "task_refs": []
    },
    "D11-20": {
      "required_outcome": "Declined / knowledge-only out-of-scope items: do not replicate Nemotron-Cascade multi-node H100 RL (3887/3888, exceeds single Colab GPU, no total GPU-hours or Code RL dataset disclosed); do not pursue Qwen-SVG / CodeAudio as voice or image serving candidates (3889/3890, zero quantitative benchmarks/baselines, no model/code/weights/license; local voice lane uses neural codecs).",
      "review_status": "closed-with-basis",
      "review_basis": "Multi-node H100 RL exceeds single-GPU Colab scope and Qwen-SVG ships no runnable artifacts or quantitative metrics.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **QSA-TOPK-ORDER-REPEAT-1** [inference] On MI210 (v12 fdfabc802 and s1-v13-unified), run 5 identical greedy requests (200 tokens, n_probs=1) on Qwen4-35B-A3B Q8_0 (np=1) at 32k and 130k prompts (fused QSA path logged) to test whether cross-workgroup atomicAdd race ordering in ggml/src/ggml-cuda/top-k.cu:549,573 breaks greedy repeatability; if any diff occurs, sort decode top-k rows by cell and ABBA-gate at <=1% decode cost, and dump 32k/130k top_k indices to measure adjacent-token union ratio (/2051) gating two-token W32X at <=1.6."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **CPU-QSA-ELIDE-ASYM-1** [non-inference] On an experimental CPU branch off fdfabc802, relax ggml_cpu_qsa_mask_elide_setup (ggml/src/ggml-cpu/ggml-cpu.c:4531) to permit v->type != k->type wherever sparse CPU flash attention (ggml/src/ggml-cpu/ops.cpp:17718-17720) already accepts asymmetric KV (e.g. q8_0 K / q4_0 V), and add a bit-exact q8_0/q4_0 elision unit test avoiding unread O(n_kv) mask materialization per layer."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KPF-42-PREFILL-DENSE-SHARE-1** [inference] Under KPF-42 on MI210 v12 (Qwen3.8-27B Q8_0, q8_0 KV, unified, np=4, 4x16k and 4x80k with 1-3 parked neighbours), capture one GGML_CUDA_FA_ROWS_TRACE=1 pass and one rocprofv3 pass reporting the prefill kernel-time share of FLASH_ATTN_EXT nodes forced dense by the r7 parity rule; close if <3%, else file a compile-time CDNA2 MFMA kv_rows prefill arm."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1** [non-inference] Harden scripts/autopilot/skill_efficacy_paired_ab.py (@963f0f3c) to close its live null false-admission gap: (1) require paired exact McNemar (paired_stats.mcnemar_from_vectors) or target_delta > measured aa_noise_floor (fail-closed, not warning-only) and fail closed when aa_noise_floor or confirmation is absent in live admission mode; (2) add a best-ever score ratchet across sequential admissions preventing cumulative <=tau drift; (3) record per-item artifact activation (fired bit) reporting fired-item paired deltas plus a null-simulated futility early stop; and (4) add an A/A null-simulation unit test verifying false-admission rate <= alpha."
    },
    {
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "task_text": "- [ ] **SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1** [non-inference] Harden GGUF supply-chain integrity against 2-byte in-place Q6_K control-boundary tampering: (1) add st_ctime_ns to the stat fingerprint in epyc-orchestrator src/registry/artifact_integrity.py (with a unit test patching 2 bytes in-place and restoring mtime via os.utime to prove re-hash catches tampering); and (2) extend epyc-root scripts/utils/gguf_security_gate.py --base (clean stdlib+numpy reimplementation, zero AGPL code copied) to diff control/role token rows of output.weight and token_embd.weight against a trusted base GGUF."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1** [non-inference] Run an offline contract audit of retained AKX receipts and extend CPU/HIP canary fixtures (keeping op-ak-hold intact, zero autonomous loop launch, zero CC BY-NC ammo code copied): freeze reference, numeric class, tolerance, and >=5 seeded plus edge-case inputs (near-zero, cancellation, extremes, tails, precision mutants, stream/input-mutation checks) by hash before selection; bind matched-baseline precision, byte/residency disclosure, attempted-variant failure counts, and strict fast_p denominator (no 1.0 failure floor) into receipts; keep BOUND-AUDIT/AKX-SOLSCORE descriptive-only and flag precision/workload shifts across served gfx90a and Zen 5 shapes."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1** [non-inference] Run two zero-training offline screens on existing saved Qwen3.8-27B/Qwen4 Q/K/V captures: (1) HGCA/Async-Attention synchronous split GPU/CPU attention merge + per-head sparse selection error and a Zen 5 DDR5-5600 (539 GB/s) + 2x MI210 PCIe latency-budget model checking whether host sparse search fits 1-token slack without retraining; and (2) cross-layer consensus byte screen using Apache-2.0 BellowsKV fit.py complex per-band pre-RoPE regression (rotary dims only, explicit q_norm/k_norm placement, GDN layers exact) vs per-layer maps and PHOTON C0/C1/C2/C3 at equal physical bytes (incl. maps/scales) on held-out causal suffixes; advance only at >=30% held-out output-KL reduction vs equal-byte PHOTON on >=12/16 attention layers, else DROP."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1** [non-inference] Prepare an opt-in frozen-model logit-distillation loss arm (PiedPiperKV healing objective) inside the existing COLAB-PHOTON-KV-COMPRESSOR-27B-1 1-2 G4-h smoke package (zero extra Colab jobs or GPU-hours added; preserves 24h checkpoint/resume, C0/C3 + full-KV controls, actual-byte accounting incl. maps/scales/scratch, multi-doc/generated-answer/nontermination denominators, and 20-step OOM/time stop rule); keep full training held for Qwen4-27B and full FSQ training monitor-only."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **MEQ-GDN-SSMDT-BIAS-PROBE-1** [inference] Run a two-stage zero-training GDN time-step-bias probe testing intake-3880's overturned winning edit locally (skipping Colab self-rewriting): Stage 0 (offline, 0 GPU) counts length-truncated and looping answers in existing Qwen3.8-27B and Qwen4-35B-A3B traces and stops immediately if <5%; Stage 1 (only if >=5%) patches a copied GGUF (ssm_dt.bias +0.5 across the 48 or 30 F32 GDN tensors, production pins untouched) and runs >=400 paired math/code items (N/2 checkpoint) + stock rerun arm + long-context recall + DFlash2/MTP acceptance, adopting only at exact McNemar p<0.05 with zero recall/acceptance loss."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **UFH14-TOOLS-AA-POWER-GATE-1** [non-inference] Extend epyc-inference-research scripts/benchmark/ufh14_tools1_ab_driver.py (pre-gate to open UFH14-TOOLS-1 live A/B) to measure empirical per-task discordance d from >=2 identical-arm A/A reruns and enforce exact McNemar sample-size sufficiency (80% power, alpha=0.05; e.g. n>=80 for 10 pp or n>=340 for 5 pp at d=0.10) before emitting any GO/DROP verdict, preventing underpowered small-sample tool-surface claims."
    }
  ]
}
```
