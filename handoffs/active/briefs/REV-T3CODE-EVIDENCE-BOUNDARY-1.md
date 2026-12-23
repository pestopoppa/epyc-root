---
schema: epyc.brief.v1
id: REV-T3CODE-EVIDENCE-BOUNDARY-1
box_text_sha: t:650c2be9ee1a9fda
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-root:handoffs/active/reviewer-control-plane.md
- epyc-orchestrator:src/api/routes/openai_compat.py@9e51af06e
- epyc-root:research/deep-dives/intake-20261223-dec23/w0j.md
approach: '1) Document the immutable audit-export contract sitting outside T3''s bounded event log and optional beta tool-step
  deletion so every raw provider turn, tool stdout/stderr payload, artifact SHA-256 digest, and protected-action verdict is
  persisted independently. 2) Implement an offline trace-replay fixture simulating step-pruning, UI reconnect, pending intent
  acks, and explicit approval denials, verifying that server-side reviewer policy blocks unauthorized side effects regardless
  of client-side permission picker state.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_t3code_evidence_boundary.py
new_tests:
- tests/unit/test_t3code_evidence_boundary.py
non_goals:
- Do not delegate EPYC reviewer protected-action authority to T3 UI permission toggles without server-side enforcement verification.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-root:handoffs/active/reviewer-control-plane.md: 9b386617000409edb6178483566a6c23b86e0ce9
    epyc-orchestrator:src/api/routes/openai_compat.py@9e51af06e: 03861315103e7219dbe1301164609c5415c75201
    epyc-root:research/deep-dives/intake-20261223-dec23/w0j.md: 0d07d0a7d545c5def33f5ae6836c661fe4ac0c24
---
