# LOOPED-FLASH-RESCORE-AND-PORT-NOTE-1 (2026-12-02)

- **Receipt JSON:** `repos/epyc-inference-research/data/c26-campaign-20261130/LOOPED-FLASH-RESCORE-1.json`
- **Source artifacts:** `alesha-pro/Looped-Qwen3.8-Flash-Next` (`eval_flash_full/`, 10 paired `T1`/`T2` JSONLs, ~43 MB, `731` paired items across 5 suites; zero unverified `intake-3309` claims used).
- **Explicit `M3` Gate Verdict:** **`PARK`** (do not open a `llama.cpp` runtime port for `Looped-Qwen3.8-Flash-Next`).

## 1. Complete Offline Paired Re-Score (`T=2` vs `T=1`, Zero GPU)

| Suite | `n` paired | `T1` pass% | `T2` pass% | Delta (pp) | 95% Bootstrap CI | Contingency (`T1-only` : `T2-only`) | Exact McNemar `p` | Mean Tokens (`T1 -> T2`) | `T1` `finish=length` | `T2` wins on `T1` truncated | Non-truncated subset (`T1-only` : `T2-only`, `p`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `aime_2025` | 30 | 96.67% | 93.33% | -3.33 | [-10.00, 0.00] | 1 : 0 | 1.0000 | 19,059 -> 12,790 (-32.90%) | 1 | 0 / 0 | 1 : 0 (`p=1.000`) |
| `gpqa_diamond` | 198 | 91.41% | 91.41% | 0.00 | [-3.03, +3.03] | 5 : 5 | 1.0000 | 14,062 -> 8,818 (-37.29%) | 6 | 1 / 5 | 5 : 4 (`p=1.000`) |
| `humaneval_plus_direct` | 164 | 84.15% | 79.88% | **-4.27** | **[-7.93, -1.22]** | **8 : 1** | **0.0391** | 252 -> 222 (-12.03%) | 0 | 0 / 1 | **8 : 1 (`p=0.0391`)** |
| `humaneval_plus_think` | 164 | 82.32% | 82.93% | +0.61 | [-3.05, +4.27] | 4 : 5 | 1.0000 | 648 -> 627 (-3.19%) | 0 | 0 / 5 | 4 : 5 (`p=1.000`) |
| `livecodebench_v6` | 175 | 77.71% | 85.71% | **+8.00** | [+2.86, +13.14] | 4 : 18 | 0.0043 | 26,265 -> 17,479 (-33.45%) | **30** | **17 / 18 (94.4%)** | **3 : 1 (`p=0.6250`, `n=144`)** |
| **All 5 suites aggregate** | **731** | **84.68%** | **85.64%** | **+0.96** | — | **22 : 29** | **0.4011** | — | **37** | **18 / 29** | — |

### Key Statistical Finding
- **LiveCodeBench `+8.00 pp` is 94.4% truncation relief, NOT reasoning capability gain:** `T1` hit the generation token cap (`finish == "length"`) on `30` items (`T2` on `11`). Of the `18` items where `T2` beat `T1`, **`17` (`94.4%`) were `T1` length-truncations**. On the `144` items where neither arm truncated (`both_stopped_subset`), `T1` actually led `3` to `1` (`-2` net items, McNemar `p = 0.625`).
- **Statistically significant non-thinking regression:** `humaneval_plus_direct` regressed `-4.27 pp` (`8:1`, 95% CI `[-7.93, -1.22]`, McNemar `p = 0.0391`).
- **Net compute economics are negative:** `T=2` doubles forward-pass compute per generated token (`2.0x` FLOPs/token). Even on the best token-reduction suite (`gpqa_diamond` `-37.3%`, `livecodebench_v6` `-33.5%`), `0.665 * 2.0 = 1.33x` **more total wall-clock decode compute** is spent for zero non-truncated accuracy lift.

## 2. Bounded `llama.cpp` Virtual-Slot Port-Cost Design Note

Grounded in `llama.cpp/src/models/qwen35.cpp` (hybrid GDN + full-attention recurrence flags `LLM_KV_ATTENTION_RECURRENT_LAYERS`, `full_attn_interval = 4`) and `ggml-org/Inkling-2-Mini-GGUF` per-pass KV/conv confirmation:

1. **Architecture & State Duplication (`Qwen3.8-Flash-Next` hybrid 16-layer loop core / 48-layer total):**
   - Each extra loop pass (`T - 1` additional passes) requires isolated per-pass recurrent state so pass `t` does not overwrite pass `t-1`'s conv/delta-net state or attention KV cache.
   - For a `16`-layer looped block (`3:1` GDN-to-QSA ratio), each extra loop pass adds **`12` virtual GDN recurrent layers (`(T - 1) * 12`)** (each holding `ssm_conv` + `ssm_s` delta-net state) and **`4` virtual full-attention KV layers (`(T - 1) * 4`)**.
   - At `T=2`, looped-core KV + GDN state doubles (`2x` memory for looped layers; for Inkling-2-Mini's 3-pass 16-layer core, `~3x` KV+conv budget across 48 layer evaluations instead of 24).
2. **Engine Surface Required in `llama.cpp`:**
   - `llama_hparams` + GGUF metadata loader: loop start/end layer indices, `T` pass count, per-pass `omega` / `loop_adapter` LoRA weights (`Strata@aebf1cf` `loop_adapter` pattern).
   - `llama_memory_hybrid` (`src/llama-memory-hybrid.cpp`) + `llama_kv_cache` + `llama_memory_recurrent`: remap `(physical_layer, pass_idx) -> virtual_layer_id` across both recurrent GDN slots and attention KV slots, plus speculative-verify rollback (`verify.cpp`) across all virtual recurrent states.
   - `src/models/qwen35moe.cpp`: loop unroll in `build_graph()` with per-pass adapter injection and virtual layer index routing.
3. **Engineering Cost & Risk:**
   - Estimated `3–5` focused C++/HIP engineering days + full GDN/MTP rollback verification (`2,761` CPU TBO + ROCm0 TBO + bit-exact MTP parity) across `llama-memory-hybrid`, `llama-graph`, `qwen35moe`, and `server-context`.
   - **Decision (`M3`):** **`PARK`**. Given zero non-truncated accuracy gain (`p = 0.401` aggregate, `-4.27 pp` direct regression) and `~1.33x` net compute cost at `T=2`, porting `Looped-Qwen3.8-Flash-Next` to `llama.cpp` fails ROI. Keep `DFlash2`/`MTP` as our speculative/looped drafter path (`K1` anti-trap respected).
