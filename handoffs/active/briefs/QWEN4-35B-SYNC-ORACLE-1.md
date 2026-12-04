---
schema: epyc.brief.v1
id: QWEN4-35B-SYNC-ORACLE-1
box_text_sha: t:c064cd01ead7b2b3
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-llama:src/models/qwen4exp.cpp
- epyc-llama:src/llama-vocab.cpp
- epyc-llama:ggml/src/ggml-cuda/lightning-indexer.cu
- epyc-llama:tests/test-backend-ops.cpp
- epyc-llama:convert_hf_to_gguf.py
approach: 'Rebase-sync #33380 then #33626 then #31185 plus upstream HIP lightning-indexer onto an experimental branch; keep
  the 2D PLE conv loader path; add a transformers modeling_qwen4_exp.py reference-logit oracle and a 2D Flash-Next regression
  fixture.

  '
acceptance: 'Verified: ggml-org Qwen4-35B-A3B Q8_0 GGUF loads on CPU and build-hip, first-N-token logits match the transformers
  reference within declared tolerance on fixed prompts, test_topk_qsa passes, and a pre-sync 2D Flash-Next GGUF still loads
  with identical logits (zero frozen v11 mutation).'
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-llama:src/models/qwen4exp.cpp: 5c616bc4310a071f45cacbc2b6d530822be836c6
    epyc-llama:src/llama-vocab.cpp: f0d46db8190a0f811993a33a3d377d7bac8df4e9
    epyc-llama:ggml/src/ggml-cuda/lightning-indexer.cu: 1bce72da65908d0aa2e4e963d273a948355fe138
    epyc-llama:tests/test-backend-ops.cpp: ebbd6dd7835e6c1393f4d0c6d6a8bb6185b274e3
    epyc-llama:convert_hf_to_gguf.py: 2c5e62a16fbef67ef1bba243df7e3aa7b4de1543
---
