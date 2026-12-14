# 2026-12-14 — Research Intake (Dec 14 Monday Morning Brief)

## Summary
- **Lane head:** `c3309ebad7cfed7f69b593cea375864df8c4e29c` (live champion `production-consolidated-v13.1@b50185a54`; E23 AutoPilot Wave 5 active)
- **Sources ingested:** `27` submitted external sources (`1` dated re-encounter `intake-3881` PiedPiperKV v1 + `26` new entries `intake-4008..intake-4033`) + `8` Stage-2b Wave-1 expansions (`intake-4034..intake-4041`: `Liger-DSA`, `DoSA`, `Guess-Verify-Refine`, `TableTune`, `ROCm InferaSim`, `HIGGS`, `Purified OPSD`, `CATS`) = **`35` total sources** (`34` brand-new entries, `4,037` total index entries).
- **Verification & Audit:**
  - `33/34` new entries `dive-verified` with **`154/154` (`100%`)** raw anchors cryptographically verified (`anchor_mark: found=true`).
  - `1` entry (`intake-4016` `gitlab.inria.fr/bramas/treecode-attention`) kept honestly `stage1-unverified` (`PARTIAL`) due to an Anubis Proof-of-Work anti-bot challenge on the HTTP raw endpoint (not bypassed; repo inspected via standard `git clone @30e765bf175d`; all BIRCH-TC metrics anchored under companion `intake-4015` `2612.18616v1`).
  - SC76 independent second-reader entailment audit (`4x Haiku`, `154/154` pairs): `71` entailed, `83` partial, `0` swapped indices, `0` contradictions.
  - Stage-4 post-reconciliation `validate_intake.sh --plan-file ... --session-file ...` **PASS (`EXIT=0`)**, `DIFF-GATE: 14 touched open boxes, 0 failing`, `index_state.py --check: 0 problem(s)`.
- **Artifacts landed:**
  - Deep dives: `research/deep-dives/intake-20261214-dec14/{README,d01..d08,w1a..w1c}.md` + digest via `intake_dive_digests.py --ids 4008-4041`.
  - **14 new handoff boxes + 14 compiled briefs (`0` `--force-quality` overrides):**
    - **S1 (MI210 GPU — 1 box):** `QSA-GVR-TOPK-1` (`long-context-program.md`; measured `0.604`/`0.547` consecutive-step overlap on our saved 32K/130K `indexer_top_k` traces; targets `k_top_k_w34c` `6.38–9.16%` of decode wall bit-exactly).
    - **S2 (EPYC 9655 CPU — 5 boxes):** `TPOOL-NSEQ-GUARD-1` (`numa-placement-and-contention.md`; confirmed latent bug at `src/llama-context.cpp:2301`), `MOE-CASE-ALPHA-1` (`cpu-decode-roofline-program.md`), `Q38FN-MTP-DEPTH-SAMPLED-RECHECK-1` (`speculative-decoding.md`), plus offline CPU screens `QSA-LIGER-GROUPING-RECALL-SCREEN-1` & `BIRCH-FARFIELD-OFFLINE-ARM-1` (`long-context-program.md`).
    - **S3 (Orchestrator / SSOT / Offline — 8 boxes):** 4× E23 AutoPilot/EVL14 hardening (`EV14-WIRE-INVALIDATE-1`, `AP-PREDECLARE-EFFECT-1`, `AP-PROPOSER-GENWISE-EVAL-1`, `EV-ADAPT-TEST-GAP-1` across `eval-tower-program.md` & `autopilot-program.md`), `AKX-FPA-GFX90A-1` (`autokernel-akx-program.md`), `KPF-CKPT-GEOMETRIC-RETENTION-1` & `AQUAKV-HYBRID-PREDICT-PROBE-1` (`kv-cache-program.md`), and `ROUTE-MOER-SHADOW-1` (`routing-program.md`; with S2/S1 read-only tap support if needed).
  - **Deferred/Monitor (`M1`–`M3`, `0` new Colab G4-h) & Knowledge (`K1`):** `ExLlamaV3 v1.7.4` (`>2M` trigger), `DoSA` (`>=512K` sparse prefill), `KVCC` (no code), `BudgetSpec` (batched `np>=4`), `PR #34584` (`DP2 +30.43%` vs TP2), `HIGGS` (DP reference), `intake-3881` PiedPiperKV re-encounter, `MinCPSD`/`Purified OPSD` (`0 G4-h`; Qwen4 RL stays blocked), and `--kv-unified` HTTP 500 hazard (`intake-4024`).
  - **9 explicit declines:** `#34606` (`gfx906`-only + `<=128`-row cap), `llm.asm#265` (`0.00%` HIP graph wall time), `#34639` (`GGML_IQK=1` multi-row already live), `Downshift`, `PivotDraft`, `Liger-DSA`, `TableTune`, `ROCm InferaSim`, and `CATS`.
