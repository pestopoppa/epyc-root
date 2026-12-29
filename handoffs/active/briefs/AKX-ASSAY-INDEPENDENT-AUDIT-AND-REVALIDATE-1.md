---
schema: epyc.brief.v1
id: AKX-ASSAY-INDEPENDENT-AUDIT-AND-REVALIDATE-1
box_text_sha: t:9319b65f77936778
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:docs/policy/kernel-promotion-ladder.md
- epyc-root:scripts/champion/assay_promotion_gate.py
- epyc-root:research/deep-dives/intake-20261229-arch-review/w0_assay_arc.md
approach: '1) Add a runner-side timing and token-rescoring verifier module alongside assay_promotion_gate.py that measures
  wall-clock latency externally, scores actual emitted tokens through the pinned original baseline engine, and records separate
  throughput on held-out unseen prompt manifests.

  2) Attach structured dependency fingerprints (shape distribution, KV-cache layout, concurrency level, dtype, and HIP graph
  state) to promotion receipts so any shift in a kernel''s declared dependency tuple automatically flags selective leave-one-out
  revalidation.

  3) Write deterministic adversarial pytest fixtures simulating an early-stopped timer, cached-response replay, perturbed
  token stream, and stale dependency fingerprint, proving every poisoned fixture fails while valid reference receipts pass
  cleanly.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_assay_promotion_gate.py
new_tests:
- tests/test_assay_promotion_gate.py
non_goals:
- Pure-CPU policy and validator hardening only (0 GPU, 0 CU); never alter sealed v14.2.3 binaries or production launch manifests.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 64661ad8c03094ef69395c930bbbb1af6eaa4ae3
    epyc-root:docs/policy/kernel-promotion-ladder.md: dd17a32802cb18a0f864cff42c8a02c213877cae
    epyc-root:scripts/champion/assay_promotion_gate.py: 3dda142a0788378512c164f7d200cc4a415fb947
    epyc-root:research/deep-dives/intake-20261229-arch-review/w0_assay_arc.md: a09210f94438876a2c0966f89c28c24c0511f5c7
---
