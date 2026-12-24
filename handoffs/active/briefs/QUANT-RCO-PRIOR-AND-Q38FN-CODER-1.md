---
schema: epyc.brief.v1
id: QUANT-RCO-PRIOR-AND-Q38FN-CODER-1
box_text_sha: t:452535e3c1a8f84c
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w0a.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w0m.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w2a.md
approach: '1) Parse the per-tensor precision schedules archived in w0a.md and w0m.md into a machine-readable JSON prior table
  under GGUF-RECIPE-REFTRACES so imatrix and mixed-bit allocation recipes inherit empirically validated layer-tier ratios.
  2) Download the pruned coder checkpoint shards to /mnt/raid0/llm/cache, check GGUF metadata tensor counts against 256 active
  experts per block, and smoke-test greedy logit generation on a single 64 GB card. 3) Execute deterministic coding, general
  reasoning, and full-vocabulary divergence evaluations side-by-side against the unpruned 512-expert build.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_q38fn_coder_rco_prior.py
new_tests:
- tests/test_q38fn_coder_rco_prior.py
non_goals:
- Do not modify frozen v13.1 production serving configurations during this evaluation.
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: 3aecb21d401a5a869fe3f47a85ee13a8d52e7782
    epyc-root:research/deep-dives/intake-20261224-dec24/w0a.md: d38491f995f6ec8981df930c3949119a5a1e98d0
    epyc-root:research/deep-dives/intake-20261224-dec24/w0m.md: 5f25053240d4a94d1895e409428e512e9cebdd12
    epyc-root:research/deep-dives/intake-20261224-dec24/w2a.md: 1c41444a136158809f08edb09924f819a503bf46
---
