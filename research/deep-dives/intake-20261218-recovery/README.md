# Recovery filing — 2026-12-18

First live end-to-end `stage2-quality/v1` execution: 7/7 workers, 21/21 new URLs filed as `intake-4279..4299`. `llama.cpp#33626` (`intake-3433`) and `#31185` (`intake-3474`) were `already_expanded`. This completes the approved 19-item Tier-1+Tier-2 recovery wave and its verified companion records.

The immutable quality report is copied verbatim (SHA-256 `180c3de5c1b4cd8f975cd98e4a83f2b5d005904a5a77ea433acbfa22e2cbb0ac`). Source workers, dispatch receipts and manifest remain unchanged. The r3 `error_max_turns` false positive was a regex match against ordinary worker prose; the existing `run_stage2_template.sh` fix and its regression test are preserved. The requested checks currently find an undefined `RunBuilder` in the pre-existing added test (83 passed / 1 failed, ruff F821); the regex launcher itself passes `bash -n`.

Quest G7 self-correction: README marks `- [x] Support GQA models` complete (2024/10 Llama-3.1/Mistral-v0.3). MIT CUDA 12.4 kernels use flash-attn and libraft; no direct CPU/ROCm/llama.cpp execution path, but the selector formula can inform offline replay.

PolarReg catches finite-batch SIGReg weakness: at d=64 and B=256 the test accepts all rank-48 and 90% of rank-32 batches. Geometry diagnostics must not treat a small SIGReg value as proof of full rank.

SC76 initially reported 119 entailed, 30 partial_ok and 10 not_entailed. Ten grouped claims are tightened only in merged entries; the archived r6 erratum distinguishes the prose nearest-neighbor comparison from Table 9’s SCOT+ row. Grouped re-audit: **6 entailed / 4 partial_ok / 0 not_entailed** after including the preceding PBMC attribution. New anchors: **162**, total verified: **8,589**. See `sc76_audit_summary.json` and the retained re-audit objects/result.

## ID mapping

| Recovery | Intake | Source URL |
|---|---|---|
| rec-01 | intake-4279 | https://github.com/hzeng2000/Ocyroe |
| rec-02 | intake-4280 | https://huggingface.co/collections/naughtyrabbit/ocyroe-6b222710b5da0b60e4f001a9 |
| rec-03 | intake-4281 | https://github.com/larryllr/LuckySpec |
| rec-04 | intake-4282 | https://github.com/longcheng-nv/GVR_TopK_supplementaty_materials |
| rec-05 | intake-4283 | https://github.com/NVIDIA/TensorRT-LLM/pull/12385 |
| rec-06 | intake-4284 | https://github.com/mit-han-lab/Quest |
| rec-07 | intake-4285 | https://github.com/Superone77/AlphaQ |
| rec-08 | intake-4286 | https://huggingface.co/collections/delip/rev-gen1 |
| rec-09 | intake-4287 | https://github.com/lifeiteng/FTQ/blob/main/src/cuda/ftq_cuda_decode.cu |
| rec-10 | intake-4288 | https://github.com/galilai-group/lejepa |
| rec-11 | intake-4289 | https://github.com/galilai-group/platonic-reasoning |
| rec-12 | intake-4290 | https://github.com/galilai-group/prh-proof |
| rec-13 | intake-4291 | https://github.com/lucas-maes/le-wm |
| rec-14 | intake-4292 | https://github.com/TalOved1/Short_Hops_WM |
| rec-15 | intake-4293 | https://github.com/galilai-group/counterfactual-WM |
| rec-16 | intake-4294 | https://arxiv.org/abs/2611.31216 |
| rec-17 | intake-4295 | https://arxiv.org/abs/2610.09411v3 |
| rec-18 | intake-4296 | https://github.com/bminixhofer/implicit-neural-tokenizers |
| rec-19 | intake-4297 | https://huggingface.co/galilai-group/platonic-captioner-photo |
| rec-20 | intake-4298 | https://huggingface.co/galilai-group/platonic-search-photo |
| rec-21 | intake-4299 | https://huggingface.co/datasets/galilai-group/platonic-views-wikipedia-10m |

## Deduplicated Wave-2 candidates

These 13 URLs are retained as `outside_authorized_scope` beyond the approved recovery wave, not as tasks or newly ingested entries:

- https://github.com/NVIDIA/TensorRT-LLM/pull/13477
- https://github.com/NVIDIA/TensorRT-LLM/pull/13714
- https://huggingface.co/naughtyrabbit/Qwen3-4B-Ocyroe-b16
- https://huggingface.co/naughtyrabbit/Qwen3-4B-NonThinking-Ocyroe-b16
- https://huggingface.co/naughtyrabbit/Qwen3-8B-Ocyroe-b16
- https://huggingface.co/naughtyrabbit/Qwen3-14B-Ocyroe-b16
- https://huggingface.co/delip/Rev-gen1-nano
- https://huggingface.co/delip/Rev-gen1-micro-lite
- https://huggingface.co/delip/Rev-gen1-nano-GGUF
- https://huggingface.co/benjamin/int-10
- https://huggingface.co/benjamin/int-1000
- https://github.com/larryllr/LLR
- https://github.com/larryllr/EchoRoute

`hf:model:papers/2612.26162` is a `duplicate_alias` for `intake-4186`.

Session checkpoint follows the prior root `.research-session.json` filename convention, scoped here to this run’s directory; `session.json` is the matching portable copy.

## Validation status

Anchor validation exits 0 (`162` new / `8,589` verified overall), SC76 re-audit exits 0 (`6` entailed / `4` `partial_ok` / `0` `not_entailed` on the `10` tightened claims; `159/159` covered), hub index check exits 0, `pytest` exits 0 (`84` passed across `test_html_sidecar.py` and `test_audit_stage2_quality.py`), `ruff` is clean, launcher syntax exits 0, and `validate_intake.sh --plan-file ... --session-file ... --stage2-run ...` exits 0 against the refreshed `stack_capabilities.yaml` and final `quality-report.json` (all original worker outputs `r1..r7`, dispatch receipts, and manifest remain immutable).
