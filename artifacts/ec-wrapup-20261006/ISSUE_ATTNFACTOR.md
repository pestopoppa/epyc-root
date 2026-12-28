> **INTERNAL DRAFT — DANIELE’S FINAL TEXT SIGN-OFF REQUIRED**
> **AI-Assisted Disclosure (mandatory per operator Round-2 policy):** This bug report and its diagnostic evidence were drafted with AI assistance under human operator direction, verification, and final review.

# context: user --yarn-attn-factor is silently discarded when yarn_ext_factor != 0

## Upstream HEAD source check (2026-12-28)

**STILL_PRESENT** at upstream `df263f8d224348370e1c5cd0cab7cd04c863f953` (`b13758`, 2026-12-28). Fork source checked at v14.1 `3c53936fc3271a5a8c2bba4d548da6792a18b2d7`.

Both revisions parse the flag and initially accept nonnegative values. Upstream delegates to get_yarn_attn_factor, whose default implementation discards the explicit value when extension is enabled. The DeepSeek2 and OLMo2 overrides delegate or return a constant for their special cases. Context then applies kernel compensation and the model multiplier. The fork still overwrites the explicit value in its inline derivation before compensation and the model multiplier.

Use a model on the default getter path for the two-value CLI repro. Identical effective factors are a source prediction; logits have yet to be compared. Update the historical patch for the virtual getter and specify whether the explicit value represents pre-compensation kernel input or the effective magnitude before the model multiplier. Guarding the derivation alone gives the latter for a matching frequency scale.

Upstream references

- `common/arg.cpp` lines 2475–2479
- `common/common.h` lines 503
- `src/llama-context.cpp` lines 220, 319–330
- `src/llama-model.cpp` lines 3059–3087
- `src/models/deepseek2.cpp` lines 3–13
- `src/models/olmo2.cpp` lines 3–17
- `ggml/src/ggml-cpu/ops.cpp` lines 6377–6388

Fork references

- `common/arg.cpp` lines 2407–2411
- `common/common.h` lines 533
- `src/llama-context.cpp` lines 266, 404–440
- `ggml/src/ggml-cpu/ops.cpp` lines 10441–10452

The findings above come from source inspection. Daniele should author the final external report where applicable under upstream’s contribution rules.

Historical evidence source `/mnt/raid0/llm/tmp/yarn-inert-design-20261006/CTX2_KSHIFT.md`. Probe `tests/test-kshift-probe.cpp` on `llama.cpp-experimental-kshift-probe-20261006` (`db306f54a`, `f9cb7cd32`).

## Historical affected code (ffc1bac82)
- `src/llama-context.cpp:113` honours `params.yarn_attn_factor >= 0`, but the block at `:194` (`if (cparams.yarn_ext_factor != 0)`) then unconditionally overwrites `cparams.yarn_attn_factor` (:215 / :220, scaled at :228), so the CLI value (`common/arg.cpp` `--yarn-attn-factor`, default -1 = unset, `common/common.h`) never takes effect under YaRN (ext_factor defaults to 1 for YARN rope scaling).
- Hence there is no way to override the derived mscale; the flag is inert exactly when YaRN is active.

## Historical repro or proposed procedure
Run any YaRN-scaled model (`--rope-scaling yarn --rope-scale 2 --yarn-orig-ctx N`) with `--yarn-attn-factor 1.0` and with `--yarn-attn-factor 2.0`: the effective `cparams.yarn_attn_factor` is identical (the derived value), so the source predicts identical logits. (Read from code; no synthetic test or measured numbers exist for this one yet. Add a logits comparison before filing.)

## Historical expected and actual behavior
- Expected: an explicit value (>= 0) is used verbatim; The historical proposal still runs context compensation and applies the model multiplier.
- Actual: the value is discarded whenever `ext_factor != 0`.
- Default path (flag not passed, value -1) is unchanged by the fix: the guard `params.yarn_attn_factor < 0.0f` is true, so the derived computation runs as before. Note `0.0` now means an explicit zero rather than being overwritten.

## Historical proposed fix (commit 720a98e2a on experimental branch)

```diff
diff --git a/src/llama-context.cpp b/src/llama-context.cpp
index c566e71fc..b599164ed 100644
--- a/src/llama-context.cpp
+++ b/src/llama-context.cpp
@@ -191,7 +191,8 @@ llama_context::llama_context(
         cparams.yarn_ext_factor = rope_scaling_type == LLAMA_ROPE_SCALING_TYPE_YARN ? 1.0f : 0.0f;
     }
 
-    if (cparams.yarn_ext_factor != 0) {
+    // a user-supplied --yarn-attn-factor (>= 0) is bypasses the derived value below
+    if (cparams.yarn_ext_factor != 0 && params.yarn_attn_factor < 0.0f) {
         static auto get_mscale = [](float scale, float mscale) {
             return scale <= 1.0f ? 1.0f : (0.1f * mscale * logf(scale) + 1.0f);
         };
```

## Archived internal disclosure and publication controls (2026-12-26)
- **AI-assisted disclosure (draft, operator sign-off required):** Analysis, drafting and measurements for this item were AI-assisted (Claude, Anthropic) under operator direction on v14@3be46ad2a. The human author reviewed, reproduced and takes responsibility for every claim before any external use. No text here is final.
- **EXTERNAL_PUBLICATION_AUTHORIZED: false** — no external GitHub filing until final operator text sign-off (and human DCO sign-off where a PR is involved).
