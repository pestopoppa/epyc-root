---
schema: epyc.brief.v1
id: KVQ-LOCAL-AFFINE-AND-SCALE-GATES-1
box_text_sha: t:a3a59771b9543558
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark
- epyc-orchestrator:scripts/eval
approach: 'Extend the closed KVQ-KMEAN-SIM-1 offline harness with rotated key-projection bias subtraction/restoration and
  token-vs-channel 2/4-bit K-cache grouping evaluated by task loss/KLD (never MSE alone). Add three fail-closed unit gates:
  non-unit k_scale != 1.0 vs dequantized FP32 reference, loader refusal naming missing scale tensors, and Gemma4 SWA window-boundary
  probes (w-1, w, w+1, 2w).

  '
acceptance: 'Verified: offline simulation and unit tests pass covering bias-subtract vs baseline KLD/loss, non-unit k_scale
  bug-injection catch, missing-scale fail-closed refusal, and SWA boundary probe fixtures.'
non_goals:
- Do not modify production MI210 KV kernels or run GPU inference in this task.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-inference-research:scripts/benchmark: tree:88d1a88dc310bc37cf79d0935bc27f85bacc0df2
    epyc-orchestrator:scripts/eval: tree:1b6d5e1a68308cae68688eb2029fbad39aa1cae4
---
