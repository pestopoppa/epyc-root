# Upstream Bug Report Draft (Operator Review): KV-Cache K-Shift H1–H3 Fixes

> **Note:** Draft for operator review before any upstream submission (rewrite in operator's own words per upstream policy).

## Summary

Three defects in KV-cache RoPE K-shift (`llama_kv_cells_generic::pos_div` and `llama_kv_cache::build_graph_shift`):

1. **H1 (YaRN `mscale` re-applied on every K-shift):** Already fixed in local tree at `dcc853b55` (pure rotation without re-applying YaRN `mscale` on shift). Without it, 4 round-trip shifts on `Qwen3-4B-Instruct-2507-Q8_0` (`rope_freq_scale=0.25`) accumulate `mean KLD = 5.70 / max 27.4` (`51/64` top-1 mismatches); with it, `mean KLD = 1.7e-4` (`0/64` mismatches).
2. **H2 (`pos_div` shift sign inverted in `src/llama-kv-cells.h:674`):** `shift[i] += p_old - pos[i]` uses `old - new` instead of `new - old` (inconsistent with `pos_add`). On `Qwen3-4B-Instruct-2507-Q8_0` (`f16` KV, 64 teacher-forced probe positions):
   - `seq_div(d=2)` vs `seq_add` reference: baseline `mean KLD 1.008 / max 9.29` (`17/64` mismatches) → fixed `0.0 / 0.0` (`0/64` mismatches).
   - `seq_div(d=4)` vs `seq_add` reference: baseline `mean KLD 0.601 / max 5.12` (`16/64` mismatches) → fixed `0.0 / 0.0` (`0/64` mismatches).
3. **H3 (Partial-rotary quantized K-shift view width in `src/llama-kv-cache.cpp:3919`):** When K is Hadamard-rotated and quantized on a partial-rotary model (`n_rot < n_embd_head_k`, e.g. `Qwen3.5-0.8B` `n_rot=64, head_k=256`), viewing only `n_rot` elements corrupts full-head Hadamard mixing and produces a non-contiguous quantized `ggml_cpy` destination that hard-aborts at `ggml-cpu/ops.cpp:675`. Widening the view to `n_embd_head_k` (while `ggml_rope_ext` still rotates only `n_rot` dims):
   - `q8_0` K shift `-64` & round-trip: baseline **abort** → fixed `mean KLD 4.1e-4` (`0/64` mismatches).
   - `q4_0` K shift `-64` & round-trip: baseline **abort** → fixed `mean KLD 2.7e-3 / 1.2e-3` (`1/64` mismatches).
   - *(Follow-up note: widening whenever `ggml_is_quantized(layer.k->type) && n_embd_nope == 0` also avoids the `LLAMA_ATTN_ROT_K=0` non-contiguous quantized `ggml_cpy` abort.)*

## Provenance

- Verified branch atop Wave 37 `0a183dfce`: `fork/experimental/s2-kshift-h1-h3-w37-20261208` @ `f810599a6`
- No-shift control: `0.000000` max abs logit diff across all 6 model/KV configs
- Full JSON receipt: `epyc-inference-research@9556d2532` (`data/wave37-20261208/KSHIFT-H1-H3-MODEL-VERIFY-W37.json`)
