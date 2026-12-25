---
schema: epyc.brief.v1
id: MODEL-QWEN4-THINKINGLESS-AND-THINKINGCAP-1
box_text_sha: t:c9abcb655541df8e
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-llama:src/models/qwen4exp.cpp@b50185a54
- epyc-root:handoffs/active/model-evaluation-queue.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0j.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w2c.md
approach: '1) Fetch the 72 KB thinkingless_lora.gguf adapter and ThinkingCap-Qwen4-35B-A3B-GGUF Q4_K_M weights to /mnt/raid0/llm/cache
  and confirm build_lora_mm loads cleanly on MI210 with zero throughput penalty. 2) Run matched deterministic holdout evaluation
  across T2/T3/T4 reasoning and coding prompts comparing base Qwen4, base + thinking-budget clamp, Thinkingless (--lora-scaled
  :1.0 and :2.0), and ThinkingCap Q4_K_M. 3) Record token counts, accuracy deltas, KLD/output sanity, and decode tok/s in
  a structured JSON receipt.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_qwen4_thinkingless_thinkingcap.py
new_tests:
- tests/test_qwen4_thinkingless_thinkingcap.py
non_goals:
- Do not run Thinkingless on CPU with GGML_FUSED_DECODE_ON=1 or alter live production :8070 flags before holdout passes.
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-llama:src/models/qwen4exp.cpp@b50185a54: 501fc2aa34c72f3f83449d5ecad5ec057164608a
    epyc-root:handoffs/active/model-evaluation-queue.md: 5c6d8889d2022c4175142eb1d88c80588dd7a256
    epyc-root:research/deep-dives/intake-20261225-dec25/w0j.md: 9880f5d96182917b8ceb5c01af793d43cbc23115
    epyc-root:research/deep-dives/intake-20261225-dec25/w2c.md: 3df9088768e3bbd2bf20245d591f63fb296434ca
---
