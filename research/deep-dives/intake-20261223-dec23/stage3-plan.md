# Stage 3 Action Plan — Dec 23 Research Intake (`intake-20261223-dec23`)

- **Lane HEAD:** `46ad5bebe11ff7db24c4a1187c1c0618b797a3da` (`epyc-root@origin/main`)
- **Corpus:** `45` FULL-depth entries (`41` new `intake-4458..intake-4498` + `4` mandatory FULL re-encounters `intake-2470`, `intake-4443`, `intake-3599`, `intake-2650` incl. `pingdotgg/t3code`) across Waves 0–3 (natural closure at Wave 3 < 4-wave cap, `0` waivers)
- **Subagent Count by Model:** Wave 0–3 depth dives + repairs = `19` worker tracks (`8` Claude `opus` high, `11` Codex `gpt-6.1-sol` high/medium); SC76 second reader = `8`-shard Claude `sonnet` low (`exit=0`, `316/316` claims: `274 entailed`, `42 partial_ok`, `0 not_entailed`)
- **Certified Gate Digests:** `stage2_quality_sha256=85c91971bae418e7586edc8fb6207e751a73bf9ddadf492fa96c5482b0a9228d` (`PASS exit=0`), `sc76_audit_sha256=4953b73807d37293959224d4db2b95d2d354f03b1f69f06c989471a725b5420c` (`SC76 exit=0`), `anchor_marks=331/331` (`0` errors)
- **S0 Coordination (`LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1`):** Confirmed **NO kernel sprint required** — offline CPU build + 2-slot regression test runnable now in isolated worktree off `v13.1@b50185a54` on cores `24-31`; brief 2-min `:8074` swap after `T1889` (~`08:05Z`) + sealed `T4-v1.2` (`179q`) baseline (~30–40m), then folded into `v14`.

## Work packets

| Packet | Action | Owner |
|---|---|---|
| P1 | Replace root LICENSE + PEP 639 metadata + README on first-party repos, author THIRD_PARTY_NOTICES.md per repo, keep pestopoppa/llama.cpp MIT, and verify with mitnc-audit + ScanCode + wheel METADATA readback. | handoffs/active/stack-lifecycle-program.md |
| P2 | Hand-port #33149 UE4M3 v_ldexp_f32 into v14 common.cuh:894 (never frozen v13.1), A/B CDNA2 WPR decoders with 7,233-kernel resource diff + TBO, archive #33359, and run the 12-length Qwen4 QSA MI210-vs-CPU parity sweep. | handoffs/active/kernel-champion-and-promotion.md |
| P3 | Run 0-CU offline corpus/NLL audit + trainer wiring first, then run a gated 6-10 G4-h two-arm Colab pilot (PRL vs JOLT+ vs SFT) on 4B-class student validated locally on T4-v1.2 holdout + KLD gate. | handoffs/active/colab-training-program.md |
| P4 | Land Oppi shell/timeout/edit hygiene + fx payload inventory + Zebra correctness matrix in epyc-orchestrator, and run an isolated t3code-over-managed-OpenCode spike + evidence-boundary spec. | handoffs/active/harness-program.md |
| P5 | Verify :8090 EG2 contract + build default-OFF CPU uce-gemma adapter & frozen SkillBank/cluster A/B; build default-OFF Muse-Engram verified-command comparator; add 4-state verifier outcome schema to Path 3. | handoffs/active/memory-program.md |
| P6 | Implement byte-bounded passthrough/bridge admission + real-TCP 413 & SSE terminal-vs-EOF fixtures + extended CS14 trace replay, and wire 4 transport mutants into the mutant-gate CI suite. | handoffs/active/engineering-hygiene-backlog.md |
| P7 | Build observe-only wall-clock goodput ledger + eval receipt evidence-matrix checks in AutoPilot, and add frozen-manifest contamination/same-byte BPB audit in eval-tower. | handoffs/active/autopilot-program.md |
| P8 | Add zero-action grammar/AX fast-path arm, route/decline/ask taxonomy fixture, and common stage-clock schema beside SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1. | handoffs/active/speech-and-multimodal.md |
| M1 | Retain RCO as dormant monitor arm for QUANT-ALPHAQ-MOE-MAP-1 and gate any operator-directed 2-6 G4-h Qwen4-35B-A3B test behind a <=0.5 G4-h Phase-0 load/5-step/VRAM preflight. | handoffs/active/quantization-and-low-bit.md |
| M2 | Hold #35594 off v14 until upstream merges; carry #32476+#32483 only as a paired unit if an FP8 qwen4exp GGUF is adopted; gate future MI210 -ctk f8_e4m3 screen on #33149+#33359. | handoffs/active/kernel-champion-and-promotion.md |
| M3 | Keep uce-gemini/llama-nemotron-uce and LRC-1 sparse-concept features dormant until P5 clears EG2 parity and writer-path leakage + difference-in-means controls are ready. | handoffs/active/routing-program.md |
| M4 | Keep SOMA mid-layer JSD critic dormant until Path 3 captures exist, and keep NemoSand evidence-only (zero code/weight import) until DS4.1 Engram donor provenance and deterministic suffix-bridge checks are scheduled. | handoffs/active/model-evaluation-queue.md |
| M5 | Confirm carryover status unchanged, reconcile intake-4467 as updated read of intake-254, and require checksum/ELF/outbound-network verification whenever a native goose release enters a headless arm. | handoffs/active/colab-training-program.md |
| K1 | Keep pestopoppa/llama.cpp under upstream MIT and record OSD Section 5 / GitHub 'Other' note in migration documentation. | handoffs/active/amd-upstream-contribution.md |
| K2 | Retain intake-4459 and intake-4463 as context-only unanchored records; ground P2 QSA sweep in our own QSA kernel boundary audit and P3 PRL pilot in anchored companions intake-4476 + intake-4482. | handoffs/active/long-context-program.md |
| K3 | Record AKX coverage and the v14 review rule (use host-scalar ggml_scale on -ot ...=CPU tensors such as Q38FN PLE / DS41 Engram, never device ggml_mul). | handoffs/active/autokernel-akx-program.md |
| K4 | Coordinated with S0: confirmed NO kernel sprint required; offline CPU build + 2-slot regression test can run immediately in isolated worktree off v13.1@b50185a54 on cores 24-31, followed by a 2-minute :8074 swap after T1889 (~08:05Z) + sealed T4-v1.2 baseline (~30-40m). | handoffs/active/kv-cache-program.md |

## Paste-Ready Handoff Edits & Brief Specs (`17` Immediate Boxes, `0` New Stubs)

### `GOV-MITNC-FIRSTPARTY-RELICENSE-1` -> `handoffs/active/stack-lifecycle-program.md` (`## Track: model-artifact-integrity`)
- [ ] **GOV-MITNC-FIRSTPARTY-RELICENSE-1** [non-inference] Replace root LICENSE with verbatim MITNC-1.0 text (SPDX LicenseRef-MITNC-1.0, preserving Section 1 Notice/Flow-Down and Section 2(c) independent third-party developer use), update pyproject.toml PEP 639 license metadata, README license notices, epyc-orchestrator CONTRIBUTING.md inbound grant, and epyc-root mkdocs.yml/opencode-plugin manifests across all 4 first-party EPYC repos (epyc-root, epyc-orchestrator, epyc-inference-research, epyc-web) while keeping pestopoppa/llama.cpp under upstream MIT, and run mitnc-audit SARIF + ScanCode + wheel METADATA readback verification.
      · done when: All 4 first-party repos (epyc-root, epyc-orchestrator, epyc-inference-research, epyc-web) carry verbatim MITNC-1.0 LICENSE + PEP 639 LicenseRef-MITNC-1.0 metadata + updated README/CONTRIBUTING/mkdocs, pestopoppa/llama.cpp remains upstream MIT, and npx mitnc-audit + ScanCode + wheel METADATA readback exit 0 with zero permissive drift.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0d.md`
      · brief where: `epyc-root:LICENSE epyc-orchestrator:pyproject.toml epyc-inference-research:LICENSE epyc-web:LICENSE`

### `GOV-MITNC-THIRD-PARTY-NOTICES-1` -> `handoffs/active/engineering-hygiene-backlog.md` (`## Track: refactoring-multirepo-2026-10`)
- [ ] **GOV-MITNC-THIRD-PARTY-NOTICES-1** [non-inference] Author per-repo THIRD_PARTY_NOTICES.md across epyc-root, epyc-orchestrator, and epyc-inference-research enumerating every vendored/upstream-licensed path retaining its original license (including root vendored LICENSE files + ggml-sycl.h, orchestrator hermes_trajectory Apache-2.0 fixture, and inference-research eagle-official/oolong/sushi_mit/slipstream plus upstream license lookup for vendored FR-Spec and SpecMQuant) and verify data_admission_guard first-party compatibility.
      · done when: THIRD_PARTY_NOTICES.md is committed in epyc-root, epyc-orchestrator, and epyc-inference-research covering 100% of vendored third-party trees (including FR-Spec and SpecMQuant upstream terms), referenced in pyproject.toml license-files, and data_admission_guard regression test passes.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0d.md`
      · brief where: `epyc-root:THIRD_PARTY_NOTICES.md epyc-orchestrator:THIRD_PARTY_NOTICES.md`

### `KERN-V14-HIP-FP8-LDEXPF-AB-1` -> `handoffs/active/kernel-champion-and-promotion.md` (`## Track: autokernel-champion-aggregate`)
- [ ] **KERN-V14-HIP-FP8-LDEXPF-AB-1** [inference] On the experimental v14 sprint branch (398afd2, never frozen v13.1), hand-port the UE4M3 half of llama.cpp PR #33149 (5c9cd37, CDNA branchless v_ldexp_f32+guard) into ggml-cuda/common.cuh:894 (since v14 lacks #27512 GGML_TYPE_F8_E4M3 and #34725 common-float.cuh split; hold F8_E4M3 + #32477 until #27512 lands), A/B our WPR-private ggml_cuda_ue4m3_to_fp32_cdna2_fast against PR #33149 CDNA v_ldexp_f32 inside vec_dot_nvfp4_q8_1_cdna2_half/_half_g4 on MI210 gfx90a (7,233-kernel resource diff, VGPRs, spills, occupancy, TBO bit-exactness across finite inputs), and archive upstream issue #33359 comments via gh CLI for the INF-80 FP8-KV precondition record.
      · done when: v14 branch compiles cleanly with UE4M3 hand-port at common.cuh:894, MI210 gfx90a A/B receipt records 7,233-kernel resource diff + WPR VGPR/spill/throughput comparison + TBO pass, and #33359 thread is archived in EIR.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0a.md research/deep-dives/intake-20261223-dec23/w1a.md research/deep-dives/intake-20261223-dec23/w2a.md`
      · brief where: `llama.cpp:ggml/src/ggml-cuda/common.cuh llama.cpp:ggml/src/ggml-cuda/vecdotq.cuh`

### `QSA-NKV-BOUNDARY-PARITY-SWEEP-1` -> `handoffs/active/long-context-program.md` (`## Track: yarn-context-extension-research`)
- [ ] **QSA-NKV-BOUNDARY-PARITY-SWEEP-1** [inference] Add and execute a Qwen4 QSA n_kv block-boundary parity sweep across n_kv in {2047, 2048, 2050, 2051, 2052, 2053, 2054, 2055, 4099, 8195, 12288, 12291} (decode + chunked prefill, np=1 and np=4) comparing MI210 gfx90a fused QSA against Zen 5 EPYC CPU reference sparse attention (max logit diff, KLD, greedy token identity).
      · done when: Parity receipt files max logit diff, KLD, and greedy token identity across all 12 n_kv lengths for np=1 and np=4 on MI210 vs CPU reference with zero unexplained divergence at block/chunk boundaries.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0a.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

### `COLAB-PRL-JOLT-ZERO-CU-AUDIT-1` -> `handoffs/active/colab-training-program.md` (`## Track: colab-immediate-month1`)
- [ ] **COLAB-PRL-JOLT-ZERO-CU-AUDIT-1** [non-inference] Run a 0-CU offline audit over all autopilot_journal shards and existing CDOPD external_codex/external_claude train rows: count all-fail T4/AutoPilot coding tasks carrying deterministic privileged context (reference solution + unit tests), score student logprobs/surprisal distributions to check G1 (median train NLL < 0.5 bits/tok kill) for operator ruling, and wire PRL surprisal-gating (opposite to dwc_token_weights) plus JOLT+ teacher-student log-ratio drift logging into distill_dwc_cdopd_trainer.py.
      · done when: Zero-CU audit JSON receipt files all-fail privileged-context task counts and student NLL/surprisal percentiles on existing CDOPD rows, distill_dwc_cdopd_trainer.py unit tests pass with PRL surprisal-gate arm + KL drift kill metric, and G1 operator ruling prompt is filed.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0b.md research/deep-dives/intake-20261223-dec23/w1b.md`
      · brief where: `epyc-inference-research:scripts/colab_prep/distill_dwc_cdopd_trainer.py`

### `COLAB-PRL-HARD-CODE-PILOT-1` -> `handoffs/active/colab-training-program.md` (`## Track: colab-immediate-month1`)
- [ ] **COLAB-PRL-HARD-CODE-PILOT-1** [non-inference] Execute a 6-10 G4-h two-arm Colab Blackwell G4 pilot on >=200 all-fail single-turn unit-test T4/AutoPilot coding tasks with disjoint holdout (4B-class student QLoRA -> GGUF LoRA; Arm A Pedagogical RL reachability-gated self-teacher per intake-4476 vs Arm B JOLT+ frozen Table 3 coefficients per intake-4482 vs SFT control), validated locally on MI210/EPYC against T4-v1.2 holdout pass rate, escalation rate, and KLD gate (keeping Qwen4 own-harness RL BLOCKED).
      · done when: Colab G4 receipt (<=10 G4-h) delivers GGUF LoRAs for Arm A (PRL), Arm B (JOLT+), and SFT control, local MI210/EPYC holdout receipt files T4-v1.2 pass rate + KLD vs baseline with explicit GO/DROP verdict, and runtime is deleted to 0.00 CU/hr.
      · gate: COLAB-PRL-JOLT-ZERO-CU-AUDIT-1        · inputs: `research/deep-dives/intake-20261223-dec23/w0b.md research/deep-dives/intake-20261223-dec23/w1b.md`
      · brief where: `epyc-inference-research:scripts/colab_prep/distill_dwc_cdopd_trainer.py`

### `HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1` -> `handoffs/active/harness-program.md` (`## Track: agentic-serving-harness-fixes`)
- [ ] **HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1** [non-inference] Repair run_shell early head-only truncation using full-output spill plus bounded head+tail recovery, add deterministic service-task fixtures for background-process survival and SIGINT-only foreground timeouts, add bounded changed-line/path feedback to safe-write/edit transaction receipts, add an offline multi-turn chat payload inventory auditing reasoning_content/reasoning_details replay bloat, and extend tool-contract + Zebra cache/speculation correctness regressions.
      · done when: All 5 harness hygiene fixes + offline payload inventory + service-task/tool-contract/Zebra regression suites pass targeted pytest and ruff in epyc-orchestrator with zero live serving disruption.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0e.md research/deep-dives/intake-20261223-dec23/w0f.md research/deep-dives/intake-20261223-dec23/w1e.md`
      · brief where: `epyc-orchestrator:src/tools/ epyc-orchestrator:src/repl_environment/ epyc-orchestrator:src/api/routes/`

### `UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1` -> `handoffs/active/harness-program.md` (`## Track: opencode-shell-integration`)
- [ ] **UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1** [non-inference] Evaluate pingdotgg/t3code (intake-2650) as a candidate user-facing harness over managed OpenCode in an isolated T3 home and throwaway worktree against local EPYC endpoints, reusing UFH-CLIENT-SPIKE-1 frozen tasks and direct-OpenCode baseline (fake-upstream/unit smoke first; zero mutation of production configs).
      · done when: Isolated spike receipt compares t3code-over-managed-OpenCode vs direct OpenCode on UFH-CLIENT-SPIKE-1 frozen tasks (latency, context handoff fidelity, approval latency, failure modes) with explicit adopt/defer verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0j.md`
      · brief where: `epyc-orchestrator:src/api/routes/openai_compat.py`

### `REV-T3CODE-EVIDENCE-BOUNDARY-1` -> `handoffs/active/reviewer-control-plane.md` (`## Track: reviewer-typed-artifacts`)
- [ ] **REV-T3CODE-EVIDENCE-BOUNDARY-1** [non-inference] Specify and test the trial evidence boundary for t3code-driven sessions: export raw provider/tool traces and artifact SHA-256 hashes before T3 step retention/compaction, and verify remote approval enforcement and denied-action logging on recorded traces.
      · done when: Evidence-boundary spec + offline trace-replay test verifying raw trace export integrity and denied-action enforcement pass pytest and ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0j.md`
      · brief where: `epyc-orchestrator:src/trace/`

### `MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1` -> `handoffs/active/memory-program.md` (`## Track: memory-program`)
- [ ] **MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1** [non-inference] Verify the :8090 EmbeddingGemma-2 input contract (768-dim vs 256-dim Matryoshka, pooling, task prompt) against klpeng/uce-gemma (Apache 2.0 weights; kennylpeng/UCE code MIT), implement a default-OFF CPU-only (device=cpu, HIP_VISIBLE_DEVICES=-1) head adapter with bounded parity/RSS smoke and concept-persistence validation across disjoint EPYC trace splits, and run an offline frozen-manifest SkillBank sparse side-index and trajectory-cluster comparison against dense MiniBatchKMeans.
      · done when: EG2 contract check passes, CPU head-only adapter smoke logs RSS/latency at 0 VRAM, concept-persistence Jaccard/matching receipt is filed, and frozen-manifest SkillBank/cluster A/B receipt records explicit GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0g.md research/deep-dives/intake-20261223-dec23/w0h.md research/deep-dives/intake-20261223-dec23/w1c.md`
      · brief where: `epyc-orchestrator:orchestration/repl_memory/`

### `MEM-MUSE-ENGRAM-CMD-RECALL-COMPARATOR-1` -> `handoffs/active/memory-program.md` (`## Track: memory-program`)
- [ ] **MEM-MUSE-ENGRAM-CMD-RECALL-COMPARATOR-1** [non-inference] Implement a default-OFF verified-command event adapter and bounded fresh-session recall interface beside SkillBank / MEM-SWM-LITE-AND-RETRO-FLAG-1, and run an offline frozen-trace 4-arm comparison (no memory, exact last-success command lookup, incumbent SkillBank, Muse-Engram verified command catalogue).
      · done when: Default-OFF adapter + 4-arm offline frozen-trace comparator pass targeted pytest/ruff and file recall/precision/token-overhead receipt against incumbent SkillBank.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0k.md`
      · brief where: `epyc-orchestrator:orchestration/repl_memory/`

### `ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1` -> `handoffs/active/routing-program.md` (`## Track: learned-routing-controller`)
- [ ] **ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1** [non-inference] Extend the Path 3 ROUTE-ACT-PROBE-DEADEND-SCREEN-1 label schema and pre-screen fixture suite with explicit verifier outcome predicates (success, failure, infra_error, timeout) separating infrastructure/timeout aborts from genuine model dead-ends.
      · done when: act_probe_deadend_screen.py schema + unit tests enforce the 4-state verifier outcome taxonomy with zero synthetic AUROC claims and pass pytest/ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0k.md`
      · brief where: `epyc-inference-research:scripts/analysis/act_probe_deadend_screen.py`

### `HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1` -> `handoffs/active/engineering-hygiene-backlog.md` (`## Track: refactoring-multirepo-2026-10`)
- [ ] **HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1** [non-inference] Add a model-free real-TCP early-refusal (413 drain-before-close) and passthrough SSE terminal-event vs transport-EOF fixture on epyc-orchestrator (passthrough.py, openai_compat.py, streaming_bridge.py), enforce a cumulative encoded-byte admission budget plus byte-bounded cancellation-aware worker-to-ASGI handoff, and extend test_cs14_token_streaming.py with compositional chat/voice SSE trace replay.
      · done when: Real-TCP 413 early-refusal, byte-bounded passthrough/bridge admission, terminal-event vs EOF separation, and extended CS14 compositional trace replay pass targeted pytest and ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0i.md research/deep-dives/intake-20261223-dec23/w1d.md research/deep-dives/intake-20261223-dec23/w2b.md research/deep-dives/intake-20261223-dec23/w3a.md`
      · brief where: `epyc-orchestrator:src/api/routes/passthrough.py epyc-orchestrator:src/api/routes/openai_compat.py epyc-orchestrator:src/api/streaming_bridge.py`

### `EVAL-TRANSPORT-MUTANT-GATES-1` -> `handoffs/active/benchmark-suites.md` (`## Track: tool-use-eval-contract`)
- [ ] **EVAL-TRANSPORT-MUTANT-GATES-1** [non-inference] Extend EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 with compositional HTTP/SSE transport mutants (abandon readable response after send failure, drop final SSE chunk, erase terminal error, omit upstream abort) verifying every mutant is deterministically killed by the CI gate.
      · done when: All 4 transport mutants are wired into the mutant-gate suite and confirmed 100% killed in targeted pytest + ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0i.md research/deep-dives/intake-20261223-dec23/w1d.md`
      · brief where: `epyc-orchestrator:tests/unit/test_cs14_token_streaming.py`

### `AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1` -> `handoffs/active/autopilot-program.md` (`## Track: objective-task-rate-goodput`)
- [ ] **AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1** [non-inference] Add an observe-only AutoPilot wall-clock goodput/availability ledger joining measurement_disposition and task_rate replay to anomaly/recovery intervals (intake-4468), and extend evaluation receipts with a score/meter/trajectory evidence matrix plus deterministic missing/empty/partial/hash-mismatch/identity-mismatch fixtures (intake-3599).
      · done when: Observe-only goodput ledger + eval receipt evidence-matrix validator pass targeted pytest/ruff against historical autopilot_journal replays with zero mutation of live AutoPilot behavior.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0e.md research/deep-dives/intake-20261223-dec23/w0f.md`
      · brief where: `epyc-orchestrator:scripts/autopilot/`

### `EVAL-FROZEN-MANIFEST-CONTAMINATION-AUDIT-1` -> `handoffs/active/eval-tower-program.md` (`## Track: scoring-infra-standardization`)
- [ ] **EVAL-FROZEN-MANIFEST-CONTAMINATION-AUDIT-1** [non-inference] Add a contamination-audit extension for frozen benchmark manifests recording scored byte spans, provenance dates, exact/partial overlap, and unknown exposure while preserving same-byte scoring and repository-cluster intervals for BPB comparisons (intake-4468).
      · done when: Contamination-audit CLI + manifest schema extension pass targeted pytest/ruff on frozen EPYC eval manifests and emit deterministic overlap/exposure JSON reports.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0f.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

### `SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1` -> `handoffs/active/speech-and-multimodal.md` (`## Track: multimodal-pipeline`)
- [ ] **SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1** [non-inference] Add a zero-action deterministic grammar/accessibility-tree fast-path arm, a route/decline/ask split-accounting fixture (separating rule-resolved vs learned decisions), and common stage clocks (speech-end, AX acquisition, rule match, model load/prefill, grounding, approval/ack; cold vs cached) beside SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1.
      · done when: Zero-action AX fast-path fixture, route/decline/ask taxonomy validator, and unified stage-clock schema pass targeted pytest/ruff without requiring live macOS actions.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0j.md research/deep-dives/intake-20261223-dec23/w1e.md`
      · brief where: `epyc-orchestrator:src/voice/`

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| L1 | intake-4462, intake-4443 | Adopt MITNC-1.0 across first-party EPYC repos (LICENSE, PEP 639 metadata, README) and verify via mitnc-audit SARIF + ScanCode + wheel METADATA readback | P1 / GOV-MITNC-FIRSTPARTY-RELICENSE-1 |
| L2 | intake-4462 | Author per-repo THIRD_PARTY_NOTICES.md enumerating all vendored upstream-licensed paths and document data_admission_guard first-party exception | P1 / GOV-MITNC-THIRD-PARTY-NOTICES-1 |
| L3 | intake-4462 | Keep pestopoppa/llama.cpp under upstream MIT and record OSD Section 5 source-available / GitHub Other status | K1 |
| L4 | intake-4458, intake-4479, intake-4480 | Hand-port #33149 UE4M3 CDNA v_ldexp_f32 into v14 common.cuh:894 (holding F8_E4M3 + #32477 until #27512 lands), A/B against WPR CDNA2 bit-construct on MI210 gfx90a, and archive issue #33359 comments | P2 / KERN-V14-HIP-FP8-LDEXPF-AB-1 |
| L5 | intake-4459 | Add and run 12-length Qwen4 QSA n_kv block-boundary parity sweep (2047..12291, np=1 and np=4) comparing MI210 fused QSA vs CPU reference | P2 / QSA-NKV-BOUNDARY-PARITY-SWEEP-1 |
| L6 | intake-4481, intake-4492, intake-4493 | Hold unmerged #35594 off v14, pair #32476+#32483 only with FP8 qwen4exp GGUFs gated on #27512, and record #33149+#33359 as FP8-KV preconditions | M2 |
| L7 | intake-4493 | Codify v14 review rule requiring host-scalar ggml_scale (never device ggml_mul) on -ot ...=CPU pinned tensors | K3 |
| L8 | intake-4476, intake-4482, intake-4463 | Run 0-CU offline audit over autopilot_journal + CDOPD train rows (all-fail privileged counts, student NLL/G1 check) and wire PRL surprisal-gate + JOLT+ KL drift kill metric | P3 / COLAB-PRL-JOLT-ZERO-CU-AUDIT-1 |
| L9 | intake-4476, intake-4482 | Execute gated 6-10 G4-h two-arm Colab G4 pilot (PRL vs JOLT+ vs SFT on >=200 all-fail coding tasks) validated locally on T4-v1.2 holdout + KLD gate | P3 / COLAB-PRL-HARD-CODE-PILOT-1 |
| L10 | intake-2470 | Retain RCO v3 as dormant monitor arm for QUANT-ALPHAQ-MOE-MAP-1 and gate any operator-directed Qwen4-35B-A3B run behind <=0.5 G4-h Phase-0 VRAM preflight | M1 |
| L11 | intake-4464, intake-4465, intake-4466, intake-4490 | Land Oppi shell head+tail truncation/spill, SIGINT/background service-task fixtures, edit diff feedback, fx reasoning_details payload inventory, and Zebra cache/speculation matrix | P4 / HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1 |
| L12 | intake-2650 | Run isolated pingdotgg/t3code-over-managed-OpenCode evaluation against local EPYC endpoints reusing UFH-CLIENT-SPIKE-1 frozen tasks | P4 / UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1 |
| L13 | intake-2650 | Specify and test t3code raw provider/tool trace export boundary and remote approval/denied-action enforcement | P4 / REV-T3CODE-EVIDENCE-BOUNDARY-1 |
| L14 | intake-4470, intake-4471, intake-4472, intake-4477, intake-4485 | Verify :8090 EmbeddingGemma-2 contract vs klpeng/uce-gemma, build default-OFF CPU head adapter + persistence gate, and run frozen SkillBank/cluster comparison | P5 / MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1 |
| L15 | intake-4483, intake-4484, intake-4472 | Monitor uce-gemini/llama-nemotron-uce companion backbones and gate LRC-1 sparse-concept router features on EG2 parity + writer-path leakage guard | M3 |
| L16 | intake-4475 | Build default-OFF verified-command event adapter + bounded fresh-session recall comparator beside SkillBank and run 4-arm offline frozen-trace A/B | P5 / MEM-MUSE-ENGRAM-CMD-RECALL-COMPARATOR-1 |
| L17 | intake-4469 | Carry explicit 4-state verifier outcome predicates (success, failure, infra_error, timeout) into Path 3 ROUTE-ACT-PROBE-DEADEND-SCREEN-1 label schema | P5 / ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1 |
| L18 | intake-4469, intake-4491, intake-4494 | Monitor SOMA mid-layer critic/HRR until Path 3 captures exist and retain MITNC-1.0 NemoSand as evidence-only monitor (zero code/weight import) | M4 |
| L19 | intake-4473, intake-4474, intake-4478, intake-4486, intake-4487, intake-4488, intake-4495, intake-4496, intake-4497, intake-4498 | Implement real-TCP 413 early-refusal, byte-bounded passthrough/bridge admission, terminal-event vs EOF separation, and extended CS14 compositional SSE replay | P6 / HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1 |
| L20 | intake-4473, intake-4474 | Extend EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 with 4 compositional HTTP/SSE transport mutants verified 100% killed in CI | P6 / EVAL-TRANSPORT-MUTANT-GATES-1 |
| L21 | intake-4468, intake-3599 | Build observe-only AutoPilot wall-clock goodput/availability ledger and eval-receipt score/meter/trajectory evidence-matrix fixtures | P7 / AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1 |
| L22 | intake-4468 | Add frozen-manifest contamination audit (scored byte spans, provenance dates, overlap, same-byte BPB cluster intervals) to eval-tower | P7 / EVAL-FROZEN-MANIFEST-CONTAMINATION-AUDIT-1 |
| L23 | intake-4460, intake-4461, intake-4489 | Add zero-action grammar/AX fast-path arm, route/decline/ask split-accounting fixture, and unified cold-vs-cached stage-clock schema beside SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1 | P8 / SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1 |
| L24 | intake-4467 | Confirm Colab carryover queue unchanged and monitor native static aaif-goose/goose binary pinning whenever an ACP headless comparison arm is selected | M5 |
| L25 | intake-4459, intake-4463, intake-4468 | Retain unanchored intake-4459/intake-4463 custody as context-only, record AKX agent-kernel gate coverage, and record S0 coordination on LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 | K2 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-4458",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 KERN-V14-HIP-FP8-LDEXPF-AB-1: cherry-pick #33149 onto v14 + MI210 CDNA2 A/B vs WPR decoder."
      ]
    },
    {
      "id": "intake-4459",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2: unanchored inline X post (External Content Quarantine); motivates own-code QSA parity sweep P2 without promoting inline claims."
      ]
    },
    {
      "id": "intake-4460",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1: zero-action accessibility-tree fast-path arm."
      ]
    },
    {
      "id": "intake-4461",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1: unified cold-vs-cached desktop stage-clock schema."
      ]
    },
    {
      "id": "intake-4462",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/stack-lifecycle-program.md",
        "handoffs/active/engineering-hygiene-backlog.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 GOV-MITNC-FIRSTPARTY-RELICENSE-1 + GOV-MITNC-THIRD-PARTY-NOTICES-1 (explicit operator MITNC-1.0 directive); K1 preserves upstream MIT on llama.cpp fork."
      ]
    },
    {
      "id": "intake-4463",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2: retained_pdf_unanchored custody (read FULL, stays stage1-unverified); anchored Pedagogical RL companion intake-4476 + JOLT+ intake-4482 carry P3."
      ]
    },
    {
      "id": "intake-4464",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1: spill+head/tail shell truncation, SIGINT/background fixtures, edit diff receipts."
      ]
    },
    {
      "id": "intake-4465",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1: harness failure-mode ablations and tool-contract regressions."
      ]
    },
    {
      "id": "intake-4466",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1: offline chat payload inventory auditing reasoning_details replay bloat."
      ]
    },
    {
      "id": "intake-4467",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M5: aaif-goose/goose reconciled against intake-254 (block/goose); monitor native binary checksum/ELF/network verification when ACP arm is scheduled."
      ]
    },
    {
      "id": "intake-4468",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autopilot-program.md",
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1 + EVAL-FROZEN-MANIFEST-CONTAMINATION-AUDIT-1; K3 records AKX agent-kernel coverage."
      ]
    },
    {
      "id": "intake-4469",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1 (4-state verifier outcome taxonomy); mid-layer critic/HRR held in M4; X marketing claims absent from README."
      ]
    },
    {
      "id": "intake-4470",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1: UCE sparse concept indexing & trajectory clustering on CPU."
      ]
    },
    {
      "id": "intake-4471",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1: MIT reference codebase powering CPU UCE SkillBank/cluster comparison."
      ]
    },
    {
      "id": "intake-4472",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1: Apache 2.0 klpeng/uce-gemma weights paired with :8090 EG2 contract check; LRC-1 held in M3."
      ]
    },
    {
      "id": "intake-4473",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/engineering-hygiene-backlog.md",
        "handoffs/active/benchmark-suites.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1 + EVAL-TRANSPORT-MUTANT-GATES-1: real-TCP 413 drain-before-close + SSE terminal-vs-EOF + transport mutants."
      ]
    },
    {
      "id": "intake-4474",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/engineering-hygiene-backlog.md",
        "handoffs/active/benchmark-suites.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1 + EVAL-TRANSPORT-MUTANT-GATES-1: Stateright compositional TCP reproduction harness."
      ]
    },
    {
      "id": "intake-4475",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MEM-MUSE-ENGRAM-CMD-RECALL-COMPARATOR-1: default-OFF verified-command recall adapter and 4-arm offline comparator beside SkillBank."
      ]
    },
    {
      "id": "intake-4476",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 COLAB-PRL-JOLT-ZERO-CU-AUDIT-1 + COLAB-PRL-HARD-CODE-PILOT-1: anchored author HTML companion grounding Pedagogical RL reachability reward + surprisal gating."
      ]
    },
    {
      "id": "intake-4477",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1: atomic-feature theory persistence gate and co-activation hierarchy recipe."
      ]
    },
    {
      "id": "intake-4478",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/engineering-hygiene-backlog.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1: sans-IO RFC subset target implementation clarifying local queue vs remote delivery boundary."
      ]
    },
    {
      "id": "intake-4479",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2: llama.cpp PR #32477 (8b8ca4c, CPU ggml_f8_e4m3_to_fp32) gated on #27512 (GGML_TYPE_F8_E4M3) landing in v14; optional companion recorded alongside P2 KERN-V14-HIP-FP8-LDEXPF-AB-1."
      ]
    },
    {
      "id": "intake-4480",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 KERN-V14-HIP-FP8-LDEXPF-AB-1: archive upstream issue #33359 comments via gh CLI for INF-80 FP8-KV precondition tracking."
      ]
    },
    {
      "id": "intake-4481",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2: hold unmerged llama.cpp PR #35594 (b2d3f13) off v14 until upstream merges or resolves requested review changes."
      ]
    },
    {
      "id": "intake-4482",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 COLAB-PRL-JOLT-ZERO-CU-AUDIT-1 + COLAB-PRL-HARD-CODE-PILOT-1: JOLT+ (arXiv:2610.10447) second arm + teacher-student KL drift kill metric."
      ]
    },
    {
      "id": "intake-4483",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3: uce-gemini companion backbone retained as monitor comparator behind uce-gemma P5 parity."
      ]
    },
    {
      "id": "intake-4484",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3: llama-nemotron-uce companion backbone retained as monitor comparator behind uce-gemma P5 parity."
      ]
    },
    {
      "id": "intake-4485",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1: atomic_theory matching/persistence scripts reused for EPYC concept stability gate."
      ]
    },
    {
      "id": "intake-4486",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/engineering-hygiene-backlog.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1: upstream rattle-http1/issues/1 boundary confirmation."
      ]
    },
    {
      "id": "intake-4487",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/engineering-hygiene-backlog.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1: pinned 7d091f40 stateright case-study trace evidence."
      ]
    },
    {
      "id": "intake-4488",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/engineering-hygiene-backlog.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1: rattle-cat socket caller framing informing passthrough drain/EOF separation."
      ]
    },
    {
      "id": "intake-4489",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1: route/decline/ask split-accounting taxonomy from Skyfall CoreAI card."
      ]
    },
    {
      "id": "intake-4490",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1: offline cache/speculation correctness matrix from Zebra audit."
      ]
    },
    {
      "id": "intake-4491",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4: MITNC-1.0 NemoSand retained as evidence-only monitor (zero code/weight import); revisit cross-tokenizer suffix bridge only after DS4.1 donor provenance checks."
      ]
    },
    {
      "id": "intake-4492",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2: llama.cpp PR #32476 (d3064fd) paired with #32483 only if an FP8 qwen4exp GGUF is ever evaluated (gated on #27512)."
      ]
    },
    {
      "id": "intake-4493",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3: llama.cpp PR #32483 (ad9d9e8) establishes v14 review rule requiring host-scalar ggml_scale on -ot ...=CPU tensors; paired monitor in M2."
      ]
    },
    {
      "id": "intake-4494",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4: NemoSand v0.1.0 release confirms MITNC-1.0 Anthropic exclusion; kept evidence-only with zero code/weight import."
      ]
    },
    {
      "id": "intake-4495",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/engineering-hygiene-backlog.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1: rattle-http PROFILE.md byte-denominated queue admission pattern."
      ]
    },
    {
      "id": "intake-4496",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/engineering-hygiene-backlog.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1: rattle-tls cancellation and stopped-worker boundary clauses."
      ]
    },
    {
      "id": "intake-4497",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/engineering-hygiene-backlog.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1: rattle-http THEOREM.md compositional chat/voice SSE trace replay contract."
      ]
    },
    {
      "id": "intake-4498",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/engineering-hygiene-backlog.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1: rattle-cat lib.rt cumulative encoded-byte admission & terminal-vs-EOF contract."
      ]
    },
    {
      "id": "intake-2470",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1: 2026-12-23 FULL reread (arXiv:2605.00649v3 + RCO@9a1e09c) confirmed zero ggml/GGUF quantization code; monitor arm for QUANT-ALPHAQ-MOE-MAP-1 with <=0.5 G4-h Phase-0 VRAM gate."
      ]
    },
    {
      "id": "intake-4443",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/stack-lifecycle-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 GOV-MITNC-FIRSTPARTY-RELICENSE-1: 2026-12-23 FULL reread routes mitnc-audit SARIF verification into first-party MITNC-1.0 relicense."
      ]
    },
    {
      "id": "intake-3599",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autopilot-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1: 2026-12-23 FULL reread routes eval receipt score/meter/trajectory evidence matrix."
      ]
    },
    {
      "id": "intake-2650",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md",
        "handoffs/active/reviewer-control-plane.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1 + REV-T3CODE-EVIDENCE-BOUNDARY-1: 2026-12-23 FULL reread routes isolated t3code user-facing harness evaluation."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Execute explicit operator licensing governance directive adopting MITNC-1.0 (LicenseRef-MITNC-1.0) across first-party EPYC repos without breaking upstream third-party licenses or automated compliance scanners.",
      "implementation_ref": "epyc-root@46ad5be LICENSE + 11 vendored LICENSE files; epyc-orchestrator@9e51af0 pyproject.toml; epyc-inference-research@478a778 LICENSE; intake-4462 + intake-4443.",
      "gap": "First-party EPYC repos currently lack MITNC-1.0 LICENSE, PEP 639 LicenseRef-MITNC-1.0 metadata, THIRD_PARTY_NOTICES.md boundary enumeration, and mitnc-audit SARIF verification.",
      "operational_change": "Replace root LICENSE + PEP 639 metadata + README on first-party repos, author THIRD_PARTY_NOTICES.md per repo, keep pestopoppa/llama.cpp MIT, and verify with mitnc-audit + ScanCode + wheel METADATA readback.",
      "benefit_direction": "Enforces operator's exact MITNC-1.0 licensing posture with zero permissive drift and zero legal contamination of vendored upstream MIT/Apache files.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Implementation authorized upon Stage-3 plan approval; isolated audit runs mitnc-audit + ScanCode locally before push; upstream fork pestopoppa/llama.cpp explicitly excluded from relicensing.",
      "closure_basis": "Immediate governance adoption routed across GOV-MITNC-FIRSTPARTY-RELICENSE-1 and GOV-MITNC-THIRD-PARTY-NOTICES-1; legal boundary on upstream fork recorded in K1."
    },
    "P2": {
      "project_objective": "Maintain MI210 gfx90a software FP8 decode parity/speed for v14 and verify zero silent block-boundary divergence in Qwen4 QSA long-context kernels.",
      "implementation_ref": "epyc-inference-research@478a778 S1-WAVE29-a8ae93177.patch (WPR-private ggml_cuda_ue4m3_to_fp32_cdna2_fast); experimental/v14-consolidated-20261221 (398afd2); handoffs/active/long-context-program.md QSA parity.",
      "gap": "v14 branch (398afd2) lacks #27512 (GGML_TYPE_F8_E4M3) and #34725 (common-float.cuh split), so #33149 UE4M3 must be hand-ported into common.cuh:894 and A/B'd against our WPR-private CDNA2 bit-construct decoder; Qwen4 QSA tests lack exact block-boundary n_kv sweeps (2047..2055, 4099, 8195, 12288, 12291).",
      "operational_change": "Hand-port #33149 UE4M3 v_ldexp_f32 into v14 common.cuh:894 (never frozen v13.1), A/B CDNA2 WPR decoders with 7,233-kernel resource diff + TBO, archive #33359, and run the 12-length Qwen4 QSA MI210-vs-CPU parity sweep.",
      "benefit_direction": "Prevents silent VGPR/occupancy regressions on CDNA2 software FP8 decode and catches any silent sparse-indexer boundary divergence on MI210/EPYC before production promotion.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Code/build isolated to v14 sprint worktree (never touches frozen v13.1 live servers); MI210 parity sweeps run only in clean GPU windows; promotion gated by full S1+S2 champion gates.",
      "closure_basis": "Immediate v14 FP8 A/B and QSA boundary parity routed in KERN-V14-HIP-FP8-LDEXPF-AB-1 and QSA-NKV-BOUNDARY-PARITY-SWEEP-1; unmerged #35594 and FP8-KV held in M2."
    },
    "P3": {
      "project_objective": "Improve coding failure recovery on hard T4/AutoPilot tasks via Colab Blackwell G4 QLoRA training without repeating the HARNESS-ADAPTER-LOCAL-PILOT-1 (-8.00 pp) failure.",
      "implementation_ref": "epyc-inference-research@478a778 scripts/colab_prep/distill_dwc_cdopd_trainer.py (dwc_token_weights up-weights high-NLL); epyc-orchestrator@9e51af0 src/autopilot_core/rlvr_tiers.py; intake-4476 + intake-4482.",
      "gap": "No offline census of all-fail T4/AutoPilot coding tasks with deterministic privileged context exists, distill_dwc_cdopd_trainer.py lacks PRL surprisal-gating (down-weighting unreachable tokens) and JOLT+ KL drift logging, and G1 (median NLL < 0.5 kill) has not been checked on PRL demos.",
      "operational_change": "Run 0-CU offline corpus/NLL audit + trainer wiring first, then run a gated 6-10 G4-h two-arm Colab pilot (PRL vs JOLT+ vs SFT) on 4B-class student validated locally on T4-v1.2 holdout + KLD gate.",
      "benefit_direction": "De-risks Colab CU spend with 0-CU local gating before spending 6-10 G4-h, directly testing whether reachability-aware privileged teaching beats SFT on hard coding failures.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "COLAB-PRL-JOLT-ZERO-CU-AUDIT-1 runs immediately at 0 G4-h; COLAB-PRL-HARD-CODE-PILOT-1 executes on Colab S4 (<=10 G4-h from 2,079.93 CU pool) ONLY after 0-CU audit clears and operator confirms G1/budget; Qwen4 own-harness RL remains BLOCKED.",
      "closure_basis": "Staged zero-CU audit + gated two-arm Colab pilot routed in COLAB-PRL-JOLT-ZERO-CU-AUDIT-1 and COLAB-PRL-HARD-CODE-PILOT-1."
    },
    "P4": {
      "project_objective": "Eliminate agent-harness shell truncation/timeout/edit-feedback reliability bugs in epyc-orchestrator and evaluate pingdotgg/t3code as a user-facing control surface over managed OpenCode.",
      "implementation_ref": "epyc-orchestrator@9e51af0 src/tools/, src/repl_environment/, src/api/routes/{chat_delegation.py,openai_compat.py}; intake-4464, intake-4465, intake-4466, intake-2650, intake-4490.",
      "gap": "run_shell truncates head-only instead of bounded head+tail with spill recovery; service-task background survival & SIGINT-only timeouts lack deterministic fixtures; edit receipts lack changed-line summaries; chat boundary lacks reasoning_details bloat telemetry; t3code has not been evaluated over managed OpenCode with a raw-trace evidence boundary.",
      "operational_change": "Land Oppi shell/timeout/edit hygiene + fx payload inventory + Zebra correctness matrix in epyc-orchestrator, and run an isolated t3code-over-managed-OpenCode spike + evidence-boundary spec.",
      "benefit_direction": "Directly improves agentic coding/service-task reliability and answers operator's t3code usability question with controlled evidence and zero production config risk.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "All fixes + unit/offline suites run on spare CPU cores with zero live serving impact; live activation of harness edits follows standard Wave rollout gates; t3code runs strictly in an isolated home/throwaway worktree.",
      "closure_basis": "Immediate harness reliability and t3code evaluation routed in HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1, UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1, and REV-T3CODE-EVIDENCE-BOUNDARY-1."
    },
    "P5": {
      "project_objective": "Evaluate zero-VRAM CPU sparse concept indexing (uce-gemma) and lightweight verified-command recall (Muse-Engram) for MemRL/SkillBank, and harden Path 3 residual-probe outcome labels.",
      "implementation_ref": "epyc-orchestrator@9e51af0 orchestration/model_registry.yaml (:8090 EmbeddingGemma-2), orchestration/repl_memory/; epyc-inference-research@478a778 scripts/analysis/act_probe_deadend_screen.py; intake-4470..4472, 4475, 4477, 4469.",
      "gap": ":8090 EmbeddingGemma-2 768-vs-256 dim/pooling contract is unverified against klpeng/uce-gemma; SkillBank lacks both a sparse concept side-index and a Muse-style verified-command recall comparator; Path 3 label schema lacks explicit 4-state verifier outcome predicates.",
      "operational_change": "Verify :8090 EG2 contract + build default-OFF CPU uce-gemma adapter & frozen SkillBank/cluster A/B; build default-OFF Muse-Engram verified-command comparator; add 4-state verifier outcome schema to Path 3.",
      "benefit_direction": "Provides interpretable, zero-VRAM CPU concept/command retrieval levers for MemRL and prevents infra/timeout noise from corrupting Path 3 dead-end probes.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "All adapters land default-OFF on CPU (HIP_VISIBLE_DEVICES=-1, 0 MI210 VRAM); offline frozen-manifest comparisons run before any live MemRL/routing activation (routing/learning freezes preserved).",
      "closure_basis": "Immediate CPU memory/comparator and Path-3 schema tasks routed in MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1, MEM-MUSE-ENGRAM-CMD-RECALL-COMPARATOR-1, and ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1; routing-feature activation held in M3."
    },
    "P6": {
      "project_objective": "Prevent compositional HTTP/SSE socket-close races (lost 413 replies, unbounded passthrough buffering, conflated EOF vs terminal error) across epyc-orchestrator proxy/streaming routes.",
      "implementation_ref": "epyc-orchestrator@9e51af0 src/api/routes/{passthrough.py,openai_compat.py}, src/api/streaming_bridge.py, tests/unit/test_cs14_token_streaming.py; intake-4473, 4474, 4478, 4486..4488, 4495..4498.",
      "gap": "Existing tests cover local 413/unit paths but lack real-TCP early-refusal drain-before-close tests, cumulative encoded-byte admission budgets on passthrough/bridge queues, terminal-event vs transport-EOF separation, and compositional transport mutants in EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1.",
      "operational_change": "Implement byte-bounded passthrough/bridge admission + real-TCP 413 & SSE terminal-vs-EOF fixtures + extended CS14 trace replay, and wire 4 transport mutants into the mutant-gate CI suite.",
      "benefit_direction": "Eliminates silent error-reply loss and memory blowups on aborted/oversized HTTP/SSE streams while strengthening mutant-gate regression coverage.",
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "execution_conditions": "Pure model-free CPU/loopback-TCP unit & integration tests (0 GPU, 0 live port disruption); production rollout via standard orchestrator API reload.",
      "closure_basis": "Immediate transport hardening and mutant gates routed in HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1 and EVAL-TRANSPORT-MUTANT-GATES-1."
    },
    "P7": {
      "project_objective": "Improve AutoPilot operational observability (wall-clock goodput & complete eval receipt evidence) and prevent benchmark contamination drift on frozen evaluation manifests.",
      "implementation_ref": "epyc-orchestrator@9e51af0 scripts/autopilot/; epyc-root@46ad5be handoffs/active/{autopilot-program.md,eval-tower-program.md}; intake-4468 + intake-3599.",
      "gap": "AutoPilot journals lack an observe-only wall-clock goodput/availability ledger joining anomaly/recovery intervals; eval receipts lack a unified score/meter/trajectory evidence matrix; frozen eval manifests lack byte-span provenance/overlap contamination audits.",
      "operational_change": "Build observe-only wall-clock goodput ledger + eval receipt evidence-matrix checks in AutoPilot, and add frozen-manifest contamination/same-byte BPB audit in eval-tower.",
      "benefit_direction": "Tightens AutoPilot efficiency accounting and benchmark integrity with zero runtime overhead or live trial disruption.",
      "owner": "handoffs/active/autopilot-program.md",
      "execution_conditions": "Strictly observe-only offline replay over existing autopilot_journal shards and frozen benchmark manifests (0 inference, 0 live AutoPilot mutation).",
      "closure_basis": "Immediate observe-only observability and contamination gates routed in AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1 and EVAL-FROZEN-MANIFEST-CONTAMINATION-AUDIT-1."
    },
    "P8": {
      "project_objective": "Reduce desktop/GUI computer-use latency by gating VLM escalation behind a deterministic accessibility-tree fast-path cascade with standardized stage-latency clocks.",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/speech-and-multimodal.md (SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1); epyc-orchestrator@9e51af0 src/voice/d5_routing.py; intake-4460, 4461, 4489.",
      "gap": "Existing macOS desktop dry-run preparation lacks a deterministic grammar/AX fast-path arm, route/decline/ask split accounting, and unified cold-vs-cached stage clocks.",
      "operational_change": "Add zero-action grammar/AX fast-path arm, route/decline/ask taxonomy fixture, and common stage-clock schema beside SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1.",
      "benefit_direction": "Prepares falsifiable latency accounting separating sub-millisecond rule hits from VLM/model escalations before live macOS hardware trials.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Zero-action offline fixture/schema work on CPU; live macOS dry-run remains operator-hardware-gated.",
      "closure_basis": "Immediate zero-action cascade/clock prep routed in SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1; Skyfall CoreAI model weights remain monitor/knowledge context."
    },
    "M1": {
      "project_objective": "Evaluate whether Riemannian Constrained Optimization (RCO) outperforms imatrix/AlphaQ for exact-budget mixed-precision GGUF allocation or MoE expert pruning on Qwen4/Q38FN.",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/{quantization-and-low-bit.md,colab-training-program.md}; intake-2470 FULL reread (arXiv:2605.00649v3 + IST-DASLab/RCO@9a1e09c).",
      "gap": "Public IST-DASLab/RCO@9a1e09c still contains zero GGUF/ggml type-allocation code (GGUF in paper refers to uniform per-layer expert counts for pruned MoE export); 177B Q38FN exceeds single 96 GB G4 VRAM.",
      "operational_change": "Retain RCO as dormant monitor arm for QUANT-ALPHAQ-MOE-MAP-1 and gate any operator-directed 2-6 G4-h Qwen4-35B-A3B test behind a <=0.5 G4-h Phase-0 load/5-step/VRAM preflight.",
      "benefit_direction": "Avoids burning 2-6 G4-h on unadapted public code before matched-byte ggml option databases or VRAM fit are verified.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Trigger fires when QUANT-ALPHAQ-MOE-MAP-1 produces matched-byte ggml option tables OR operator explicitly schedules the <=0.5 G4-h Qwen4-35B-A3B BF16 Phase-0 preflight.",
      "closure_basis": "Monitor only; no immediate checkbox because public code lacks ggml/GGUF quantization export and Phase-0 preflight awaits operator selection against the higher-ROI P3 PRL/JOLT+ pilot."
    },
    "M2": {
      "project_objective": "Track upstream llama.cpp HIP FP8 / qwen4exp follow-ons (#35594, #32476+#32483, MI210 FP8-KV -ctk f8_e4m3) without destabilizing frozen v13.1 or v14 sprint.",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/{kernel-champion-and-promotion.md,quantization-and-low-bit.md}; intake-4481, 4492, 4493.",
      "gap": "PR #35594 has unresolved upstream review changes; #32476+#32483 apply only to FP8 qwen4exp GGUFs gated on #27512; MI210 FP8-KV requires #33149+#33359 first.",
      "operational_change": "Hold #35594 off v14 until upstream merges; carry #32476+#32483 only as a paired unit if an FP8 qwen4exp GGUF is adopted; gate future MI210 -ctk f8_e4m3 screen on #33149+#33359.",
      "benefit_direction": "Prevents unmerged upstream regressions and keeps FP8-KV prerequisites clean.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Trigger fires when upstream merges #35594, an FP8 qwen4exp GGUF enters INF-80 evaluation, or P2 completes #33149+#33359.",
      "closure_basis": "Monitor only; immediate merged PRs (#32477+#33149) are already captured in P2."
    },
    "M3": {
      "project_objective": "Gate optional UCE companion backbones (uce-gemini, llama-nemotron-uce) and LRC-1 sparse-concept routing features behind primary uce-gemma parity and anti-leakage checks.",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/routing-program.md (LRC-1, detect_writer_path_leakage); intake-4472, 4483, 4484.",
      "gap": "Router feature expansion is premature until uce-gemma clears :8090 EG2 contract parity and owner-frozen current-stack labelled routing manifests exist.",
      "operational_change": "Keep uce-gemini/llama-nemotron-uce and LRC-1 sparse-concept features dormant until P5 clears EG2 parity and writer-path leakage + difference-in-means controls are ready.",
      "benefit_direction": "Avoids premature multi-backbone maintenance and protects router integrity.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Trigger fires after P5 MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1 clears parity/persistence and an owner-frozen routing manifest exists.",
      "closure_basis": "Monitor only; immediate CPU uce-gemma contract/SkillBank screen is already active in P5."
    },
    "M4": {
      "project_objective": "Preserve SOMA mid-layer critic/HRR and NemoSand cross-tokenizer Engram graft ideas as evidence-only comparators without importing unverified or MITNC-encumbered third-party artifacts.",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/{routing-program.md,memory-program.md,model-evaluation-queue.md}; intake-4469, 4491, 4494.",
      "gap": "Path 3 currently lacks paired residual captures (BLOCKED_MISSING_RESIDUAL_CAPTURES), SOMA X claims are absent from README, and NemoSand is MITNC-1.0 with Anthropic exclusion and targets NemoChonk-Nano-95B.",
      "operational_change": "Keep SOMA mid-layer JSD critic dormant until Path 3 captures exist, and keep NemoSand evidence-only (zero code/weight import) until DS4.1 Engram donor provenance and deterministic suffix-bridge checks are scheduled.",
      "benefit_direction": "Prevents wasted effort on unverified claims and keeps clean licensing hygiene on third-party MITNC artifacts.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Trigger fires when Path 3 residual captures land (SOMA critic comparator) or when DS4.1 Engram donor grafting enters explicit evaluation.",
      "closure_basis": "Monitor only; immediate verifier-predicate hygiene from SOMA is already captured in P5 ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1."
    },
    "M5": {
      "project_objective": "Maintain clean carryover tracking for Colab/local training queues and optional native ACP headless goose binary verification.",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/{colab-training-program.md,harness-program.md}; intake-4467 (aaif-goose/goose vs intake-254 block/goose).",
      "gap": "Carryover jobs remain governed by existing gates (DF2-FT1-W4-DFUSION local MI210/EPYC only 0 G4-h; moonshiner gated on DISTILL-TEACHER-TOS-GATE-1; Qwen4 RL BLOCKED by -8.00 pp NO_GO); no ACP goose arm is currently selected.",
      "operational_change": "Confirm carryover status unchanged, reconcile intake-4467 as updated read of intake-254, and require checksum/ELF/outbound-network verification whenever a native goose release enters a headless arm.",
      "benefit_direction": "Prevents duplicate carryover checkboxes and preserves binary hygiene for future headless harness arms.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Trigger fires when DISTILL-TEACHER-TOS-GATE-1 clears or a native ACP goose binary is selected for headless benchmarking.",
      "closure_basis": "Monitor only; no new checkbox needed beyond existing carryover boxes."
    },
    "K1": {
      "project_objective": "Preserve upstream MIT license integrity on pestopoppa/llama.cpp while executing first-party MITNC-1.0 relicense in P1.",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/amd-upstream-contribution.md; pestopoppa/llama.cpp root LICENSE ('The ggml authors') + licenses/LICENSE-jsonhpp; intake-4462.",
      "gap": "Upstream llama.cpp/ggml code cannot legally be unilaterally relicensed to MITNC-1.0; OSD Section 5 classifies MITNC-1.0 as source-available ('Other' on GitHub).",
      "operational_change": "Keep pestopoppa/llama.cpp under upstream MIT and record OSD Section 5 / GitHub 'Other' note in migration documentation.",
      "benefit_direction": "Prevents upstream license violation and upstream PR rejection on AMD/llama.cpp contributions.",
      "owner": "handoffs/active/amd-upstream-contribution.md",
      "execution_conditions": "Permanent licensing boundary; no code execution required.",
      "closure_basis": "Knowledge-only / explicit exclusion boundary accompanying P1."
    },
    "K2": {
      "project_objective": "Maintain strict unanchored custody hygiene for inline X reports (intake-4459) and unanchored PDFs (intake-4463).",
      "implementation_ref": "epyc-root@46ad5be research/intake_index.yaml (intake-4459, intake-4463); raw_anchor_store text-only custody rule.",
      "gap": "Inline posts and PDFs cannot receive script-verified anchor_marks and therefore stay stage1-unverified with no unanchored metrics quoted in plans.",
      "operational_change": "Retain intake-4459 and intake-4463 as context-only unanchored records; ground P2 QSA sweep in our own QSA kernel boundary audit and P3 PRL pilot in anchored companions intake-4476 + intake-4482.",
      "benefit_direction": "Preserves zero-fabrication anchor integrity across the intake corpus.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Ongoing custody rule; no separate task required.",
      "closure_basis": "Knowledge-only custody closure."
    },
    "K3": {
      "project_objective": "Retain AKX agent-kernel verification coverage and the v14 -ot ...=CPU host-scalar review rule.",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/{autokernel-akx-program.md,kernel-champion-and-promotion.md}; intake-4468, intake-4493.",
      "gap": "Existing AKX independent-reference + model-output-identity gates already cover agent-written kernel validation; #32483 revealed a subtle graph-reallocation bug when multiplying CPU-pinned tensors by device scalar tensors.",
      "operational_change": "Record AKX coverage and the v14 review rule (use host-scalar ggml_scale on -ot ...=CPU tensors such as Q38FN PLE / DS41 Engram, never device ggml_mul).",
      "benefit_direction": "Avoids duplicating AKX verification infrastructure and prevents silent graph reallocations on hybrid CPU-pinned tensors in v14.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Durable review rule; enforced during v14 PR reviews.",
      "closure_basis": "Knowledge-only engineering rule."
    },
    "K4": {
      "project_objective": "Resolve operator question on whether LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 requires a kernel sprint via direct S0 coordination.",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/kv-cache-program.md:882; S0 direct reply 2026-12-23T06:53:49Z.",
      "gap": "Operator needed confirmation whether warm-cache :8074 Arm 1 evaluation is blocked behind a full kernel sprint.",
      "operational_change": "Coordinated with S0: confirmed NO kernel sprint required; offline CPU build + 2-slot regression test can run immediately in isolated worktree off v13.1@b50185a54 on cores 24-31, followed by a 2-minute :8074 swap after T1889 (~08:05Z) + sealed T4-v1.2 baseline (~30-40m).",
      "benefit_direction": "Unblocks warm-cache :8074 evaluation without waiting for the post-T4 kernel sprint.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Already coordinated with S0; tracked under existing open box LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 (owner S2).",
      "closure_basis": "Knowledge-only coordination resolution; no duplicate checkbox minted."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S1",
      "source_ref": "intake-4462 (MITNC-1.0 LICENSE + README), intake-4443 (mitnc-radar)",
      "implementation_ref": "epyc-root@46ad5be LICENSE + 11 vendor licenses; epyc-orchestrator@9e51af0 pyproject.toml; epyc-inference-research@478a778 LICENSE",
      "mechanism": "MITNC-1.0 SPDX LicenseRef-MITNC-1.0 licensing + THIRD_PARTY_NOTICES boundary + mitnc-audit SARIF scan",
      "consumer": "First-party EPYC repos (root, orchestrator, inference-research) vs upstream MIT fork pestopoppa/llama.cpp",
      "application": "Relicense first-party EPYC repos with clean third-party boundary and automated scanner verification",
      "disposition": "actionable",
      "ledger_ids": [
        "L1",
        "L2",
        "L3"
      ],
      "basis": "Explicit operator governance directive (Steering #5) verified against repo inventories in w0d."
    },
    {
      "scan_id": "S2",
      "source_ref": "intake-4458 (#33149), intake-4479 (#32477), intake-4480 (#33359), intake-4481 (#35594), intake-4492 (#32476), intake-4493 (#32483)",
      "implementation_ref": "epyc-inference-research@478a778 S1-WAVE29-a8ae93177.patch; experimental/v14-consolidated-20261221 (398afd2)",
      "mechanism": "CDNA branchless v_ldexp_f32 software UE4M3/F8_E4M3 decode + host-scalar ggml_scale on CPU-pinned tensors",
      "consumer": "MI210 gfx90a v14 NVFP4/FP8 decode kernels and CPU-pinned PLE/Engram graphs",
      "application": "Cherry-pick #32477+#33149 onto v14 with CDNA2 A/B against WPR decoder; monitor #35594/#32476; codify #32483 scalar rule",
      "disposition": "actionable",
      "ledger_ids": [
        "L4",
        "L6",
        "L7"
      ],
      "basis": "Verified PR diffs in w0a/w1a/w2a directly target gfx90a CDNA2 without touching frozen v13.1."
    },
    {
      "scan_id": "S3",
      "source_ref": "intake-4459 (inline QSA boundary motivation \u2014 unanchored custody)",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/{long-context-program.md,kv-cache-program.md} QSA fused kernels",
      "mechanism": "Block-boundary n_kv parity testing across 2047..12291 tokens",
      "consumer": "MI210 gfx90a fused QSA vs Zen 5 CPU sparse attention reference",
      "application": "Execute 12-length decode + chunked-prefill QSA boundary parity sweep while keeping inline claims unanchored",
      "disposition": "actionable",
      "ledger_ids": [
        "L5",
        "L25"
      ],
      "basis": "Own QSA code lacks exact 2047..2055/4099/8195/12288/12291 boundary coverage; verified in w0a."
    },
    {
      "scan_id": "S4",
      "source_ref": "intake-4476 (noahziems.com/pedagogical-rl HTML), intake-4482 (arXiv:2610.10447 JOLT+), intake-4463 (PDF unanchored)",
      "implementation_ref": "epyc-inference-research@478a778 scripts/colab_prep/distill_dwc_cdopd_trainer.py; epyc-orchestrator@9e51af0 src/autopilot_core/rlvr_tiers.py",
      "mechanism": "Reachability-gated privileged self-teaching (PRL surprisal down-weighting) and JOLT+ joint logit-teacher RL",
      "consumer": "S4 Colab Blackwell G4 QLoRA post-training pipeline for hard T4/AutoPilot coding tasks",
      "application": "Run 0-CU offline corpus/NLL audit & trainer wiring first, then gated 6-10 G4-h two-arm Colab pilot",
      "disposition": "actionable",
      "ledger_ids": [
        "L8",
        "L9"
      ],
      "basis": "Verified anchored HTML + JOLT+ paper in w0b/w1b directly address hard all-fail coding recovery while gating Colab CU spend."
    },
    {
      "scan_id": "S5",
      "source_ref": "intake-2470 FULL reread (arXiv:2605.00649v3 + IST-DASLab/RCO@9a1e09c)",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/{quantization-and-low-bit.md,colab-training-program.md}",
      "mechanism": "Riemannian manifold expected-budget optimization for mixed-precision quantization / MoE pruning",
      "consumer": "INF-80 QUANT-ALPHAQ-MOE-MAP-1 and Colab G4 quantization search",
      "application": "Monitor as second arm once matched-byte ggml option tables exist or gate any Qwen4 test behind <=0.5 G4-h VRAM preflight",
      "disposition": "context-only",
      "ledger_ids": [
        "L10"
      ],
      "basis": "Public RCO@9a1e09c confirmed to have zero ggml/GGUF quantization code in w0c FULL reread."
    },
    {
      "scan_id": "S6",
      "source_ref": "intake-4464 (oppi), intake-4465 (oppi blog), intake-4466 (fx), intake-4490 (Zebra)",
      "implementation_ref": "epyc-orchestrator@9e51af0 src/tools/, src/repl_environment/, src/api/routes/",
      "mechanism": "Spill+head/tail shell truncation, SIGINT-only foreground timeout + background survival, edit diff receipts, reasoning_details bloat audit, cache/spec correctness matrix",
      "consumer": "epyc-orchestrator agentic coding harness and Wave CX tool surface",
      "application": "Fix verified shell/timeout/edit/payload/cache gaps in epyc-orchestrator",
      "disposition": "actionable",
      "ledger_ids": [
        "L11"
      ],
      "basis": "Verified live gaps in epyc-orchestrator against Oppi/fx/Zebra audits in w0e/w0f/w1e."
    },
    {
      "scan_id": "S7",
      "source_ref": "intake-2650 FULL reread (pingdotgg/t3code)",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/{harness-program.md,reviewer-control-plane.md}; epyc-orchestrator@9e51af0 src/api/routes/openai_compat.py",
      "mechanism": "Provider-agnostic web/desktop/mobile control surface over installed agent CLIs (OpenCode, Pi, fx, Antigravity)",
      "consumer": "User-facing harness layer (UFH-01) and reviewer trace evidence boundary (REV-02)",
      "application": "Run isolated t3code-over-managed-OpenCode spike on UFH-CLIENT-SPIKE-1 tasks and define raw trace export boundary",
      "disposition": "actionable",
      "ledger_ids": [
        "L12",
        "L13"
      ],
      "basis": "Operator steering #16 asked if t3code is a viable user-facing harness; w0j verified clean OpenCode adapter path."
    },
    {
      "scan_id": "S8",
      "source_ref": "intake-4470, intake-4471, intake-4472, intake-4477 (arXiv:2610.05794), intake-4483, intake-4484, intake-4485",
      "implementation_ref": "epyc-orchestrator@9e51af0 orchestration/model_registry.yaml (:8090 EmbeddingGemma-2), orchestration/repl_memory/",
      "mechanism": "Sparse 62,311-concept linear projection head over EmbeddingGemma-2 + atomic concept persistence tests",
      "consumer": "CPU MemRL SkillBank indexing, trajectory clustering, and prospective LRC-1 router features",
      "application": "Verify :8090 EG2 768-vs-256 contract, build default-OFF CPU uce-gemma adapter & offline SkillBank A/B; hold companion backbones/LRC-1 in monitor",
      "disposition": "actionable",
      "ledger_ids": [
        "L14",
        "L15"
      ],
      "basis": "Zero-VRAM CPU match to EPYC's live EmbeddingGemma-2 stack verified in w0g/w0h/w1c."
    },
    {
      "scan_id": "S9",
      "source_ref": "intake-4475 (lna-lab/Muse-Engram)",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/memory-program.md (MEM-SWM-LITE-AND-RETRO-FLAG-1); epyc-orchestrator@9e51af0 orchestration/repl_memory/",
      "mechanism": "Zero-MCP, zero-second-model verified passing command capture & fresh-session recall hooks",
      "consumer": "MemRL / SkillBank executable command memory",
      "application": "Build default-OFF verified-command adapter and run 4-arm offline frozen-trace comparator",
      "disposition": "actionable",
      "ledger_ids": [
        "L16"
      ],
      "basis": "Direct lightweight comparator to MEM-SWM-LITE-AND-RETRO-FLAG-1 verified in w0k."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-4469 (xirtus/soma), intake-4491 & intake-4494 (NemoSand)",
      "implementation_ref": "epyc-inference-research@478a778 scripts/analysis/act_probe_deadend_screen.py; handoffs/active/{routing-program.md,model-evaluation-queue.md}",
      "mechanism": "Explicit 4-state verifier outcome taxonomy (success/failure/infra_error/timeout); mid-layer critic & cross-tokenizer Engram graft",
      "consumer": "Path 3 residual dead-end probe schema and prospective DS4.1 Engram research",
      "application": "Add 4-state verifier outcome predicates to Path 3 schema; hold SOMA critic & MITNC-1.0 NemoSand as monitor only",
      "disposition": "actionable",
      "ledger_ids": [
        "L17",
        "L18"
      ],
      "basis": "w0k/w1e/w2a verified SOMA X claims absent from README and NemoSand MITNC-1.0 license; 4-state predicate schema has immediate value."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-4473, intake-4474, intake-4478, intake-4486, intake-4487, intake-4488, intake-4495, intake-4496, intake-4497, intake-4498",
      "implementation_ref": "epyc-orchestrator@9e51af0 src/api/routes/{passthrough.py,openai_compat.py}, src/api/streaming_bridge.py, tests/unit/test_cs14_token_streaming.py",
      "mechanism": "Compositional client-server-TCP model checking, drain-before-close on 413, cumulative byte admission, terminal-event vs transport-EOF separation",
      "consumer": "epyc-orchestrator HTTP/SSE passthrough/streaming routes and EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1",
      "application": "Harden passthrough/bridge byte budgets + real-TCP 413 & SSE replay tests + 4 transport mutants",
      "disposition": "actionable",
      "ledger_ids": [
        "L19",
        "L20"
      ],
      "basis": "Direct gaps confirmed in passthrough.py, streaming_bridge.py, and mutant-gate suite across w0i/w1d/w2b/w3a."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-4468 (primeintellect.ai/pretraining), intake-3599 (Harness Leaderboard FULL reread)",
      "implementation_ref": "epyc-orchestrator@9e51af0 scripts/autopilot/; epyc-root@46ad5be handoffs/active/{autopilot-program.md,eval-tower-program.md,autokernel-akx-program.md}",
      "mechanism": "Autonomous operator goodput/availability accounting, complete eval evidence matrix, contamination byte-span auditing",
      "consumer": "AutoPilot observability, eval-tower frozen manifests, and AKX kernel validation",
      "application": "Build observe-only goodput ledger + eval receipt evidence matrix + frozen-manifest contamination audit; note AKX already covers agent-kernel verification",
      "disposition": "actionable",
      "ledger_ids": [
        "L21",
        "L22"
      ],
      "basis": "Verified in w0e/w0f against live AutoPilot scripts and frozen manifest schemas."
    },
    {
      "scan_id": "S13",
      "source_ref": "intake-4460 (skyfall), intake-4461 (RESULTS.md), intake-4489 (gemma-4-E2B-skyfall-coreai)",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/speech-and-multimodal.md (SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1); epyc-orchestrator@9e51af0 src/voice/d5_routing.py",
      "mechanism": "Deterministic accessibility-tree rule cascade gating VLM escalation + cold-vs-cached stage clocks + route/decline/ask split accounting",
      "consumer": "macOS desktop computer-use dry-run preparation",
      "application": "Add zero-action AX fast-path arm, split-accounting fixture, and unified stage-clock schema",
      "disposition": "actionable",
      "ledger_ids": [
        "L23"
      ],
      "basis": "Directly strengthens SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1 without requiring live macOS hardware; verified in w0j/w1e."
    },
    {
      "scan_id": "S14",
      "source_ref": "intake-4467 (aaif-goose/goose), Colab carryover steering #13, S0 coordination steering #15",
      "implementation_ref": "epyc-root@46ad5be handoffs/active/{colab-training-program.md,harness-program.md,kv-cache-program.md:882}",
      "mechanism": "ACP static headless binary pinning; carryover gate preservation; S0 CPU-build swap schedule for LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1",
      "consumer": "Colab training queue, optional ACP headless arms, and :8074 warm-cache Arm 1 benchmarking",
      "application": "Monitor native goose pinning & carryover gates; document S0 confirmation that LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 does not need a kernel sprint",
      "disposition": "context-only",
      "ledger_ids": [
        "L24"
      ],
      "basis": "Carryover boxes and LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 already exist; S0 confirmed non-sprint schedule."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "L1",
      "source": "intake-4462, intake-4443",
      "action": "Adopt MITNC-1.0 across first-party EPYC repos (LICENSE, PEP 639 metadata, README) and verify via mitnc-audit SARIF + ScanCode + wheel METADATA readback",
      "terminal_mapping": "P1 / GOV-MITNC-FIRSTPARTY-RELICENSE-1"
    },
    {
      "ledger_id": "L2",
      "source": "intake-4462",
      "action": "Author per-repo THIRD_PARTY_NOTICES.md enumerating all vendored upstream-licensed paths and document data_admission_guard first-party exception",
      "terminal_mapping": "P1 / GOV-MITNC-THIRD-PARTY-NOTICES-1"
    },
    {
      "ledger_id": "L3",
      "source": "intake-4462",
      "action": "Keep pestopoppa/llama.cpp under upstream MIT and record OSD Section 5 source-available / GitHub Other status",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "L4",
      "source": "intake-4458, intake-4479, intake-4480",
      "action": "Hand-port #33149 UE4M3 CDNA v_ldexp_f32 into v14 common.cuh:894 (holding F8_E4M3 + #32477 until #27512 lands), A/B against WPR CDNA2 bit-construct on MI210 gfx90a, and archive issue #33359 comments",
      "terminal_mapping": "P2 / KERN-V14-HIP-FP8-LDEXPF-AB-1"
    },
    {
      "ledger_id": "L5",
      "source": "intake-4459",
      "action": "Add and run 12-length Qwen4 QSA n_kv block-boundary parity sweep (2047..12291, np=1 and np=4) comparing MI210 fused QSA vs CPU reference",
      "terminal_mapping": "P2 / QSA-NKV-BOUNDARY-PARITY-SWEEP-1"
    },
    {
      "ledger_id": "L6",
      "source": "intake-4481, intake-4492, intake-4493",
      "action": "Hold unmerged #35594 off v14, pair #32476+#32483 only with FP8 qwen4exp GGUFs gated on #27512, and record #33149+#33359 as FP8-KV preconditions",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "L7",
      "source": "intake-4493",
      "action": "Codify v14 review rule requiring host-scalar ggml_scale (never device ggml_mul) on -ot ...=CPU pinned tensors",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "L8",
      "source": "intake-4476, intake-4482, intake-4463",
      "action": "Run 0-CU offline audit over autopilot_journal + CDOPD train rows (all-fail privileged counts, student NLL/G1 check) and wire PRL surprisal-gate + JOLT+ KL drift kill metric",
      "terminal_mapping": "P3 / COLAB-PRL-JOLT-ZERO-CU-AUDIT-1"
    },
    {
      "ledger_id": "L9",
      "source": "intake-4476, intake-4482",
      "action": "Execute gated 6-10 G4-h two-arm Colab G4 pilot (PRL vs JOLT+ vs SFT on >=200 all-fail coding tasks) validated locally on T4-v1.2 holdout + KLD gate",
      "terminal_mapping": "P3 / COLAB-PRL-HARD-CODE-PILOT-1"
    },
    {
      "ledger_id": "L10",
      "source": "intake-2470",
      "action": "Retain RCO v3 as dormant monitor arm for QUANT-ALPHAQ-MOE-MAP-1 and gate any operator-directed Qwen4-35B-A3B run behind <=0.5 G4-h Phase-0 VRAM preflight",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "L11",
      "source": "intake-4464, intake-4465, intake-4466, intake-4490",
      "action": "Land Oppi shell head+tail truncation/spill, SIGINT/background service-task fixtures, edit diff feedback, fx reasoning_details payload inventory, and Zebra cache/speculation matrix",
      "terminal_mapping": "P4 / HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1"
    },
    {
      "ledger_id": "L12",
      "source": "intake-2650",
      "action": "Run isolated pingdotgg/t3code-over-managed-OpenCode evaluation against local EPYC endpoints reusing UFH-CLIENT-SPIKE-1 frozen tasks",
      "terminal_mapping": "P4 / UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1"
    },
    {
      "ledger_id": "L13",
      "source": "intake-2650",
      "action": "Specify and test t3code raw provider/tool trace export boundary and remote approval/denied-action enforcement",
      "terminal_mapping": "P4 / REV-T3CODE-EVIDENCE-BOUNDARY-1"
    },
    {
      "ledger_id": "L14",
      "source": "intake-4470, intake-4471, intake-4472, intake-4477, intake-4485",
      "action": "Verify :8090 EmbeddingGemma-2 contract vs klpeng/uce-gemma, build default-OFF CPU head adapter + persistence gate, and run frozen SkillBank/cluster comparison",
      "terminal_mapping": "P5 / MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1"
    },
    {
      "ledger_id": "L15",
      "source": "intake-4483, intake-4484, intake-4472",
      "action": "Monitor uce-gemini/llama-nemotron-uce companion backbones and gate LRC-1 sparse-concept router features on EG2 parity + writer-path leakage guard",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "L16",
      "source": "intake-4475",
      "action": "Build default-OFF verified-command event adapter + bounded fresh-session recall comparator beside SkillBank and run 4-arm offline frozen-trace A/B",
      "terminal_mapping": "P5 / MEM-MUSE-ENGRAM-CMD-RECALL-COMPARATOR-1"
    },
    {
      "ledger_id": "L17",
      "source": "intake-4469",
      "action": "Carry explicit 4-state verifier outcome predicates (success, failure, infra_error, timeout) into Path 3 ROUTE-ACT-PROBE-DEADEND-SCREEN-1 label schema",
      "terminal_mapping": "P5 / ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1"
    },
    {
      "ledger_id": "L18",
      "source": "intake-4469, intake-4491, intake-4494",
      "action": "Monitor SOMA mid-layer critic/HRR until Path 3 captures exist and retain MITNC-1.0 NemoSand as evidence-only monitor (zero code/weight import)",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "L19",
      "source": "intake-4473, intake-4474, intake-4478, intake-4486, intake-4487, intake-4488, intake-4495, intake-4496, intake-4497, intake-4498",
      "action": "Implement real-TCP 413 early-refusal, byte-bounded passthrough/bridge admission, terminal-event vs EOF separation, and extended CS14 compositional SSE replay",
      "terminal_mapping": "P6 / HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1"
    },
    {
      "ledger_id": "L20",
      "source": "intake-4473, intake-4474",
      "action": "Extend EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 with 4 compositional HTTP/SSE transport mutants verified 100% killed in CI",
      "terminal_mapping": "P6 / EVAL-TRANSPORT-MUTANT-GATES-1"
    },
    {
      "ledger_id": "L21",
      "source": "intake-4468, intake-3599",
      "action": "Build observe-only AutoPilot wall-clock goodput/availability ledger and eval-receipt score/meter/trajectory evidence-matrix fixtures",
      "terminal_mapping": "P7 / AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1"
    },
    {
      "ledger_id": "L22",
      "source": "intake-4468",
      "action": "Add frozen-manifest contamination audit (scored byte spans, provenance dates, overlap, same-byte BPB cluster intervals) to eval-tower",
      "terminal_mapping": "P7 / EVAL-FROZEN-MANIFEST-CONTAMINATION-AUDIT-1"
    },
    {
      "ledger_id": "L23",
      "source": "intake-4460, intake-4461, intake-4489",
      "action": "Add zero-action grammar/AX fast-path arm, route/decline/ask split-accounting fixture, and unified cold-vs-cached stage-clock schema beside SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1",
      "terminal_mapping": "P8 / SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1"
    },
    {
      "ledger_id": "L24",
      "source": "intake-4467",
      "action": "Confirm Colab carryover queue unchanged and monitor native static aaif-goose/goose binary pinning whenever an ACP headless comparison arm is selected",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "L25",
      "source": "intake-4459, intake-4463, intake-4468",
      "action": "Retain unanchored intake-4459/intake-4463 custody as context-only, record AKX agent-kernel gate coverage, and record S0 coordination on LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1",
      "terminal_mapping": "K2"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "KERNELS/1 llama.cpp PR #33149: Optimizes software UE4M3 and F8_E4M3 to fp32 decode on HIP builds only (branchless ldexpf / v_ldexp_f32 on GCN/CDNA; memcpy bit-construct on RDNA). Targets AMD HIP including MI210/gfx90a. Value: direct cherry-pick into our llama.cpp fork for gfx90a software FP8 dequant/decode paths (INF-80 / HIP kernel parity).",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Merged llama.cpp PR #33149 UE4M3 half routed into v14 common.cuh:894 hand-port + MI210 CDNA2 WPR A/B (KERN-V14-HIP-FP8-LDEXPF-AB-1); F8_E4M3 half + #32477 gated on #27512 alongside unmerged #35594 in M2."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "KERNELS/2 Source I1 (@superalesha 2026-12-22): Qwen4-35B-A3B sparse lightning indexer 2,054-KV-token silent parity break in llm.asm. Extract performance principles and check MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) and Zen 5 EPYC CPU (AVX-512, NPS4): sparse-attention block-boundary indexing and KV-length edge tests at 2,048/2,051/2,054/12,288 tokens in Qwen4 QSA. Value: INF-59 long-context Qwen4 QSA parity test suite.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Qwen4 QSA n_kv block-boundary parity sweep routed into QSA-NKV-BOUNDARY-PARITY-SWEEP-1 while keeping inline Source I1 unanchored under K2."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "KERNELS/3 + COLAB/14 RCO (arXiv:2605.00649 + IST-DASLab/RCO, KB intake-2470 re-encounter on ICLR 2027 acceptance + GSQ-RCO GGUF release): Value INF-80 mixed-precision GGUF allocation and expert pruning vs imatrix baselines; Colab training/optimization approved per Dec 8 decision, budget estimate 2-6 G4-h for target Qwen3.8/Qwen4 GGUFs.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "RCO v3 FULL reread confirmed public IST-DASLab/RCO@9a1e09c still has zero ggml/GGUF quantization export; retained as monitor M1 with <=0.5 G4-h Phase-0 VRAM preflight gate before any 2-6 G4-h run."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "KERNELS/4 Skyfall (PycKamil/skyfall + RESULTS.md): Extract performance principles and check MI210 and Zen 5 EPYC CPU: deterministic accessibility-tree fast-path rule cascade gating VLM escalation for low-latency desktop/GUI actions. Value: T4 computer-use latency routing reference.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Skyfall deterministic accessibility-tree cascade, route/decline/ask taxonomy, and cold-vs-cached stage clocks routed into SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "SYSTEMS/5 EXPLICIT OPERATOR DIRECTIVE \u2014 Adopt and implement the MITNC-1.0 (MIT + NO CLAUDE, SPDX LicenseRef-MITNC-1.0) license across the ENTIRE EPYC project (epyc-root, epyc-orchestrator, epyc-inference-research, and any related project repos). Inspect exact MITNC-1.0 license text from the-shop/mitnc (Section 1 Notice/Flow-Down, Section 2 No Claude Exclusion, Section 2(c)), prepare exact LICENSE file replacements, SPDX headers, and NOTICE/README updates across all EPYC repos, and run mitnc-radar / mitnc-audit to verify zero scanner false-positive permissive drift or manifest conflicts.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Explicit operator MITNC-1.0 project-wide relicense directive routed into GOV-MITNC-FIRSTPARTY-RELICENSE-1 + GOV-MITNC-THIRD-PARTY-NOTICES-1 (with upstream MIT boundary on pestopoppa/llama.cpp preserved in K1)."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "SYSTEMS/6 + COLAB/13 Pedagogical RL (oasys-lab.org/papers/pedagogical-rl.pdf): High priority for AutoPilot refinement and hard T4/coding failure-recovery training; Colab pilot approved per Dec 8 decision, budget estimate 4-12 G4-h to train a privileged-info teacher on hard AutoPilot/T4 coding failures (4B-14B QLoRA) -> student GGUF LoRA validated on T4-v1.2 holdout + KLD gate.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Pedagogical RL (anchored intake-4476) + JOLT+ (intake-4482) staged as 0-CU offline corpus/NLL audit + trainer wiring (COLAB-PRL-JOLT-ZERO-CU-AUDIT-1) gating the 6-10 G4-h two-arm Colab pilot (COLAB-PRL-HARD-CODE-PILOT-1)."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "SYSTEMS/7 Harness Leaderboard (intake-3599) + Oppi + fx + aaif-goose/goose: Direct tool-contract, timeout/background-process hygiene (SIGPIPE/SIGINT, 12K head+tail truncation, diff-only edits), and reasoning_details replay bloat lessons for epyc-orchestrator Wave CX / T4 harnesses.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Oppi shell/timeout/edit hygiene, fx reasoning_details replay audit, and Harness Leaderboard receipt evidence matrix routed across P4 (HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1) and P7 (AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1); aaif-goose/goose tracked in M5."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "SYSTEMS/8 Prime Intellect INTELLECT-5-mini pretraining: Extract performance principles and check MI210 and Zen 5 EPYC CPU: autonomous ablation/operator-agent orchestration patterns and contamination-filtered eval methodology. Value: s3/AutoKernel autonomous loop design and eval contamination hygiene.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "INTELLECT-5-mini autonomous goodput ledger and frozen-manifest contamination audit routed into P7 (AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1, EVAL-FROZEN-MANIFEST-CONTAMINATION-AUDIT-1); AKX kernel verification coverage recorded in K3."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "SYSTEMS/9 xirtus/soma: Extract performance principles and check MI210 and Zen 5 EPYC CPU: mid-layer residual-stream tap + logit-lens surprise early-exit critic and deterministic QEMU verifier design. Value: ROUTE-ACT-PROBE-DEADEND-SCREEN-1 / escalation critic reference and verifier harness patterns (treat marketing claims skeptically).",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Verified SOMA X marketing claims absent from README; extracted explicit 4-state verifier outcome taxonomy into P5 (ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1) and held SOMA mid-layer critic/HRR in M4."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "SYSTEMS/10 Universal Concept Encoders (kennypeng.me/uce + kennylpeng/UCE + klpeng/uce-gemma): Apache 2.0 EmbeddingGemma 2 sparse binary concept vectors over 62,311 named concepts on CPU. Value: lightweight CPU-side trajectory clustering, MemRL skill-bank indexing, and routing features in epyc-orchestrator.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Universal Concept Encoders (klpeng/uce-gemma Apache 2.0 + kennylpeng/UCE MIT) routed into P5 (MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1) verifying :8090 EG2 768-vs-256 contract; companion backbones/LRC-1 held in M3."
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "SYSTEMS/11 Stateright rattle-http1 case study (blog + repo): Value epyc-orchestrator HTTP/SSE proxy error-handling hygiene (draining input before close on 413/error paths) and EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 compositional verification boundaries.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Stateright rattle-http1 compositional TCP 413 drain-before-close, passthrough/bridge byte budgets, SSE terminal-vs-EOF separation, and 4 transport mutants routed into P6 (HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1, EVAL-TRANSPORT-MUTANT-GATES-1)."
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "SYSTEMS/12 lna-lab/Muse-Engram: MIT-licensed CPU-only Claude Code hooks saving verified passing test/build commands per project without MCP server or second model. Value: direct lightweight comparator for MEM-SWM-LITE-AND-RETRO-FLAG-1 executable skills in epyc-orchestrator.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Muse-Engram zero-MCP verified-command recall hooks routed into P5 (MEM-MUSE-ENGRAM-CMD-RECALL-COMPARATOR-1) as a 4-arm offline comparator beside SkillBank / MEM-SWM-LITE-AND-RETRO-FLAG-1."
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "COLAB/15 Carryover: DF2-FT1-W4-DFUSION Q8_0 drafter needs local MI210/EPYC validation only (0 G4-h); Morphik-style distillation SFT via moonshiner stays at 1-3 G4-h pending DISTILL-TEACHER-TOS-GATE-1; Qwen4 own-harness RL (6.76 h) stays BLOCKED by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp).",
      "disposition": "planned",
      "plan_ref": "M5",
      "reason": "Carryover Colab/local training boundaries verified unchanged and recorded under M5 (DF2-FT1-W4-DFUSION local 0 G4-h; moonshiner gated on DISTILL-TEACHER-TOS-GATE-1; Qwen4 own-harness RL remains BLOCKED)."
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Authorized and executed Stage 2 Wave 0 plus Waves 1-3 (45 FULL entries, natural closure at Wave 3 < 4-wave cap, quality + SC76 exit 0); Stage 3 plan still stops for operator approval before Stage 4."
    },
    {
      "seq": 15,
      "stage": 1,
      "verbatim": "Operator query on LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1: does this need a kernel sprint? Coordinate with S0 about it.",
      "disposition": "planned",
      "plan_ref": "K4",
      "reason": "Coordinated directly with S0: LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 does NOT require a kernel sprint; offline CPU build + regression test runnable now, 2-min :8074 swap after T1889 + sealed T4-v1.2 baseline."
    },
    {
      "seq": 16,
      "stage": 1,
      "verbatim": "add this to your stage 1 pleae: https://github.com/pingdotgg/t3code \u2014 could be a viable userfacing harness to work with",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "pingdotgg/t3code deduplicated to existing intake-2650, FULL-reread, and routed into P4 (UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1 + REV-T3CODE-EVIDENCE-BOUNDARY-1) as a concrete isolated user-facing harness evaluation over managed OpenCode."
    }
  ],
  "outcome_reviews": {
    "L1": {
      "required_outcome": "Adopt MITNC-1.0 across first-party EPYC repos (LICENSE, PEP 639 metadata, README) and verify via mitnc-audit SARIF + ScanCode + wheel METADATA readback",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task GOV-MITNC-FIRSTPARTY-RELICENSE-1 in handoffs/active/stack-lifecycle-program.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/stack-lifecycle-program.md",
          "task_id": "GOV-MITNC-FIRSTPARTY-RELICENSE-1",
          "task_text": "- [ ] **GOV-MITNC-FIRSTPARTY-RELICENSE-1** [non-inference] Replace root LICENSE with verbatim MITNC-1.0 text (SPDX LicenseRef-MITNC-1.0, preserving Section 1 Notice/Flow-Down and Section 2(c) independent third-party developer use), update pyproject.toml PEP 639 license metadata, README license notices, epyc-orchestrator CONTRIBUTING.md inbound grant, and epyc-root mkdocs.yml/opencode-plugin manifests across all 4 first-party EPYC repos (epyc-root, epyc-orchestrator, epyc-inference-research, epyc-web) while keeping pestopoppa/llama.cpp under upstream MIT, and run mitnc-audit SARIF + ScanCode + wheel METADATA readback verification.",
          "acceptance": "All 4 first-party repos (epyc-root, epyc-orchestrator, epyc-inference-research, epyc-web) carry verbatim MITNC-1.0 LICENSE + PEP 639 LicenseRef-MITNC-1.0 metadata + updated README/CONTRIBUTING/mkdocs, pestopoppa/llama.cpp remains upstream MIT, and npx mitnc-audit + ScanCode + wheel METADATA readback exit 0 with zero permissive drift."
        }
      ]
    },
    "L2": {
      "required_outcome": "Author per-repo THIRD_PARTY_NOTICES.md enumerating all vendored upstream-licensed paths and document data_admission_guard first-party exception",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task GOV-MITNC-THIRD-PARTY-NOTICES-1 in handoffs/active/engineering-hygiene-backlog.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/engineering-hygiene-backlog.md",
          "task_id": "GOV-MITNC-THIRD-PARTY-NOTICES-1",
          "task_text": "- [ ] **GOV-MITNC-THIRD-PARTY-NOTICES-1** [non-inference] Author per-repo THIRD_PARTY_NOTICES.md across epyc-root, epyc-orchestrator, and epyc-inference-research enumerating every vendored/upstream-licensed path retaining its original license (including root vendored LICENSE files + ggml-sycl.h, orchestrator hermes_trajectory Apache-2.0 fixture, and inference-research eagle-official/oolong/sushi_mit/slipstream plus upstream license lookup for vendored FR-Spec and SpecMQuant) and verify data_admission_guard first-party compatibility.",
          "acceptance": "THIRD_PARTY_NOTICES.md is committed in epyc-root, epyc-orchestrator, and epyc-inference-research covering 100% of vendored third-party trees (including FR-Spec and SpecMQuant upstream terms), referenced in pyproject.toml license-files, and data_admission_guard regression test passes."
        }
      ]
    },
    "L3": {
      "required_outcome": "Keep pestopoppa/llama.cpp under upstream MIT and record OSD Section 5 source-available / GitHub Other status",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K1: Knowledge-only / explicit exclusion boundary accompanying P1. (Permanent licensing boundary; no code execution required.).",
      "task_refs": []
    },
    "L4": {
      "required_outcome": "Hand-port #33149 UE4M3 CDNA v_ldexp_f32 into v14 common.cuh:894 (holding F8_E4M3 + #32477 until #27512 lands), A/B against WPR CDNA2 bit-construct on MI210 gfx90a, and archive issue #33359 comments",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task KERN-V14-HIP-FP8-LDEXPF-AB-1 in handoffs/active/kernel-champion-and-promotion.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "KERN-V14-HIP-FP8-LDEXPF-AB-1",
          "task_text": "- [ ] **KERN-V14-HIP-FP8-LDEXPF-AB-1** [inference] On the experimental v14 sprint branch (398afd2, never frozen v13.1), hand-port the UE4M3 half of llama.cpp PR #33149 (5c9cd37, CDNA branchless v_ldexp_f32+guard) into ggml-cuda/common.cuh:894 (since v14 lacks #27512 GGML_TYPE_F8_E4M3 and #34725 common-float.cuh split; hold F8_E4M3 + #32477 until #27512 lands), A/B our WPR-private ggml_cuda_ue4m3_to_fp32_cdna2_fast against PR #33149 CDNA v_ldexp_f32 inside vec_dot_nvfp4_q8_1_cdna2_half/_half_g4 on MI210 gfx90a (7,233-kernel resource diff, VGPRs, spills, occupancy, TBO bit-exactness across finite inputs), and archive upstream issue #33359 comments via gh CLI for the INF-80 FP8-KV precondition record.",
          "acceptance": "v14 branch compiles cleanly with UE4M3 hand-port at common.cuh:894, MI210 gfx90a A/B receipt records 7,233-kernel resource diff + WPR VGPR/spill/throughput comparison + TBO pass, and #33359 thread is archived in EIR."
        }
      ]
    },
    "L5": {
      "required_outcome": "Add and run 12-length Qwen4 QSA n_kv block-boundary parity sweep (2047..12291, np=1 and np=4) comparing MI210 fused QSA vs CPU reference",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task QSA-NKV-BOUNDARY-PARITY-SWEEP-1 in handoffs/active/long-context-program.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "QSA-NKV-BOUNDARY-PARITY-SWEEP-1",
          "task_text": "- [ ] **QSA-NKV-BOUNDARY-PARITY-SWEEP-1** [inference] Add and execute a Qwen4 QSA n_kv block-boundary parity sweep across n_kv in {2047, 2048, 2050, 2051, 2052, 2053, 2054, 2055, 4099, 8195, 12288, 12291} (decode + chunked prefill, np=1 and np=4) comparing MI210 gfx90a fused QSA against Zen 5 EPYC CPU reference sparse attention (max logit diff, KLD, greedy token identity).",
          "acceptance": "Parity receipt files max logit diff, KLD, and greedy token identity across all 12 n_kv lengths for np=1 and np=4 on MI210 vs CPU reference with zero unexplained divergence at block/chunk boundaries."
        }
      ]
    },
    "L6": {
      "required_outcome": "Hold unmerged #35594 off v14, pair #32476+#32483 only with FP8 qwen4exp GGUFs gated on #27512, and record #33149+#33359 as FP8-KV preconditions",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M2: Monitor only; immediate merged PRs (#32477+#33149) are already captured in P2. (Trigger fires when upstream merges #35594, an FP8 qwen4exp GGUF enters INF-80 evaluation, or P2 completes #33149+#33359.).",
      "task_refs": []
    },
    "L7": {
      "required_outcome": "Codify v14 review rule requiring host-scalar ggml_scale (never device ggml_mul) on -ot ...=CPU pinned tensors",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K3: Knowledge-only engineering rule. (Durable review rule; enforced during v14 PR reviews.).",
      "task_refs": []
    },
    "L8": {
      "required_outcome": "Run 0-CU offline audit over autopilot_journal + CDOPD train rows (all-fail privileged counts, student NLL/G1 check) and wire PRL surprisal-gate + JOLT+ KL drift kill metric",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task COLAB-PRL-JOLT-ZERO-CU-AUDIT-1 in handoffs/active/colab-training-program.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-PRL-JOLT-ZERO-CU-AUDIT-1",
          "task_text": "- [ ] **COLAB-PRL-JOLT-ZERO-CU-AUDIT-1** [non-inference] Run a 0-CU offline audit over all autopilot_journal shards and existing CDOPD external_codex/external_claude train rows: count all-fail T4/AutoPilot coding tasks carrying deterministic privileged context (reference solution + unit tests), score student logprobs/surprisal distributions to check G1 (median train NLL < 0.5 bits/tok kill) for operator ruling, and wire PRL surprisal-gating (opposite to dwc_token_weights) plus JOLT+ teacher-student log-ratio drift logging into distill_dwc_cdopd_trainer.py.",
          "acceptance": "Zero-CU audit JSON receipt files all-fail privileged-context task counts and student NLL/surprisal percentiles on existing CDOPD rows, distill_dwc_cdopd_trainer.py unit tests pass with PRL surprisal-gate arm + KL drift kill metric, and G1 operator ruling prompt is filed."
        }
      ]
    },
    "L9": {
      "required_outcome": "Execute gated 6-10 G4-h two-arm Colab G4 pilot (PRL vs JOLT+ vs SFT on >=200 all-fail coding tasks) validated locally on T4-v1.2 holdout + KLD gate",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task COLAB-PRL-HARD-CODE-PILOT-1 in handoffs/active/colab-training-program.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-PRL-HARD-CODE-PILOT-1",
          "task_text": "- [ ] **COLAB-PRL-HARD-CODE-PILOT-1** [non-inference] Execute a 6-10 G4-h two-arm Colab Blackwell G4 pilot on >=200 all-fail single-turn unit-test T4/AutoPilot coding tasks with disjoint holdout (4B-class student QLoRA -> GGUF LoRA; Arm A Pedagogical RL reachability-gated self-teacher per intake-4476 vs Arm B JOLT+ frozen Table 3 coefficients per intake-4482 vs SFT control), validated locally on MI210/EPYC against T4-v1.2 holdout pass rate, escalation rate, and KLD gate (keeping Qwen4 own-harness RL BLOCKED).",
          "acceptance": "Colab G4 receipt (<=10 G4-h) delivers GGUF LoRAs for Arm A (PRL), Arm B (JOLT+), and SFT control, local MI210/EPYC holdout receipt files T4-v1.2 pass rate + KLD vs baseline with explicit GO/DROP verdict, and runtime is deleted to 0.00 CU/hr."
        }
      ]
    },
    "L10": {
      "required_outcome": "Retain RCO v3 as dormant monitor arm for QUANT-ALPHAQ-MOE-MAP-1 and gate any operator-directed Qwen4-35B-A3B run behind <=0.5 G4-h Phase-0 VRAM preflight",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M1: Monitor only; no immediate checkbox because public code lacks ggml/GGUF quantization export and Phase-0 preflight awaits operator selection against the higher-ROI P3 PRL/JOLT+ pilot. (Trigger fires when QUANT-ALPHAQ-MOE-MAP-1 produces matched-byte ggml option tables OR operator explicitly schedules the <=0.5 G4-h Qwen4-35B-A3B BF16 Phase-0 preflight.).",
      "task_refs": []
    },
    "L11": {
      "required_outcome": "Land Oppi shell head+tail truncation/spill, SIGINT/background service-task fixtures, edit diff feedback, fx reasoning_details payload inventory, and Zebra cache/speculation matrix",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1 in handoffs/active/harness-program.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1",
          "task_text": "- [ ] **HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1** [non-inference] Repair run_shell early head-only truncation using full-output spill plus bounded head+tail recovery, add deterministic service-task fixtures for background-process survival and SIGINT-only foreground timeouts, add bounded changed-line/path feedback to safe-write/edit transaction receipts, add an offline multi-turn chat payload inventory auditing reasoning_content/reasoning_details replay bloat, and extend tool-contract + Zebra cache/speculation correctness regressions.",
          "acceptance": "All 5 harness hygiene fixes + offline payload inventory + service-task/tool-contract/Zebra regression suites pass targeted pytest and ruff in epyc-orchestrator with zero live serving disruption."
        }
      ]
    },
    "L12": {
      "required_outcome": "Run isolated pingdotgg/t3code-over-managed-OpenCode evaluation against local EPYC endpoints reusing UFH-CLIENT-SPIKE-1 frozen tasks",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1 in handoffs/active/harness-program.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1",
          "task_text": "- [ ] **UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1** [non-inference] Evaluate pingdotgg/t3code (intake-2650) as a candidate user-facing harness over managed OpenCode in an isolated T3 home and throwaway worktree against local EPYC endpoints, reusing UFH-CLIENT-SPIKE-1 frozen tasks and direct-OpenCode baseline (fake-upstream/unit smoke first; zero mutation of production configs).",
          "acceptance": "Isolated spike receipt compares t3code-over-managed-OpenCode vs direct OpenCode on UFH-CLIENT-SPIKE-1 frozen tasks (latency, context handoff fidelity, approval latency, failure modes) with explicit adopt/defer verdict."
        }
      ]
    },
    "L13": {
      "required_outcome": "Specify and test t3code raw provider/tool trace export boundary and remote approval/denied-action enforcement",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task REV-T3CODE-EVIDENCE-BOUNDARY-1 in handoffs/active/reviewer-control-plane.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/reviewer-control-plane.md",
          "task_id": "REV-T3CODE-EVIDENCE-BOUNDARY-1",
          "task_text": "- [ ] **REV-T3CODE-EVIDENCE-BOUNDARY-1** [non-inference] Specify and test the trial evidence boundary for t3code-driven sessions: export raw provider/tool traces and artifact SHA-256 hashes before T3 step retention/compaction, and verify remote approval enforcement and denied-action logging on recorded traces.",
          "acceptance": "Evidence-boundary spec + offline trace-replay test verifying raw trace export integrity and denied-action enforcement pass pytest and ruff."
        }
      ]
    },
    "L14": {
      "required_outcome": "Verify :8090 EmbeddingGemma-2 contract vs klpeng/uce-gemma, build default-OFF CPU head adapter + persistence gate, and run frozen SkillBank/cluster comparison",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1 in handoffs/active/memory-program.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1",
          "task_text": "- [ ] **MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1** [non-inference] Verify the :8090 EmbeddingGemma-2 input contract (768-dim vs 256-dim Matryoshka, pooling, task prompt) against klpeng/uce-gemma (Apache 2.0 weights; kennylpeng/UCE code MIT), implement a default-OFF CPU-only (device=cpu, HIP_VISIBLE_DEVICES=-1) head adapter with bounded parity/RSS smoke and concept-persistence validation across disjoint EPYC trace splits, and run an offline frozen-manifest SkillBank sparse side-index and trajectory-cluster comparison against dense MiniBatchKMeans.",
          "acceptance": "EG2 contract check passes, CPU head-only adapter smoke logs RSS/latency at 0 VRAM, concept-persistence Jaccard/matching receipt is filed, and frozen-manifest SkillBank/cluster A/B receipt records explicit GO/DROP verdict."
        }
      ]
    },
    "L15": {
      "required_outcome": "Monitor uce-gemini/llama-nemotron-uce companion backbones and gate LRC-1 sparse-concept router features on EG2 parity + writer-path leakage guard",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M3: Monitor only; immediate CPU uce-gemma contract/SkillBank screen is already active in P5. (Trigger fires after P5 MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1 clears parity/persistence and an owner-frozen routing manifest exists.).",
      "task_refs": []
    },
    "L16": {
      "required_outcome": "Build default-OFF verified-command event adapter + bounded fresh-session recall comparator beside SkillBank and run 4-arm offline frozen-trace A/B",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task MEM-MUSE-ENGRAM-CMD-RECALL-COMPARATOR-1 in handoffs/active/memory-program.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-MUSE-ENGRAM-CMD-RECALL-COMPARATOR-1",
          "task_text": "- [ ] **MEM-MUSE-ENGRAM-CMD-RECALL-COMPARATOR-1** [non-inference] Implement a default-OFF verified-command event adapter and bounded fresh-session recall interface beside SkillBank / MEM-SWM-LITE-AND-RETRO-FLAG-1, and run an offline frozen-trace 4-arm comparison (no memory, exact last-success command lookup, incumbent SkillBank, Muse-Engram verified command catalogue).",
          "acceptance": "Default-OFF adapter + 4-arm offline frozen-trace comparator pass targeted pytest/ruff and file recall/precision/token-overhead receipt against incumbent SkillBank."
        }
      ]
    },
    "L17": {
      "required_outcome": "Carry explicit 4-state verifier outcome predicates (success, failure, infra_error, timeout) into Path 3 ROUTE-ACT-PROBE-DEADEND-SCREEN-1 label schema",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1 in handoffs/active/routing-program.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1",
          "task_text": "- [ ] **ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1** [non-inference] Extend the Path 3 ROUTE-ACT-PROBE-DEADEND-SCREEN-1 label schema and pre-screen fixture suite with explicit verifier outcome predicates (success, failure, infra_error, timeout) separating infrastructure/timeout aborts from genuine model dead-ends.",
          "acceptance": "act_probe_deadend_screen.py schema + unit tests enforce the 4-state verifier outcome taxonomy with zero synthetic AUROC claims and pass pytest/ruff."
        }
      ]
    },
    "L18": {
      "required_outcome": "Monitor SOMA mid-layer critic/HRR until Path 3 captures exist and retain MITNC-1.0 NemoSand as evidence-only monitor (zero code/weight import)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M4: Monitor only; immediate verifier-predicate hygiene from SOMA is already captured in P5 ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1. (Trigger fires when Path 3 residual captures land (SOMA critic comparator) or when DS4.1 Engram donor grafting enters explicit evaluation.).",
      "task_refs": []
    },
    "L19": {
      "required_outcome": "Implement real-TCP 413 early-refusal, byte-bounded passthrough/bridge admission, terminal-event vs EOF separation, and extended CS14 compositional SSE replay",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1 in handoffs/active/engineering-hygiene-backlog.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/engineering-hygiene-backlog.md",
          "task_id": "HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1",
          "task_text": "- [ ] **HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1** [non-inference] Add a model-free real-TCP early-refusal (413 drain-before-close) and passthrough SSE terminal-event vs transport-EOF fixture on epyc-orchestrator (passthrough.py, openai_compat.py, streaming_bridge.py), enforce a cumulative encoded-byte admission budget plus byte-bounded cancellation-aware worker-to-ASGI handoff, and extend test_cs14_token_streaming.py with compositional chat/voice SSE trace replay.",
          "acceptance": "Real-TCP 413 early-refusal, byte-bounded passthrough/bridge admission, terminal-event vs EOF separation, and extended CS14 compositional trace replay pass targeted pytest and ruff."
        }
      ]
    },
    "L20": {
      "required_outcome": "Extend EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 with 4 compositional HTTP/SSE transport mutants verified 100% killed in CI",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task EVAL-TRANSPORT-MUTANT-GATES-1 in handoffs/active/benchmark-suites.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/benchmark-suites.md",
          "task_id": "EVAL-TRANSPORT-MUTANT-GATES-1",
          "task_text": "- [ ] **EVAL-TRANSPORT-MUTANT-GATES-1** [non-inference] Extend EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 with compositional HTTP/SSE transport mutants (abandon readable response after send failure, drop final SSE chunk, erase terminal error, omit upstream abort) verifying every mutant is deterministically killed by the CI gate.",
          "acceptance": "All 4 transport mutants are wired into the mutant-gate suite and confirmed 100% killed in targeted pytest + ruff."
        }
      ]
    },
    "L21": {
      "required_outcome": "Build observe-only AutoPilot wall-clock goodput/availability ledger and eval-receipt score/meter/trajectory evidence-matrix fixtures",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1 in handoffs/active/autopilot-program.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1",
          "task_text": "- [ ] **AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1** [non-inference] Add an observe-only AutoPilot wall-clock goodput/availability ledger joining measurement_disposition and task_rate replay to anomaly/recovery intervals (intake-4468), and extend evaluation receipts with a score/meter/trajectory evidence matrix plus deterministic missing/empty/partial/hash-mismatch/identity-mismatch fixtures (intake-3599).",
          "acceptance": "Observe-only goodput ledger + eval receipt evidence-matrix validator pass targeted pytest/ruff against historical autopilot_journal replays with zero mutation of live AutoPilot behavior."
        }
      ]
    },
    "L22": {
      "required_outcome": "Add frozen-manifest contamination audit (scored byte spans, provenance dates, overlap, same-byte BPB cluster intervals) to eval-tower",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task EVAL-FROZEN-MANIFEST-CONTAMINATION-AUDIT-1 in handoffs/active/eval-tower-program.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVAL-FROZEN-MANIFEST-CONTAMINATION-AUDIT-1",
          "task_text": "- [ ] **EVAL-FROZEN-MANIFEST-CONTAMINATION-AUDIT-1** [non-inference] Add a contamination-audit extension for frozen benchmark manifests recording scored byte spans, provenance dates, exact/partial overlap, and unknown exposure while preserving same-byte scoring and repository-cluster intervals for BPB comparisons (intake-4468).",
          "acceptance": "Contamination-audit CLI + manifest schema extension pass targeted pytest/ruff on frozen EPYC eval manifests and emit deterministic overlap/exposure JSON reports."
        }
      ]
    },
    "L23": {
      "required_outcome": "Add zero-action grammar/AX fast-path arm, route/decline/ask split-accounting fixture, and unified cold-vs-cached stage-clock schema beside SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1 in handoffs/active/speech-and-multimodal.md with mechanically checkable done-when criteria and separated implementation/probe/activation gates.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1",
          "task_text": "- [ ] **SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1** [non-inference] Add a zero-action deterministic grammar/accessibility-tree fast-path arm, a route/decline/ask split-accounting fixture (separating rule-resolved vs learned decisions), and common stage clocks (speech-end, AX acquisition, rule match, model load/prefill, grounding, approval/ack; cold vs cached) beside SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1.",
          "acceptance": "Zero-action AX fast-path fixture, route/decline/ask taxonomy validator, and unified stage-clock schema pass targeted pytest/ruff without requiring live macOS actions."
        }
      ]
    },
    "L24": {
      "required_outcome": "Confirm Colab carryover queue unchanged and monitor native static aaif-goose/goose binary pinning whenever an ACP headless comparison arm is selected",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M5: Monitor only; no new checkbox needed beyond existing carryover boxes. (Trigger fires when DISTILL-TEACHER-TOS-GATE-1 clears or a native ACP goose binary is selected for headless benchmarking.).",
      "task_refs": []
    },
    "L25": {
      "required_outcome": "Retain unanchored intake-4459/intake-4463 custody as context-only, record AKX agent-kernel gate coverage, and record S0 coordination on LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K2: Knowledge-only custody closure. (Ongoing custody rule; no separate task required.).",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "task_text": "- [ ] **GOV-MITNC-FIRSTPARTY-RELICENSE-1** [non-inference] Replace root LICENSE with verbatim MITNC-1.0 text (SPDX LicenseRef-MITNC-1.0, preserving Section 1 Notice/Flow-Down and Section 2(c) independent third-party developer use), update pyproject.toml PEP 639 license metadata, README license notices, epyc-orchestrator CONTRIBUTING.md inbound grant, and epyc-root mkdocs.yml/opencode-plugin manifests across all 4 first-party EPYC repos (epyc-root, epyc-orchestrator, epyc-inference-research, epyc-web) while keeping pestopoppa/llama.cpp under upstream MIT, and run mitnc-audit SARIF + ScanCode + wheel METADATA readback verification."
    },
    {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "task_text": "- [ ] **GOV-MITNC-THIRD-PARTY-NOTICES-1** [non-inference] Author per-repo THIRD_PARTY_NOTICES.md across epyc-root, epyc-orchestrator, and epyc-inference-research enumerating every vendored/upstream-licensed path retaining its original license (including root vendored LICENSE files + ggml-sycl.h, orchestrator hermes_trajectory Apache-2.0 fixture, and inference-research eagle-official/oolong/sushi_mit/slipstream plus upstream license lookup for vendored FR-Spec and SpecMQuant) and verify data_admission_guard first-party compatibility."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **KERN-V14-HIP-FP8-LDEXPF-AB-1** [inference] On the experimental v14 sprint branch (398afd2, never frozen v13.1), hand-port the UE4M3 half of llama.cpp PR #33149 (5c9cd37, CDNA branchless v_ldexp_f32+guard) into ggml-cuda/common.cuh:894 (since v14 lacks #27512 GGML_TYPE_F8_E4M3 and #34725 common-float.cuh split; hold F8_E4M3 + #32477 until #27512 lands), A/B our WPR-private ggml_cuda_ue4m3_to_fp32_cdna2_fast against PR #33149 CDNA v_ldexp_f32 inside vec_dot_nvfp4_q8_1_cdna2_half/_half_g4 on MI210 gfx90a (7,233-kernel resource diff, VGPRs, spills, occupancy, TBO bit-exactness across finite inputs), and archive upstream issue #33359 comments via gh CLI for the INF-80 FP8-KV precondition record."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **QSA-NKV-BOUNDARY-PARITY-SWEEP-1** [inference] Add and execute a Qwen4 QSA n_kv block-boundary parity sweep across n_kv in {2047, 2048, 2050, 2051, 2052, 2053, 2054, 2055, 4099, 8195, 12288, 12291} (decode + chunked prefill, np=1 and np=4) comparing MI210 gfx90a fused QSA against Zen 5 EPYC CPU reference sparse attention (max logit diff, KLD, greedy token identity)."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-PRL-JOLT-ZERO-CU-AUDIT-1** [non-inference] Run a 0-CU offline audit over all autopilot_journal shards and existing CDOPD external_codex/external_claude train rows: count all-fail T4/AutoPilot coding tasks carrying deterministic privileged context (reference solution + unit tests), score student logprobs/surprisal distributions to check G1 (median train NLL < 0.5 bits/tok kill) for operator ruling, and wire PRL surprisal-gating (opposite to dwc_token_weights) plus JOLT+ teacher-student log-ratio drift logging into distill_dwc_cdopd_trainer.py."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-PRL-HARD-CODE-PILOT-1** [non-inference] Execute a 6-10 G4-h two-arm Colab Blackwell G4 pilot on >=200 all-fail single-turn unit-test T4/AutoPilot coding tasks with disjoint holdout (4B-class student QLoRA -> GGUF LoRA; Arm A Pedagogical RL reachability-gated self-teacher per intake-4476 vs Arm B JOLT+ frozen Table 3 coefficients per intake-4482 vs SFT control), validated locally on MI210/EPYC against T4-v1.2 holdout pass rate, escalation rate, and KLD gate (keeping Qwen4 own-harness RL BLOCKED)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARN-OPPI-SHELL-TIMEOUT-EDIT-HYGIENE-1** [non-inference] Repair run_shell early head-only truncation using full-output spill plus bounded head+tail recovery, add deterministic service-task fixtures for background-process survival and SIGINT-only foreground timeouts, add bounded changed-line/path feedback to safe-write/edit transaction receipts, add an offline multi-turn chat payload inventory auditing reasoning_content/reasoning_details replay bloat, and extend tool-contract + Zebra cache/speculation correctness regressions."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **UFH-T3CODE-MANAGED-OPENCODE-SPIKE-1** [non-inference] Evaluate pingdotgg/t3code (intake-2650) as a candidate user-facing harness over managed OpenCode in an isolated T3 home and throwaway worktree against local EPYC endpoints, reusing UFH-CLIENT-SPIKE-1 frozen tasks and direct-OpenCode baseline (fake-upstream/unit smoke first; zero mutation of production configs)."
    },
    {
      "owner": "handoffs/active/reviewer-control-plane.md",
      "task_text": "- [ ] **REV-T3CODE-EVIDENCE-BOUNDARY-1** [non-inference] Specify and test the trial evidence boundary for t3code-driven sessions: export raw provider/tool traces and artifact SHA-256 hashes before T3 step retention/compaction, and verify remote approval enforcement and denied-action logging on recorded traces."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1** [non-inference] Verify the :8090 EmbeddingGemma-2 input contract (768-dim vs 256-dim Matryoshka, pooling, task prompt) against klpeng/uce-gemma (Apache 2.0 weights; kennylpeng/UCE code MIT), implement a default-OFF CPU-only (device=cpu, HIP_VISIBLE_DEVICES=-1) head adapter with bounded parity/RSS smoke and concept-persistence validation across disjoint EPYC trace splits, and run an offline frozen-manifest SkillBank sparse side-index and trajectory-cluster comparison against dense MiniBatchKMeans."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-MUSE-ENGRAM-CMD-RECALL-COMPARATOR-1** [non-inference] Implement a default-OFF verified-command event adapter and bounded fresh-session recall interface beside SkillBank / MEM-SWM-LITE-AND-RETRO-FLAG-1, and run an offline frozen-trace 4-arm comparison (no memory, exact last-success command lookup, incumbent SkillBank, Muse-Engram verified command catalogue)."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1** [non-inference] Extend the Path 3 ROUTE-ACT-PROBE-DEADEND-SCREEN-1 label schema and pre-screen fixture suite with explicit verifier outcome predicates (success, failure, infra_error, timeout) separating infrastructure/timeout aborts from genuine model dead-ends."
    },
    {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "task_text": "- [ ] **HYG-SSE-COMPOSITIONAL-TCP-BYTE-BUDGET-1** [non-inference] Add a model-free real-TCP early-refusal (413 drain-before-close) and passthrough SSE terminal-event vs transport-EOF fixture on epyc-orchestrator (passthrough.py, openai_compat.py, streaming_bridge.py), enforce a cumulative encoded-byte admission budget plus byte-bounded cancellation-aware worker-to-ASGI handoff, and extend test_cs14_token_streaming.py with compositional chat/voice SSE trace replay."
    },
    {
      "owner": "handoffs/active/benchmark-suites.md",
      "task_text": "- [ ] **EVAL-TRANSPORT-MUTANT-GATES-1** [non-inference] Extend EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 with compositional HTTP/SSE transport mutants (abandon readable response after send failure, drop final SSE chunk, erase terminal error, omit upstream abort) verifying every mutant is deterministically killed by the CI gate."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1** [non-inference] Add an observe-only AutoPilot wall-clock goodput/availability ledger joining measurement_disposition and task_rate replay to anomaly/recovery intervals (intake-4468), and extend evaluation receipts with a score/meter/trajectory evidence matrix plus deterministic missing/empty/partial/hash-mismatch/identity-mismatch fixtures (intake-3599)."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVAL-FROZEN-MANIFEST-CONTAMINATION-AUDIT-1** [non-inference] Add a contamination-audit extension for frozen benchmark manifests recording scored byte spans, provenance dates, exact/partial overlap, and unknown exposure while preserving same-byte scoring and repository-cluster intervals for BPB comparisons (intake-4468)."
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1** [non-inference] Add a zero-action deterministic grammar/accessibility-tree fast-path arm, a route/decline/ask split-accounting fixture (separating rule-resolved vs learned decisions), and common stage clocks (speech-end, AX acquisition, rule match, model load/prefill, grounding, approval/ack; cold vs cached) beside SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1."
    }
  ]
}
```
