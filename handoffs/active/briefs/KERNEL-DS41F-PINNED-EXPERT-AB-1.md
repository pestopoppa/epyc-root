---
schema: epyc.brief.v1
id: KERNEL-DS41F-PINNED-EXPERT-AB-1
box_text_sha: t:ac5a945ed605cb25
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu@b50185a54
- epyc-llama:src/models/deepseek41.cpp@b50185a54
- epyc-root:research/deep-dives/intake-20261225-dec25/w0a.md
approach: '1) Audit current DS41F hybrid host-buffer allocation under GGML_CUDA_NO_PINNED=1 versus hipHostRegister/pinned
  host pools and verify expert-slice transfer sizes relative to ROCm''s 4 MiB SDMA crossover. 2) Run a controlled ABBA sweep
  on 48T Nodes 2+3 + 2x MI210 comparing unpinned baseline against selectively pinned >=4 MiB expert buffers and full-pinned
  host experts across pp512, pp4096, and tg128. 3) Capture NPS4 numastat locality, hipMemcpyAsync wall time, and deterministic
  greedy parity to decide whether to update the DS41F launch recipe.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ds41f_pinned_expert_ab.py
new_tests:
- tests/test_ds41f_pinned_expert_ab.py
non_goals:
- Do not exceed 48T CPU threads or port Strata's sm_80 PTX/CUDA-only split-K kernels.
tier: terra
grounded:
  at: '2026-12-25'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu@b50185a54: 321500217a3ca055c257fac3e87ff91a6182d198
    epyc-llama:src/models/deepseek41.cpp@b50185a54: 07b1f1d61f59ba1288b5c0ed990c2690520bbba1
    epyc-root:research/deep-dives/intake-20261225-dec25/w0a.md: d7624ab137b3a73f12a5ed7901e50f9a1fb597d1
---
