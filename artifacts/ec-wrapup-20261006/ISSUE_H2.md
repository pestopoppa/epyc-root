> **INTERNAL DRAFT — DANIELE’S FINAL TEXT SIGN-OFF REQUIRED**
> **AI-Assisted Disclosure (mandatory per operator Round-2 policy):** This bug report and its diagnostic evidence were drafted with AI assistance under human operator direction, verification, and final review.

# kv-cells: pos_div records the K-shift with the wrong sign

## Upstream HEAD source check (2026-12-28)

**STILL_PRESENT** at upstream `df263f8d224348370e1c5cd0cab7cd04c863f953` (`b13758`, 2026-12-28). Fork source checked at v14.1 `3c53936fc3271a5a8c2bba4d548da6792a18b2d7`.

Upstream pos_div accumulates old minus new. pos_add accumulates the delta to add. set_input_k_shift copies get_shift directly into the RoPE shift input. The cache-copy consumer propagates the stored delta with its sign intact. The fork uses new minus old and both its fast and scalar input paths preserve that sign.

The draft’s old line numbers are historical. The positive-position fixture still predicts the reported sign reversal upstream. For the general rule describe the new position as C++ integer division, which equals floor for this fixture’s nonnegative positions.

Upstream references

- `src/llama-kv-cells.h` lines 571, 606–613, 635–646
- `src/llama-kv-cache.cpp` lines 694, 832, 1816–1827, 2435–2437, 2453–2455, 2488

Fork references

- `src/llama-kv-cells.h` lines 605, 651–661, 699–713
- `src/llama-kv-cache.cpp` lines 1069, 2673–2695

The findings above come from source inspection. Daniele should author the final external report where applicable under upstream’s contribution rules.

Historical evidence source `/mnt/raid0/llm/tmp/yarn-inert-design-20261006/CTX2_KSHIFT.md`. Probe `tests/test-kshift-probe.cpp` on `llama.cpp-experimental-kshift-probe-20261006` (`db306f54a`, `f9cb7cd32`).

## Historical affected code (ffc1bac82)
- `src/llama-kv-cells.h:478` (`pos_div`): `shift[i] += p_old - pos[i];` while `pos_add` does `shift[i] += d` (:447), i.e. new - old.
- `set_input_k_shift` hands `get_shift()` straight to rope (`src/llama-kv-cache.cpp:1549`) as a delta to add, so the delta must be new - old = floor(p/G) - p (negative). The other `get_shift` consumer (`llama-kv-cache.cpp:515`) just copies the value and is unaffected.

## Historical repro or proposed procedure

Standalone ggml test `tests/test-kshift-probe.cpp` (CPU backend; builds the K-shift ops as `build_rope_shift`/`build_graph_shift` do). Fixture: head 256, n_rot 64, NEOX, base 1e7, 2 heads x 8 cells, normal(0,1) seed 1234, orig ctx 262144, YaRN freq_scale 0.5 ext_factor 1 attn_factor 1, plus a no-YaRN control. Compare shifted K against K freshly roped at the final position.

H2 variant: uses the live `llama_kv_cells`, G=2, 8 cells at positions 10,13,...,31, no-YaRN, f32.

## Historical expected and actual behavior
- get_shift actual: +5,+7,+8,+10,+11,+13,+14,+16; expected: -5,-7,-8,-10,-11,-13,-14,-16.
- Max-abs error vs fresh K at floor(p/G): 4.711 as shipped; 1.699e-6 with fix (equals the pos_add(-5) control floor 1.445e-6, the fp32 floor).

## Historical proposed fix (commit 4c9f61d96 on experimental branch)

```diff
diff --git a/src/llama-kv-cells.h b/src/llama-kv-cells.h
index 5167c037d..19d36dcb3 100644
--- a/src/llama-kv-cells.h
+++ b/src/llama-kv-cells.h
@@ -475,7 +475,7 @@ public:
         seq_pos_rm(i);
 
         pos[i]   /= d;
-        shift[i] += p_old - pos[i];
+        shift[i] += pos[i] - p_old; // delta to ADD to the cached position (new - old), same sign convention as pos_add
 
         seq_pos_add(i);
 
```

## Archived internal disclosure and publication controls (2026-12-26)
- **AI-assisted disclosure (draft, operator sign-off required):** Analysis, drafting and measurements for this item were AI-assisted (Claude, Anthropic) under operator direction on v14@3be46ad2a. The human author reviewed, reproduced and takes responsibility for every claim before any external use. No text here is final.
- **EXTERNAL_PUBLICATION_AUTHORIZED: false** — no external GitHub filing until final operator text sign-off (and human DCO sign-off where a PR is involved).
