# PestoPoppa Inference Lab — `production-consolidated-v12`

Outward-facing serving-speed showcase for **AMD EPYC 9655** (96C/192T, NPS4, DDR5-5600 E22) + **2x AMD Instinct MI210** (64 GiB HBM2e each; PCIe Gen4 x16, NUMA 1 + NUMA 2).
Per-model Pure-GPU matrices use a **single MI210, 64 GiB HBM2e** serving envelope.

Production: **[production-consolidated-v12](https://github.com/pestopoppa/llama.cpp/tree/production-consolidated-v12)**, `fdfabc802` (`fdfabc802ac26c13b1b1bd9dfd6de53508b80972`), `b11498`, `-DLLAMA_LLGUIDANCE=ON`, **2026-12-10**.
Static HTML, CSS, and JavaScript with zero build step or external font dependency.

## Wave 1 verified d32k serving speeds

All v12 values come from committed `epyc-inference-research@origin/main` JSON receipts named in each card. Concurrent rates are steady overlap sum tok/s; prefill is warm np=1 prefill.

| Model | Surface / recipe | Prefill | np=1 | np=4 sum |
|---|---|---|---|---|
| Qwen4-35B-A3B | gpu · Q4_K_M · np=1 MTP · np=2/4/8 pure · Q8/Q8 KV | 1,490 t/s | 179.96 t/s | 299.07 t/s |
| Qwen3-VL-30B-A3B | gpu · Q4_K_M · Text-only · no drafter · Q8/Q8 KV | 691 t/s | 40.18 t/s | 41.42 t/s |
| Qwen3.8-Flash-Next (125B MoE) | cpu · UD-IQ4_XS · 48T-MI · no drafter | 446 t/s | 33.59 t/s | 35.95 t/s |
| DeepSeek-V4.1-Flash (460B MoE) | cpu · MXFP4 · 48T · no drafter | 273 t/s | 14.15 t/s | 30.33 t/s |
| Qwen3-VL-30B-A3B | cpu · Q4_K_M · 48T · no drafter | 516 t/s | 31.23 t/s | 38.90 t/s |

Qwen4: np=1 MTP Short–d1M (7/7), pure Q8/Q8 KV np=2/4/8 Short–d128k (12/12); deep concurrent cells are Pending because no committed deep receipt exists. Receipt model filenames say Q4_K_M; the requested Q8_0 weight label awaits alias confirmation. GPU Qwen3-VL includes d8k (15/15). CPU cards are 48T or 48T-MI (12/12 each); 96T passes are queued.

Qwen3.8-27B GPU and both hybrid cards retain their numbers as **v11 baseline — v12 re-measurement in progress**. Speech, OCR, image cards and historical kernel provenance are retained.

## v12 highlights and external upstream anchors

- Production v12 unifies the verified CPU/GPU release with LLGUIDANCE enabled.
- External upstream `origin/master@0a59041a3`: CPU Qwen3.8-Flash-Next IQ4_XS 48T pp512 mean **181.344 → 550.831 t/s**, paired ratio **3.03768×** (3 reps; Wave 39 precursor). `EIR@8a760c730`, `data/wave39-20261208/P-UPSTREAM-CPU-1-RECEIPT-20261208.json`.
- GPU Qwen3.8-27B Q8_0 pp512 mean **902.83 → 1285.275 t/s** (3 reps; upstream ROCm 6.4.1 container, v12 ROCm 6.2 host). `EIR@651d3eb9d`, `data/wave40-20261209/P-UPSTREAM-GPU-1-RECEIPT-20261209.json`.

## Sync & validation

The hub serves the publication snapshot at `/amd-ai-lab/`. Copy only `index.html`, `README.md`, and `data/catalog.json`; preserve the hub's chain timeline JavaScript and styles.
Run Node syntax/browser checks and the serving scoreboard, exporter drift, and chain timeline tests with `HIP_VISIBLE_DEVICES=-1 nice -n 19 taskset -c 24-31`.

Protected renderer limitation: unchanged `app.js` hardcodes the historical v11 production-pill fallback and modal GitHub link; static HTML and catalog metadata carry v12.
