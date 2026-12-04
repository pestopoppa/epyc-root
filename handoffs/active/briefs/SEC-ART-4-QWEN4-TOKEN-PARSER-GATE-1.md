---
schema: epyc.brief.v1
id: SEC-ART-4-QWEN4-TOKEN-PARSER-GATE-1
box_text_sha: t:eaafea9452c2b78b
author: intake
written: '2026-12-04'
accepted: owner
where:
- epyc-root:scripts/utils/gguf_security_gate.py
- epyc-root:tests/
- epyc-orchestrator:src/
approach: 'Port the five hazards from encoding_qwen4.py/tokenization_qwen4.py into deterministic fixtures, add template-rule
  detectors to gguf_security_gate.py, and wire the sanitized template SHA into the SEC-ART-4 pin with a one-byte-mutation
  refusal test.

  '
acceptance: 'Verified: Six Qwen4 tokenizer/parser/template fixtures pass, gguf_security_gate.py flags the unsanitized compat
  template with a failing verdict, and a one-byte-modified Qwen4 template copy is refused by the SEC-ART-4 pin test.'
non_goals: []
tier: local
grounded:
  at: '2026-12-04'
  blobs:
    epyc-root:scripts/utils/gguf_security_gate.py: ffe22d96932ca0c857c20de6e472fe9842c745bf
    epyc-root:tests/: tree:4777b9d96ade94bddb56a07ba897d67e275c06f9
    epyc-orchestrator:src/: tree:557959dae930a34450a7c10ab6d8dbab8f53f66c
---
