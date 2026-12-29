---
schema: epyc.brief.v1
id: V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1
box_text_sha: t:555dcaea8903cf98
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_patent_sleek.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_playbook_basalt_sleek.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_tundra_v020.md
- epyc-inference-research:scripts/benchmark/v12_moe_mmq_mi210.py@520484fcb
approach: '1) Create a scratch HIP branch leaving production binaries untouched; halve the value-dimension threadblock tile
  in the recurrent linear-attention kernel to increase compute-unit occupancy while inspecting compiler ISA reports for register-count
  caps, and sweep small-batch quantized matmul dispatch thresholds.

  2) Measure real device memory consumption across half-precision, 8-bit, and 4-bit cache storage modes at long context lengths
  and concurrency slots, alongside asymmetric projection dispatch paths across GPU and host backends.

  3) Execute repeated baseline stability checks, bit-exact numerical verifiers, and dtype-tagged snapshot reload assertions
  before emitting a promotion or drop decision receipt.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_v142_sleek_gdn_tile_tundra_kv.py
new_tests:
- tests/test_v142_sleek_gdn_tile_tundra_kv.py
non_goals:
- Never mutate sealed v14.2.1 binaries or relax VGPR<=64 / 0-bit parity gates.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 2a7b84ec9725cd34c9e15d21f46ef5424571e8ed
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_patent_sleek.md: 1a5ed21b4ad5c0b3a7688d863eba30dce4ad2670
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_playbook_basalt_sleek.md: 1979291860acb0081d74aff7bab8ce881dda35d8
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_tundra_v020.md: a6b81568cd93464c4e2d93e70e1e3fc2d146d8cc
    epyc-inference-research:scripts/benchmark/v12_moe_mmq_mi210.py@520484fcb: 3818f628cbe3b363c5e19102fed720a640fef138
---
