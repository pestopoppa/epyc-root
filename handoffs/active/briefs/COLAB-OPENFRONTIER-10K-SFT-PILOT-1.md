---
schema: epyc.brief.v1
id: COLAB-OPENFRONTIER-10K-SFT-PILOT-1
box_text_sha: t:c534286b0ab2a43f
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-inference-research:scripts/colab_prep/colab_common.py@478a77892
- epyc-inference-research:scripts/colab_prep/validate_colab_package.py@478a77892
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0s.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0t.md
approach: '1) Prepare a filtered OpenFrontier-10K training/sealed-holdout split on CPU preserving full <think> chains while
  stripping sandbox-infrastructure failure traces and emitting a SHA-256 sealed holdout manifest. 2) Run a Drive-checkpointed
  LoRA SFT pilot on Colab Blackwell G4 strictly capped at <=5 G4-h logging exact ReiShI nll_sum/byte_count validation receipts
  and cleanly terminating the runtime back to 0 CU/hr. 3) Pull the adapter to EPYC, merge into target GGUF via merge-gguf
  (P7), and score full-vocab KLD, TML-Honeypot, and IRT-2PL.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_openfrontier_10k_pilot.py
new_tests:
- tests/test_colab_openfrontier_10k_pilot.py
non_goals:
- Do not exceed 5 G4-h (75 CU) or promote unanchored inline thread claims from intake-4609 (K4).
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-inference-research:scripts/colab_prep/colab_common.py@478a77892: 2ce869d3207ff4d06f45cfc514d0bdddda41e19c
    epyc-inference-research:scripts/colab_prep/validate_colab_package.py@478a77892: 5bfac9c59796b0e07d055b6d10289140576383d7
    epyc-root:handoffs/active/colab-training-program.md: cdb63fef1d37e2cbe590c8768c69cb2955ea3a9e
    epyc-root:research/deep-dives/intake-20261225-dec25/w0s.md: d58f12877c503dc604105f76abb5404745d17fc7
    epyc-root:research/deep-dives/intake-20261225-dec25/w0t.md: 51436e3dee98aac0065ea44d0457253c10bef6df
---
