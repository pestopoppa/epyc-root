---
schema: epyc.brief.v1
id: TS-HARDENING-FUNNEL-AND-GITOPS-AUDIT-1
box_text_sha: t:a96e94491025ffdc
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/stack-lifecycle-program.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_tailscale_a.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_tailscale_mem_kanban.md
- epyc-orchestrator:src/api/routes/passthrough.py@de44ed29b
- epyc-orchestrator:src/api/dashboard_cors.py@de44ed29b
approach: '1) Export and analyze the additive union of effective Tailscale Grants and legacy ACLs across principals and ports,
  flagging any remaining default allow-all or overbroad host/model/speech exposure.

  2) Audit the UFH Android Tailscale Funnel loopback mapping, unauthenticated protected-route rejection, subnet-router CIDR/SNAT/exit-node
  boundaries, and Android cleartext allowlist consistency.

  3) Commit a sanitized HuJSON policy with positive/negative test blocks and a read-only drift-hash check in health telemetry
  without storing any write-scoped Tailscale API tokens on the host.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ts_hardening_policy_audit.py
new_tests:
- tests/unit/test_ts_hardening_policy_audit.py
non_goals:
- Never store write-scoped Tailscale API keys on the EPYC host or auto-push live tailnet policy changes without operator review.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/stack-lifecycle-program.md: f32621c8d913ae9139db864798997a8aca516172
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_tailscale_a.md: d7e6471bbdf7f41cadad0fdc3a727134aa8ad1f3
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_tailscale_mem_kanban.md: 319b40318ac6f65922601798c75eba4b10379b68
    epyc-orchestrator:src/api/routes/passthrough.py@de44ed29b: 5f4c69c370940f726f5ac927b290013aa567c061
    epyc-orchestrator:src/api/dashboard_cors.py@de44ed29b: bd66e872a08c78fc46bcb0761cce656237287c0c
---
