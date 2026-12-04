# Session S2 Progress Note: Wave 6 & Wave 7 (OPT-8 to OPT-10)

- **Commits Pushed:** `epyc-inference-research@3e362a8d1` (17 commits including P2, P3, P5, P6 harness, DS41-CONF.1, RT-10, D6, OPT-2..OPT-9) and `epyc-root@93963c6f0e4e` (P1 + progress + verified ticks + `:8100` hub refresh rc=0).
- **OPT-3 Fix:** OpenMP spin-livelock caught via `test-backend-ops` and fixed by `gpt-6.1-sol` (`f9a095cd4` → cherry-picked to `049f1d0db`; 21 mixed-team graph evals pass).
- **Flagship CPU v12 Unified (`cpu-v12-opt10-indexer-tile-20261204@500f6f129`):**
  - **OPT-8 (`08fb8798c`):** `LLAMA_DSV41_PREFILL_SPARSE_GATHER=1` 32-token chunked CSA2 sparse gather for `d32k` prefill + executable A/B & greedy-parity runner (14 tests green).
  - **OPT-9 (`38dee16e4`):** `GGML_CPU_TOPK_PREFILL_RADIX=1` L1d-local AVX-512 radix top-k for many-row `d32k` prefill (160/160 differential rows passing).
  - **OPT-10 (`500f6f129`):** `GGML_CPU_LIGHTNING_INDEXER_TILED=1` 4-K-row tiled AVX-512 VNNI `lightning_indexer` (`max_abs_diff=0.0`, **1.136x** speedup).
- **Live P6 48T Progress:** `d1k` complete beating no-spec (`12.38..12.39` vs `11.93 t/s`); `d32k_nospec` reps 1-3 = `12.12, 12.04, 11.38 t/s`, followed by 5 PID-chained 48T benchmarks.
