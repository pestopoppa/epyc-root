---
schema: epyc.brief.v1
id: COLAB-TORCHSPEC-V2-DF2-REPLAY-PILOT-1
box_text_sha: t:1767fb6ce63775ae
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_mirage_torchspec.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_torchspec_dsh_skills.md
- epyc-inference-research:scripts/models/canonicalize_dflash_target_layers.py@520484fcb
- epyc-inference-research:scripts/benchmark/run_ds41f_dflash2_stage3.py@520484fcb
approach: '1) Run offline host unit tests verifying anchor-index wrap-around ordering, adjacent supervision masks, and tokenizer/loss-mask
  alignment before provisioning any cloud GPU.

  2) Execute a budgeted single-GPU Colab pilot caching immutable target hidden states once on disk, then running multi-epoch
  drafter training with fresh anchor resampling and an intentional kill-and-resume check confirming bit-exact state restoration
  from Drive.

  3) Compare epoch-two wall-clock throughput and held-out mean acceptance length across dense versus strided anchor sampling
  schedules, aborting strictly within budget.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_torchspec_v2_df2_replay.py
new_tests:
- tests/test_colab_torchspec_v2_df2_replay.py
non_goals:
- Hard cap <=3 G4-h (<=38 CU); do not launch multi-day full DS41F drafter runs without clearing pilot MAL and speedup gates.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 5738df71581534ef52b78040febca38da8801519
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_mirage_torchspec.md: d28938d836a655b85f8f9788873ca4cb164ff7f6
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_torchspec_dsh_skills.md: 99680a7ba721a66a9576d5ee9b8c5d220e737428
    epyc-inference-research:scripts/models/canonicalize_dflash_target_layers.py@520484fcb: ba52da983a2f9da1e954666530eef10f2fa4be64
    epyc-inference-research:scripts/benchmark/run_ds41f_dflash2_stage3.py@520484fcb: 1f03402054a16dc7356f9ca647d0add31f426d0e
---
