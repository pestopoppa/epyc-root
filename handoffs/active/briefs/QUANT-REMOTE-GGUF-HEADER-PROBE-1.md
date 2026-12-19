---
schema: epyc.brief.v1
id: QUANT-REMOTE-GGUF-HEADER-PROBE-1
box_text_sha: t:b79089ef6c32aeff
author: intake
written: '2026-12-19'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
approach: 'Build a small script on gguf-py that fetches only the header via HTTP Range, validates status, Content-Range and
  size caps before parsing, and prints tensor types, quant mix and MTP presence.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_gguf_remote_header_probe.py
new_tests:
- tests/test_gguf_remote_header_probe.py
non_goals:
- Do not adopt gguf_xray.py.
tier: local
grounded:
  at: '2026-12-19'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: bd53483626a6c91dc9d8b441b669fca1dafbe23f
---
