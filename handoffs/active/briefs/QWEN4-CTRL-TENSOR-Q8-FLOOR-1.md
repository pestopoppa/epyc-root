---
schema: epyc.brief.v1
id: QWEN4-CTRL-TENSOR-Q8-FLOOR-1
box_text_sha: t:92eeabb5ef281684
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-llama:src/llama-quant.cpp
approach: 'In llama_tensor_get_type_impl, keep the tiny (~7.9 MB) ssm_beta, ssm_alpha, and ple_conv1d tensors unquantized
  and clamp hc_* control matrices no lower than Q8_0 unless --pure or explicit --tensor-type overrides apply. Compare file
  bytes, WikiText-2 20k KLD, and decode throughput against unpatched imatrix quantizations on both hardware targets.

  '
acceptance: Synthetic override/type-map unit tests PASS, and paired 20k KLD + size + MI210/Zen 5 tg128 receipt decides whether
  to adopt the Q8_0 hc_* floor for future Qwen4 GGUFs.
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-llama:src/llama-quant.cpp: c929227f34b5c226397b9bebe222390fc2e21c83
---
