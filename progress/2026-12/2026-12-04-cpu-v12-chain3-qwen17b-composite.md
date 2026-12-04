# 2026-12-04 — S2 CPU v12 Chain #3 Live 48T Qwen3-1.7B Composite Ablation Receipt

- **Session:** `antigravity-cpu-v12` (S2)
- **Receipt:** `epyc-inference-research`: `data/ds41-verify-20261204/composite_v12_qwen17b_ab_receipt.json`
- **48T Qwen3-1.7B-Q8_0 (`p=512, n=128, r=3`, `build-composite-exp`):**
  - `baseline`: `pp=1951.2`, `tg=95.74 tok/s`
  - `iqk_mxfp4`: `tg=101.01 (+5.50%)`, `pp=1863.1 (-4.52%)`
  - `opt2_hina_moe`: `tg=100.56 (+5.04%)`, `nta_prefetch`: `tg=100.88 (+5.36%)`
  - `opt4_sibling`: `tg=96.74 (+1.05%)`, `priv_quant`: `tg=95.01 (-0.76%)`
  - `d6_small_gemv`: `tg=70.02 (-26.86%)` — clear empirical guard NOT to enable `GGML_CPU_D6_SMALL_GEMV=1` on Q8_0 dense 1.7B.
- **Note on Chain #2 (`task-259`, P2/P5 capture):** Failed (`rc=-6` SIGABRT) solely because `task-259` pointed at the legacy `build-opt4-exp` binary (`GGML_ASSERT(q->ne[3] % mask->ne[3] == 0)` on DS41F); diagnosing & re-queuing on the working DS41F binary immediately.
