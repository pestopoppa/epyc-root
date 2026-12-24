---
schema: epyc.brief.v1
id: KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1
box_text_sha: t:09d8cde5f189da23
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark/eval_expected_attention.py@478a77892
- epyc-inference-research:scripts/benchmark/attention_matching.py@478a77892
- epyc-llama:src/llama-kv-compress.cpp@b50185a54
- epyc-root:research/deep-dives/intake-20261224-dec24/w0j.md
approach: '1) Implement an offline Python prototype of runtime per-layer budget sizing driven by probe entropy and inter-layer
  similarity signals (with minimum retention floors and bypassed boundary layers) inside our existing cache-compaction testbench.
  2) Wire value-magnitude scoring and layer-global top-budget head allocation as sibling baselines sharing identical input
  traces. 3) Enforce strict blind-context compression ahead of query presentation and report nominal-cap and effective-retained
  memory footprints separately via unit-tested receipt schemas.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_atp_valuenorm_adakv_ref.py
new_tests:
- tests/test_kv_atp_valuenorm_adakv_ref.py
non_goals:
- Do not port ragged per-head HIP physical KV reclamation to llama.cpp until the CPU reference proves a clear matched-retention
  win (M3).
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-inference-research:scripts/benchmark/eval_expected_attention.py@478a77892: 78dfccd036fe59b245dd55f795dcb803740ee11c
    epyc-inference-research:scripts/benchmark/attention_matching.py@478a77892: 1ff2f885f005a784acc83d288940b20983a23d93
    epyc-llama:src/llama-kv-compress.cpp@b50185a54: 02b6d4b49c28d114299bae7281d4a512a1befa1c
    epyc-root:research/deep-dives/intake-20261224-dec24/w0j.md: 6b84a8c34c64473826fcb468d96a69113c758fdc
---
