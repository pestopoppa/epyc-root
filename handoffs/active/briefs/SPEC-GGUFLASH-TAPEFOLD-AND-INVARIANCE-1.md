---
schema: epyc.brief.v1
id: SPEC-GGUFLASH-TAPEFOLD-AND-INVARIANCE-1
box_text_sha: t:1c9c5b4b29745730
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_gguflash_wavefit.md
approach: '1) Build an automated numerical determinism harness comparing single-token versus multi-token batched verification
  across widths one through sixteen, pinning cross-wave matrix accumulation order and sequential attention splits so quantized
  logits stay bit-exact.

  2) Replace full recurrent-state snapshotting in our hybrid state-space layers with an append-only scratch journal capturing
  convolution taps and state updates, paired with a replay pass that folds only accepted tokens using strict IEEE fused multiply-add
  rounding.

  3) Wire deterministic per-position random draws keyed by request seed and sequence offset, verifying stochastic outputs
  remain invariant across speculative burst sizes and recording rollback overhead versus snapshot memory.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_spec_gguflash_tapefold_invariance.py
new_tests:
- tests/test_spec_gguflash_tapefold_invariance.py
non_goals:
- Experimental worktree verification only; do not modify sealed production binaries or live :8083/:8070 servers.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 2cb80c93daa714235f60f371031c81801f25c7a9
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_gguflash_wavefit.md: 3acf1cec10a363f5133b19d3da3ede5f08dff030
---
