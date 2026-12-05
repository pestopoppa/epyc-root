# Dec 5 2026 morning-brief intake — Stage 2 dive index

- **Session:** `dec05-2026-morning-brief`
- **Lane head:** `d6f22d341b7830db458b517f1aaf3f8b1913129d`
- **Entries:** intake-3513 to intake-3573. Of these, 56 are dive-verified (501 stamped anchors) and 5 stay stage1-unverified:
  - intake-3519: not dived, relevance low.
  - intake-3529: Hybrid-Recast, PDF-only, checked by hand.
  - intake-3532: Fujitsu PHOTON, HTTP 429.
  - intake-3535 and intake-3536: inline X-thread distillations.
- **Stage-2b waves:** 4 (the cap).

The integrator report, with the operator-question inputs, actionables ledger and steering ledger, is outside the repo at `/mnt/raid0/llm/tmp/intake-20261205-dec5/STAGE12-REPORT.md`.

| Dive | Entries | Topic |
|---|---|---|
| [w1a](w1a-vllm-qwen4-pdl-mtp.md) | 3513 3514 3520 (3536 inline) | vLLM Qwen4 day-0, PDL Figure 3, MTP eh_proj PR; dashboard Figure-3 evaluation |
| [w1b](w1b-moe-expert-correction.md) | 3515 | MoE Expert Correction (CPU top-r recompute for 2-bit GPU experts) |
| [w1c](w1c-llmasm-qwen4-determinism.md) | 3516 3517 | llm.asm ea7512b and PR #134; CPU thread-count determinism |
| [w1d](w1d-qwen4-inkling-harness-adapters.md) | 3521 3522 3523 3538 3542 (3535 inline) | Qwen4 and Inkling harness adapters; note-12 cost inputs |
| [w1e](w1e-local-adapter-pilot-evidence.md) | 3524 3525 3537 3539 3541 (+3235 re-read) | Small-model and local adapter pilot evidence; zero-mismatch RL |
| [w1f](w1f-notetaker-codejudge-carat.md) | 3526 3527 3528 3540 | NoteTaker, code judges, CARAT |
| [w1g](w1g-moe-residual-offload-literature.md) | 3543 3544 3545 | RapidMoE, low-rank compensation, MoBiLE |
| [w1h](w1h-ark-raven-hybrid-recast.md) | 3529 3530 3531 3546 | Ark, Raven, Hybrid-Recast |
| [w1i](w1i-tensorlean-repo-constellation-platos.md) | 3518 3533 3534 | TensorLean repo, Constellation, Plato's Key |
| [w2a](w2a-pdl-figure-hip-vocabsplit.md) | 3547 3548 3549 | Figure-3 page, vLLM vocab-split sampler PR, HIP execution control |
| [w2b](w2b-vosti-racer.md) | 3550 3554 | Vosti, Racer |
| [w2c](w2c-asyncgrpo-rollout-allocation-notes.md) | 3551 3552 3553 3556 | TRL AsyncGRPO, TRACE, Pilot-Commit, Notes to Self |
| [w2d](w2d-photon-critique-hybrid-distillation.md) | 3555 3557 3558 | PHOTON critique, retrieval-aware distillation, HAM |
| [w3a](w3a-hip-launch-bitwise-equivalence.md) | 3559 3562 3566 3567 | HIP launch API and ROCm 6.2.1 header; bitwise and equivalence checkers |
| [w3b](w3b-vosti-code-margingate-asyncrl-ga.md) | 3560 3561 3563 3564 3565 | Vosti code, MarginGate, async-RL landscape, OpenEnv, G&A heads |
| [w4a](w4a-no-nccl-lora-and-delta-weight-sync.md) | 3568 3569 | No-NCCL LoRA sync, delta weight sync |
| [w4b](w4b-mfma-bit-accurate-models.md) | 3570 3571 | MMA-Sim (bit-accurate MFMA), MIOpen MI200 flush |
| [w5a](w5a-amd-matrix-core-models.md) | 3572 3573 | Independent AMD matrix-core models; MMA-Sim repo |

Artifact audit: clean (every anchor passed `check_quote.py` and was script-stamped; scratch scripts sit beside their outputs under `/mnt/raid0/llm/tmp/dive-*`).
