---
schema: epyc.brief.v1
id: KRN-HIP-HC-EXPERT-PRECOPY-GATE-1
box_text_sha: t:5982421beb544866
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/cpu-decode-roofline-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_sglang_amd_qwen.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_sglang_vllm_prs.md
approach: '1) Add a side-stream next-layer router predictor applying hyper-connection mixing weights to residual streams for
  hybrid offloaded MoE serving.

  2) Enforce strict activation guards limiting prefetch to low residency fractions and single-token decode steps, with an
  explicit consume-and-clear handoff token.

  3) Sweep residency thresholds on MI210 hybrid offload and archive hit-rate deltas plus single-row and multi-row verify ABBA
  receipts.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_hip_hc_expert_precopy.py
new_tests:
- tests/test_krn_hip_hc_expert_precopy.py
non_goals:
- Exclude pure-CPU Zen 5 serving and multi-token speculative verification batches from precopy firing.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: b05ad3aaa02b9c6ea4b85c97fd630d15a3c61ff5
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_sglang_amd_qwen.md: a3500f3de07346a08ceecbb19b447410be8759f4
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_sglang_vllm_prs.md: 5841a1b48cc59a35a614b035f49008ae3dd6e63d
---
