> **INTERNAL DRAFT — DANIELE’S FINAL TEXT SIGN-OFF REQUIRED**
> **AI-Assisted Disclosure (mandatory per operator Round-2 policy):** This bug report and its diagnostic evidence were drafted with AI assistance under human operator direction, verification, and final review.

# kv-cache: K-shift re-applies the YaRN mscale on every shift

## Upstream HEAD source check (2026-12-28)

**STILL_PRESENT** at upstream `df263f8d224348370e1c5cd0cab7cd04c863f953` (`b13758`, 2026-12-28). Fork source checked at v14.1 `3c53936fc3271a5a8c2bba4d548da6792a18b2d7`.

Upstream build_rope_shift takes per-layer RoPE parameters and passes rp.attn_factor and rp.ext_factor to ggml. The default model getter forwards the context factor. Context-time cancellation offsets ggml’s logarithmic term for the matching frequency scale, leaving the forward-pass magnitude, which the shift applies again. With default mscale derivation, model multiplier 1, and frequency scale 0.5, the effective shift magnitude is 1 + 0.1 × ln(2). The fork instead supplies the reciprocal kernel term using the shift’s own per-layer scale, or 1 with extension disabled.

The historical patch and test fixture predate the per-model RoPE interface. For a graph-level replay use the current build_rope_shift path and report the effective magnitude for the chosen model and layer. The historical CPU ratios remain historical measurements.

Upstream references

- `src/llama-kv-cache.cpp` lines 2404–2411, 2426–2437, 2453–2455, 2513
- `src/llama-model.cpp` lines 3029–3044
- `src/llama-context.cpp` lines 319–330
- `ggml/src/ggml-cpu/ops.cpp` lines 6377–6388

Fork references

- `src/llama-kv-cache.cpp` lines 3992–4014, 4035–4053, 4136
- `ggml/src/ggml-cpu/ops.cpp` lines 10441–10452

The findings above come from source inspection. Daniele should author the final external report where applicable under upstream’s contribution rules.

Historical evidence source `/mnt/raid0/llm/tmp/yarn-inert-design-20261006/CTX2_KSHIFT.md`. Probe `tests/test-kshift-probe.cpp` on `llama.cpp-experimental-kshift-probe-20261006` (`db306f54a`, `f9cb7cd32`).

## Historical affected code (ffc1bac82)
- `src/llama-kv-cache.cpp:1992` `const auto & yarn_attn_factor = cparams.yarn_attn_factor;` passed to `ggml_rope_ext` at :2012 / :2022 together with `yarn_ext_factor`.
- ggml multiplies cos/sin by `1 + 0.1*ln(1/freq_scale)` when `ext_factor != 0` (`ggml/src/ggml-cpu/ops.cpp:6181`). The cached K already carries that factor from the forward pass, so each shift compounds it. Also affects server context-shift under YaRN.

## Historical repro or proposed procedure

Standalone ggml test `tests/test-kshift-probe.cpp` (CPU backend; builds the K-shift ops as `build_rope_shift`/`build_graph_shift` do). Fixture: head 256, n_rot 64, NEOX, base 1e7, 2 heads x 8 cells, normal(0,1) seed 1234, orig ctx 262144, YaRN freq_scale 0.5 ext_factor 1 attn_factor 1, plus a no-YaRN control. Compare shifted K against K freshly roped at the final position.

## Historical expected and actual behavior
Norm of rotated dims, shifted vs fresh, after n shifts:
- no-YaRN: expected 1.0, actual 1.00000 for n=1..4 (f16 and f32).
- YaRN: expected 1.0, actual 1.06931 / 1.14342 / 1.22270 / 1.30747 for n=1..4 (= 1.0693^n; f16 and f32 identical). Max-abs error vs fresh up to 1.2.
- With fix: ratio 1.00000 for n=1..4, max-abs 1.1e-5..2.0e-5 (f32 noise).

Unit-verified only; not run end to end through a model.

## Historical proposed fix (commit 800aee1da on experimental branch)

```diff
diff --git a/src/llama-kv-cache.cpp b/src/llama-kv-cache.cpp
index c0715cb10..781463e7d 100644
--- a/src/llama-kv-cache.cpp
+++ b/src/llama-kv-cache.cpp
@@ -1989,7 +1989,9 @@ ggml_tensor * llama_kv_cache::build_rope_shift(
     const auto & yarn_ext_factor  = cparams.yarn_ext_factor;
     const auto & yarn_beta_fast   = cparams.yarn_beta_fast;
     const auto & yarn_beta_slow   = cparams.yarn_beta_slow;
-    const auto & yarn_attn_factor = cparams.yarn_attn_factor;
+    // The cached K already carries the YaRN magnitude scale (attn_factor * (1 + 0.1*ln(1/freq_scale)) when ext_factor != 0).
+    // A shift must be a pure rotation, so cancel what ggml_rope_ext applies on its own and drop the rest (factor 1.0).
+    const float yarn_attn_factor = yarn_ext_factor != 0.0f ? 1.0f / (1.0f + 0.1f * logf(1.0f / freq_scale)) : 1.0f;
 
     const auto & n_rot     = hparams.n_rot(il);
     const auto & rope_type = hparams.rope_type == LLAMA_ROPE_TYPE_MROPE || hparams.rope_type == LLAMA_ROPE_TYPE_IMROPE
```

## Archived internal disclosure and publication controls (2026-12-26)
- **AI-assisted disclosure (draft, operator sign-off required):** Analysis, drafting and measurements for this item were AI-assisted (Claude, Anthropic) under operator direction on v14@3be46ad2a. The human author reviewed, reproduced and takes responsibility for every claim before any external use. No text here is final.
- **EXTERNAL_PUBLICATION_AUTHORIZED: false** — no external GitHub filing until final operator text sign-off (and human DCO sign-off where a PR is involved).
