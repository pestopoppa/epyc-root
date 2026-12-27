---
schema: epyc.brief.v1
id: COLAB-TORCHSPEC-REPLAY-AND-TAP-CONTRACT-1
box_text_sha: t:b0da32d0102f04d7
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k0_torchspec.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k1_torchspec.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k2_torchspec.md
approach: '1) Extend the feature-dump serializer with per-sample CRC32C checksums verified at load, run-length encoded assistant-only
  mask spans, fixed anchor metadata, and a break-even timing calculator comparing one-time capture cost against multi-epoch
  replay savings.

  2) Add strict metadata validation to the exporter and C++ loader verifying per-tap normalization weights, tap count, and
  residual capture stream match, disabling incremental split-projection shortcuts whenever per-tap normalization is enabled.

  3) Build a prompt-extraction pipeline over the public conversation dataset that strips foreign model outputs, translates
  tool tags into local chat templates, and exposes optional sliding-window attention and decayed-loss hyperparameters.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_torchspec_replay_contract.py
new_tests:
- tests/test_colab_torchspec_replay_contract.py
non_goals:
- Do not train directly on Kimi-K2.5 response tokens or port 40-GB200 online frontier training topologies (declined in D3).
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 793d06b53911efdbe88bbb78f8706ff62310ca92
    epyc-root:research/deep-dives/intake-20261227-dec27/k0_torchspec.md: 9826a898745b934b1452ef39ef6dc2771a0df7f6
    epyc-root:research/deep-dives/intake-20261227-dec27/k1_torchspec.md: 33e5b6d04e2d86fd50bba76b4cef5419077fd1c0
    epyc-root:research/deep-dives/intake-20261227-dec27/k2_torchspec.md: a91364a0a386f0ca2669d10c211cc0c0bfda60ac
---
