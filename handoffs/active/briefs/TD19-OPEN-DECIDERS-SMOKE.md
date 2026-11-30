---
schema: epyc.brief.v1
id: TD19-OPEN-DECIDERS-SMOKE
box_text_sha: t:6eedd1ba8dd6040f
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-orchestrator:src/typed_decisions/native.py
- epyc-root:handoffs/active/routing-program.md
- epyc-root:scripts/session/preflight_membw.sh
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-frontier-decision-models-knowline-mammoth-elephant.md
approach: 'OP-D4 T2 (KnowLine-4B-Gen5.5 Q8_0 4.7 GB, elephant-1 Q8_0 9.6 GB) and T3 (KnowLine-35B-A3B-Gen1 Q4_K_M

  21.8 GB) are operator-approved; T4 mammoth-1 is deferred. Benchmark all 4 arms on frozen v10 (10303)

  with -b 16384 -ub 16384 --ctx-checkpoints 0 for grafted elephant-1 and preflight_membw.sh for CPU arms.

  '
acceptance: Per-arm balanced accuracy, Brier/ECE, abstention F1, p50/p95 ms, and TD-19 role assignment are filed on frozen
  TD-17 with complete denominators.
non_goals:
- Do not download OP-D4 T4 mammoth-1 Q8_0 (28.7 GB) before disk reclaim or 2nd MI210.
tier: luna
grounded:
  at: '2026-11-30'
  blobs:
    epyc-orchestrator:src/typed_decisions/native.py: e23ef30becc9f992905cd4ce36e77a9134bf3faf
    epyc-root:handoffs/active/routing-program.md: e3c5bedf6e3d820e1324de4826494fcc0d217bd2
    epyc-root:scripts/session/preflight_membw.sh: 7786aa36d75624800f171080ef67ab6391321960
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-frontier-decision-models-knowline-mammoth-elephant.md: e0665fbef37b3e417038fc5ec44875d1657830b8
---
