---
schema: epyc.brief.v1
id: EVAL-MISTRAL5-NANO-FRONTDOOR-3WAY-1
box_text_sha: t:712779ce8ecafd08
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-root:handoffs/active/model-evaluation-queue.md
- epyc-root:handoffs/active/eval-tower-program.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0i.md
approach: '1) Run matched low-effort frontdoor prompts across Mistral-5-Nano MXFP4, Muse Glimmer 1.5, and Qwen4-35B-A3B under
  locked temperature, top-p, and tool-schema settings, recording TTFT, decode tok/s, VRAM footprint, and accuracy. 2) Extend
  the scorecard aggregator to separate pass@1 from pass@3 and split non-passing outcomes cleanly into refusal, invalid-tool-call,
  and task-failed denominators. 3) Emit a single decision receipt comparing frontdoor cost/quality parity post-v14 promotion.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_mistral5_nano_frontdoor_3way.py
new_tests:
- tests/test_mistral5_nano_frontdoor_3way.py
non_goals:
- Do not hold S0 v14 production promotion for this post-v14 evaluation.
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-root:handoffs/active/model-evaluation-queue.md: 65b35ef6bd8eed3fbfa13a3842e35057df235760
    epyc-root:handoffs/active/eval-tower-program.md: 10ae5db35c6aceb86e197e5ffbafae5d9cadef79
    epyc-root:research/deep-dives/intake-20261225-dec25/w0i.md: 4b64783ff748fe0bd01cbefcf1948f4e65e54c37
---
