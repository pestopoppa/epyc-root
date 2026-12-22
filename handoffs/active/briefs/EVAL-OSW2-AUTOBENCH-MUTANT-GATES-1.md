---
schema: epyc.brief.v1
id: EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1
box_text_sha: t:7ae3f9acd29300c1
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-orchestrator:scripts/benchmark/tu_mh1_shared_acceptance.py
- epyc-orchestrator:src/autopilot_core/tier_specs.py
- epyc-root:research/deep-dives/intake-20261222-dec22/w1_4_nerfaudit.md
approach: 'Land four zero-inference verifier-soundness gates cleanly separated from sealed T4-v1.1 thresholds: (1) commit
  an immutable T4 release manifest and implement OSWorld 2.0 dual strict-binary + order-free final-state partial-checkpoint
  scoring, Handled/Blocked/Untested exposure attribution, and 8 offline post-run side-effect probes; (2) build a standalone
  public-only AutomationBench@e1d85be WorldState smoke driver testing gold, no-op, shotgun, and unrelated-damage controls
  with contract hashes and raw-vs-wrapper tool-discovery toggles; (3) add a baseline-controlled typed mutant non-vacuity gate
  (distinguishing assertion kill from infra-error invalid) plus per-turn independent stateful invariant receipts to tu_mh1_shared_acceptance.py::verify_attempt;
  and (4) add an offline CoT legibility probe (mean words/sentence, dictionary fraction, hedge markers) for reasoning-compression
  checks.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_verifier_soundness_gates.py
new_tests:
- tests/unit/test_verifier_soundness_gates.py
non_goals:
- Do not alter sealed T4-v1.1 tasks/thresholds or deploy a full 108-task local OSWorld 2.0 desktop suite.
- Do not re-open Inkling-2-Mini serving (retired 2026-12-10).
tier: luna
grounded:
  at: '2026-12-22'
  blobs:
    epyc-orchestrator:scripts/benchmark/tu_mh1_shared_acceptance.py: c1def26b59956ec7f8acc8486fe0f5c09c19b3b4
    epyc-orchestrator:src/autopilot_core/tier_specs.py: 7c19887743e5aaadda0989334029c75ee4410186
    epyc-root:research/deep-dives/intake-20261222-dec22/w1_4_nerfaudit.md: 34697d73f2493fd632d3bcca26c21c2167ae54bf
---
