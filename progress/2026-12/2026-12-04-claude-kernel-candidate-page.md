# 2026-12-04 — Claude session: Kernel R&D page follows the champion candidate

- **`/loop` rebuilt around the unified champion candidate** (`b9b1a1b89`, `59f919828`), in the production
  site's section order: identity, promotion gates, candidate vs production, commits past production,
  lanes ahead, roofline headroom. AutoKernel-loop panels unchanged, collapsed in `#sec-akloop`.
- **No hand-maintained status.** The candidate is the tip of ONE stable branch, `champion/llama-cpp`
  (created at `9811e364a` = `experimental/s1-v12-candidate-20261204`), read live by `/api/candidate`.
  Gates and measured cells are commit-bound receipts in `data/champion/receipts/`; a gate counts only at
  the exact commit the branch points at, so every advance resets the gates.
- **Tool:** `scripts/kernel/champion.py` (`adopt`, `receipt`, `cell`, `status`, `verify`); called from the
  kernel-promotion skill (steps 1, 5, 9) and described in `docs/reference/kernel-manifests/README.md`.
- **Live state at deploy:** v12 candidate @ `9811e364a`, 38 commits past v11; MI210 gate PASS at tip;
  CPU gate PASS recorded at `96dc34adc` (18 commits behind, not counted); no-regression pending.
- **Resolved 2026-12-05 (S1):** `v12_mi210_gate_receipt.json` (EIR `1ebd9df99`) recorded
  `b_backend_ops: ok_lines 0` because of a regex parser bug in the receipt writer; the op tests did run
  and pass on MI210 ROCm0 (100/100: TOPK_QSA 4/4, LIGHTNING_INDEXER 96/96). S1 pushes the repaired
  receipt and raw log to epyc-inference-research.

Next: S2 — re-run the CPU gate on `champion/llama-cpp` @ `9811e364a` and record it with `champion.py receipt`.
