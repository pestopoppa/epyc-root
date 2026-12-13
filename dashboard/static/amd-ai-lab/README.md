# PestoPoppa Inference Lab — `production-consolidated-v13.1`

Outward-facing serving-speed showcase for **AMD EPYC 9655** (96C/192T, NPS4, DDR5-5600 E22) + **2x AMD Instinct MI210** (64 GiB HBM2e each; PCIe Gen4 x16, NUMA 1 + NUMA 2).
Per-model Pure-GPU matrices use a **single MI210, 64 GiB HBM2e** serving envelope.

Production: **[production-consolidated-v13.1](https://github.com/pestopoppa/llama.cpp/tree/production-consolidated)**, `b50185a54` (`b50185a545b9a21511a828424ae4be5f69121d56`), `b11518`, `-DLLAMA_LLGUIDANCE=ON`, **2026-12-13**.
Static HTML, CSS, and JavaScript with zero build step or external font dependency.

## v13.1 verified d32k serving speeds

All v13.1 values come from committed `epyc-inference-research` JSON receipts named in each card (receipts built on `b50185a54`/`b11518`, or on the v13 base `940a961bf`/`b11517`). Concurrent rates are steady overlap sum tok/s; prefill is warm np=1 prefill.

| Model | Surface / recipe | Prefill | np=1 | np=4 sum |
|---|---|---|---|---|
| Qwen4-35B-A3B | gpu · Q8_0 · single MI210 · MTP d=2 · pure | 2,445 t/s | 166.61 t/s | 274.12 t/s |
| Qwen4-35B-A3B | gpu · Q4_K_M · single MI210 · MTP d=2 · pure | 2,550 t/s | 163.92 t/s | 313.46 t/s |
| Qwen3.8-Flash-Next 125B-A10B | gpu · EXL3-3.05bpw · single MI210 · DFlash2 | 1,065 t/s | 67.94 t/s | 89.63 t/s |
| Qwen3.8-27B | gpu · Q8_0 · single MI210 · DFlash2 | 1,268 t/s | 109.96 t/s | 170.19 t/s |
| Qwen3.8-27B | gpu · EXL3-4.00bpw · single MI210 · DFlash2 | 981 t/s | 70.40 t/s | 116.43 t/s |
| Qwen3-VL-30B-A3B | gpu · Q4_K_M · single MI210 · no drafter | 725 t/s | 39.94 t/s | 40.97 t/s |
| Qwen4-35B-A3B | cpu · Q8_0 · 48T-MI · MTP d=4 | 574 t/s | 28.95 t/s | 48.88 t/s |
| Qwen4-35B-A3B | cpu · Q4_K_M · 48T-MI · MTP d=4 | 715 t/s | 41.98 t/s | 53.84 t/s |
| Qwen3.8-Flash-Next (125B MoE) | cpu · UD-IQ4_XS · 48T-MI · MTP d=5 | 415 t/s | 44.46 t/s | 34.70 t/s |
| DeepSeek-V4.1-Flash (460B MoE) | cpu · MXFP4 · 48T · no drafter | 274 t/s | 13.96 t/s | 30.21 t/s |
| Qwen3-VL-30B-A3B | cpu · Q4_K_M · 48T · no drafter | 514 t/s | 31.59 t/s | 38.64 t/s |
| DeepSeek-V4.1-Flash (460B MoE) | hybrid · MXFP4 · 2× MI210 + 24T · no drafter | 123 t/s | 21.51 t/s | 40.69 t/s |
| Qwen3.8-Flash-Next (125B MoE) | hybrid · UD-IQ4_XS · 2× MI210 + 16T · MTP d=5 | 1,136 t/s | 75.76 t/s | 143.18 t/s |

14 cards: 4 single-MI210 LLM cards (Qwen4-35B-A3B and Qwen3.8-27B with Q8_0 default plus a second quant toggle), 4 cool 48T Nodes 2+3 CPU cards, 2 hybrid 2× MI210 + EPYC cards, and retained speech, OCR and image cards. CPU Qwen4 np=2/np=4 d256k–d1M were not collected; GPU OOM cells are labeled `64 GiB OOM`.

## v13.1 highlights and external upstream anchors

- Production v13.1 adds the EXL3 M=33..63 guard, 4-wave BK32, moe_small32, mixed Q8/Q4 FA_ROWS_INPLACE and an adaptive DFlash2 np=4 cap on top of v13 (`940a961bf`, `b11517`).
- External upstream `origin/master@0a59041a3`: CPU Qwen3.8-Flash-Next IQ4_XS 48T pp512 mean **181.344 → 550.831 t/s**, paired ratio **3.03768×** (3 reps; Wave 39 precursor). `EIR@8a760c730`, `data/wave39-20261208/P-UPSTREAM-CPU-1-RECEIPT-20261208.json`.
- GPU Qwen3.8-27B Q8_0 pp512 mean **902.83 → 1285.275 t/s** (3 reps; upstream ROCm 6.4.1 container, prior-release ROCm 6.2 host). `EIR@651d3eb9d`, `data/wave40-20261209/P-UPSTREAM-GPU-1-RECEIPT-20261209.json`.

## Sync & validation

The hub serves the publication snapshot at `/amd-ai-lab/`. Copy only `index.html`, `README.md`, and `data/catalog.json`; preserve the hub's chain timeline JavaScript and styles.
Run Node syntax/browser checks and the serving scoreboard, exporter drift, and chain timeline tests with `HIP_VISIBLE_DEVICES=-1 nice -n 19 taskset -c 24-31`.

Protected renderer limitation: unchanged `app.js` hardcodes a historical production-pill fallback and modal GitHub link; static HTML and catalog metadata carry v13.1.
