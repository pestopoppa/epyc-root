---
schema: epyc.brief.v1
id: GOV-MITNC-THIRD-PARTY-NOTICES-1
box_text_sha: t:1c88650a62e2c73b
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-root:LICENSE
- epyc-orchestrator:src/autopilot_core/data_admission_guard.py@9e51af06e
- epyc-inference-research:LICENSE@478a77892
- epyc-root:research/deep-dives/intake-20261223-dec23/w0d.md
approach: '1) Run an automated filesystem sweep across tracked trees to verify every third-party license file matches the
  w0d.md inventory (markdown-it-py, mdurl, RightNow AI, llguidance, bfcl-v3, ifbench, fm2_adamast, fast-rlm, AMD MIT-x11,
  Infosec Consult, ggml-sycl.h in root; hermes_trajectory in orchestrator; eagle-official, oolong, sushi_mit, slipstream in
  research). 2) Look up exact upstream terms for the two license-less vendored research directories (FR-Spec 164 files, SpecMQuant
  336 files) and place them explicitly outside our grant scope in THIRD_PARTY_NOTICES.md. 3) Verify src/autopilot_core/data_admission_guard.py
  keeps fail-closing external LicenseRef-* datasets while remaining green on internal first-party training rows, adding a
  focused regression test.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_data_admission_guard_license.py
new_tests:
- tests/unit/test_data_admission_guard_license.py
non_goals:
- Do not delete vendored upstream directories or weaken HARNESS-LICENSE-ADMISSION-FIX-1 external fail-closed checks.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-root:LICENSE: e317cf4e47156c0bd57ad3961a29ccc2c7b7ccf6
    epyc-orchestrator:src/autopilot_core/data_admission_guard.py@9e51af06e: 8c002ab229d65721031cdacdc34f6a37f46ca936
    epyc-inference-research:LICENSE@478a77892: e317cf4e47156c0bd57ad3961a29ccc2c7b7ccf6
    epyc-root:research/deep-dives/intake-20261223-dec23/w0d.md: 6f6235eb156d464935793f4f101bcbed1b2722d0
---
