# Session S2 Wave 9 Progress Note (Flagship-15)

- **15-patch experimental CPU v12 super-flagship `cpu-v12-opt13-mqa512-q8-k2tile-20261204@f6df25dbb`** built cleanly (`build-opt13-exp`: `llama-bench`, `llama-server`, `llama-moe-trace`, `test-backend-ops`; zero v11 store mutation).
- **OPT-13 (`f6df25dbb`):** `GGML_CPU_MQA512_Q8_K2TILE=1` 2-K-row AVX-512 VNNI Q8_0 `mqa512` microtile (`0` bit mismatches, `max_abs_diff=0`, **`2.030x`** speedup `44.041 -> 21.695 us`).
- **OPT-14 (`GGML_CPU_MQA512_V2STRIP=1`) dropped cleanly** after microbench showed Q8_0 `0.954x` regression (branch/worktree removed).
- **Correctness gates verified (`task-433` + `task-513`, total >7,600 backend-ops tests 100% PASS):**
  - `OPT-7` (`SKIP_MASKED_BLOCKS=1`, `KV_SPLIT64=1`): `5,683/5,683 FLASH_ATTN_EXT` PASS
  - `OPT-6` (`IQK_MXFP4=1`, `VERIFY_NOBARRIER=1`): `854/854 MUL_MAT_ID` PASS
  - `OPT-10 + OPT-11` (`LIGHTNING_INDEXER_TILED=1`, `F16_TILED=1`): `108/108 LIGHTNING_INDEXER` PASS
  - `OPT-9` (`TOPK_PREFILL_RADIX=1`): `472/472 TOP_K` PASS
  - `OPT-3` (`CCD_BARRIER=1`, `gpt-6.1-sol` fix): `854/854 MUL_MAT_ID` PASS
  - `OPT-12 + OPT-13` (`MQA512_K2TILE=1`, `Q8_K2TILE=1`): running 5,683-test `FLASH_ATTN_EXT` gate now on Node 1 `32-47` (`task-537`).
- Pushed `epyc-inference-research@32fb32143` (`scripts/ds41_flagship15_ab.py` + 3 tests) and armed **Chain #8** on Nodes 2+3 behind P6 `d32k` (`d32k_nospec` mean 11.46 t/s complete; `d32k_d0` healthy and running) → `task-255` → `task-259` → `task-393` → `task-398` → `task-404` → `task-455` → `task-464` → `task-531`.
