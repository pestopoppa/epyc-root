---
schema: epyc.brief.v1
id: INK2-NVFP4-PI-DSPARK-EVAL-1
box_text_sha: t:5fd19f25a233af75
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/mmvq.cu
- epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c
- epyc-root:handoffs/active/model-evaluation-queue.md
approach: 'Check actual gfx90a and Zen 5 AVX-512 throughput of existing ggml NVFP4 kernels (17.6 GB vs 27.8 GB at equal KLD!)
  with explicit 48-layer per-pass looped KV sizing, then test the pre-merged Q8_0 pi-adapter (~28 GB, avoiding ~20% runtime
  --lora overhead) vs F16 LoRA and measure intuit vs bundled DSpark alpha before running the bounded efficiency-under-budget
  A/B (never assuming vLLM''s +12.7 pp 1h gain transfers).

  '
acceptance: Paired MI210 + Zen 5 E22 JSON records (a) NVFP4 vs Q8_0 tok/s, VRAM/RAM footprint with 48-layer looped KV budget
  verified, and KLD parity; (b) base vs merged-Q8_0 vs F16-LoRA decode/prefill tok/s and DSpark alpha; and (c) bounded terminal-task
  pass@budget, timeout, tool-call, and token deltas (complete denominator; stop-on-futility if DSpark alpha drops >15% or
  merged Q8_0 fails to cut tool calls >=15% on both-solved tasks).
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/mmvq.cu: 77f711be4fd5b88e514d3f4ecfb3c91e9346164f
    epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c: 15fbf5251e4c2580ff07e8837a2015bda3fb71d9
    epyc-root:handoffs/active/model-evaluation-queue.md: 6e6711665a69dec3694e3499af99f237e2fe5234
---
