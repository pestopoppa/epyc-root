---
schema: epyc.brief.v1
id: SPEC-DFLASH2-BUFFER-SLICE-AND-ARENAS-1
box_text_sha: t:74d3ab515ad433fe
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_llamacpp_prs.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w1_llamacpp_dflash_a.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w2_llamacpp_dflash_issues.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w2_llamacpp_dflash_prs_a.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w2_llamacpp_dflash_prs_b.md
approach: '1) Branch off our current speculative engine workspace and trim the draft forward pass so only final output positions
  reach the vocabulary projection head, shrinking reservation workspaces to one block per active slot without breaking existing
  encoder calls.

  2) Add runtime counters around graph capture and replay to quantify host-dispatch rebuilds during injection versus draft
  steps, then evaluate lightweight sub-scheduler memory pools that isolate scratch allocations across graph topologies.

  3) Guard full-context draft geometry behind an opt-in CLI switch, confirm identical greedy tokens against baseline, and
  capture memory-footprint and long-prompt latency measurements at 16K and 64K sequence lengths.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_spec_dflash2_buffer_slice_arenas.py
new_tests:
- tests/test_spec_dflash2_buffer_slice_arenas.py
non_goals:
- Keep --spec-draft-full-block default-off; never break llama_encode(ctx_dft) compatibility or touch sealed production binaries.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 2cb80c93daa714235f60f371031c81801f25c7a9
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_llamacpp_prs.md: 4a606c0ceb9511e9385a2959a258257a71b62891
    epyc-root:research/deep-dives/intake-20261231-dec31/w1_llamacpp_dflash_a.md: 6d224276fea5bff517ac94b5c4f0e4712c128768
    epyc-root:research/deep-dives/intake-20261231-dec31/w2_llamacpp_dflash_issues.md: fd0fe4d2cbf1930040d5d18217a0c0b70c77f769
    epyc-root:research/deep-dives/intake-20261231-dec31/w2_llamacpp_dflash_prs_a.md: 1763f94811bdb1343401f03118701772ee8b0e26
    epyc-root:research/deep-dives/intake-20261231-dec31/w2_llamacpp_dflash_prs_b.md: b741038717af8a0ab2b6d76928ad0c130f4166f4
---
