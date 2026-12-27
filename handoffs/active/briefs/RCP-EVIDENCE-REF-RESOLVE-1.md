---
schema: epyc.brief.v1
id: RCP-EVIDENCE-REF-RESOLVE-1
box_text_sha: t:fb3ff0e3b58be2cd
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/reviewer-control-plane.md
- epyc-root:research/deep-dives/intake-20261227-innoloop/k0_innoloop.md
- epyc-orchestrator:src/proactive_delegation/policy_reducer.py@f12eeb646
- epyc-orchestrator:src/proactive_delegation/review_service.py@f12eeb646
- epyc-orchestrator:src/edit_transaction.py@f12eeb646
- epyc-orchestrator:src/registry/artifact_review.py@f12eeb646
- epyc-orchestrator:src/reviewer/t3code_evidence_boundary.py@f12eeb646
approach: '1) Thread an optional server-owned manifest set (seeded from objective evidence and audit artifact digests) into
  the reducer grounding helper behind a new default-OFF boolean flag, keeping legacy truthiness untouched when disabled.

  2) Reuse existing identifier extraction and completion-evidence matching patterns so every listed blocking citation must
  match a registered server-side artifact identifier, downgrading unresolvable citations to the ungrounded rejection code.

  3) Add targeted unit tests proving flag-OFF parity, manifest-valid pass-through, fabricated-ID downgrade, and two untrusted-input
  prompt-pressure cases that attempt to spoof manifest tokens.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_policy_reducer.py tests/unit/test_policy_reducer_manifest_grounding.py
new_tests:
- tests/test_policy_reducer.py
- tests/unit/test_policy_reducer_manifest_grounding.py
non_goals:
- Do not flip the manifest-resolution flag ON by default before auditing every live manifest producer, and never introduce
  verbose chain-of-thought rationales into decision heads (D2).
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/reviewer-control-plane.md: c9bafb507e9bf97060f6be2e247c4372acedf350
    epyc-root:research/deep-dives/intake-20261227-innoloop/k0_innoloop.md: 8f91e4c8a25ad1eeb75c6ffb456f18833b55ff54
    epyc-orchestrator:src/proactive_delegation/policy_reducer.py@f12eeb646: 86312907f597f5ad0b49717626998263e0596fda
    epyc-orchestrator:src/proactive_delegation/review_service.py@f12eeb646: 06ffdb8974cbee5cd3b900985e926dbe8c3d225f
    epyc-orchestrator:src/edit_transaction.py@f12eeb646: 94954f232e9f2b6860fd2fb515ed4b780c090936
    epyc-orchestrator:src/registry/artifact_review.py@f12eeb646: 70f7b303a070f16ec648b6d8ba59f8637c05b100
    epyc-orchestrator:src/reviewer/t3code_evidence_boundary.py@f12eeb646: e913a2aaa40abc0ca87ea9eff67fb2db7fe00a82
---
