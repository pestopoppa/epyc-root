---
schema: epyc.brief.v1
id: CPU-IQ2-VNNI-CODEGEN-SCREEN-1
box_text_sha: t:bfe286bb75d06b4e
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c
approach: 'Compile the existing low-bit x86 dot routines with objdump inspection under Linux GCC/Clang to verify whether broadcast
  instructions already fold memory operands before running prefill timing.

  '
acceptance: Disassembly confirms whether Linux GCC/Clang already emits memory-source vpbroadcastd and paired Zen 5 pp512 ABBA
  files GO (>=3%, bit-exact) or DROP verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c: 5a9ca24a4d6b34e996ea3ebac2e4dfc9a7f5d4cc
---
