---
schema: epyc.brief.v1
id: ROUTE-PATH3-VERIFIER-OUTCOME-SCHEMA-1
box_text_sha: t:3492512e4efa8773
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-inference-research:scripts/analysis/act_probe_deadend_screen.py@478a77892
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261223-dec23/w0k.md
approach: '1) Add a strict Pydantic/dataclass verifier-outcome enum (success, failure, infra_error, timeout) and mandatory
  nonempty success-predicate validation to scripts/analysis/act_probe_deadend_screen.py so infrastructure crashes and task-policy
  timeouts are quarantined from true model dead-end training/eval labels. 2) Write deterministic unit fixtures covering each
  state transition, invalid empty predicates, and missing-capture fail-closed status without inventing any AUROC numbers.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_act_probe_deadend_screen.py
new_tests:
- tests/test_act_probe_deadend_screen.py
non_goals:
- Do not import SOMA GPL-3.0 harness code, do not train a mid-layer critic before real residual captures exist (M4), and do
  not fabricate synthetic AUROC metrics.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-inference-research:scripts/analysis/act_probe_deadend_screen.py@478a77892: e86b6f1e430942189b06aea3f37e18e5aa50bf2c
    epyc-root:handoffs/active/routing-program.md: 6ea7064288ecd9bd8265b24c4bd0c96c9f8cd7a8
    epyc-root:research/deep-dives/intake-20261223-dec23/w0k.md: cdee9765ff56f122babc6e2c977e713b654c063b
---
