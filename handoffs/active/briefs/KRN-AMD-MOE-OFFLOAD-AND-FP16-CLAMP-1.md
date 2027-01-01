---
schema: epyc.brief.v1
id: KRN-AMD-MOE-OFFLOAD-AND-FP16-CLAMP-1
box_text_sha: t:2cd705f11a3531a2
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_llmasm_amd_moe_codex.md
approach: '1) Assign exclusively to a Codex worker enforcing a strict clean-room boundary with zero verbatim assembly or source
  copying, and author CDNA2 FP16 matrix-core kernels using structure-of-arrays eight-bit tiles, eight-wave software pipelining,
  and deterministic split-K accumulation.

  2) Prototype sixteen-token grouped sparse-expert blocks fusing SwiGLU activation before down projection, sweeping the resident
  GPU-versus-CPU dispatch threshold around four hits with dual asynchronous command queues per transformer layer.

  3) Add numeric clamping guards bounding single-precision activations to finite half-precision extremes prior to conversion,
  verifying unit-test parity and post-soak interleaved throughput.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_amd_moe_offload_fp16_clamp.py
new_tests:
- tests/test_krn_amd_moe_offload_fp16_clamp.py
non_goals:
- 'STRICT CODEX-ONLY CLEAN-ROOM FIREWALL: zero Claude access, zero verbatim code copy; sealed production untouched.'
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 51b5bf98ddb2eab626d523419970bf7b271870a6
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_llmasm_amd_moe_codex.md: 708ae4a185ddd8c87541d65b7a37ae0bcdc36edd
---
