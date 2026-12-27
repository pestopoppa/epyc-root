# PestoPoppa Inference Lab — `production-consolidated-v14`

Public static mirror of our verified AMD EPYC 9655 (Zen 5, DDR5-5600 E22) + dual AMD Instinct MI210 (64 GiB HBM2e, gfx90a) serving catalog.

Production: **[production-consolidated-v14](https://github.com/pestopoppa/llama.cpp/tree/production-consolidated)**, `3be46ad2a`, `b11551`, `-DLLAMA_LLGUIDANCE=ON`, **2026-12-27**.

## v14 verified serving speeds

All `v14` values come from committed `epyc-inference-research` JSON receipts named in each card (fresh `v14` `3be46ad2a`/`b11551` receipts, plus verified unchanged `v13.1` `b50185a54`/`b11518` and `v13` `940a961bf`/`b11517` carry-forward receipts). Concurrent rates are steady overlap sum tok/s; prefill is warm np=1 prefill.

| Card | Model | Headline | Prefill |
|---|---|---|---|
| `gpu-qwen4-35b-a3b` | Qwen4-35B-A3B | 225.36 t/s (np=1 (single) · d32k) | 2,543.3 t/s (d32k) |
| `gpu-qwen38-flash-next` | Qwen3.8-Flash-Next 125B-A10B | 74.43 t/s (np=1 (single) · d32k) | 1,064.1 t/s (d32k) |
| `gpu-qwen38-27b` | Qwen3.8-27B | 110.47 t/s (np=1 (single) · d32k) | 1,263.9 t/s (d32k) |
| `gpu-qwen3-vl-30b` | Qwen3-VL-30B-A3B | 39.94 t/s (np=1 (single) · d32k) | 724.8 t/s (d32k) |
| `gpu-whisper-turbo` | Whisper large-v3-turbo | 124 ms (median · 19× faster than CPU) | 110 ms encode |
| `gpu-qwen3-tts` | Qwen3-TTS 0.6B | 5.9× RT (37.8 ms TTFA · 5.1× vs CPU) | 37.8 ms TTFA |
| `cpu-qwen4-35b-a3b` | Qwen4-35B-A3B | 28.95 t/s (np=1 (1x48T · cool 2-node) · d32k) | 573.9 t/s (d32k) |
| `cpu-qwen38-flash-next` | Qwen3.8-Flash-Next (125B MoE) | 30.65 t/s (np=1 (1x48T · cool 2-node) · d32k) | 408.6 t/s (d32k) |
| `cpu-deepseek-v41-flash` | DeepSeek-V4.1-Flash (460B MoE) | 13.06 t/s (np=1 (single) · d32k) | 395.8 t/s (d32k) |
| `cpu-qwen3-vl-30b` | Qwen3-VL-30B-A3B | 31.59 t/s (np=1 (single) · d32k) | 514.2 t/s (d32k) |
| `cpu-lighton-ocr` | LightOnOCR-2-1B | 4 pages (parallel · 1.24× speedup) | — |
| `cpu-ernie-image` | ERNIE-Image-Turbo | ~40.5 s (per 1024² img (pre-E22)) | — |
| `hybrid-deepseek-v41-flash` | DeepSeek-V4.1-Flash (460B Hybrid) | 19.69 t/s (np=1 (single) · d32k) | 166.6 t/s (d32k) |
| `hybrid-qwen38-flash-next` | Qwen3.8-Flash-Next (125B Hybrid) | 75.76 t/s (np=1 (single) · d32k) | 1,136.1 t/s (d32k) |

## v14 highlights

- **Qwen4-35B-A3B (`Q4_K_M` + `--ple Q8_0` + `DF2-FT1 W4` & `Q8_0` + `DFlash2`):** up to `300.58 t/s` `np=1@Short` (`+43.8%`), `303.37 t/s` `np=1@d128k` (`+133.2%`), `95.94 t/s` `np=1@d1M` (`+44.2%`), and `565.78 sum` `np=8@Short`; optional `CD-OPD W5` LoRA conciseness lever receipt preserved (`EIR@e2a26ef55`).
- **Qwen3.8-27B (`Q8_0` + `DFlash2` & `EXL3-4.00bpw` + `DFlash2`):** `np=2@d128k` `135.56` (`+34.8%`) on `Q8_0` and `15/15` 0-OOM up to `np=4@d256k` (`78.62`, `+8.3%`) on `EXL3-4.00bpw`.
- **Qwen3.8-Flash-Next (`EXL3-3.05bpw` + `DFlash2 n_max=3`):** `np=1@d64k` `71.31` (`+70.4%`), `np=2@d64k` `104.48` (`+69.4%`), `np=4@d32k` `112.71` (`+25.8%`).
- **DeepSeek-V4.1-Flash-1214 (Cool-48T `CED_TAIL=2688` + standalone `2xMI210` `14/40` MoE hybrid):** `20.53 t/s` `np=1@d128k` (`+8.7%`) and `40.96 sum` `np=4@d32k` on hybrid.
- **LFM2.5-1.2B & pure-CPU voice levers:** `LFM2.5-1.2B` `Q8_0` `1,223.3 t/s` `np=4@Short` (`19,657 t/s` prefill, `EIR@68da2198e`); `pokka-mini` CPU TTS `RTF 0.044` / `46.7 ms` TTFA (`EIR@3a7a04a7a`).
