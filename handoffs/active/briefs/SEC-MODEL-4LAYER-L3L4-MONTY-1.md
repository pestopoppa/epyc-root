---
schema: epyc.brief.v1
id: SEC-MODEL-4LAYER-L3L4-MONTY-1
box_text_sha: t:119502e38d3ef91e
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-orchestrator:src/features.py@64cabac49
- epyc-orchestrator:src/repl_environment/monty_adapter.py@64cabac49
- epyc-orchestrator:src/security/tool_output_envelope.py@64cabac49
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_sec2.md
approach: '1) Expand pre-execution command screening to block destructive interpreter one-liners, profile-script tampering,
  subshell HTTP exfiltration, and socket shells while logging anomalous thought-stream tool invocations.

  2) Lock down sandboxed process environments by blocking outbound traffic by default, stripping secret dot-files, and mounting
  shell init files immutable.

  3) Flip the Monty sandbox feature toggle to enabled by default with hard failure on init errors, verifying full compatibility
  across existing execution tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_sec_l3l4_monty_confinement.py
new_tests:
- tests/unit/test_sec_l3l4_monty_confinement.py
non_goals:
- Do not weaken existing fail-closed sandbox checks or introduce silent fallback to unrestricted exec() when monty_repl errors.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 149bbc97c7a7a89c7694139cff6b325fd66bafa5
    epyc-orchestrator:src/features.py@64cabac49: 6deb6e1f1bbdcc1eac049034d3f05a2f7f11199d
    epyc-orchestrator:src/repl_environment/monty_adapter.py@64cabac49: 3dad1144169f38b336d29a7f1fa1bb0ecaa419d1
    epyc-orchestrator:src/security/tool_output_envelope.py@64cabac49: 03f284a5584b36b8e6db8be5a6f3957f29c2475c
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_sec2.md: 7b543bbe22af7c5f6d2ed00b31585c8a69e8b6e4
---
