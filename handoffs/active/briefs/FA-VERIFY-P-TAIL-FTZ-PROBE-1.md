---
schema: epyc.brief.v1
id: FA-VERIFY-P-TAIL-FTZ-PROBE-1
box_text_sha: t:3d1c7dcb9cf50f53
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/fattn-gqa-verify.cu
- epyc-inference-research:scripts/benchmark/
approach: 'Gate ladder: CPU-only fraction first, one GPU op case second, KLD last; never change the frozen store; the GGML_HIP_VATTN_RF7_PREC
  knob is the existing remedy if the bias is real.

  '
acceptance: A probe JSON reports the gate-1 per-row dropped fraction distribution and either a futility stop (median fraction
  < 1e-6) or the gate-2 signed relative error of |O| for PREC=0 vs PREC=1 vs CPU, with the gate-3 KLD only if gate 2 exceeds
  the A/A floor. Recorded logits come from the served Qwen3.8-27B Q8_0 verify path.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/fattn-gqa-verify.cu: 78036118bd2d504cb71fc02bd591ca616e78413d
    epyc-inference-research:scripts/benchmark/: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
---
