# 2026-12-17 — Daily Research Intake (`intake-20261217-dec17`)

## Summary
- **Scope:** Dec 17, 2026 Morning Brief — `79` submitted sources (`61` new external + `6` inline = `67` primary `intake-4168..4234` + `12` exact KB re-encounters) + `5` Stage-2b Wave-1 literature expansions (`intake-4235..4239`: `llama.cpp#34893`, `vllm#67445`, `gpu-verifier/sentryward`, `Yingming-Mao/SpillKV`, `Adamlong3/ReTree`) = **`84` evaluated entries (`72` new)**.
- **Verification:** `64/72` new entries cryptographically anchored (**`261/261` `found: true`**, `8,216` total verified marks); `8` honestly kept `stage1-unverified` (`6` inline `intake-4229..4234` + `2` PDF-only `intake-4182` SentryWard, `intake-4194` Frames — zero unverified numbers quoted in Stage 3/4 prose). SC76 6-batch Haiku entailment audit resolved to **`0` remaining `not_entailed` / `swapped_index`**.
- **Hard Operator Rule (Note 23):** **Nemotron 3.5 Decision 8B (`intake-4214..4216`) recorded only — `0` test plans created.**
- **Colab INF-89 Budget:** Committed ceiling updated `9–19 h` -> **`14–34 h`** (`+5–15 G4-h` approved `DSpruce` shortlist correction-head pilot `COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1`, `0.0 h` burned of `~200 G4-h/mo`); Voyage AI `ilogs` (`2–6 G4-h`) **DECLINED** (`0 G4-h`); `SpillKV` (`<=4 G4-h`) held **`M2` monitor (`0 G4-h`, Wave-1 confirmed no public trainer/weights yet)**; Qwen4 own-harness RL (`ArtRL`) stays **BLOCKED** (`HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp`).
- **Key Direct Answers (`d06.md`, grounded in live `/proc` + `/props`):**
  - `:8070` (`PID 1577138`, Qwen4-35B-A3B `Q4_K_M`, `speculative.types=none`) vs DGX Spark `Lean v3`: not an apples-to-apples hardware win; three transferable non-NVFP4 levers (`DF2-COMPACT-VOCAB-SUBHEAD-1`, `DF2-SURVIVAL-CUTOFF-AND-REPLAY-1`, local `rs_replay` chain audit).
  - `FactorioBench`: separate **T5** candidate, NOT a T4 replacement (keep local 60-task T4 `44/60 = 73.3%` intact).
  - `MaxCrush DS41F` 96 GB: not ready to swap (closed `invram-run`, `91.47–94.02 GiB` VRAM + `24.32 GiB` host Engram RAM does not fit on one 64 GiB MI210, no paired KLD vs running `DS41F-1214 AD-MXFP4+LoRA`).
  - `EXO 2x M5 Ultra` (`intake-4230` quarantined): local `1214` gap prepped in `DS41F-1214-GAP-96T-DSPARK-PREP-1` (`48T->96T` + `80 C` DIMM A–F stop, compatible `1214` DSpark, matched `np` scaling).
  - `TableFree` Qwen4 (`-22.9 pp` TriviaQA): graphene side-quest carryover explicitly retained inside `MODEL-QWEN4-VARIANT-SCREEN-PREP-1`.

## Landed Work Packages (`16` Boxes — `10 [non-inference]`, `6 [inference]`) & Dispatch Triage

### Immediate Spare-Core Execution (`10 [non-inference]` -> `S3`, coordinated with `S0`)
1. `COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1` (`colab-training-program.md`) — Audit/fix `memento_sft.py:811` per-micro-batch mean-loss grad-accum + stochastic-rounding site inventory (`0 G4-h`).
2. `COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1` (`colab-training-program.md`) — Package approved `5–15 G4-h` Qwen4 `DSpruce` correction-head pilot in `scripts/colab_prep/`.
3. `SKILLBANK-ICSL-PRUNE-COUNTERS-1` (`routing-program.md`) — Add `ICSL` `offered/picked/reward` counters + offline A/B replay on `SkillBank`.
4. `HARNESS-DIAG-RAS-AND-NANOCODE-CI-1` (`harness-program.md`) — Fold `2612.26833` RAS conditions + Nanocode CI-denominator + timeout/overflow/re-read checks into offline tagger.
5. `EVAL-FACTORIO-T5-VERIFIER-PILOT-1` (`eval-tower-program.md`) — Separate T5 two-world FactorioBench verifier/adapter spec + `tier_specs.py:679–690` / T4 provenance.
6. `AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1` (`autokernel-akx-program.md`) — Hyperloom 3-arm ablation, Lachesis metadata, `gfx90a` release/acquire LDS litmus fixtures, SentryWard AMD adapter spec (AutoKernel loop stays hard-held).
7. `DS41F-1214-GAP-96T-DSPARK-PREP-1` (`deepseek-v41-flash-evaluation.md`) — Offline `DS41F-1214` `48T` vs `96T` + `80 C` DIMM A–F + `DSpark` prep & `MaxCrush` codec/KLD evidence packet (hands off live execution to `S2`).
8. `SPEC-RETREE-AND-OCYROE-PROBE-1` (`speculative-decoding.md`) — Offline `ReTree` sibling-recovery & `Ocyroe` LSE mask comparison vs exact `AK-DTREE`.
9. `SPEC-LUCKYSPEC-COPRUNE-REPLAY-1` (`speculative-decoding.md`) — Offline Qwen4/DS41F `CoPrune` router-union byte/accuracy replay (`DriftGuard` isolated).
10. `MODEL-QWEN4-VARIANT-SCREEN-PREP-1` (`model-evaluation-queue.md`) — Offline conversion/load/metadata parity checklist for `Lean v3` attention-delta, `HyperAlignment` scale-1.0, `TableFree` + graphene carryover.

### Staged / Queued Next Silicon Window (`6 [inference]` -> `S1` GPU / `S2` CPU / `S3` AutoPilot)
- **S1 (`MI210 Pure-GPU`, 5 boxes):** `DF2-DRAFT-SHARED-COMPUTE-BUF-1` (`#34202`), `MOE-CACHE-HOST-SWIGLU-KLD-FIX-1` (`#34973`, CPU leg cc `S2`), `DF2-COMPACT-VOCAB-SUBHEAD-1`, `DF2-SURVIVAL-CUTOFF-AND-REPLAY-1`, `HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1`.
- **S3/S0 + S2 (`Prompt Cue`, 1 box):** `PROMPT-VERIFY-BEFORE-WRITE-AB-1` (`context-and-token-economy.md`, three-budget `prompt_cue` A/B on `:8070`/`:8074`). **S2** also receives handoff-ready prep for `DS41F-1214` `48T->96T` + `DSpark` once `DS41F-1214-GAP-96T-DSPARK-PREP-1` lands.

## Final Session Closeout (2026-12-17 13:46Z)
- **Stage-4 Commit:** `epyc-root@1a8b1f5ac` (`58` files, `16/16` fresh sidecar briefs, `0` DIFF-GATE failures, `4,235` index entries validated `EXIT=0`).
- **Post-Dispatch Execution Status (`8/16` `[x]` CLOSED, `7/16` offline-prepped/packaged, `1/16` queued):**
  - **S0 (`541e9cc0e`):** Closed `4` boxes (`SKILLBANK-ICSL-PRUNE-COUNTERS-1`, `HARNESS-DIAG-RAS-AND-NANOCODE-CI-1`, `EVAL-FACTORIO-T5-VERIFIER-PILOT-1` at `epyc-orchestrator@50ca6026`, `118/118` pytest; `COLAB-GRAD-ACCUM-TOKEN-NORM-AUDIT-1` at `EIR@f405620ae`, `4/4` pytest, `0 G4-h`). Confirmed no 60-task T4 manifest exists on disk (marked unlocated/external).
  - **S3 (`9b3d4367f`):** Closed `3` boxes (`AKX-LACHESIS-LITMUS-AND-SENTRYWARD-1`, `SPEC-RETREE-AND-OCYROE-PROBE-1`, `MODEL-QWEN4-VARIANT-SCREEN-PREP-1`); packaged `COLAB-DSPRUCE-CORRECTION-HEAD-PILOT-1` offline (`EIR@c64789bbb`, `[ ]` awaiting Colab G4).
  - **S2 (`cfb2d99c6`):** Closed `DS41F-1214-GAP-96T-DSPARK-PREP-1` (`EIR@2cb0789bd`, `16/16` pytest, DIMM A–F `80.0 C` guard); logged `SPEC-LUCKYSPEC-COPRUNE-REPLAY-1` (`[ ]` awaiting Qwen4 traces/weights/live rollout; real `[1088, 40, 6]` DS41F `code`/`prose` replay at `W=8, k_min=2` cut unique experts `-48.3%`/`-47.4%`, Hybrid MI210 `cap=39` `CoPrune-Cost` modeled time `-59.5%`/`-53.5%`).
  - **S1 (`f967901c7`):** Wrap-Up #353 completed zero-GPU offline prep across all `5` queued MI210 `[inference]` boxes (`EIR@219d10827`, `[ ]` awaiting next inter-wave/v14 GPU window).
  - **Remaining Queued (`1`):** `PROMPT-VERIFY-BEFORE-WRITE-AB-1` (`[ ]` `[inference]` staged `prompt_cue` three-budget A/B).
- **Multi-Day Session Totals (Dec 15–17):** Dec 15 brief (`ecc13a104`, `48` sources, `14` boxes), NeurIPS 2026 full-conference review (`67ff1b5b0`, `9,114` papers triaged, `39` Tier-S/A entries, `21` boxes), Dec 16 brief (`81f4ef6e4`, `45` entries, `12` boxes), Dec 17 brief (`1a8b1f5ac`, `84` entries, `16` boxes).
- **Hygiene:** Terminated `11` idle Dec 15 subagents (`kill_all`), `0` background tasks, `0` stale push locks, temp worktrees/branches pruned, `kept (referenced)`. Note: `/mnt/raid0/llm/tmp/dive-20261216` and `dive-20261217` already removed; permanent raw anchors remain in `/mnt/raid0/llm/state/vidya/raw-anchors`.
