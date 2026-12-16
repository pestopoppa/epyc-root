---
schema: epyc.brief.v1
id: DF2-QWEN4-VOCAB-EXPORT-FIX-1
box_text_sha: t:f0ce05af869b5561
author: intake
written: '2026-12-16'
accepted: owner
where:
- epyc-llama:convert_hf_to_gguf.py
approach: 'Port llama.cpp PR #34791 shared BPE vocab writer fix so DFlashModel and qwen4exp draft conversion avoid cross-class
  target_cls.set_vocab(self) zero-arg super() TypeError; verify Qwen4-35B-A3B draft tokenizer GGUF export.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_dflash_vocab_export.py
new_tests:
- tests/test_dflash_vocab_export.py
non_goals:
- Do not alter full target-model weight conversion or touch live serving binaries.
tier: local
grounded:
  at: '2026-12-16'
  blobs:
    epyc-llama:convert_hf_to_gguf.py: c08bee154d664c0ce3ea341dcf2710bcae5807b4
quality_override: intake-stage4-new-box-brief
---
