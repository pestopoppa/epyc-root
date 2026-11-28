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
- epyc-root:scripts/coordination/taskflow/paid_diagnostic.py
- epyc-root:tests/coordination/test_taskflow_local_verification.py
approach: >
  Normal local dispatch now runs the full-tools worker and a deterministic acceptance pass in separate private containers.
  The controller can resume one sealed partial patch with local failure feedback and verifies it again.
  The completed optional paid diagnostic path accepts explicitly approved fields, binds disclosure to the task and failed check,
  and records the exported fields and paid usage. Private owner checks govern acceptance after local repair.
  The integrated path and its controls are in the dispatch guide and the local verification tests.
acceptance: normal Taskflow dispatch uses the qualified tool and preservation defaults, deterministic local checks precede
  paid escalation, minimal sanitized escalation packets preserve privacy boundaries, timeout/grep controls pass, and old callers
  remain compatible.
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:scripts/coordination/taskflow/dispatch.py: 2b69637bcfc8c1dff48bd4454150d521a2be58a8
    epyc-root:scripts/coordination/taskflow/harness/opencode_derived/adapter.py: a240f816b36c5f3fb55ffcabde368f3b24dbbbd8
    epyc-root:tests/coordination/test_taskflow_local_fulltools_e2e.py: 73fbcd8fa7d2abc73fd37562ca709f53a4c3fe7e
    epyc-root:docs/design/taskflow-dispatcher.md: dff0f5030ad0e92da7c70c862023919417d4db39
    epyc-root:scripts/coordination/taskflow/paid_diagnostic.py: a4f8f45418b38eea1e757d749d34a6beeace21ee
    epyc-root:tests/coordination/test_taskflow_local_verification.py: 72f3443ff41fb85a7e30149ab1f98d150096b5be
---
