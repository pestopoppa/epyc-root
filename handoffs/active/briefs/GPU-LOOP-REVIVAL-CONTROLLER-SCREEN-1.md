---
schema: epyc.brief.v1
id: GPU-LOOP-REVIVAL-CONTROLLER-SCREEN-1
box_text_sha: t:b73ec2e821fe9b71
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/model-evaluation-queue.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_loop1a.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_loop2a.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_loop2b.md
approach: '1) Assemble a double-precision numerical canary suite checking recurrence depth invariance and per-iteration KL
  divergence profiles before touching GPU hardware.

  2) Benchmark zero-shot early-exit heuristics (output entropy, top-k margin, repeated prediction lock-in) plus lightweight
  scalar layer-gain tuning and linear batch-time scaling fits on MI210.

  3) Record wall-clock speedup versus accuracy trade-offs against the existing sixty-percent compute target with one-standard-error
  statistical gating.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_gpu_loop_revival_controller.py
new_tests:
- tests/test_gpu_loop_revival_controller.py
non_goals:
- Do not train post-hoc Ouro-style frozen-trajectory exit gates (empirically declined in D5).
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/model-evaluation-queue.md: ef173c26726759240d3be087b86068fd7653b10f
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_loop1a.md: bd4780ce0217de2d4208cc22079330569baf07c3
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_loop2a.md: c7fda0a0bddf8d8585c2bf95824176b4b2433a29
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_loop2b.md: 45b07c8253035d0a0b3246892c714679326b0cda
---
