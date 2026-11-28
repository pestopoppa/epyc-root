---
schema: epyc.brief.v1
id: HS-LOCAL-CANARY-INTEGRATE
box_text_sha: t:781e09390f501afc
author: planning
written: '2026-11-28'
accepted: auto
where:
- epyc-root:scripts/coordination/taskflow/dispatch.py
- epyc-root:scripts/coordination/taskflow/harness/opencode_derived/adapter.py
- epyc-root:tests/coordination/test_taskflow_local_fulltools_e2e.py
- epyc-root:docs/design/taskflow-dispatcher.md
approach: >
  Normal local dispatch now runs the full-tools worker and a deterministic acceptance pass in separate private containers.
  The controller can resume one sealed partial patch with local failure feedback and verifies it again.
  Keep the default private path fully local. The remaining part of this box is the minimal diagnostic packet
  for optional paid escalation. Bind the packet to its task, check and accepted disclosure scope, account for the
  exported fields and paid input/output, and test that private prompts, sessions, patches and raw logs stay local.
  Use the normal dispatcher as the consumer and preserve the existing review and landing gates.
acceptance: normal Taskflow dispatch uses the qualified tool and preservation defaults, deterministic local checks precede
  paid escalation, minimal sanitized escalation packets preserve privacy boundaries, timeout/grep controls pass, and old callers
  remain compatible.
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:scripts/coordination/taskflow/dispatch.py: 902a1218147c534151884ffae9aef0fd99b344b2
    epyc-root:scripts/coordination/taskflow/harness/opencode_derived/adapter.py: 07e2f781bfe9fce9e3a0a43d781883fe430fa203
    epyc-root:tests/coordination/test_taskflow_local_fulltools_e2e.py: 79ee67e51ae4f8d14fbddae7bf381d71854291d4
    epyc-root:docs/design/taskflow-dispatcher.md: 645dcb44cd39512e2a3230dbb3b02646828c400a
---
