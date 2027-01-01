---
schema: epyc.brief.v1
id: KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1
box_text_sha: t:f734cb191e2da9be
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_tundra_frost_release.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_tundra_v031_mf.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_tundra_v031_docs.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w2_llamacpp_paging_cpu.md
approach: '1) Spin up a clean experimental llama.cpp branch off our pinned baseline and implement binary GGUF readers plus
  codebook decoders for both quantized tensor formats (types 160 and 161), loading 128-element weight blocks into local data
  share so matrix-core K32 INT8 multiply-accumulate instructions execute under a 64-register ceiling with zero spills on CDNA2
  and wide vector integer dot products on Zen 5.

  2) Build a layer-ranked resident expert cache backed by a device-side lookup table that resolves evicted experts directly
  from pinned NUMA-local host slabs via zero-copy pointers, verifying identical greedy generation when speculative draft verification
  runs under partial residency.

  3) Validate isolated CPU affinity splits across concurrent local server processes plus continuous adapter scaling across
  routed experts, scoring fidelity with our existing tail-metric CLI against baseline four-bit quants.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_krn_frost_gfx90a_zen5_overflow.py
new_tests:
- tests/test_krn_frost_gfx90a_zen5_overflow.py
non_goals:
- Never modify sealed production GPU binaries or redistribute AGPL reference materials.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 51b5bf98ddb2eab626d523419970bf7b271870a6
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_tundra_frost_release.md: c1eaa071051bb6e107cc496663a7d1a53c1cb2ba
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_tundra_v031_mf.md: 3f150458f7a6c3968e9a2d688663829b4b24fe5e
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_tundra_v031_docs.md: 4bec4f9e50ebd53399358c3058f3ec863ccd2979
    epyc-root:research/deep-dives/intake-20270101-jan01/w2_llamacpp_paging_cpu.md: dfe59215c0f30f57ec889174017fb4fb8010dd37
---
