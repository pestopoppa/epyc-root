---
schema: epyc.brief.v1
id: UFH-CUA-BOUNDED-EVENTS-AND-GUARDS-1
box_text_sha: t:20bee51f43042e82
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_harness_lmms.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_harness_table_ftlc.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_lispm.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_lispm_pix_mem.md
- epyc-orchestrator:src/cua/linux_sandbox_harness.py@de44ed29b
approach: '1) Wrap desktop action steps in a bounded execution envelope emitting typed completion, predicate, timeout, scope,
  guard, stall, and rejection events while continuing to re-raise fail-closed forbidden-tool and stale-screen exceptions.

  2) Implement a pure sub-20ms per-tick reactive guard registry (stuck-screen and unexpected-dialog triggers) plus event-escalation
  handlers over synthetic AT-SPI trees.

  3) Add clean-room staged-proposal and effect-scope trace tests verifying unchanged apply, drift conflict refusal, and discard
  without pre-approval mutation, keeping all 12 existing sandbox tests green.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ufh_linux_cua_sandbox.py tests/unit/test_ufh_cua_bounded_events_guards.py
new_tests:
- tests/unit/test_ufh_linux_cua_sandbox.py
- tests/unit/test_ufh_cua_bounded_events_guards.py
non_goals:
- Zero code import from AGPL-3.0 LispMachineLab repos (D1 firewall) and never relax FORBIDDEN_TOOL_NAMES (D4).
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 9bc83ff54a4a7b396e640c601724277044aec114
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_harness_lmms.md: 9cdaf9c4c2056671d253879470b84a0754ef069e
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_harness_table_ftlc.md: c96d1238dc67fd5fe7cd2f9562d109b3a0760f59
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_lispm.md: b2123c4508585290974c7225a2c270c29330408d
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_lispm_pix_mem.md: 598d390641329a1112348d52e1fe199e71ef7746
    epyc-orchestrator:src/cua/linux_sandbox_harness.py@de44ed29b: 8f3758a3ddd7b7dc0c5f11f681779783609fe65c
---
