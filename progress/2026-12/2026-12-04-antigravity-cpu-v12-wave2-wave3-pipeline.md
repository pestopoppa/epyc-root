# Session S2 (antigravity-cpu-v12) Wave 2 + Wave 3 Pipeline Progress

- **P3 MXFP4 Planner Gap Fixed:** `cpu-v12-ds41-verify-20261204@fd0cb69d7`, `ggml-cpu.c` +8/-3, rebuilt cleanly.
- **Live P6 CPU-only 48T Sweep (`task-127`, Nodes 2+3, port 18412):**
  - `d1k_nospec` = 11.93 t/s
  - `d1k_d0` = 11.73 t/s
  - `d1k_d1` = 11.78 t/s
  - `d1k_d2` = 12.38 t/s (+3.8%)
  - `d1k_d3` = 12.39 t/s (peak 12.56 t/s)
  - `d1k_d4` = 12.44 t/s (+4.3%) — CPU-only DSpark beats true no-spec at d=2..4!
- **Pre-Built Experimental CPU v12 Kernel Candidates (env-gated default OFF, zero v11 store mutation):**
  - D6 Small GEMV (`cpu-v12-d6-smallgemv-20261204@1255074b2`, `build-d6-exp` built)
  - OPT-4 Sibling GEMV (`cpu-v12-sibling-gemv-20261204@583406821`, `build-opt4-exp` + `llama-moe-trace` built)
  - OPT-2 HiNa-MoE zero-copy NUMA (`cpu-v12-hina-moe-20261204@ad4f1262b`, `build-opt2-exp` built)
  - WRAP-11 Cherry-pick `GGML_IQK_PREFETCH_NTA` (`cpu-v12-cherrypicks-20261204@fcc11cb0c`, `build-cp-exp` built; 535 branches triaged)
  - OPT-3 2-level per-CCD spin barrier (`cpu-v12-ccd-barrier-20261204`, building `build-opt3-exp`, stress-tested 0 errors n=17..96)
  - Composite v12 integration (`cpu-v12-composite-20261204@4a9323f45`, zero-conflict cherry-pick of P1+P3+D6+OPT-4+OPT-2+NTA)
- **Major DS41F Roofline Discovery:** `GGML_IQK_MXFP4=1` defaults OFF, keeping ~276 GiB CPU_REPACK active and dormant AVX-512 fused up+gate+SwiGLU; enabling `GGML_IQK_MXFP4=1` + `--interleave=2,3` fits 501.6 GB DS41F 100% locally in 580.5 GB Nodes 2+3 (`scripts/ds41_mxfp4_iqk_numa_ab.py` + `scripts/ds41_opt5_mxfp4_gateup_ab.py` staged).
- **Next Steps:** Immediate back-to-back 48T Nodes 2+3 execution after P6: MXFP4 IQK/NUMA 4-arm A/B, RT-10 trace recapture (unlocking real P2/P5), and composite v12 candidate A/B sweeps.
