# 2026-12-10 — Research Intake Morning Brief (`intake-3815..intake-3873`)

- **Session:** `dec10-2026-morning-brief` | **Approved Stage-3 Plan:** `research/deep-dives/intake-20261210-dec10/stage3-plan.md` (`sha256:22f643c359378e1f`)
- **Corpus:** 31 submitted sources (`26` new external `intake-3815..3840`, `1` inline `@SethBurkart` `intake-3841`, `4` KB re-encounters: `intake-112`, `intake-2467`, `intake-2988`, `intake-2999`) + 32 expansions across **3 Stage-2 waves** (`3842..3873`) = **59 new entries** (`58` `dive-verified`, `1` `stage1-unverified`).
- **Verification:** `244/244` (`100%`) raw anchors stamped `found: True`; per-claim `haiku` second-reader audit `181 yes / 60 partial / 3 no` (`intake-3856[1]`, `3861[3]`, `3863[3]` excluded from plan proof).
- **Stage-4 Filing (`8` packets, `13` checkboxes + `13` compiled briefs, `6` monitors, `6` closures; frozen champion `fdfabc802` untouched):**
  - `P1` (`kernel-champion-and-promotion.md`, post-v12 `[inference]`): `MI210-DPP-WARP-REDUCE-MAX-1`, `MI210-WVSPLITK-WHOLE-ROW-GEMV-1`.
  - `P2` (`speculative-decoding.md`, zero-Colab `[non-inference]`): `INF50-HIDRAFT-AND-WIN256-PROBE-1`, `INF50-DMTP-27B-AND-Q38FN-REPLAY-1`, `INF50-PLASM-2BIT-HEAD-SCREEN-1`.
  - `P3` (`quantization-and-low-bit.md`): `IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1`.
  - `P4` (`kv-cache-program.md`): `KPF-INDEXER-ROLLBACK-AND-BYTE-BUDGET-1`, `KPF-STAGED-DISK-CONVERSATION-1`.
  - `P5` (`long-context-program.md`): `INF59-AUTHORITY-TIER-AND-SOCKET-SCREEN-1`.
  - `P6` (`context-and-token-economy.md`): `CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1`.
  - `P7` (`eval-tower-program.md`, urgent bugfix): `EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1` (fixes verified target-score-drop admission defect in `epyc-orchestrator@b79e4975` + InfraRSI noise-calibrated gate).
  - `P8` (`memory-program.md`, `harness-program.md`): `REPL-EMB-LIMIT-RRF-CONTROL-1`, `HARNESS-BROKER-STDOUT-FD-HANG-1`.
- **Colab (`INF-89`):** Zero new Colab training jobs added (`M1`); Qwen4 own-harness RL remains BLOCKED (`-8.00 pp`).
- **[x] ** (): Fixed verified  target-drop  & missing/NaN admission defect fail-closed; added InfraRSI confirmation re-run, A/A noise-floor tau calibration, , , and distinct rejection classes ( targeted pytest + ruff PASS).
- **[x] ** (): Reproduced 5s inherited-stdout-FD hang in ; fixed with leader-exit polling, cgroup/pgroup cleanup, and 100 ms bounded final drain ( targeted pytest + ruff PASS).
