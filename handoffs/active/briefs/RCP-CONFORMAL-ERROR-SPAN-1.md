---
schema: epyc.brief.v1
id: RCP-CONFORMAL-ERROR-SPAN-1
box_text_sha: t:f7c06d03dbf9e46e
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/experiment_journal.py
approach: 'Run filtration-based conformal contiguous-span calibration offline over persisted scored agent failure JSONL logs
  with disjoint calibration/test splits, benchmarking coverage and span compactness against current FailureForensics localization
  without enabling rollback.

  '
acceptance: Targeted pytest + ruff clean and held-out JSONL audit reports empirical coverage, median span fraction vs trace
  length, and comparison against incumbent top-1 attribution.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:scripts/autopilot/experiment_journal.py: a4f5eb0fa0329690b9f0f727b9be7f8d03196299
---
