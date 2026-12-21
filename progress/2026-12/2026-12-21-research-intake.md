# 2026-12-21 research intake — `intake-20261221-dec21`

Landed 43 new entries `intake-4389`..`intake-4431` plus an in-place re-encounter update to `intake-4304` (MITNC-1.0 vs README MIT reconciliation, PR #8 cross-reference, live :8198 GPU `--lora` note).
Plan: `research/deep-dives/intake-20261221-dec21/stage3-plan.md`.

- **Quality:** `stage2-quality/v1` PASS exit=0, 0 findings, 0 waivers across 44 entries. SC76 audit: 344 claim groups, 0 `not_entailed` after 14 overrides.
- **New tasks (P1..P3):** `SPEC-ZE-TREE-PROTO-1`, `SPEC-TRIDENT-FREE-RUNNING-GATES-1`, `QSA-GLOBAL-LRU-WARMUP-REPLAY-1`.
- **Fold (no new box):** F1 Lanyon forensic audit (0 IEEE-754/Flocq proofs, 394 literal x0.0, 4 unproved bugs) into `autokernel-loop.md` as a correctness-authority governance rule.
- **Monitors:** M1 MZE relaxed speculative decoding (+12.1% tokens); M2 MFlashKV trained lookahead / FP4 Softmax Pool; M3 PTE-tuning cached GateViews (CPU BF16 only); M4 Laminar PMA pooling + pass^k reporting.
- **Declines:** Lazarus CRC cryptanalysis, Laminar biology weights (CC BY-NC 4.0), TRIDENT zero-writeback refiner.
- **Colab:** 0.0 G4-h added; 2,235.76 CU preserved.
- **Operator-approved follow-up `[non-inference]` tasks (2026-12-21):** `AK-ADVERSARIAL-BOUNDARY-ORACLE-1` (Lanyon F1 boundary fixtures) and `EVAL-PASS-POW-K-REPORTING-1` (Stanford `d44` unbiased `pass^k` repeatability in `eval_tower_summary_validator.py`).
