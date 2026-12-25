---
schema: epyc.brief.v1
id: COLAB-DS41F-1214-DFLASH2-DRAFTER-1
box_text_sha: t:e5a87c4694c4aa92
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-llama:src/llama-context.cpp@3be46ad2a
- epyc-llama:src/models/deepseek4.cpp@3be46ad2a
- epyc-llama:src/models/dflash.cpp@3be46ad2a
- epyc-inference-research:scripts/colab_prep/df2_colab_trainer.py@478a77892
- epyc-root:handoffs/active/colab-training-program.md
approach: '1) Stage 1 (Beelzebub offline capture): instrument DS41F-1214-AD-MXFP4 on real coding, agentic, and T4 prompts
  to dump 5K-20K trajectories of tapped target_layer_ids hidden states, target token IDs, and frozen 1214 token_embd/output
  tensors into compact Drive-ready .safetensors shards (verified against DSpark-1017 header and v14@3be46ad2a deepseek4.cpp/llama-context.cpp
  contracts). 2) Stage 2 (Colab 1x G4 Blackwell 96 GB, ~15-45 CU / 1-3h): train a 5-layer dense ~0.6-1.0B LLM_ARCH_DFLASH
  drafter via df2_colab_trainer.py over the frozen 1214 embedding/lm_head with Drive checkpointing, quantize/export to Q8_0
  GGUF (~2.0-2.8 GiB, strictly <=3.5 GiB), verify exact forward-pass logit parity against PyTorch, and cleanly terminate the
  Colab runtime back to 0 CU/hr. 3) Stage 3 (Beelzebub MI210 + Cool-48T Nodes 2+3 co-resident verify): load the exported drafter
  inside DS41F-CORESIDENT-50G-HYBRID-48T-1 alongside Qwen3.8-27B + DF2 + all 5/40 DS41F GPU MoE layers (confirming 0 MoE layers
  evicted and DF2-COMPACT-VOCAB-SUBHEAD-1 active), validate 100% greedy parity, and run paired np=1 and np=4 ABBA targeting
  >= +20% over the 18.3 t/s CED baseline with zero regression on co-resident Qwen4/LFM2.5/Q38-27B.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ds41f_1214_dflash2_drafter.py
new_tests:
- tests/test_ds41f_1214_dflash2_drafter.py
non_goals:
- Do not use a 128-expert MoE drafter (DSpark-1017 9.4 GiB evicts 2 target GPU MoE layers and restricts to -np 1) or reuse
  1017 token_embd/output weights.
- Do not exceed <=3.5 GiB drafter VRAM or evict any of DS41F-1214's 5/40 GPU MoE layers on GPU 1.
tier: terra
grounded:
  at: '2026-12-25'
  blobs:
    epyc-llama:src/llama-context.cpp@3be46ad2a: a93989ecb17be4d2edc26cfa20096b2d6c17c08e
    epyc-llama:src/models/deepseek4.cpp@3be46ad2a: e0cec752a0884b0a305fd38f0728e1264572e821
    epyc-llama:src/models/dflash.cpp@3be46ad2a: 5211fb5fe3b5c64da011da29defbff880ffda19b
    epyc-inference-research:scripts/colab_prep/df2_colab_trainer.py@478a77892: af85a6a7e90fc5acb2dd93fbb4f7698734bfb0af
    epyc-root:handoffs/active/colab-training-program.md: 1c669085cb4efd5182132695f68a93144c7385dc
---
