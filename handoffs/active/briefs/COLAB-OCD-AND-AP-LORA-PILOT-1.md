---
schema: epyc.brief.v1
id: COLAB-OCD-AND-AP-LORA-PILOT-1
box_text_sha: t:39c909663d08d3c6
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_ocd.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_ocd_rhe_papers.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k2_ocd_rhe_ftlc.md
approach: '1) Run a <=1 G4-hour (<=15 CU) Colab notebook executing MIT rerun.py accumulated-ridge masking-only + 10% doc-free
  passes plus a paired Attention-Patching arm (weight-only vs affine) on Qwen3-4B-Instruct over a 3-4K-token orchestrator
  prompt.

  2) Evaluate cross-section confusion and covered-versus-uncovered query splits on >=300 held-out orchestrator queries, exporting
  rank-{64,128,256} GGUF LoRAs with intercept folding.

  3) Run local MI210 and Cool-48T llama-server A/B against cached prefixes at concurrency 1, 4, and 16 with calibration break-even
  accounting, promoting only if quality and latency/KV thresholds pass.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_ocd_ap_lora_pilot.py
new_tests:
- tests/test_colab_ocd_ap_lora_pilot.py
non_goals:
- Hard cap at 1 G4-hour (<=15 CU); do not implement online FlashAttention recording hooks unless M3 triggers.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 9471cb5ffd93c1fb3f5dede002624b14597c5ae0
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_ocd.md: de722d55f46da1c52fbcf55c75584270c12d1372
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_ocd_rhe_papers.md: 44c731c42f2d0a0606ae4fc3f8f8f6e8ebd53c9d
    epyc-root:research/deep-dives/intake-20261228-dec28/k2_ocd_rhe_ftlc.md: 89692a846393adc074b3376e2e20668a6c428500
---
