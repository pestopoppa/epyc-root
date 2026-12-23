---
schema: epyc.brief.v1
id: UFH-T3CODE-HARDENING-AND-EVIDENCE-WIRE-1
box_text_sha: t:e0eb09928c2f4510
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-orchestrator:scripts/harness/t3code_opencode_probe.py@ee4e74797
- epyc-orchestrator:src/reviewer/t3code_evidence_boundary.py@ee4e74797
- epyc-orchestrator:src/api/routes/passthrough.py@ee4e74797
- epyc-orchestrator:src/api/routes/openai_compat.py@ee4e74797
- epyc-orchestrator:src/repl_environment/child_lane.py@ee4e74797
- epyc-root:research/deep-dives/intake-20261223-friend-t3-mesh/adversarial_codex_review.md
approach: '1) Fix scripts/harness/t3code_opencode_probe.py: emit x_tool_mode/x_memory/x_session_id in the JSON request body
  (matching src/api/models/openai.py instead of header-only stamping at line 129), enforce --no-connect, refuse --lan/0.0.0.0:3773
  and full-access link scopes, set per-run T3CODE_HOME with 0700 userdata/secrets assertions, record DPoP vs CLI bearer +
  30-day link expiry, pass stdin=subprocess.DEVNULL on CLI spawns, and launch subprocesses inside a bounded cgroup v2 scope
  (reusing child_lane._Cgroup or transient systemd scope with MemoryHigh/MemoryMax, never .slice OOMPolicy). 2) Wire src/reviewer/t3code_evidence_boundary.py
  (AuditRecord + authorize_action, currently imported only by tests) into the probe/runner execution seam so persistence failure
  blocks dispatch fail-closed, and test _enforce_client_session_guard missing-ID 422 + client-mode image 400 (alongside existing
  tests/unit/test_t3code_opencode_probe.py and tests/unit/test_t3code_evidence_boundary.py). 3) Harden src/api/routes/passthrough.py::_require_local
  (line 206) to reject forwarded/proxied requests (X-Forwarded-For, Forwarded, Tailscale-* headers) so a loopback Tailscale
  Serve proxy can never satisfy localhost-only admission for remote callers.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_passthrough_local_proxy_guard.py
new_tests:
- tests/unit/test_passthrough_local_proxy_guard.py
non_goals:
- Do not install Tailscale or start a live T3 daemon on this host, and do not enable K5 full-access multi-node links.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-orchestrator:scripts/harness/t3code_opencode_probe.py@ee4e74797: 490e18bc4f7fa03fa7557d5eb643cb496d3a8562
    epyc-orchestrator:src/reviewer/t3code_evidence_boundary.py@ee4e74797: ffbf086d862c5b8d13b88fbb8d75195a06f281b3
    epyc-orchestrator:src/api/routes/passthrough.py@ee4e74797: 543852a4cf9f6274d37260bc231d985b14536e0c
    epyc-orchestrator:src/api/routes/openai_compat.py@ee4e74797: 03861315103e7219dbe1301164609c5415c75201
    epyc-orchestrator:src/repl_environment/child_lane.py@ee4e74797: 9d406626e20768620c7558ae3a85a1e4e7b529cd
    epyc-root:research/deep-dives/intake-20261223-friend-t3-mesh/adversarial_codex_review.md: 2008a50e4dd768f935713725738539a0b0193c04
---
