# AMD AI Lab dashboard publication

Wave 1 publication snapshot for `/amd-ai-lab/`, sourced from the uncommitted `epyc-web` Wave 1 working tree and `data/serving_scoreboard.json`.

- Release: `production-consolidated-v12`
- Kernel commit: `fdfabc802` (`fdfabc802ac26c13b1b1bd9dfd6de53508b80972`)
- Build: `b11498`, `-DLLAMA_LLGUIDANCE=ON`
- Release date / as_of: `2026-12-10`
- Five matrices from committed `epyc-inference-research@origin/main` receipts; CPU 96T passes queued.
- Wave 2: `gpu-qwen4-35b-a3b` 28-cell matrix complete (25 measured + 3 verified 64 GiB OOM), EIR@`2fcad067f`.
- Qwen4 receipt model filenames say Q4_K_M; requested Q8_0 weight label awaits alias confirmation.
- GPU Qwen3.8-27B and both hybrid cards retain explicit v11 baseline labels.
- Two MI210 GPUs, 64 GiB HBM2e each, PCIe Gen4 x16, NUMA 1 + NUMA 2; per-model Pure-GPU matrices use one GPU.
- `app.js` and `styles.css` preserved, including the hub chain timeline feature.
- No commit or push performed; source publication changes remain reviewable in both working trees.

Protected renderer limitation: unchanged `app.js` hardcodes the historical v11 production-pill fallback and modal GitHub link; static HTML and catalog metadata carry v12.
- Wave 4: v12 CPU 96T matrices for Qwen3-VL, Qwen3.8-Flash-Next and DeepSeek-V4.1-Flash, plus new `cpu-qwen4-35b-a3b` card (96T + 48T); supersedes "CPU 96T passes queued" (13 cards).
