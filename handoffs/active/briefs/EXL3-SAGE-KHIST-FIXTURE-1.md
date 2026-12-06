---
schema: epyc.brief.v1
id: EXL3-SAGE-KHIST-FIXTURE-1
box_text_sha: t:00fc2d26e2d01e03
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-inference-research:tests
approach: 'Header-only read of the trunk shards (about 41 GB for both packs; the 41 GB n-gram sidecar is skipped). The SAGE
  allocation method is unpublished, but the files are self-describing, so the K histogram shows which families it protects
  when the budget shrinks. The card KLD figures are not adopted as a gate because the dataset and token count are not stated.
  Also list K per expert tensor: if the packs give routed experts different bit widths, that is a prior for MOE-TOPR-CORRECTION-KLD-PROBE-1.

  '
acceptance: a JSON fixture lists shape, K, codebook and bytes for every trellis tensor of both packs, sums bytes per family
  (shared expert, routed experts, GDN, QSA, MTP), diffs the two allocations per family, and a test loads the fixture through
  the EXL3-5 mixed-K metadata path with zero unsupported K values or names the unsupported ones.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-inference-research:tests: tree:4863b336b2ef5363540c462dee77f6d6ae4449e9
---
