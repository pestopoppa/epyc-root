---
schema: epyc.brief.v1
id: EVAL-FROZEN-MANIFEST-CONTAMINATION-AUDIT-1
box_text_sha: t:b42f8afc2b4f268b
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-root:handoffs/active/eval-tower-program.md
- epyc-root:research/deep-dives/intake-20261223-dec23/w0f.md
approach: '1) Extend the existing EV-35 snapshot-hashing provenance schema with explicit byte-span hashes, publication/collection
  timestamps, exact/partial n-gram corpus overlap masks, and an ''unknown_exposure'' state whenever training corpora or intermediate
  checkpoints are absent. 2) Implement an offline CLI that enforces identical fixed exclusion masks across all compared model
  arms, computes same-byte BPB with repository-clustered bootstrap intervals, and fails closed in unit tests if a clean control
  is wrongly excluded or arms diverge in mask.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_frozen_manifest_contamination_audit.py
new_tests:
- tests/test_frozen_manifest_contamination_audit.py
non_goals:
- Do not modify sealed T4-v1.1/T4-v1.2 manifests in place or fabricate behavioral exposure scores when training checkpoints
  are unavailable.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-root:handoffs/active/eval-tower-program.md: f1a741e1a55905cd9353a9dacad703f802aedab1
    epyc-root:research/deep-dives/intake-20261223-dec23/w0f.md: e3478e70cbcf015baf7627b220be42114f258159
---
