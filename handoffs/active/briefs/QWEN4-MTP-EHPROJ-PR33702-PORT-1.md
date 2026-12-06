---
schema: epyc.brief.v1
id: QWEN4-MTP-EHPROJ-PR33702-PORT-1
box_text_sha: t:80d797141dbaf018
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:src/models/qwen4exp.cpp
approach: 'Cherry-pick one feature per commit with its test; verify identical greedy text; record prefill with MTP on/off;
  no production change. Work on a lane branch cut from champion/llama-cpp; it enters the candidate only by a merge, which
  resets the gates.

  '
acceptance: 'The commit is on the lane branch cut from `champion/llama-cpp`, test-llama-archs for qwen4exp passes on CPU and
  the HIP build, greedy text with MTP on is identical before and after, and pp2048 with MTP on vs off is recorded on the MI210
  and CPU 24T. Stop rule: stop-on-answer when the four checks are recorded for the Qwen4-35B-A3B Q8_0 GGUF; stop-on-futility
  if greedy text differs with MTP on, in which case the port is reverted.'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:src/models/qwen4exp.cpp: 5c616bc4310a071f45cacbc2b6d530822be836c6
---
