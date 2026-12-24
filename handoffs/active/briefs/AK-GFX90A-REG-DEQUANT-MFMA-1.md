---
schema: epyc.brief.v1
id: AK-GFX90A-REG-DEQUANT-MFMA-1
box_text_sha: t:7b4423b9c268d2da
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/exl3.cu@b50185a54
- epyc-llama:ggml/src/ggml-cuda/mmq.cu@b50185a54
- epyc-root:research/deep-dives/intake-20261224-dec24/w0i.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w1n.md
approach: '1) Eliminate the decode_lds -> LDS -> ds_read weight expansion path in an experimental gfx90a EXL3/MXFP4 kernel
  by decoding directly into VGPRs for FP16 MFMA using bit-parallel FP6-LLM/TC-FPx unpacking. 2) Apply load-time preinterleaving
  for single ds_read_b128 operand feeds and schedule issue-first VALU/MFMA slice overlap via __builtin_amdgcn_sched_group_barrier.
  3) Validate TBO exactness (default rounding + AxCore CPU oracle for any FP16 encoding-domain scale experiment) and capture
  rocprofv3 LDS/VALU/MFMA counters on MI210.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ak_gfx90a_reg_dequant_mfma.py
new_tests:
- tests/test_ak_gfx90a_reg_dequant_mfma.py
non_goals:
- Do not target Hopper FP8 WGMMA or touch frozen v13.1 production binaries; work strictly in an isolated experimental llama.cpp
  worktree.
tier: terra
grounded:
  at: '2026-12-24'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/exl3.cu@b50185a54: 8979d5823159d628a8402054f7434af8dcf3dd0e
    epyc-llama:ggml/src/ggml-cuda/mmq.cu@b50185a54: 06df47741da609324c2f716d75e5ed6788e56355
    epyc-root:research/deep-dives/intake-20261224-dec24/w0i.md: 52e3fab5581ecb3cd7f809e74266d32981367f7f
    epyc-root:research/deep-dives/intake-20261224-dec24/w1n.md: 0450903110cba823afde72d1db4e9ebfa3d7505b
---
