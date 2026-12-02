---
schema: epyc.brief.v1
id: QUANT-SHEXP-MTP-AB-1
box_text_sha: t:b832595a8f34b55b
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-llama:src/llama-quant.cpp
- epyc-inference-research:scripts/benchmark/quant_loopchk.py
approach: 'Wait for GGUF-RECIPE-REFTRACES and P8''s gguf-dump verification; if stock quantize down-quantizes shexp or nextn/mtp
  below Q8_0, quantize one targeted --tensor-type override variant and score P-KLD-1 + QUANT-LOOPCHK-1 against Q8_0 on frozen
  held-out traces.

  '
acceptance: Paired P-KLD-1 + QUANT-LOOPCHK-1 JSON compares stock vs shexp/nextn-protected IQ4_XS and Q4_K_M against Q8_0 reference
  (reporting size delta MiB, KLD delta, and accuracy/loop metrics) with clear adopt (KLD improvement >=10% at <=2% size tax)
  or stop-on-futility verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-llama:src/llama-quant.cpp: 720c90769fd74723f88f41749d0ce12ae155a98a
    epyc-inference-research:scripts/benchmark/quant_loopchk.py: e4cccf0040bc3566b248a3ab256467c00a51e608
---
