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

### Dec 10 Non-Inference Task Closures (Live)
- **[x] `EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1`** (`epyc-orchestrator@f1c6d7a6`): Fixed verified `EvoSkillQA` target-drop `1->0` & missing/NaN admission defect fail-closed; added InfraRSI confirmation re-run, A/A noise-floor tau calibration, `check_reopen_protect`, `build_experience_record`, and distinct rejection classes (`99` pytest + ruff PASS).
- **[x] `HARNESS-BROKER-STDOUT-FD-HANG-1`** (`epyc-orchestrator@1d7e7d88`): Reproduced 5s inherited-stdout-FD hang at `broker_v6.py:1197`; fixed with leader-exit polling, cgroup/pgroup cleanup, and 100 ms bounded final drain (`9` pytest + ruff PASS).
- **[x] `REPL-EMB-LIMIT-RRF-CONTROL-1`** (`epyc-orchestrator@8739e2cc`): Added 46-doc LIMIT-small + synonym control cell (`scripts/benchmark/repl_emb_limit_control.py`, `7` pytest + ruff PASS); confirmed `RRF_K=60` demotes exact BM25 hits (`424/2070` at 256d, `137/2070` at 768d) and real CPU GTE-ModernColBERT lowered recall@2 (`0.926 -> 0.821`).
- **[x] `CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1`** (`epyc-orchestrator@896d3f4d`): Fixed 3 live defects (tool catalog now rendered after system/developer messages and before history; compaction preserves system/developer authority spans verbatim from request roles and relabels spoofed tool-output tags; compaction telemetry accepts `prompt_tokens`/`extra_requests`/`tool_call_errors`; added `PrefixFreezeAuditor`; `371` pytest across 15 files + ruff PASS; zero CC-BY 3.0 imports).
- **[x] `INF50-PLASM-2BIT-HEAD-SCREEN-1`** (`epyc-inference-research@0539ad3ef`, **DROP**): Screened on 1,520 real captured Qwen4 draft hidden states (`mtp_hc_head.f32`); plasm 2-bit chunk-winner hit `98.88/84.08/79.56%` top-1/8/16 (global top-256 `100/99.99/99.89%`) at `135.64 MB/tok`, exceeding the `60 MB/tok` gate vs FlashHead (`98.22/94.10/92.81%` at `51.58 MB/tok`) and SVD r=128 (`97.17/91.62/89.29%` at `50.60 MB/tok`).
- **[x] `IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1`** (`epyc-inference-research@da808b95d`): Sampled 42 real deployed GGUF tensors (`Q8_0` `0.409`, `Q4_K` `0.151`, `IQ4_XS` `0.107 bpw` << `1.5 bpw` -> **MINE DROP**; BF16 indexer-only `5.300 bpw`); PAIR1 `21x65536` FP16 numerical parity PASS (63 signed-zero / 601,886 unrounded strict diffs noted) + 84-cell Zen 5 AVX-512 screen + INF-80 provenance validator (`27` pytest + ruff PASS).
