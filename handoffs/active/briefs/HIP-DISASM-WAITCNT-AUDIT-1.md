---
schema: epyc.brief.v1
id: HIP-DISASM-WAITCNT-AUDIT-1
box_text_sha: t:128754fbe8e2ac90
author: intake
written: '2026-12-01'
accepted: owner
where:
- epyc-inference-research:scripts/utils/check_hip_kernel_resources.py
- epyc-inference-research:tests/test_check_hip_kernel_resources.py
approach: 'Add strictly read-only --disasm-audit (gfx90a llvm-objdump s_waitcnt/AGPR/VGPR) and --cpu-mca-audit CLI flags to
  check_hip_kernel_resources.py (no HSACO binary rewriting).

  '
acceptance: epyc-inference-research tests/test_check_hip_kernel_resources.py passes with new disassembly-audit fixtures and
  emits deterministic <10s JSON over C27-r3 builds with zero GPU usage.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-inference-research:scripts/utils/check_hip_kernel_resources.py: b3c3048ba5f4915fccaa377200cb9b7d04d6c411
    epyc-inference-research:tests/test_check_hip_kernel_resources.py: 57ef08bf0d54a68049ca0e3815b119efb82f10fd
---
