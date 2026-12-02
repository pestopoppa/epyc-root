---
schema: epyc.brief.v1
id: AKX-LOOM-GFX90A-WITNESS-1
box_text_sha: t:2e1cf255576d6d81
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-root:handoffs/active/briefs/AKX-WAVE64-REDUCE-CODEGEN.md
- epyc-inference-research:scripts/utils/check_hip_kernel_resources.py
approach: 'Use verified host glibc 2.39 (Ubuntu GLIBC 2.39-0ubuntu8.9) to probe Loom driver discovery in an isolated venv
  and emit read-only gfx90a wave64 DPP/ds_swizzle + 8 CDNA2 bf16 MFMA witness HSACO/ISA for comparison against our HIP/TileLang
  reduction kernels (no serving deployment).

  '
acceptance: Isolated-venv probe JSON records exact host glibc/driver enumeration (loom-run --list_drivers), x86:znver5 target
  availability, and side-by-side gfx90a ISA disassembly (s_waitcnt, DPP/ds_swizzle, MFMA contracts) vs AKX-WAVE64-REDUCE-CODEGEN
  with zero GPU serving claims or queue impact.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-root:handoffs/active/briefs/AKX-WAVE64-REDUCE-CODEGEN.md: 3696f2fa00b487290c4cb65228494452c0bfdb07
    epyc-inference-research:scripts/utils/check_hip_kernel_resources.py: 6a1ece3a952f82e5ce1e89804d31753a3e8f78e7
---
