---
schema: epyc.brief.v1
id: STACK-UP-RELOAD-QUEUE
box_text_sha: 5da7372b30ccb948
author: backfill
written: '2026-11-20'
accepted: pending
review: backfill
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-orchestrator:src/features.py
approach: 'Operational queue, three ordered steps once the stack is up (frontdoor/27B :8070/:8083 and embedders :8090-8095
  healthy): (1) republish embedder bring-up row spec-embedder-gpu-bringup.json and require G1-G4 green; (2) rebase feat/codemode-rel-flip,
  rerun its tests, push via serialized_push; (3) one API-only reload (orchestrator_stack.py reload orchestrator) then serving
  proof. First concrete step: prep (2) now, it needs no stack. Box has no done-when; acceptance is the closest check.

  '
acceptance: git merge-base --is-ancestor feat/codemode-rel-flip origin/main
non_goals:
- do not stop autopilot or the model servers
- no full-stack reload
tier: luna
grounded:
  at: '2026-11-20'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 3cb5ef0d88bd7c907a51544f584b042ea93e3a23
    epyc-orchestrator:src/features.py: 7410fd35cca156e436d981664d5304d6bf2ad3b2
---

## Post-soak item: :8083 prefill tuning (added 2026-12-31)

- During the v14.2.4 reload, A/B the `orcarouter_Qwen3.8-27B` (:8083) launch with `-b 2048 -ub 2048` and a higher `--prefill-budget-target-ms` against the current `-b 512 -ub 512` + `150 ms` config.
- Evidence: `orcarouter_8083_8083.log` (74-325 tok/s prefill under concurrent decode) and `EIR@a65fd97cf:data/gpu-showcase-matrix/gpu_qwen38_27b_q8_0_v14.json` (`-b 2048/-ub 2048` = 1,263.9 tok/s np1, 830.8 np4).
- **COMPLETED LIVE (`EO@35d248005`):** `:8083` `-b 2048 -ub 2048` (`EO@aee2312d9`, `stack_priors.yaml` recompiled) and `150 ms` strip on `:8083` + `:8070`. Verified by isolated 22K-token prefill probe: `:8083` = `1,017.4 tok/s` (was `74-325` live / `425` solo); `:8070` = `3,839.2 tok/s` (was `375-503` concurrent).
- **Remaining post-soak item (`v14.2.4` llama.cpp):** fix the prefill-budget controller at `server-context.cpp:5261-5330` to exclude decode/DFlash2 step time from prompt `ms/tok`. Do this before ever re-enabling `--prefill-budget-target-ms` on GPU servers; the current controller divides total mixed step time by `prompt_tokens`, causing the 64-token floor clamp (`:8083` `99.6%`, `:8070` `67.6%` of mixed iters).
