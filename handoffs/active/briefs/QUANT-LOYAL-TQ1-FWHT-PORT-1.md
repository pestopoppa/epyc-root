---
schema: epyc.brief.v1
id: QUANT-LOYAL-TQ1-FWHT-PORT-1
box_text_sha: t:b069d3b3e85e663b
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/fwht.cu
- epyc-root:research/deep-dives/intake-20261222-dec22/w0_2_quant_ternary.md
approach: 'Create an isolated experimental v14 worktree off experimental/v14-glimmer15-20261221 (never touching frozen v13.1@b50185a54).
  Apply LoyalAI''s 16 KB explicit-post patch semantics for folded Hadamard weights, implement the missing 1024-point switch
  arm in ggml_cuda_op_fwht, and add an experimental gfx90a TQ1_0 matvec/dequant dispatch alongside existing Zen 5 AVX-512
  TQ1_0 dot kernels. Verify golden-logit numerical parity between packed GGUF and BF16-expanded weights, then record KLD and
  IFEval/IFBench/tau2 provenance to settle the BF16-expanded evaluation caveat.

  '
acceptance: ctest --output-on-failure -R 'test-backend-ops'
non_goals:
- Do not touch frozen v13.1@b50185a54 or promote TQ1_0 into production serving without KLD <= 0.01.
tier: terra
grounded:
  at: '2026-12-22'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/fwht.cu: 184dc254c726e13a3bd4a8d59efaffe6b4692d7f
    epyc-root:research/deep-dives/intake-20261222-dec22/w0_2_quant_ternary.md: 225b5f10a1039b42ad498d5cb977c1bf4e4ab0b0
---
