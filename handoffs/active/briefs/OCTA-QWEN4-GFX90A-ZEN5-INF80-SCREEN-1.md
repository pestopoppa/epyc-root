---
schema: epyc.brief.v1
id: OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1
box_text_sha: t:86e09b0b03e01cba
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k0_octaquanta.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k1_octa_a.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k2_octa_commits.md
approach: '1) Consume only artifacts marked cleared in the provenance matrix; first build a standalone scalar reference decoder
  verifying bit-level layout agreement across all four custom tensor types and multi-device sign-vector buffers.

  2) Measure transform-inclusive decode micro-timings on both CDNA2 dot-product kernels (comparing cached pair tables against
  shared-memory Gaussian lookups) and 48-thread host AVX-512 offload.

  3) Run full-vocabulary KL divergence against the same-base 8-bit reference, execute the long-reasoning collapse check, and
  collect three paired prompt/decode launches isolating plain versus speculative throughput.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_octa_qwen4_inf80_screen.py
new_tests:
- tests/test_octa_qwen4_inf80_screen.py
non_goals:
- Do not bypass OCTA-LICENSE-PROVENANCE-GATE-1 or promote any arm failing scalar oracle, KLD > 0.05, or >=10 pp held-out reasoning
  accuracy loss.
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: c0e76fa706b8545c92f3229c5b975d93c89ebe40
    epyc-root:research/deep-dives/intake-20261227-dec27/k0_octaquanta.md: 541d8738392e2f8a87945170f4084cb3e86d46a9
    epyc-root:research/deep-dives/intake-20261227-dec27/k1_octa_a.md: 402eef7b868c8fdc58ab6d5f958b3e66b9c79f8e
    epyc-root:research/deep-dives/intake-20261227-dec27/k2_octa_commits.md: ed3a972ffe3fa2b81f246f2c78b6930b3591d89b
---
