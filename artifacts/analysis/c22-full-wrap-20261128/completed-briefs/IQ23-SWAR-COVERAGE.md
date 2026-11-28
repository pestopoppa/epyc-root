---
schema: epyc.brief.v1
id: IQ23-SWAR-COVERAGE
box_text_sha: t:0bae382fb3fbffca
author: intake
written: '2026-11-28'
accepted: auto
where:
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3034.md
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3038.md
- epyc-llama:ggml/src/ggml-cuda/vecdotq.cuh@b1e1864cb
approach: 'Root 1f30474ac. llama.cpp b1e1864cb ggml/src/ggml-cuda/vecdotq.cuh::unpack_ksigns; IQ4-PERM-PLACEMENT; Inkling
  per-tensor type inventory. Classify live IQ2/IQ3 MMVQ and MMQ shapes and exhaustively compare the candidate byte-negation
  against their current signed decode before choosing a kernel variant.

  Parity is already register-based. IQ4 codebooks, Zero/−128, and IQ1_S layers in the IQ3_S artifact cannot silently inherit
  the proof.

  Use the pinned tables and tensor manifests; hold out model/shape families. Save type/sign/code pairs and all mismatches,
  excluded types, row hits and static/dynamic instruction counts including spills. Baseline is existing popcount plus vector
  compare/subtract. Stage served work only if exact for all applicable pairs and measured decode time can beat A/A variation.
  For Zen 5 compare native lane masks and widening only on an actual CPU bottleneck.

  '
acceptance: IQ23-SWAR-COVERAGE.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition
  under the acceptance conditions above.
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3034.md: 68b6276dbaa615d96f4d60badaf3fac7426e29ee
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3038.md: b1cfc2d12b40d1a51b10b30a29df1e517e38756b
    epyc-llama:ggml/src/ggml-cuda/vecdotq.cuh@b1e1864cb: 82e60b8127f8862689c35ebd244fa5233d0866b6
---
