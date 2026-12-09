# Colab Ultra 20x Off-Host Training Program

**Status**: ACTIVE (operator lifted the 2026-11-24 training deferral on 2026-12-08 for **Colab-compatible off-host NVIDIA/CUDA jobs only**; local MI210/EPYC training stays deferred until kernel parity; Qwen4 own-harness RL stays **BLOCKED** by `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`)
**Row**: INF-89
**Domain**: inference-research
**Created**: 2026-12-08 · **Owner**: operator (Colab execution) + S3 (packaging/manifests in `epyc-inference-research/scripts/colab_prep/`) + S1/S2 (local MI210/Zen 5 screens & returned-artifact validation gates)
**Priority**: HIGH (dedicated ~200 G4-h/month external compute envelope)
**Workstream**: Research / Off-Host Training
**Scratch**: `/mnt/raid0/llm/tmp/colab-training-program/`
**Drive Checkpoints**: `MyDrive/epyc-colab-checkpoints/`
**Packaging Repo**: `epyc-inference-research/scripts/colab_prep/` (`README.md`, `colab_common.py`, `validate_colab_package.py`)

---

## Monthly Compute Budget & Burn Ledger (2026-12)

- **Quota:** Google AI Ultra 20x — **2,000 Colab compute units/month** (third-party planning estimate: **~180–220 RTX PRO 6000 / G4 GPU-hours** or **~110 H100 GPU-hours**, never additive; plus `$100/mo` Google Cloud credit kept unbudgeted).
- **Hard constraints:** NVIDIA/CUDA only (no ROCm), single GPU, **24 h hard session cap** (`<=20 h` active train + flush before hour 22), no reserved GPUs, never for live serving.
- **Checkpoint / resume contract (mandatory before any paid run):** Atomic SHA-256-verified checkpoints flushed to persistent Google Drive every `<=30 min` (retaining 2 generations) including weights, optimizer/scaler, scheduler, global step, CPU/CUDA RNG, dataset/shard cursor, tokenizer/token-ID map, and unit-burn log. Pass a 20-step interrupt-at-10 resume smoke before spending hours.
- **Local validation rule:** Every returning artifact (`.gguf` / `.safetensors` + SHA-256 manifest) must pass its owning domain's local MI210 (S1) and Zen 5 (S2) correctness, full-vocab verifier KLD (`<= A/A band`), and paired ABBA speed gates before adoption.
- **No-throwaway base-model rule (operator ruling, 2026-12-08):** Do **NOT** spend full multi-hour training runs (12–32 G4-h) on retiring `Qwen3.8-27B` weights (KV compressor & drafter projections are 0% transferable across base models). Aim immediate production runs (`BLOCK16`, `SELECTOR-FIT`) at **already-released `Qwen4-35B-A3B`**, and hold full `PHOTON-KV` training for **`Qwen4-27B` release** — while **approving a bounded `~1–2 G4-h` pipeline-verification smoke** (measuring real G4 unit burn rate, testing 20-step Drive interrupt-at-10 resume, and proving local C++ cache-rewrite plumbing end-to-end, especially if monthly units reset without rollover).

| Month | Pool (est. G4-h) | Committed Ceiling (Immediate + Smoke) | Burned (G4-h) | Units Burned | Remaining (est. G4-h) |
|---|---:|---:|---:|---:|---:|
| **2026-12** | **200.0 h** (180–220) | **6–15 h** (`Qwen4-35B-A3B` sweep/selector + 1–2h PHOTON smoke) | **0.0 h** | **0 / 2,000** | **~200.0 h** |

### Active Queue & Returned Artifact Ledger

| Queue | Box ID | Target Model & Gate | Status | Est. G4-h | Packaging (`scripts/colab_prep/`) | Drive Checkpoint / Returned Artifact SHA-256 |
|---|---|---|---|---:|---|---|
| **Immediate #1** | `COLAB-DF2-BLOCK16-SWEEP-1` | **`Qwen4-35B-A3B` DFlash2** (`INF-50`, post-`QWEN4-DFLASH-TAP-SOURCE-1`) | Ready (1h Phase-1 sweep) | ~1 h (16–32 h full) | Ready (`EIR@f7f624269`, Qwen4 enforced) | — |
| **Immediate #2** | `COLAB-SELECTOR-FIT-1` | **`Qwen4-35B-A3B` DFlash2** (`INF-50`, verify RadixArk top-16 lattice) | Ready (4–12h Colab) | 4–12 h | Ready (`EIR@f7f624269`, Qwen4 enforced) | — |
| **Smoke 1–2h / HOLD Full** | `COLAB-PHOTON-KV-COMPRESSOR-27B-1` | **Full -> wait `Qwen4-27B`** (`INF-59` GO `EIR@4a4133418`); **1–2h smoke OK on 27B** | Smoke approved (1–2h); full held for `Qwen4-27B` | 1–2 h smoke (12–24 h full post-`Qwen4-27B`) | Ready (`EIR@f7f624269`, 1-2h smoke default) | — |
| **HOLD (traces)** | `COLAB-DF2-FT1-REALIGN-PILOT-1` | **`Qwen4-35B-A3B` drafter** (`INF-50`) | Hold: post-lineup-swap fresh traces | 8–16 h | Ready (`EIR@a730ea494`) | — |
| **HOLD (stack)** | `COLAB-DISTILL-DWC-CDOPD-PILOT-1` | **`1.7B–4B` specialist** (`INF-50` / `RTG-09`) | Hold: post-stack + autopilot | 12–24 h | Deferred | — |
| **PARKED** | `COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1` | `Qwen4-35B-A3B` MTP (`INF-50` `EIR@756478c66`) | Parked (`+1.05 pp` vs SVD, `-0.8 pp` multi) | 2–6 h | Shelved (`EIR@4a68da0db`) | — |

---

## Track: colab-immediate-month1

Immediate Month-1 off-host Colab Ultra 20x jobs with **zero dependency on finalized orchestrator stack or live traces** (all train on frozen weights / public corpora / captured lattices).

### Backlog

- [ ] **COLAB-PHOTON-KV-COMPRESSOR-27B-1** [non-inference] Train a PHOTON-style learned KV compressor (using Lux@797e992c2 trainer math, ~10:1 chunk ratio + local window + landmarks) on Google AI Ultra 20x Colab against frozen Qwen3.8-27B 16 full-attention layers only (estimate: 12-32 G4 GPU-h, 24h checkpoint/resume), returning compact compressor weights (qwen-kv-compressor.safetensors) for local MI210/Zen 5 KLD, LongBench/RULER, and decode tok/s validation via post-prefill cache rewrite (forward-porting per-cell bias from 379bf8695).
      · done when: Colab-trained qwen-kv-compressor.safetensors archived with SHA-256 and local MI210 + Zen 5 validation receipt reports KLD, LongBench/RULER parity vs full KV, and 32K/256K decode tok/s.
      · gate: INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1        · inputs: `research/deep-dives/intake-20261208-dec8/w4a-photon-lux-rebuilt-code.md` `research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md`
      · 2026-12-08 (operator Month-1 Colab sequencing): **IMMEDIATE Queue #1** once S2's running `INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1` clears GO (trains on frozen full-attn KV captures; zero dependency on finalized stack or live traces).
      · 2026-12-08 (S3 W15 packaging prep — box stays `[ ]` OPEN pending off-host Colab Ultra 20x execution + local MI210/Zen 5 validation; `epyc-inference-research@3247cbd22`): landed `scripts/colab_prep/{colab_photon_kv_compressor_27b.{py,ipynb},manifests/colab_photon_kv_compressor_27b.manifest.json}` + updated `{README.md,make_notebooks.py,validate_colab_package.py}` + `tests/test_colab_prep_packages.py` (`51/51` PASS with torch in `dsenv`, `46` pass + `5` skipped on system `python3`, `validate_colab_package.py` PASS across all 5 packages, `0` ruff). Pins S2 receipt SHA-256 (`data/w36-q4k-fix-20261208/INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1.json`, `EIR@4a4133418` GO); enforces 16 full-attn layers (`3,7,...,63`, 24Q/4KV, `d=256`, `n_rot=64`, `freq_base=1e7`, recurrent GDN untouched), RoPE-free default pooling (`--use-rope-center-align` opt-in), zero-init rank-22 residual adapter, 24h Drive checkpoint/resume + 20-step interrupt-at-10 smoke, `qwen-kv-compressor.safetensors` + SHA-256 export, and strict budget-matched local MI210+Zen 5 gate (32K/64K full-vocab KLD `<= 0.02 nats`, 60-item retrieval drop `<= 2 pp`, decode `>= 1.05x`, post-prefill per-cell bias `379bf8695`). Remaining before paid Colab run: Q/K/V capture script + llama.cpp pooled-cell weight loader. [no-belief: build/landing]
      · 2026-12-08 (operator no-throwaway ruling): **HOLD full 12–24 G4-h run until `Qwen4-27B` release** (KV compressor weights are 0% transferable across base models). **Approved for bounded `~1–2 G4-h` pipeline-verification smoke ONLY** (measure real G4 unit burn rate, verify 20-step Drive interrupt/resume, and prove local C++ cache-rewrite plumbing end-to-end).
- [ ] **COLAB-DF2-BLOCK16-SWEEP-1** [non-inference] Colab Ultra 20x Rank #2/#3: Run DF2-BLOCK16 drafter first sweep on Colab Ultra 20x (estimate: ~1 G4 GPU-h initial sweep; 16-32 G4 GPU-h full block-16 run if sweep clears, 24h checkpoint/resume), returning df2-block16-Q8_0.gguf (with explicit dflash.block_size=16) for local MI210 + Zen 5 acceptance, KLD, and paired tok/s validation.
      · done when: Initial ~1 GPU-h Colab sweep receipt filed with GO/DROP; if GO, df2-block16-Q8_0.gguf SHA-256 + local MI210/Zen 5 paired acceptance and tok/s receipt filed.
      · 2026-12-08 (S3 W11 packaging prep — box stays `[ ]` OPEN pending off-host Colab Ultra 20x sweep + local GGUF validation; `epyc-inference-research@a730ea494`): landed `scripts/colab_prep/{colab_df2_block16_sweep.{py,ipynb},manifests/colab_df2_block16_sweep.manifest.json,validate_colab_package.py}` + `tests/test_colab_prep_packages.py` (`10/10` PASS, `0` ruff; enforces explicit `dflash.block_size=16` GGUF metadata, Phase-1 ~1 G4-h GO/DROP gate before Phase-2, and KLD `<= 0.005` + A/A band gate; operator question: keep Qwen3.8-27B target or retarget BLOCK16 to Qwen4-35B-A3B too?). [no-belief: build/landing]
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md`
      · 2026-12-08 (operator Month-1 Colab sequencing): **IMMEDIATE Queue #2** (~1 G4-h feasibility sweep; zero dependency on finalized stack or live traces; prefer Qwen4 DFlash2 once `QWEN4-DFLASH-TAP-SOURCE-1` lands, else 27B DFlash2).
      · 2026-12-08 (operator target ruling): **Immediate Queue #1 — explicitly target already-released `Qwen4-35B-A3B` DFlash2** (once `QWEN4-DFLASH-TAP-SOURCE-1` lands); do NOT sink full training hours into retiring `Qwen3.8-27B`.
- [ ] **COLAB-SELECTOR-FIT-1** [non-inference] Colab Ultra 20x Immediate Queue #3: Fit a trained top-16 candidate-lattice re-selector head on Colab Ultra 20x (estimate: 4-12 G4 GPU-h, single 24h-checkpointed session) following DF2-LAT GO (Holdout H=+0.274, LB95=+0.217, tau_B 5.647->7.193; first verify whether RadixArk Qwen4-35B-A3B DFlash2 exposes the same top-16 lattice or scope to 27B DFlash2), returning selector.safetensors + projection/layout metadata for local MI210 and Zen 5 acceptance, KLD, and paired tok/s validation.
      · done when: Offline replay matches live accepted counts exactly before fitting; Colab-trained selector.safetensors archived with SHA-256 and local MI210 + Zen 5 paired receipt verifies held-out acceptance >= +0.02, decode >= 1.05x, prefill >= 0.98x, and verifier KLD within A/A band.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md` `handoffs/active/speculative-decoding.md`
      · 2026-12-08 (operator Month-1 Colab sequencing): **IMMEDIATE Queue #3** (4-12 G4-h; backed by `DF2-LAT` GO `H=+0.274` / `LB95=+0.217`; zero dependency on finalized stack or live traces).
      · 2026-12-08 (S3 W13 packaging prep — box stays `[ ]` OPEN pending off-host Colab Ultra 20x execution + local MI210/Zen 5 validation; `epyc-inference-research@0d2e16eb5`): landed `scripts/colab_prep/{colab_selector_fit.{py,ipynb},manifests/colab_selector_fit.manifest.json}` + updated `{README.md,make_notebooks.py,validate_colab_package.py}` + `tests/test_colab_prep_packages.py` (`32/32` PASS with torch in `dsenv`, `29` pass + `3` skipped on system `python3`, `validate_colab_package.py` PASS, `0` ruff; wires `DF2Drafter` top-16 `candidate_selector` CE loss parity test, RadixArk Qwen4 vs 27B top-16 lattice pre-flight gate, fail-closed exact `0`-mismatch offline server-parity replay gate, 24h Drive checkpoint/resume, and local MI210+Zen 5 acceptance `>= +0.02`, decode `>= 1.05x`, prefill `>= 0.98x`, KLD `<= 0.005` + A/A band contract; updated `scripts/colab_prep/README.md` with finalized Month-1 Colab Ultra 20x queue #1/#2/#3 and HOLD/PARKED items). [no-belief: build/landing]
      · 2026-12-08 (operator target ruling): **Immediate Queue #2 — explicitly target already-released `Qwen4-35B-A3B` DFlash2** (verify RadixArk top-16 lattice geometry first); do NOT sink full training hours into retiring `Qwen3.8-27B`.

---

## Track: colab-deferred-and-parked

Deferred jobs waiting on post-lineup-swap fresh `<think>`/tool/code traces or post-autopilot stack finalization, plus parked low-ROI candidates.

### Backlog

- [ ] **COLAB-DF2-FT1-REALIGN-PILOT-1** [non-inference] Colab Ultra 20x Rank #1: Execute DF2-FT-1 (27B DFlash2 KL re-alignment pilot on served agentic traffic, target frozen; estimate: 8-16 G4 GPU-h pilot / 21-30 GPU-h full + regen, 24h checkpoint/resume), returning df2-ft1-*-Q8_0.gguf drafter weights for local MI210 + Zen 5 validation (KLD <= 0.005, :8083 temp-1 agentic acceptance lift over 0.29-0.39 baseline, paired ABBA decode tok/s).
      · done when: Colab-trained df2-ft1-*-Q8_0.gguf archived with SHA-256 and local MI210 + Zen 5 ABBA receipt confirms acceptance lift and decode tok/s delta with zero KLD regression.
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md`
      · 2026-12-08 (operator preference): target the new Qwen4-35B-A3B drafter (RadixArk attn_mix DFlash2 or 1207 MTP head after P1 baseline) rather than legacy 27B DFlash2.
      · 2026-12-08 (S3 W11 packaging prep — box stays `[ ]` OPEN pending off-host Colab Ultra 20x execution + local MI210/Zen 5 GGUF validation; `epyc-inference-research@a730ea494`): landed `scripts/colab_prep/{README.md,colab_common.py,colab_df2_ft1_qwen4_realign.{py,ipynb},manifests/colab_df2_ft1_qwen4_realign.manifest.json,validate_colab_package.py}` + `tests/test_colab_prep_packages.py` (`10/10` PASS, `0` ruff; enforces Qwen4-35B-A3B target, 24h Drive checkpoint/resume ledger, and KLD `<= 0.005` + A/A band export contract; remaining before Colab run: `--trainer` adapter wiring for Qwen4 + RadixArk/1207 pin after `QWEN4-DFLASH-TAP-SOURCE-1`/`QWEN4-MTP-1207-BENCH-1`). [no-belief: build/landing]
      · 2026-12-08 (operator Month-1 Colab sequencing — **HOLD**): defer off-host execution until Qwen4-35B-A3B lineup swap lands and produces fresh, non-stale `<think>`/tool/code orchestrator traces (no non-stale traces available yet).
- [ ] **COLAB-DISTILL-DWC-CDOPD-PILOT-1** [non-inference] Colab Ultra 20x Conditional Rank #4/#7: Run a budget-matched Colab distillation pilot comparing DWC restricted-KL (intake-3645, estimate: 8-16 G4 GPU-h) vs CD-OPD causal step selection (intake-3727, estimate: 16-32 G4 GPU-h, noting 56.8% top-1 causal selector precision) on a small drafter/student, returning Q8_0 GGUF artifacts for local Zen 5 + MI210 KLD and acceptance/eval validation after Ranks #1-#3.
      · done when: Paired DWC vs CD-OPD student Q8_0 GGUF artifacts archived with SHA-256 and local Zen 5 + MI210 KLD, acceptance, and benchmark receipt filed.
      · gate: COLAB-DF2-FT1-REALIGN-PILOT-1        · inputs: `research/deep-dives/intake-20261208-dec8/d11-splice-recycling-cdopd-colab.md` `research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md`
      · 2026-12-08 (operator Month-1 Colab sequencing — **HOLD**): defer off-host execution until serving stack is finalized and tuned with autopilot (target 1.7B-4B orchestrator specialist once stack stabilizes).
- [ ] **COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1** [non-inference] Colab Ultra 20x Rank #2: Fit FlashHead-style cluster centroids for the Qwen4-35B-A3B MTP / DFlash2 draft head on Colab Ultra 20x (estimate: 2-6 G4 GPU-h, single session), returning qwen4-mtp-clusters.safetensors for local Zen 5 + MI210 draft acceptance and prefill/decode tok/s validation (verify head kept exact).
      · done when: Cluster centroid artifact archived with SHA-256 and local Zen 5 + MI210 paired receipt compares FlashHead clusters vs top-65536 and full 248k draft vocab on acceptance and tok/s.
      · gate: QWEN4-FLASHHEAD-OFFLINE-SCREEN-1        · inputs: `research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md` `research/deep-dives/intake-20261208-dec8/w4b-colab-training-reeval.md`
      · 2026-12-08 (S3 W12 packaging prep — box stays `[ ]` OPEN pending off-host Colab GPU cluster fit & held-out validation; `epyc-inference-research@4a68da0db`): landed `scripts/colab_prep/{colab_flashhead_qwen4_cluster_fit.{py,ipynb},manifests/colab_flashhead_qwen4_cluster_fit.manifest.json}` + validator & `tests/test_colab_prep_packages.py` (`15/15` PASS with torch / `14` pass + `1` skip without torch, `0` ruff); pins S2 `EIR@756478c66` receipt SHA-256 `17886701...af73`, enforces raw-mean `int8` `c=7760, b=32, p=512` (forbids `fp32` `c=15520` by default), and gates held-out GO/DROP against SVD `r=128 -> top-8192` (`97.17%` top-1, `50.6 MB`, plus multilingual/high-ID non-regression). [no-belief: build/landing]
      · 2026-12-08 (operator Month-1 Colab sequencing — **DEPRIORITIZED / PARKED**): S2 `EIR@756478c66` showed only +1.05 pp top-1 over existing SVD `r=128` (`98.22%` vs `97.17%`) and -0.8 pp multilingual regression (`95.4%` vs `96.2%`); S3 packaging retained (`EIR@4a68da0db`), hold GPU spend unless a future model breaks SVD `r=128`.
### Dec 9, 2026 Morning Brief — Monitors & Closures (`intake-3757..intake-3814`, zero checkboxes)
- **M5 (`INF-89` Colab backlog & Qwen4 own-harness RL governance record, `intake-3769,3772`):** Zero new Colab training jobs added today; existing `1–2 G4-h` `COLAB-PHOTON-KV-COMPRESSOR-27B-1` smoke is enriched by `INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1` (`C2` per-head constant-bias control + key-token KLD). Qwen4 own-harness RL remains **BLOCKED** by `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO` (`-8.00 pp`) — `intake-3772` (2B financial-tool RLVR) is a different regime and does not unblock it.
- **K4 (Terminal-RSI non-Colab closure, `intake-1996` v3, `intake-3774,3775`):** Knowledge-only / declined — requires multi-node Ray + 256k context + Daytona cloud sandboxes (violates Colab single-GPU envelope); `Teriminal-RSI` HF typo confirmed authors' own bidirectional link; no weight download or Colab row (`research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md`).
