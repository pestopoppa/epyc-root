---
schema: epyc.brief.v1
id: HIP-MULTIGPU-RECEIVER-PROMPT-1
box_text_sha: t:96182fd2bf741c0a
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu
- epyc-llama:ggml/src/ggml-cuda/common.cuh
approach: 'Step 1: Collect a rocprofv3 kernel-dispatch and host-API timeline across split prompts (ub=512 and ub=2048) on
  dual MI210 to isolate host submission blocking and repeated graph capture. Step 2: Stop early if combined overhead sits
  below the five percent threshold. Step 3: Otherwise add a bounded shape-keyed graph table with LRU eviction plus capture-safe
  receiver preallocation, guarding memory lifetime across topology switches.

  '
acceptance: rocprofv3 launch-queue/graph-rebuild profile receipt filed; if <5% close DROP; if >=5%, targeted HIP graph prototype
  passes bit-exact parity, bounded-VRAM soak, >=3% warm TTFT gain, and <=2% decode regression.
new_tests:
- Alternating-topology VRAM soak test + bit-exact greedy parity check + paired warm TTFT and decode timing.
non_goals:
- Do not touch frozen v12 fdfabc802 or permit unbounded graph arena growth across alternating batch shapes.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu: 38831eca8b04d9c0dddeb4cac0bc5656c5b4b3cd
    epyc-llama:ggml/src/ggml-cuda/common.cuh: ac1a15c7aa4895e924f939d55cbe1cb821f7e22d
---
