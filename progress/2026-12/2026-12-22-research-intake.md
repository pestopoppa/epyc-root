# 2026-12-22 — Research Intake (`intake-20261222-dec22`) + 4-Path Fleet Escalation/Latent-Transfer Deep Dive

- **Run ID:** `intake-20261222-dec22` (`format_version: 2`, `plan_sha256=137d7748f0d48325e0eab06160844b72862beeb13ccb7577dd300b0dfce5e937`)
- **KB Range:** `intake-4432`..`intake-4457` (`16` submitted primary URLs + `10` Stage-1/Stage-2b Wave-1–2 expansions = `26` total entries; `intake-001..4431` preserved byte-for-byte; `meta-models/muse-inference` excluded as `intake-4347`; `Zip-NeRF` `intake-4446` cleanly declined at Stage 1)
- **Verification Gates:**
  - `stage2-quality/v1`: **`PASS exit=0`**, `13/13` frontier Stage-2/2b workers (`7` `claude/opus --effort high` + `6` `codex/gpt-6.1-sol high/medium`), `0` findings, `0` waivers.
  - Strict anchors & script marks: **`288/288` verified (`0` errs, `0` mark errs)**.
  - Claim-grouped SC76 audit (12-shard `claude/sonnet --effort low`): **`PASS exit=0`**, `251` claim groups (`220 entailed`, `31 partial_ok`, `0 not_entailed`, `missing=0`).
  - Stage-4 `validate_plan_payload` + `intake_box_lint` + `DIFF-GATE` + `index_state.py --check`: **`0` errors**, **`13/13` `epyc.brief.v1` sidecars `fresh`**, **`0` hub index problems**.
- **Archived Reports (`18` files):** `research/deep-dives/intake-20261222-dec22/` (`w0_1..w2_2` primary dives, `path1..path4` fleet escalation/latent-transfer specialist reports, exact `stage3-plan.md`), plus wiki digest `research/deep-dives/intake-digests/`.

## Newly Filed Boxes (`13` total: `11` `[non-inference]` + `2` `[inference]`)

| Packet | Task ID | Class | Location | Target Repo / Lane |
|---|---|---|---|---|
| P1 | `SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1` | `[non-inference]` | `handoffs/active/speculative-decoding.md:382` | `epyc-llama` (`test-kpf-rs1-state-hash`, HIP pad-block determinism) |
| P1 | `QUANT-GLIMMER15-RCO-ARM-1` | `[inference]` | `handoffs/active/model-evaluation-queue.md:260` | `epyc-inference-research` / v14 Glimmer Phase B (`MODEL-GLIMMER15-30B-V14-PORT-AND-EVAL-1`) |
| P1 | `QUANT-LOYAL-TQ1-FWHT-PORT-1` | `[non-inference]` | `handoffs/active/quantization-and-low-bit.md:478` | `epyc-llama` experimental v14 (`fwht.cu`, `TQ1_0`, explicit-post) |
| P2 | `MEM-SWM-LITE-AND-RETRO-FLAG-1` | `[non-inference]` | `handoffs/active/memory-program.md:213` | `epyc-orchestrator` (`orchestration/repl_memory/`) |
| P2 | `EVAL-SERVELEARNBENCH-PILOT-1` | `[inference]` | `handoffs/active/eval-tower-program.md:415` | `epyc-orchestrator` / `:8070` Banking L1 (gated on `MEM-SWM-LITE-AND-RETRO-FLAG-1`) |
| P3 | `HARNESS-NOCA-CONTAIN-AND-TXN-1` | `[non-inference]` | `handoffs/active/harness-program.md:456` | `epyc-orchestrator` (`edit_transaction.py`, `attempt_ledger.py`, `D-RI-CONTAIN`) |
| P3 | `HARNESS-LICENSE-ADMISSION-FIX-1` | `[non-inference]` | `handoffs/active/harness-program.md:460` | `epyc-orchestrator` (`src/autopilot_core/data_admission_guard.py` — live security fix!) |
| P4 | `EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1` | `[non-inference]` | `handoffs/active/benchmark-suites.md:667` | `epyc-orchestrator` (`tu_mh1_shared_acceptance.py`, `tier_specs.py`, immutable T4 manifest) |
| P5 | `COLAB-MOONSHINER-SIDECAR-AND-TOS-1` | `[non-inference]` | `handoffs/active/colab-training-program.md:114` | `epyc-inference-research` (`scripts/colab_prep/`, `0 G4-h`, `DISTILL-TEACHER-TOS-GATE-1`) |
| P6 | `ESC-UNIFIED-CONTROL-EVAL-1` | `[non-inference]` | `handoffs/active/context-and-token-economy.md:101` | `epyc-orchestrator` (Path 4 Arm 1 control + 5-arm evaluator + 4 live wiring fixes) |
| P6 | `ESC-QSA-VERBATIM-SLICE-SCREEN-1` | `[non-inference]` | `handoffs/active/context-and-token-economy.md:105` | `epyc-inference-research` / `epyc-llama` (Path 2 Stage A offline QSA screen, `0 G4-h`) |
| P6 | `ROUTE-ACT-PROBE-DEADEND-SCREEN-1` | `[non-inference]` | `handoffs/active/routing-program.md:268` | `epyc-orchestrator` / `epyc-llama` (Path 3 offline `~1 us` DFlash2 residual probe + `TransLatent`) |
| P6 | `COLAB-LATENT-ROTATION-STEER-SCREEN-1` | `[non-inference]` | `handoffs/active/colab-training-program.md:118` | `S4: Colab` (Path 1 Phase 0A `<=1.5 G4-h` approved cap -> Phase 0B CPU; soft-prefix `DROP`ped) |

## Governance, Monitors & Colab Budget
- **Monitors (`M1`–`M4`) & Closures (`K1`–`K2`):** Durable prose recorded across `speculative-decoding.md`, `autokernel-akx-program.md` (`FerroTorch` `dive-overturned`), `harness-program.md` (NOCA `:8090` collision documented), `memory-program.md`, and `eval-tower-program.md` (OSWorld `2.0` vs `2.1` & AutomationBench public-30 reconciliation).
- **Operator Approvals (`2026-12-22T11:09Z`):** Approved `P1`–`P5` (`0.0 G4-h`), `P6` (`<=1.5 G4-h` Colab Phase 0A hard cap out of `~169 G4-h` / `2,091.85 CU` remaining; soft-prefix `llama_batch.embd` explicitly `DROP`ped), and `DISTILL-TEACHER-TOS-GATE-1` (self-hosted open-weight teachers only; commercial CLI trajectories blocked).
