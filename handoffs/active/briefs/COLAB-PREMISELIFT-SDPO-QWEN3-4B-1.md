---
schema: epyc.brief.v1
id: COLAB-PREMISELIFT-SDPO-QWEN3-4B-1
box_text_sha: t:88f966d8a1db0275
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_stopharm_premiselift.md
approach: '1) Configure a single-GPU Colab ablation on frozen Qwen3-4B-Thinking with uniform rank-16 adapters, P12 four-stage
  decontamination, and a 20/10 resume smoke gate comparing our incumbent SDPO lambda-1 objective against SDPO augmented with
  sign-symmetric frozen-reference edited-prompt token credit.

  2) Include random-reward null and meaning-preserving versus conflict-premise control arms to isolate genuine causal premise
  sensitivity from generic gradient noise within a four-to-eight GPU-hour cap.

  3) Score Pass@1, Pass@8, perturbed-premise accuracy, and prior-role instruction/tool retention guards, exporting checksummed
  GGUF adapters for post-soak local parity checks.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_premiselift_sdpo_qwen3_4b.py
new_tests:
- tests/test_colab_premiselift_sdpo_qwen3_4b.py
non_goals:
- Off-host Colab S4 ablation only; strictly uniform r=16 LoRA; zero Gemma.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: a3b7043ea374455357286fc6ecb91123dd1e72a5
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_stopharm_premiselift.md: a830043b044cffe25e875d774da60ef4b38c2e5f
---
