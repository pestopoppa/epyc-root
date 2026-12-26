---
schema: epyc.brief.v1
id: UFH-LINUX-CUA-SANDBOX-HARNESS-1
box_text_sha: t:ef3798ca47af76c3
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-orchestrator:src/reviewer/t3code_evidence_boundary.py@64cabac49
- epyc-orchestrator:src/mcp_client.py@64cabac49
- epyc-root:research/deep-dives/intake-20261226-dec26/k3_loop_cua.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k4_cua_ws.md
approach: '1) Wrap an accessibility-tree Linux desktop MCP controller inside ephemeral isolated display and D-Bus namespaces,
  stripping arbitrary command execution and plaintext transport endpoints.

  2) Bind operator confirmations to monotonic frame hashes so stale approvals abort automatically, stream multi-step UI operations
  with immediate abort on mismatch, and support resilient session reconnects with compact action telemetry.

  3) Wire local document extraction with strict fail-closed challenge refusal and zero third-party solver hooks.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ufh_linux_cua_sandbox.py
new_tests:
- tests/unit/test_ufh_linux_cua_sandbox.py
non_goals:
- Permanently prohibit Skypro concealment drivers (D2), 2captcha/CAPTCHA-solving (D3), and unencrypted MCP/shell exposure.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 149bbc97c7a7a89c7694139cff6b325fd66bafa5
    epyc-orchestrator:src/reviewer/t3code_evidence_boundary.py@64cabac49: ffbf086d862c5b8d13b88fbb8d75195a06f281b3
    epyc-orchestrator:src/mcp_client.py@64cabac49: 173c2bec6026a94c7e49ae99874954366894aba8
    epyc-root:research/deep-dives/intake-20261226-dec26/k3_loop_cua.md: dc79e8a09cd6580c11039acdbd3d0f81872e5f96
    epyc-root:research/deep-dives/intake-20261226-dec26/k4_cua_ws.md: dc65de5def640edb52b77520c6c0b91abcb3f9a8
---
