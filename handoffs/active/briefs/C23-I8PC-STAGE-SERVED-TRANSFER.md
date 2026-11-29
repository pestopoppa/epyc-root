---
schema: epyc.brief.v1
id: C23-I8PC-STAGE-SERVED-TRANSFER
box_text_sha: t:9953fc571826b26e
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:handoffs/active/rocm-kernel-authoring.md
- epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu::ggml_cuda_mul_mat_cublas_impl
approach: 'Use default-OFF direct packed-I8PC conversion on provisional5b1, preserve actual GEMM and original graph policy,
  require registered graph replay plus N2048 and strict parent/ON/OFF Q256 streams, then the fixed six reversed OFF/ON pairs
  and incumbent A/A envelope. Record each feature fold only after supported transfer.

  '
acceptance: python3 /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/stage-served-controller-20261129-r5/row_job.py
  --complete
non_goals:
- No production promotion, reboot, kernel search, unrelated native run or 20-percent keep floor.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:handoffs/active/rocm-kernel-authoring.md: aabf80ff309fdbb760f353503e345fe1360d7894
    epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu: fe4652125893551b139328a54d4b243ccaba3bf2
---
