---
schema: epyc.brief.v1
id: HARNESS-ULTRATERM-QUARANTINE-1
box_text_sha: t:9b7525f9a896b3eb
author: intake
written: '2026-12-02'
accepted: owner
where:
- epyc-orchestrator:src/autopilot_core/artifact_admission_prefilter.py
- epyc-orchestrator:src/autopilot_core/learning_exclusions.py
approach: 'Enforce fail-closed admission filtering on dataset provenance/license flags (coding_baseline, quarantine_only,
  training_admissible=false, empty source_license_spdx) and run a read-only cross-check of the 9 tasksmith-* IDs in pi_adapted_tasks.txt
  against tasksmith_gap_v1..v4 and UltraTerminal''s card metadata.

  '
acceptance: Data-admission guard unit tests pass (rejecting planted quarantine_only, training_admissible=false, and missing-SPDX
  rows 100%), and an archived JSON audit reconciles the exact overlap of the 9 tasksmith-* IDs and >=522 SWE-style IDs against
  UltraTerminals dataset card.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-orchestrator:src/autopilot_core/artifact_admission_prefilter.py: eabb4201ca7a076cc9fb190d0a737c0274d380e7
    epyc-orchestrator:src/autopilot_core/learning_exclusions.py: 2cd67a9cdbce01693c7678414771a3e2770eebd1
---
