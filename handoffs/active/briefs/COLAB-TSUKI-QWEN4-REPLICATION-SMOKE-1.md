---
schema: epyc.brief.v1
id: COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1
box_text_sha: t:26b0699d7bce58df
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-inference-research:scripts/benchmark
approach: 'Step 1: Build an isolated Colab-prep package (in epyc-inference-research origin/main scripts/colab_prep/) running
  Tsuki strictly inside an ephemeral Colab VM (loopback-only proxy, never exposed on 0.0.0.0) capped at 2-3 G4-h with G1-G6
  OPSD collapse/jailbreak monitors and >=2 seeds on external held-out tasks. Step 2: Export the 80-tensor BF16 delta, merge
  offline into Qwen4-35B-A3B, and produce two GGUFs: pure Q4_K_M and mixed Q4_K_M experts with Q8_0 on only those 80 dense
  overlay projections. Step 3: Validate KLD and held-out accuracy locally on MI210.

  '
acceptance: Isolated Colab prep package + smoke receipt (~2-3 G4-h) reporting multi-seed held-out delta, G1-G6 OPSD/jailbreak/length
  checks, and local MI210 KLD/eval parity of pure Q4_K_M vs mixed Q4_K_M+80-dense-Q8_0 merged GGUF.
new_tests:
- Colab-prep unit tests + throwaway-VM smoke receipt + local MI210 pure-Q4_K_M vs 80-dense-Q8_0 KLD/eval receipt.
non_goals:
- Never run Tsuki's unauthenticated proxy on the EPYC host, do not lift the LoRA-GRPO RL block, and do not exceed 3 G4-h.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 5718f7f93a85adf290820d55b429363ba6e8ab10
    epyc-inference-research:scripts/benchmark: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
---
