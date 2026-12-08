---
schema: epyc.brief.v1
id: QWEN4-LMHEAD-CS-AND-PLE-PROBE-1
box_text_sha: t:a5b41c79732d1151
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-llama:src/models/qwen4exp.cpp
- epyc-root:research/deep-dives/intake-20261208-dec8/d02-qwen4fast-playbook.md
approach: 'Prototype exact Cauchy-Schwarz row-norm top-k pruning on Qwen4 lm_head verifying 0 greedy mismatches vs full GEMV,
  and time PLE table lookups across VRAM, pinned host PCIe zero-copy, and NPS4 DRAM on MI210 and Zen 5.

  '
acceptance: Feasibility JSON with 0-diff greedy check and 3-placement PLE timings filed.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-llama:src/models/qwen4exp.cpp: 5c616bc4310a071f45cacbc2b6d530822be836c6
    epyc-root:research/deep-dives/intake-20261208-dec8/d02-qwen4fast-playbook.md: 3e2fd78773892a19c29efe5cbdb24fd7d338a17d
---
