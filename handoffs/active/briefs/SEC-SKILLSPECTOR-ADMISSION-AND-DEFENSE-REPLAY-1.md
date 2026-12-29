---
schema: epyc.brief.v1
id: SEC-SKILLSPECTOR-ADMISSION-AND-DEFENSE-REPLAY-1
box_text_sha: t:bb35f88f37562fbd
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/stack-lifecycle-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_cyber_mitnc_security.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_torchspec_dsh_skills.md
- epyc-orchestrator:src/security/skill_scan.py@ecc70ee5e
- epyc-orchestrator:orchestration/repl_memory/skill_bank.py@ecc70ee5e
approach: '1) Wire static vulnerability-pattern scanning, SHA-256 content digests, signature-state classification, and schema
  verification into the skill-installation admission path so tampered or incomplete bundles fail closed.

  2) Construct an original, clean-room seven-category synthetic HTTP and host-audit replay benchmark (strictly excluding non-commercial
  third-party rules or corpus rows) comparing alert-only detection precision and recall against the incumbent scanner.

  3) Add deterministic pytest suites covering benign, poisoned, and stale-digest bundles plus ROC/FPR summary emission without
  enabling active request blocking.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_sec_skillspector_admission_defense_replay.py
new_tests:
- tests/unit/test_sec_skillspector_admission_defense_replay.py
non_goals:
- 'STRICT D1 MITNC-1.0 FIREWALL: zero code, rules, or items from inclusionAI/cyber-jev-bench; zero AGPL-3.0 code from live-weights;
  alert-only (no live blocking).'
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/stack-lifecycle-program.md: 93a30de8f0f9bd72330740ce1f67ec77aeaf364b
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_cyber_mitnc_security.md: e914b336f299674d21edcf00aa80c23fb32a0948
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_torchspec_dsh_skills.md: 99680a7ba721a66a9576d5ee9b8c5d220e737428
    epyc-orchestrator:src/security/skill_scan.py@ecc70ee5e: 91b501ae3d724abd5de8f00a1b56b8cf950e98b6
    epyc-orchestrator:orchestration/repl_memory/skill_bank.py@ecc70ee5e: 5879ee1084e075631d86740547ff60ace3acadfb
---
