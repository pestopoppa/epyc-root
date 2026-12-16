---
schema: epyc.brief.v1
id: AKX-GFX90A-HAZARD-AND-RECEIPT-GATE-1
box_text_sha: t:0770f62e7188fe61
author: intake
written: '2026-12-16'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
approach: 'Extend read-only disassembly gate with advisory CDNA2 gfx90a CFG hazard checks grounded in LLVM GCNHazardRecognizer.cpp
  (MFMA/DGEMM wait states, 5-state VALU->SGPR->VMEM, gfx90a DGEMM->VMEM 2-state bug), add offline negative ISA fixtures, and
  add MEAKO structured fields to bounded manual kernel receipts.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_gfx90a_hazard_gate.py
new_tests:
- tests/test_gfx90a_hazard_gate.py
non_goals:
- Keep MegaVerify-HIP separate and keep the retired AutoKernel autonomous loop hard-held.
tier: local
grounded:
  at: '2026-12-16'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: 1a481c13ce9cd984a276997d1597f36be961dd8d
quality_override: intake-stage4-new-box-brief
---
