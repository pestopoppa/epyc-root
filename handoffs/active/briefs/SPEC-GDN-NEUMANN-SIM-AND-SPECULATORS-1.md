---
schema: epyc.brief.v1
id: SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1
box_text_sha: t:60ffca6ee082fe8f
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu@b50185a54
- epyc-llama:conversion/qwen.py@b50185a54
- epyc-root:research/deep-dives/intake-20261224-dec24/w0e.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w1r.md
approach: '1) Write a clean standalone NumPy/PyTorch reference evaluator computing the depth-truncated power-series matrix
  product across arbitrary branching draft topologies, including decay gates and initial recurrent state propagation, and
  assert tight floating-point agreement against our existing step-by-step recurrent tree walk. 2) Inspect the third-party
  speculator checkpoint JSON schema documented in w1r.md, draft a mapping table for nested transformer keys and sliding-window
  attributes, and add unit-tested ingestion cases to the GGUF converter without changing default weights export.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_gdn_neumann_and_speculators_remap.py
new_tests:
- tests/test_gdn_neumann_and_speculators_remap.py
non_goals:
- Do not implement HIP wave64 GDN Neumann kernels in this CPU verification box.
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu@b50185a54: 70a6c056f799cec796115532ef6df83b1fba1bf8
    epyc-llama:conversion/qwen.py@b50185a54: a3f7543228f2da22222f98ec932b64e921fc6d47
    epyc-root:research/deep-dives/intake-20261224-dec24/w0e.md: 1904425501383e9c652ff17a416e05349e2086b4
    epyc-root:research/deep-dives/intake-20261224-dec24/w1r.md: 081263350e564b25ee2d10781e76abc35fd8355c
---
