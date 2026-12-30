---
schema: epyc.brief.v1
id: MM-MINICPMO55-LLAMACPP-OMNI-MI210-SMOKE-1
box_text_sha: t:af9a1a30e5698d34
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_minicpm.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_minicpm_les_duflex.md
approach: '1) Build MIT tc-mb/llama.cpp-omni in an isolated directory with GGML_HIP=ON (gfx90a) and Zen 5 AVX-512 CPU flags,
  recording compiler/ROCm versions and binary hashes.

  2) Load Apache-2.0 openbmb/MiniCPM-o-5_5 GGUF (Q8_0/Q4_K_M plus F16 audio, vision, TTS, and Token2Wav sidecars) on an idle
  MI210 window and run bounded FcDuplex 1 s unit sessions and tool-calling sanity prompts.

  3) Measure VRAM footprint, 1 s streaming prefill/spoken latency, and basic OCR/vision sanity against our live :9000->LLM->:9002
  cascade and :8086/:9003 to file a GO/HOLD receipt for M3.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_mm_minicpmo55_llamacpp_omni_smoke.py
new_tests:
- tests/test_mm_minicpmo55_llamacpp_omni_smoke.py
non_goals:
- Isolated smoke binary only; never merge into or perturb live production servers or E24 AutoPilot.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: 0f083d31bead677ff6d28414ff6c7e5bfd88ea33
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_minicpm.md: 27b636e66c18801ea55527690044f7a9d7dcbb3f
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_minicpm_les_duflex.md: e98722d35c304d62532dd3e7fc6720b45e645ef6
---
