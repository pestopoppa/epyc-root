---
schema: epyc.brief.v1
id: MOBIUS-FLASH-LLAMACPP-PROMOTE-1
box_text_sha: t:a7a43ccc73570373
author: wrap-up
written: '2026-12-29'
accepted: owner
where:
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_mobius_contracts.md
- epyc-root:handoffs/active/routing-program.md
approach: 'Apply archived EIR@6005f8359 patch (or branch from /mnt/raid0/llm/tmp/mobius_llamacpp_cow) onto a clean llama.cpp
  branch off fork/experimental/v14.2.2-consolidated, add explicit --state-tokens/--question-tokens 2-call prefix_bidir mode
  + seq_cp multi-question reuse to tools/mobius-eval/mobius-eval.cpp, expose readout in llama-server, and verify CPU+MI210
  parity <=1e-3.

  '
acceptance: python3 /mnt/raid0/llm/tmp/mobius_parity_verifier.py passes 5/5 argmax with max_abs_prob_diff <= 1e-3 on BF16
  Base+LoRA and CPU+HIP cmake builds exit 0
non_goals:
- Do not mutate /mnt/raid0/llm/kernels/production/ or disturb live :8074 before S1 paired GO verdict and explicit operator
  cutover approval.
tier: luna
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_mobius_contracts.md: e0150a1c667c44f581349cf274cfc3d07469e671
    epyc-root:handoffs/active/routing-program.md: 0d7ea731af2ba352c0e1441a3697a1a7e293cbbb
---
