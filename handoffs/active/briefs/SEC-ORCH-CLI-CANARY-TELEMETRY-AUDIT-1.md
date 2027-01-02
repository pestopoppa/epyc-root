---
schema: epyc.brief.v1
id: SEC-ORCH-CLI-CANARY-TELEMETRY-AUDIT-1
box_text_sha: t:699a7bf7c2cf4ddd
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/engineering-hygiene-backlog.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_llama_d2t_telemetry.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_pc_telemetry.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w2_runtime_audit.md
approach: '1) Build a paired telemetry-ON versus telemetry-OFF test harness injecting synthetic secret canaries into disposable
  workspaces behind a local proxy interceptor.

  2) Account for failed/aborted uploads, verify per-sink domain allowlists, and distinguish redacted payload fields from structural
  metadata leakage.

  3) Run mocked proxy verification tests covering positive canary detection and clean allowlist enforcement across wired coding
  CLIs.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_sec_orch_cli_canary_telemetry.py
new_tests:
- tests/test_sec_orch_cli_canary_telemetry.py
non_goals:
- Use strictly synthetic canary tokens; never capture or store real operator credentials.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/engineering-hygiene-backlog.md: 6a3f1966e3b52e43183c9e8cad1b1a947a99b626
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_llama_d2t_telemetry.md: c08ed729136b97297774457dc3d8ecc877930cfa
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_pc_telemetry.md: b189462756314f32cd6ebaec0f8a816950a93b86
    epyc-root:research/deep-dives/intake-20270102-jan02/w2_runtime_audit.md: 875d958d31c13c205f917f27993cb7b38c0a4048
---
