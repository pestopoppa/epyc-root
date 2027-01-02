---
schema: epyc.brief.v1
id: SPEC-D2T-DRAFTVOCAB-AND-PHILOX-TREE-1
box_text_sha: t:def755121f279e57
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_llama_d2t_telemetry.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_llama_31031.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_tundra_v032_prs.md
approach: '1) Integrate baked draft-to-target index mapping with runtime subset flags, enforcing baked-over-runtime precedence
  and post-softcap row scatter on 248K-vocab Qwen drafters.

  2) Generate 32K and 59K corpus draft vocabulary tables and benchmark acceptance length versus LM-head speedup on MI210 and
  Zen 5.

  3) Prototype in-graph 3-pass radix probability filtering paired with fixed-point Philox Gumbel-max sampling for deterministic
  tree verification.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_spec_d2t_draftvocab_philox.py
new_tests:
- tests/test_spec_d2t_draftvocab_philox.py
non_goals:
- Zero Colab CU spend; keep production speculative flags unchanged until ABBA parity passes.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 7bddff5793ec196d8d42b98a8a59a3dccb154ee7
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_llama_d2t_telemetry.md: c08ed729136b97297774457dc3d8ecc877930cfa
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_llama_31031.md: 4c8aae7c1f09e1905bae7877644f4f6638cd5e07
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_tundra_v032_prs.md: bbc8814a9aab83920ad283dd3e645d6b5ae998ff
---
