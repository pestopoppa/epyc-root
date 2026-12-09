---
schema: epyc.brief.v1
id: HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1
box_text_sha: t:d4ee449aad059351
author: intake
written: '2026-12-09'
accepted: auto
where:
- epyc-llama:tests/test-backend-ops.cpp@fdfabc802
- epyc-llama:ggml/src/ggml-cuda/fattn-common.cuh@fdfabc802
- epyc-root:research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md
approach: 'Backport upstream exact-rational IQ matrix test cases into our backend-ops test suite to detect sub-block scale
  truncation permanently, and replace plain char casts in HIP Q8/Q2_K helpers with explicit int8_t types.

  '
acceptance: MUL_MAT_IQ_EXACT unit test passes on CPU and MI210 experimental branch (failing if fractional sub-block scales
  are dropped), and signed-Q8 portability audit + CI -fsigned-char check are committed.
non_goals:
- Do not modify frozen v12 release artifacts or alter runtime MMVQ math already fixed in 9f1f83d38.
tier: terra
grounded:
  at: '2026-12-09'
  blobs:
    epyc-llama:tests/test-backend-ops.cpp@fdfabc802: 7f2174470093ebf8b4e97fe26295bb91694bd9a1
    epyc-llama:ggml/src/ggml-cuda/fattn-common.cuh@fdfabc802: 90bd4e8d87afce51ade199bc94671bc24fd71497
    epyc-root:research/deep-dives/intake-20261209-dec9/d03-aiter-lds-swizzle-and-hip-prs.md: fe753e0c9ea5457fe718c0032717475d77f4af6b
---
