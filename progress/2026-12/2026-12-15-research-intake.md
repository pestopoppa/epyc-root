# Research Intake Progress — 2026-12-15

## Dec 15, 2026 Morning Brief (`intake-4042..intake-4085` + 4 re-encounters)
- **Scope:** 40 submitted sources (4 exact re-encounters: `intake-2772` FlashStates zero commits since Nov 21, `intake-014` ReAct, `intake-018` Toolformer, `intake-030` Lost in the Middle; 36 brand-new entries `intake-4042..4077`) + 8 Stage-2b Wave-1 expansions (`intake-4078..4085`: `ut-infraai/kcert`, `2611.31174v1`, `Prism-1` `2610.22066v2`, `2609.29769v3`, `qwen-rlcd`, `DFlow` `2609.06498v1`, `Model-Optimizer#3712`, `Model-Optimizer#3714`) = **48 total sources**.
- **Verification:** `41/44` new entries `dive-verified` with **`129/129` (`100%`)** raw anchors cryptographically marked `found: true`; `3` entries kept honestly `stage1-unverified` (`intake-4054` `SoloSpec.pdf`, `intake-4063` `2612.17084v1`, `intake-4077` `inline:agent-runtime-checklist`) with zero unanchored numbers quoted. SC76 independent second-reader audit (`129/129`): `65` entailed, `63` partial, `1` false-alarm swap flag, `0` contradicted.
- **Filed (`14` boxes + compiled briefs; `7 [inference]`, `7 [non-inference]`; `0` new Colab G4-h):**
  - `speculative-decoding.md`: `DF2-GRAPH-DIRECT-CAPTURE-1` (`#34702`), `DF2-SKIP-ANCHOR-LMHEAD-1` (`#34734`), `DTREE-UNIFIED-GRAPH-AND-TOPK-D2H-1` (`#34666`), `SOLOSPEC-LOCAL-PROTO-27B-1` (`nvidia/Qwen3.8-27B-SoloSpec` local two-graph prototype at `0` Colab G4-h), `GDN-REPLAY-NP48-AUDIT-1` (`#34708/#34709`).
  - `cpu-decode-roofline-program.md`: `MTP-MOE-PLACEMENT-AUDIT-1` (`#34774`).
  - `autokernel-akx-program.md`: `RUNBOOK-CANARY-AND-ABBA-AUDIT-1` (`cuda-xray`), `MEGAVERIFY-HIP-CONTRACTS-1` (`MegaVerify`/`TIRx-harness`).
  - `kv-cache-program.md`: `KPF-LIFECYCLE-EVICT-REPLAY-1` (`CoRE+APP`/`EvolvingInfra`).
  - `routing-program.md`: `TD-ORDER-AUDIT-AND-REV-BENCH-1` (`Rev`/`Prism-1`/`qwen-rlcd`/`2611.31174`, `:8197/:8198` `debias=1` gap).
  - `eval-tower-program.md`: `EVL14-JUDGE-REPEAT-AND-KSHIFT-1` (`Rev` + `Adaptive-Harmonic` cap confound), `CJ-16-CORRELATED-ERROR-AND-AUROC-GATE-1` (`2609.29769`).
  - `autopilot-program.md`: `AP-FORENSICS-V2-SCORED-SPLIT-1` (`traj-analyser`).
  - `colab-training-program.md`: `COLAB-SELECTOR-LITETREE-HYGIENE-1` (`Model-Optimizer#3714` + `#33583` folded into queued `COLAB-SELECTOR-FIT-1` at `0` added G4-h).
- **Monitors (`M1`–`M3`), Knowledge-Only (`K1`), and Explicit Declines (`5`):** Declined `#34732` (2-row MMVQ already live on `gfx90a`), `#34665` (`AK-DTREE-2` already surpasses Mamba-2 tree scan), `#34757` (fork memory-shift guards already block hybrid `--cache-reuse`), `Model-Optimizer#3712` (batch-1 PyTorch evaluator, not training), and `metal-xray` (Apple-only parent). Deep dives: `research/deep-dives/intake-20261215-dec15/`.

## Session Wrap-Up & Post-Dispatch Tally (2026-12-15T09:41Z, `epyc-root@ede860b0e`)
- **Stage-4 Landing:** `epyc-root@ecc13a104` (14 boxes + compiled briefs, `129/129` anchors verified, SC76 `0` contradictions, `0` new Colab G4-h; `:8100` refreshed).
- **Closed `[x]` (`8/14` — 100% of all `7 [non-inference]` boxes + `1 [inference]` hybrid box):**
  - **S3 (`4/4` closed, `136/136` pytest PASS, ruff clean):** `COLAB-SELECTOR-LITETREE-HYGIENE-1` (`a2b837dfd`), `RUNBOOK-CANARY-AND-ABBA-AUDIT-1` (`a2b837dfd`), `KPF-LIFECYCLE-EVICT-REPLAY-1` (`a7cd2bc6d`, **`DROP`**: `+10.78%` whole-slot erase penalty), `MEGAVERIFY-HIP-CONTRACTS-1` (`ea7916f34`).
  - **S0 (`4/4` closed at `f1c21f412`):** `EVL14-JUDGE-REPEAT-AND-KSHIFT-1`, `CJ-16-CORRELATED-ERROR-AND-AUROC-GATE-1`, `AP-FORENSICS-V2-SCORED-SPLIT-1`, `MTP-MOE-PLACEMENT-AUDIT-1` (`epyc-orchestrator@8ff6a432`, zero live `-ncmoe` roles confirmed by S2).
- **Open `[ ]` (`6/14`, all `[inference]`):**
  - **S2 (`1` live audit complete, `1` parked pre-v14):** `TD-ORDER-AUDIT-AND-REV-BENCH-1` (`ab6546a3b`, `EIR@962830ce3` — `920` live CPU calls caught `KnowLine-4B` `K>=10` `41.7%` flip / 5-step `62.5%` flip hazard & `native.py:1043,1055` T=0 one-hot collapse; open pending `Rev-gen1-mini`/`qwen-rlcd` local weights); `SOLOSPEC-LOCAL-PROTO-27B-1` parked cleanly for pre-v14 sprint (`0` Colab G4-h).
  - **S1 (`4/4` offline patch/audit/CPU readiness staged in Wrap-Up #350 at `b992f25f6` / `EIR@bb9e9684f`, awaiting MI210 v14 window):** `DF2-GRAPH-DIRECT-CAPTURE-1`, `DF2-SKIP-ANCHOR-LMHEAD-1`, `DTREE-UNIFIED-GRAPH-AND-TOPK-D2H-1`, `GDN-REPLAY-NP48-AUDIT-1`.
- **Hygiene:** Temp staging directory `/mnt/raid0/llm/tmp/dive-20261215` and isolated worktrees cleaned; host `claude -p` OAuth remains expired pending operator `claude auth login`.
