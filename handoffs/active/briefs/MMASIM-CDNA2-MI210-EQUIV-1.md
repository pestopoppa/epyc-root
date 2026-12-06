---
schema: epyc.brief.v1
id: MMASIM-CDNA2-MI210-EQUIV-1
box_text_sha: t:4f38aaba31ee2323
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-inference-research:scripts/kernel_rnd/autokernel
approach: 'Read the repo first (never execute unread code); isolated venv; one granted MI210 slot; stop on answer (pass or
  fail).

  '
acceptance: 'A receipt records the per-instruction pass/fail of the CDNA2 equivalence test on the MI210 with trial counts
  and the added FTZ-boundary vectors, and states whether MMA-Sim is adopted as the keep-gate oracle. Stop rule: stop-on-answer
  at the first completed pass or fail per instruction; stop-on-futility if no ROCm PyTorch wheel can drive the MI210 under
  the installed ROCm 6.2 driver. Scope: instruction-level numerics that the fp16 kernels of Qwen3.8-27B and Qwen4-35B-A3B
  depend on; no LLM is loaded.'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-inference-research:scripts/kernel_rnd/autokernel: tree:938cb90acc3fadf024e9f297e68e5b61dc59cdd7
---
