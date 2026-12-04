# 2026-12-04 — S2 CPU v12 Chain #1 Live 48T DS41F MXFP4/NUMA A/B/C/D Receipt

- **Session:** `antigravity-cpu-v12` (S2 — Nodes 2+3 `48-95` 48T live bench; Node 1 `24-47` builds/audits)
- **Receipt:** `epyc-inference-research`: `data/ds41-verify-20261204/mxfp4_iqk_numa_ab_receipt.json`
- **48T DS41F 4-Arm Results (2 paired trials, `build-cpu-exp`, `c=4096`):**
  - **Arm A (`GGML_IQK_MXFP4=0`, `--interleave=1,2,3`):** `12.50 tok/s` (`-0.17%` vs B)
  - **Arm B (`GGML_IQK_MXFP4=1`, `--interleave=1,2,3`):** `12.52 tok/s` (baseline — **+11.4% faster** than 2-node interleave C/D)
  - **Arm C (`GGML_IQK_MXFP4=1`, `--interleave=2,3`):** `11.23 tok/s` (`-10.26%` vs B)
  - **Arm D (`GGML_IQK_MXFP4=1 GGML_IQK_PRIV_MAX_ELEMS=32768`, `--interleave=2,3`):** `11.27 tok/s` (`-9.99%` vs B)
- **Takeaway:** 3-node interleave (`--interleave=1,2,3`, 9 DDR5 channels) yields +11.4% over 2-node interleave (`2,3`, 6 channels) on 48T DS41F decode. Chain #2 (`task-259`, P2/P5 unblocker) started automatically at 0.0s gap.
- **Lineage Progress:** Super-165 (`2f4b5b167`) running `FLASH_ATTN_EXT` gate; 46 cross-family audited-CLEAN patches queued for Super-210+ (`OPT-309` Terra PASS; `OPT-303`/`313`/`315` committed & under cross-family audit).
