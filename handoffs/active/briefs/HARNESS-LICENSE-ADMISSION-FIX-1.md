---
schema: epyc.brief.v1
id: HARNESS-LICENSE-ADMISSION-FIX-1
box_text_sha: t:c898f0a30258c4ab
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-orchestrator:src/autopilot_core/data_admission_guard.py
- epyc-root:research/deep-dives/intake-20261222-dec22/w0_7_ferro_mitnc.md
approach: 'Replace the presence-only license predicate in check_training_row_admission with an explicit SPDX allowlist / fail-closed
  validator that rejects NOASSERTION, NONE, empty strings, and unapproved LicenseRef-* tokens (specifically covering LicenseRef-MITNC-1.0).
  Require artifact-bound release-scoped license metadata carrying evidenceScope (distinguishing exact-release vs upstream-HEAD
  scans so drift forces review), and add conflict/regression unit tests confirming HARNESS-ULTRATERM-QUARANTINE-1 remains
  enforced.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_data_admission_guard_license.py
new_tests:
- tests/unit/test_data_admission_guard_license.py
non_goals:
- Do not rewrite upstream ScanCode or license-checker packages (monitored in M3).
tier: luna
grounded:
  at: '2026-12-22'
  blobs:
    epyc-orchestrator:src/autopilot_core/data_admission_guard.py: 0ef1ab397b329d6b7263477ffcfc90e30006826f
    epyc-root:research/deep-dives/intake-20261222-dec22/w0_7_ferro_mitnc.md: ed586f707f72442fadc32284c9af2e787f395a88
---
