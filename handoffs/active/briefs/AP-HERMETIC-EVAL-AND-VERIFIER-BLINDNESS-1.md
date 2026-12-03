---
schema: epyc.brief.v1
id: AP-HERMETIC-EVAL-AND-VERIFIER-BLINDNESS-1
box_text_sha: t:e294fafac4f30f0e
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-orchestrator:src/harness_loop
- epyc-orchestrator:src/autopilot_core
approach: 'Add hermetic pytest invocation guards (ignoring agent-writable conftest.py hooks via hash/isolation checks and
  trapping os._exit(0) early-exit bypasses), enforce outcome-key stripping on delivery-gate verifiers so pass signals never
  bias acceptance, add early futility stops for unsolvable tasks, and run a static audit of shared writable cache/tmp paths.

  '
acceptance: 'Verified: unit tests catch planted conftest.py hook and os._exit(0) hacks, delivery-gate verifier rejects payloads
  carrying raw pass-signal keys, and shared writable namespace audit report is filed.'
non_goals:
- Do not launch the AutoPilot daemon while autopilot-loop-hold remains active.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-orchestrator:src/harness_loop: tree:59c37cdb22a5446f5b7b93f9071407981e8ff545
    epyc-orchestrator:src/autopilot_core: tree:913904462b001e033296bfd5cc5acd71655eecba
---
