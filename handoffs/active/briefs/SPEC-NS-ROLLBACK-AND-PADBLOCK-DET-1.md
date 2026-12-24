---
schema: epyc.brief.v1
id: SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1
box_text_sha: t:f74f6f7c27352e5d
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-llama:tests/test-kpf-rs1-state-hash.cpp
- epyc-llama:tests/test-recurrent-state-rollback.cpp
- epyc-root:research/deep-dives/intake-20261222-dec22/w0_1_neuralsplice.md
approach: 'Inspect Ring.lean trim-balance invariants and verify_rows.h 256-cell pad-block split from the archived NeuralSplice
  dive. Add a W=8 sweep across every accepted count j=0..7 to test-kpf-rs1-state-hash plus a negative mutation check that
  intentionally trims W-1-j instead of W-j and asserts hash divergence. Wire the 256-cell pad-block boundary memcmp across
  W=1..8 into our MI210 HIP determinism suite, and log measured verify-row slope c_W on :8070 and :8074 without modifying
  frozen v13.1.

  '
acceptance: ctest --output-on-failure -R 'test-kpf-rs1-state-hash|test-recurrent-state-rollback'
non_goals:
- Do not port NeuralSplice LSP1 single-slot mailbox, xkv-bridge across :8070/:8074, ANE tile, or discounted UCB bandit.
- Do not mutate frozen v13.1@b50185a54 binaries or disrupt live :8070/:8083/:8074 serving.
tier: sol
grounded:
  at: '2026-12-24'
  blobs:
    epyc-llama:tests/test-kpf-rs1-state-hash.cpp: 3bda35184e7bffe24a5e76743f044911ef07fe95
    epyc-llama:tests/test-recurrent-state-rollback.cpp: af588d208ca8fafa8a5abab18187e8b176c8e992
    epyc-root:research/deep-dives/intake-20261222-dec22/w0_1_neuralsplice.md: 7f2e97f8ef4455088e27c397df915f2e32513b4d
---
