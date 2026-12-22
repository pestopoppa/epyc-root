---
schema: epyc.brief.v1
id: QUANT-GLIMMER15-RCO-ARM-1
box_text_sha: t:f0cc2c4ac415a6dc
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-inference-research:scripts/validate_model_registry.py
- epyc-root:handoffs/active/model-evaluation-queue.md
- epyc-root:research/deep-dives/intake-20261222-dec22/w0_2_quant_ternary.md
approach: 'Fetch the stock unedited RCO GGUF artifact from AtomicChat/Muse-Glimmer-1.5-30B-GGUF (excluding uncensored intake-4435)
  and confirm tensor allocation uses standard llama.cpp IQ/K block types without custom kernels. Execute it as a paired low-bit
  arm inside the scheduled Glimmer Phase-B window on experimental/v14-glimmer15-20261221@4ad48b4e1, comparing KLD against
  BF16, MI210 DFlash2 throughput, and coding/agentic quality against the official Q4_K baseline.

  '
acceptance: python3 scripts/validate_model_registry.py
non_goals:
- Do not download or benchmark refusal-edited/uncensored weights (intake-4435).
- Do not build custom GSQ kernels or contend with live AutoPilot inference.
tier: luna
grounded:
  at: '2026-12-22'
  blobs:
    epyc-inference-research:scripts/validate_model_registry.py: 26d5d56fd29b598fcb5ece6d739a8c2c580084ea
    epyc-root:handoffs/active/model-evaluation-queue.md: 191ebaac9af0bb02ef31b791cfe345180c7b70b5
    epyc-root:research/deep-dives/intake-20261222-dec22/w0_2_quant_ternary.md: 225b5f10a1039b42ad498d5cb977c1bf4e4ab0b0
---
