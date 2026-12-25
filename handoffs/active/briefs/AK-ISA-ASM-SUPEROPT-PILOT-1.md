---
schema: epyc.brief.v1
id: AK-ISA-ASM-SUPEROPT-PILOT-1
box_text_sha: t:cee68f5400271f00
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-inference-research:scripts/analysis/gfx90a_hazard_gate.py@478a77892
- epyc-llama:ggml/src/ggml-cuda/exl3.cu@b50185a54
- epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c@b50185a54
- epyc-root:docs/guides/kernel-performance-runbook.md
approach: '1) Select 1-2 highest-share integer/bit-unpack/dequant hot inner loops (from IQ4_XS, Q1_0, EXL3, or FITQ2) with
  explicit input alignment, stride, aliasing, and register contracts after AK-NOCOMPILER-CERT-AND-FP64-ORACLE-1 lands. 2)
  Run a bounded untrusted-search / trusted-replay loop proposing clean-room inline __asm__ instruction schedules for Zen 5
  AVX-512 and gfx90a CDNA2, rejecting any candidate failing bit-exact/SMT + exhaustive 65,536-pattern equivalence, gfx90a_hazard_gate
  0-spill/0-MFMA-hazard checks, FP64-oracle eager-error ceiling, or NaN-prefill/canary OOB tests. 3) Benchmark surviving verified
  inner loops in an isolated worktree via thermally gated paired ABBA (Cool-48T Nodes 2+3 or MI210) with rocprofv3/perf counter
  attribution and emit a GO/NO_GO promotion receipt.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ak_isa_asm_superopt_pilot.py
new_tests:
- tests/test_ak_isa_asm_superopt_pilot.py
non_goals:
- Strict zero code or derivative reuse from MITNC-1.0 alesha-pro/llm.asm (intake-3057, K3).
- Do not release the op-ak-hold autonomous loop daemon or block S0 v14 promotion (bounded post-v14 pilot).
tier: terra
grounded:
  at: '2026-12-25'
  blobs:
    epyc-inference-research:scripts/analysis/gfx90a_hazard_gate.py@478a77892: 5f34f47b2d70fdae6ca83dd8903806e9966469e1
    epyc-llama:ggml/src/ggml-cuda/exl3.cu@b50185a54: 8979d5823159d628a8402054f7434af8dcf3dd0e
    epyc-llama:ggml/src/ggml-cpu/arch/x86/quants.c@b50185a54: 5a9ca24a4d6b34e996ea3ebac2e4dfc9a7f5d4cc
    epyc-root:docs/guides/kernel-performance-runbook.md: e4109a1d3eead787fe2b085aeef9b914cfb8bc75
---
