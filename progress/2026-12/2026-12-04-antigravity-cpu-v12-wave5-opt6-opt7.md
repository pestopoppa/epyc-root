# Session S2 (antigravity-cpu-v12) Wave 5 Wrap-Up (OPT-6 + OPT-7)

- **Unified 9-Patch Branch**: `cpu-v12-opt7-csa2-skipmask-20261204@942073ebd` combining OPT-6 (`GGML_IQK_VERIFY_NOBARRIER=1`) and OPT-7 (`GGML_CPU_FA_SKIP_MASKED_BLOCKS=1`, `GGML_CPU_FA_KV_SPLIT64=1`) cleanly on 7-patch composite `3fadb1c4a`; zero v11 store mutation.
- **OPT-7 Finding (`epyc-inference-research@0e689c6f2`, `ed80dce67`)**: DS41F CSA2 sparse gather turns off at `n_tokens > 32`, causing `d32k` prefill to compute 98.4% `-inf`-masked KV rows (~70% prefill time wasted); `d32k_nospec` decode rep 1/5 = 12.12 t/s confirming `O(1)` decode.
- **OPT-6 Finding (`epyc-inference-research@c318c0fd0`, `d562aaaa0`)**: `GGML_IQK_MXFP4=1` fused up+gate+SwiGLU + `WSUM_FOLD` eligible at 2..5 verify tokens; prototyped per-thread local quant+expert-map eliminating global MoE barrier.
- **Correctness Gate (`task-264`, Node 1 `32-47`)**: `baseline`, `D6`, and `OPT-4` `MUL_MAT` passed `test-backend-ops` 100%; 9-patch build + `FLASH_ATTN_EXT`/`MUL_MAT_ID` gate PID-chained on Node 1 (`task-319`).
- **Nodes 2+3 Queue**: PID-chained `task-127` (`d32k`) → `task-255` (MXFP4 IQK/Local23) → `task-259` (RT-10) → `task-268` (Qwen-1.7B) → `task-272` (DS41F Local23).
