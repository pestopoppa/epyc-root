---
schema: epyc.brief.v1
id: DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1
box_text_sha: t:877deb524ebb5a79
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md
- epyc-llama:src/models/deepseek41.cpp@b50185a54
- epyc-root:research/deep-dives/intake-20261224-dec24/w0a.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w1a.md
approach: '1) Fetch the ISTA-DASLab IQ1_M shard set plus Engram-IQ4_NL.gguf and verify SHA-256 manifests. 2) Measure full-vocab
  top-k KLD and T4 holdout accuracy versus native 1214 MXFP4 with an A/A repeatability floor and an explicit BF16/Q8_0-vs-IQ4_NL
  Engram arm to close the paper''s unmeasured Engram gap. 3) Benchmark 2x MI210 + -ncmoe (blk.25,38,39 on Zen 5, Engram host
  mmap) against our C26 hybrid baseline at matched np/ctx on 48T+2xMI210.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ds41f_gsq_rco_iq1m_place.py
new_tests:
- tests/test_ds41f_gsq_rco_iq1m_place.py
non_goals:
- Do not use 96T full-box CPU arms while cooling is constrained (stay within 48T+2xMI210).
- Do not promote IQ1_M over native MXFP4 before both KLD and BF16-vs-IQ4_NL Engram receipts clear thresholds.
tier: terra
grounded:
  at: '2026-12-24'
  blobs:
    epyc-root:handoffs/active/deepseek-v41-flash-evaluation.md: a931991f1f513b978270058f1ad7f22d131922a5
    epyc-llama:src/models/deepseek41.cpp@b50185a54: 07b1f1d61f59ba1288b5c0ed990c2690520bbba1
    epyc-root:research/deep-dives/intake-20261224-dec24/w0a.md: d38491f995f6ec8981df930c3949119a5a1e98d0
    epyc-root:research/deep-dives/intake-20261224-dec24/w1a.md: 381c1be1047dcbcdd5ae802109d908eb1827ea7c
---
