---
schema: epyc.brief.v1
id: HIP-MMVQ-MMQ-GFX90A-CROSSOVER-1
box_text_sha: t:f20fa1f251734353
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/mmvq.cu::ggml_cuda_should_use_mmvq
approach: 'Add an env-only forced-route switch (not shipped), sweep both kernels at the real 27B and Qwen4 verify shapes,
  and record whether MMVQ on CDNA2 drops to one warp per row at widths 5..8. The fork already routes ne11>=5 to MMQ for some
  types (EXL3-LB1b in C23), so the question is the per-type cut, not whether to route. A flip changes the activation quantizer,
  so each flipped route re-runs KLD. A measured gfx90a table is the evidence an upstream CDNA2 line would need (INF-88).

  '
acceptance: 'a JSON receipt holds forced-MMVQ and forced-MMQ timings for 3 types x 7 widths (>=5 ABA repeats, rocm-smi clock
  and power echo, test-backend-ops MUL_MAT pass on both routes), the end-to-end np=4/np=8 verify tok/s for each flipped route,
  and the KLD of each flipped route against the unflipped one, with one verdict per type: flip at width N, keep, or no difference
  above 2x spread. Stop rule: model Qwen3.8-27B Q8_0 and UD-Q4_K_M, Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 and
  upstream >= fda623ac · metric per-kernel time (lower) and verify tok/s (higher) · question: at which width does MMQ beat
  MMVQ per type on gfx90a · effect vs error: upstream reports +25 to +39% on gfx906 at widths 6..8; act only on >= +3% and
  > 2x run spread · checkpoints: after Q8_0, after IQ4_XS, after Q4_K · stop on answer: a type whose two routes differ by
  < 2x spread at every width is closed as no-change · futility: stop the end-to-end leg if no type flips in the kernel sweep'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/mmvq.cu: 9160b9fd3c7fe13fab930a85ffe987de9db5bc7a
---
