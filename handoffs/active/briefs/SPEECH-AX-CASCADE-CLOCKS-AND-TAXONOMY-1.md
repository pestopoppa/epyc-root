---
schema: epyc.brief.v1
id: SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1
box_text_sha: t:3e8b063a38603666
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-orchestrator:src/voice/d5_routing.py@9e51af06e
- epyc-inference-research:scripts/analysis/speech_macos_dryrun_preflight.py@478a77892
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20261223-dec23/w0j.md
approach: '1) Extend the offline macOS dry-run prep (speech_macos_dryrun_preflight.py and D5 routing logger contracts) with
  a proposal-only deterministic accessibility-label/phrase-grammar matcher tested on normal, duplicate-label, stale-tree,
  stop, permission, and protected-action cases. 2) Separate deterministic rule hits from learned model escalations via explicit
  route/decline/ask count denominators so small categories always carry raw counts alongside percentages. 3) Define a single
  JSON stage-clock schema separating cold compilation, cached process load, warm inference, and unchanged-screen cache hits
  across speech-end, tree-walk, rule-match, model prefill, grounding, and acknowledgement timestamps.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_speech_ax_cascade_clocks.py
new_tests:
- tests/unit/test_speech_ax_cascade_clocks.py
non_goals:
- Do not execute live macOS desktop actions, do not require macOS 27/Core AI binaries on EPYC, and do not extrapolate Apple
  Neural Engine timings to MI210/EPYC.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-orchestrator:src/voice/d5_routing.py@9e51af06e: 8c48886d2b8e3825be6899fb054ca74bab1a7cfd
    epyc-inference-research:scripts/analysis/speech_macos_dryrun_preflight.py@478a77892: dd08b39564461d45ac0988b9dd60fde904819de4
    epyc-root:handoffs/active/speech-and-multimodal.md: 2f0b48198261760663ffc895bed8f1777c41d741
    epyc-root:research/deep-dives/intake-20261223-dec23/w0j.md: 0d07d0a7d545c5def33f5ae6836c661fe4ac0c24
---
