# d01 — Watch Your Norms: token α for test-time top-k changes (intake-3977..3980)

- **lane_head:** `b804b1e970e5852ecff83e37da81f34e9f800062`
- **Dive date:** 2026-12-13 · champion reference `v13.1@b50185a54` (`/mnt/raid0/llm/llama.cpp-experimental`, read-only)
- **Intake IDs / primary sources (effective_url from `raw/fetch_manifest.json`):**
  | intake | source | revision |
  |---|---|---|
  | intake-3977 | Ebing & Glavaš, *Watch Your Norms: On Test-Time Expert Reduction in Multilingual MoEs* (EMNLP 2026), arXiv:2612.13386 | `https://arxiv.org/html/2612.13386v1` (v1, sha256 `41b2f86b…`) |
  | intake-3978 | sglang issue #57122 (namastex888, open, 2026-12-10) | `https://api.github.com/repos/sgl-project/sglang/issues/57122` (comments: `[]`, empty) |
  | intake-3979 | namastex888 gist `89d6b678…` (README + `w1_topk_hook.py`) | `https://api.github.com/gists/89d6b67857b793d7cd961258d286dedc` |
  | intake-3980 | automagik-si/alexandria `sglang_norm_topk_hook.py` (dev) | `https://raw.githubusercontent.com/automagik-si/alexandria/dev/tools/worker-images/sglang_norm_topk_hook.py` |

## 1. What the paper actually says (verified in the HTML text)

- **Scope is reduction only.** Defined as `r < k` ("activates only the top-r experts per token, with r < k", §3). Models: Qwen3-30B-A3B, Qwen3.5-35B-A3B, Gemma4-26B-A4B (all k=8, **base** checkpoints), 100 languages, 5 tasks (Belebele, GlobalMMLU, XCOPA, XStoryCloze, Flores+ x2en). Appendix I adds Mixtral, GPT-OSS and Olmoe, on English Belebele only. **No `r > k` experiment appears anywhere in the paper.**
- **Diagnosis.** Renormalizing over the surviving `S_r` (Eq. 1 with r) inflates the MoE output relative to the residual. Low-resource languages have smaller residual norms, so they lose the most. The overshoot is shown per layer in Fig. 4 (Qwen3.5) and Figs. 8–9.
- **Eq. 4 (token α):** `α_token(x) = Σ_{j∈S_r(x)} w_j(x) / Σ_{j∈S_k(x)} w_j(x)`, where `w = softmax(g(x))` over **all m experts** and `k` is the trained top-k. The paper says this is equivalent to "retaining the training-time ℓ1 renormalization (over the top-k set) but zeroing out" experts not in `S_r`. For r<k it follows that α ≤ 1. So the paper's formula is a **mass ratio**. It is *not* a norm-preservation proof: the paper's evidence is empirical (norm-ratio plots plus retention), and it never states a theorem that `‖MoE_r‖` is preserved.
- **Eq. 3 (global α):** one scalar, grid-searched over [0.25, 1.0] in steps of 0.05. The objective is the median cosine similarity (top-k vs rescaled top-r, measured after the residual add) on 10 Flores+ sentences × 100 languages.
- **Where α is applied:** for Qwen3/Qwen3.5 it multiplies "the output of the MoE block", meaning the routed ℓ1-weighted sum *before* the shared-expert add. Appendix C separates "MoE block output", "after the shared-expert sum" and "after the residual" as distinct points. For Gemma4 it is applied *after* the post-ℓ1 RMSNorm.
- **Results:** at r=2, Qwen3 retention goes from 30.1% → 70.0% with global α and 69.1% with token α; Qwen3.5 goes from 47.0% → 89.3% / 90.2%. At r=3 the T5–T1 gap roughly halves (Qwen3.5: 10.0 → 5.1 / 4.4 pp). Token α is **no better than global α** ("does not yield a performance advantage"). Table 3 shows the median α_token tracks the grid-searched global α (r=4: 0.69 vs 0.70 on Qwen3).
- **Negative results:** token α is *destructive* on Gemma4 (ℓ1 followed by RMSNorm). It is **not applicable** to non-renormalizing models (Olmoe): there the mass ratio is ≤1, which would compound the *undershoot*, so global α>1 is used instead. Limitations: base models only, and generation coverage is translation only.

## 2. Claim-by-claim audit

| # | Claim (where made) | Status | Evidence |
|---|---|---|---|
| 1 | α_token = Σtop-r probs / Σtop-k_train probs (issue, gist, hook) | **CONFIRMED** | Paper Eq. 4, §5 "Token α". Probabilities are a softmax over all experts. |
| 2 | The paper proves norm preservation | **OVERTURNED** | Eq. 4 is motivated as undoing a renormalization mass ratio, and the paper calls it "equivalent to retaining the training-time ℓ1 renormalization". The support is empirical (Figs. 4, 5; Table 3). There is no proof. |
| 3 | The paper covers k > k_train ("works in BOTH directions", gist; "showed … fixes this norm drift", issue) | **NOT-FOUND-IN-SOURCE** | The paper defines `r < k`, and its sweep is r ∈ {2,3,4,5,6,8}. The r=16 extension is the community's own (issue/gist). At r>k, α = mass16/mass8 > 1, so routed weights sum to >1. That puts the block outside the training distribution in the *opposite* direction, and the paper never tested it. |
| 4 | The shared expert stays untouched | **CONFIRMED** (paper + hook) | Paper: α multiplies the routed MoE-block output, distinct from "after the shared-expert sum" (App. C). Hook: `r = top_k - num_shared_topk_slots` and only `w[:, :r]` is scaled. The gist variant has no `num_shared_topk_slots` handling, so it assumes the shared columns sit at `[:, r:]`. **PARTIAL** for the gist. |
| 5 | "Global α regressed at k=16" | **PARTIAL / within noise** | Issue table: k=16 plain is 150/210 (71.43%) and k=16 + global α 1.15 is 149/210 (70.95%). That is −1 item. The same table shows **k=8 stock run-to-run spread of 144 vs 139** (5 items, about 2.4 pp). The −1 is therefore not a regression signal. One structural reason a constant can underperform: at r>k the per-token mass ratio varies with routing entropy, and a constant over-scales confident tokens. The paper, however, found token ≈ global for r<k. Neither source explains it. |
| 6 | k=16 + token α: 157/210 vs k=8 144/139; −18% thinking tokens; −12% wall | **PARTIAL (self-reported, underpowered)** | Single runs, n=210, no CIs, no paired test. The +7 items over k=16 plain is about 1.4× the observed k=8 run-to-run spread. Subsets are n=30–60. At xhigh, token α *lost* 10 pp on AIME25 (17/30 vs 20/30). |
| 7 | k=4 + token α 135/210 vs standard 107 (+13.3 pp) | **PARTIAL** | Direction agrees with the paper (r<k is the paper's regime). The effect is large compared with the noise. The model is Qwen4-35B-A3B-NVFP4 *instruct* with reasoning, which the paper did not cover (it used base models). |
| 8 | B=1 decode cost of k=16: +5.4% (B=8 +2.2%, B=32 +0.8%) | **CONFIRMED-as-reported** | Measured on 1× RTX PRO 6000 (Blackwell) with NVFP4 and CUDA graphs. It does not transfer to MI210 or EPYC (see §3). |
| 9 | "zero/negligible latency" | **PARTIAL** | Paper: "add no latency" holds when the top-k sum comes from the existing routing. The hook recomputes softmax plus **two** full top-k ops over 256 experts per layer, so it is small but not zero. |
| 10 | Paper recommends token α for ℓ1-to-residual models, global α otherwise | **CONFIRMED** | §6 Conclusion. |

## 3. Mapping onto `v13.1@b50185a54` `build_moe_ffn` (`src/llama-graph.cpp`)

**Current behaviour (read at b50185a54):**
- `src/llama-graph.cpp:2559-2576`: `probs = soft_max(logits)` for SOFTMAX gating and `sigmoid` for SIGMOID gating. `exp_probs_b` biases only the *selection* (`:2583-2586`).
- `:2663-2700`: the **fused** path (`ggml_moe_topk_norm`) is used only when `all_backends_are_cpu && SOFTMAX && norm_w && expert_weights_norm_eps==0`. The comment block at `:2667-2680` records the −30% MI210 regression that occurs when the fused path is emitted while an accelerator is present.
- `ggml/src/ggml-cpu/ops.cpp:2644-2694` (`ggml_moe_topk_norm_row_f32`) computes the full softmax (`ex/sum`), keeps the selected `n_used` entries, then divides by their sum (clamped at 6.1e-5). **Yes, the weights are renormalized so the top-r entries sum to 1.** This is exactly the paper's Eq. 1 applied at r, which is the inflation the paper describes.
- The unfused path (`:2722-2751`) uses `get_rows(probs, sel)`, `sum_rows`, `clamp`, `div`. Same semantics.
- `n_expert_used` comes from `hparams.n_expert_used` (`:1997`). `--override-kv <arch>.expert_used_count=int:R` therefore **overwrites k_train**, and the graph has no record of the trained k. A new knob is required. Aggregation uses `hparams.n_expert_used_il(il)` (`:2962`), so per-layer k exists.
- Callers: `qwen35moe.cpp:613`, `qwen3next.cpp:544` and `qwen4exp.cpp:1703` all call with SOFTMAX, `norm_w=true` and no `exp_probs_b`, and add the shared expert *after* `build_moe_ffn` returns. Scaling `weights` therefore leaves the shared expert untouched, as the paper requires. `deepseek41.cpp:1819` calls with `exp_probs_b`, `hparams.expert_weights_norm`, `expert_weights_scale` and `expert_gating_func` (sigmoid for the DS family), then `ggml_add(moe_out, ffn_shexp)`. **`qwen4exp-fused.cpp:171` "mirrors build_moe_ffn"**, so a graph-level change in `build_moe_ffn` will *not* reach that path. It must either be patched in parallel or the token-α arm must run with that path disabled.
- `ggml_argsort_top_k` (`ggml/src/ggml.c:5684`) is a full DESC argsort followed by a view, so its output is **sorted**. One argsort of width `max(r, k_train)` therefore gives both `S_r` (as a prefix) and `S_k`.

**Proposed graph change** (about 15 lines, inserted after `weights` is final and before `w_scale`, env-gated `LLAMA_MOE_TOKEN_ALPHA_KTRAIN=<k_train>`, off by default):
```cpp
const int k_tr = llama_moe_token_alpha_ktrain();            // 0 = off; parsed once
if (k_tr > 0 && k_tr != (int) n_expert_used && norm_w && arch != LLM_ARCH_GEMMA4 &&
    (gating_op == LLAMA_EXPERT_GATING_FUNC_TYPE_SOFTMAX || gating_op == LLAMA_EXPERT_GATING_FUNC_TYPE_SIGMOID)) {
    const int kmax = std::max<int>(k_tr, n_expert_used);
    ggml_tensor * sel_all = ggml_argsort_top_k(ctx0, selection_probs, kmax);          // sorted DESC, [kmax, T]
    ggml_tensor * p3   = ggml_reshape_3d(ctx0, probs, 1, n_expert, n_tokens);          // unbiased probs (DS: bias only selects)
    ggml_tensor * sel_r = ggml_view_2d(ctx0, sel_all, n_expert_used, n_tokens, sel_all->nb[1], 0);
    ggml_tensor * sel_k = ggml_view_2d(ctx0, sel_all, k_tr,          n_tokens, sel_all->nb[1], 0);
    ggml_tensor * m_r = ggml_sum_rows(ctx0, ggml_reshape_2d(ctx0, ggml_get_rows(ctx0, p3, sel_r), n_expert_used, n_tokens));
    ggml_tensor * m_k = ggml_sum_rows(ctx0, ggml_reshape_2d(ctx0, ggml_get_rows(ctx0, p3, sel_k), k_tr, n_tokens));
    ggml_tensor * a   = ggml_div(ctx0, m_r, ggml_clamp(ctx0, m_k, 6.103515625e-5f, INFINITY)); // [1, T]
    weights = ggml_reshape_3d(ctx0, ggml_mul(ctx0, ggml_reshape_2d(ctx0, weights, n_expert_used, n_tokens), a),
                              1, n_expert_used, n_tokens);
    cb(weights, "ffn_moe_weights_token_alpha", il);
}
```
- Every op used here (`argsort`, `view`, `get_rows`, `sum_rows`, `clamp`, `div`, `mul`) is already used on the unfused path that "every backend implements". So there is **no new HIP kernel and no host split** on MI210 (gfx90a), and nothing new on Zen 5. If the existing `argsort_top_k(n_expert_used)` is widened to `kmax` (sharing the node), the second argsort costs nothing. That variant may, however, break the CUDA/HIP `topk-moe` fusion pattern ("call early so that topk-moe can be used", `:2755`). **Gate requirement:** confirm the topk-moe fusion still fires on HIP for the k_train==r identity path, and measure the arm separately.
- On the fused CPU path, `probs` must be materialized: one extra 256-wide softmax per token per layer. The cost is negligible at decode, but **check against the `MOE_WSUM_FOLD` keep**.
- Per-layer k: use `n_expert_used_il(il)` in place of `n_expert_used` where they differ.
- Sigmoid/DS41: the mass ratio over *unbiased* sigmoid scores, with `S_r`/`S_k` taken from the *biased* selection, is the faithful analogue. **The paper never tested it.** Correction to the community hook: it uses `softmax(router_logits)` and unbiased top-k, which would be **wrong for DS-style** routers. If `expert_weights_norm=false` for a given DS41 GGUF, token α is N/A (the paper's Olmoe case), and the guard `norm_w` above skips it.

## 4. Hardware lens (derived estimates; nothing measured in this dive)

Routed-share estimate for Qwen3.5/Qwen4-35B-A3B-class models, from the paper's Table 4 (35B total, 3B active, 256 experts, k=8, 40 layers, shared expert 1×). About 33B of routed params / (256·40) ≈ 3.2M params per expert. That gives about 1.0B routed-active params at k=8, roughly **1/3 of active bytes**. Ratios against k=8: **k=4 ≈ −17%, k=6 ≈ −9%, k=12 ≈ +17%, k=16 ≈ +34%** of active weight bytes per token at B=1.

- **EPYC 9655 Zen 5 (DDR5 about 485–539 GB/s, NPS4).** Per our roofline program, CPU MoE decode is bytes-bound for large active sets but barrier/threadpool-bound for small ones (INF70-TWOLINE: `PRIORITIZE_BARRIER_THREADPOOL_OVER_BYTES` for CPU MoE). The realistic upside of k=4–6 on a 3B-active model is therefore **less than** the byte ratio: high single digits up to about 15% tg. This is the existing chapter-02 lever (`expert_used_count` override). Token α turns it from a "judge-gated, quality-risky" lever into one with a principled quality fix at zero bandwidth cost. **k=16 on CPU costs about +34% routed bytes, which is the wrong direction for this host.**
- **DS41F (468B, CPU decode).** In DeepSeek-style models the routed experts dominate active bytes much more than in 3B-active Qwen. A 25% reduction of k therefore moves tg nearly proportionally *if* bytes-bound (the handoff gives `CONFIRM_BYTES_FIRST` for ≥13 GB active). This is the highest-upside target, but it has the least evidence: sigmoid+bias gating, `norm_w` unverified, and nothing in the paper. Screen it only after the Qwen-class KLD result.
- **MI210 (HBM2e about 1.6 TB/s per GPU, gfx90a wave64, no FP8/FP4).** At B=1 our MoE decode is far from the HBM floor (114 t/s on Qwen3-VL-30B Q4_K_M is about 8.8 ms/token, against about 1 ms for ideal byte streaming). k=12/16 cost is therefore driven by `mul_mat_id` per-expert work and launches, not bytes: expect somewhere between Blackwell's +5.4% and the +34% byte ratio, so **it must be measured**. The NVFP4/fp8-KV numbers in the issue cannot transfer because gfx90a has no native FP4/FP8. k=16 is the only regime where the claim is *quality-positive*, and its evidence is n=210 with a single run.

## 5. Tier-2b adversarial pass

- **Independent evidence:** only the paper (peer-reviewed, EMNLP 2026). It is credible for **r<k on base models, measuring multilingual classification plus x2en**. It does not cover reasoning, tool-JSON or r>k.
- **Promoter restatement:** intake-3978, 3979 and 3980 all come from one actor (namastex888 / automagik-si). The gist README, the issue body and the hook docstring restate the same table. The three are **not independent confirmations**: there is one benchmark run, self-reported, no seeds or CIs, a 5-item k=8 spread inside the same table, and the gist calls a production hook "merged" in its own org. The "works in BOTH directions" framing attributes to the paper something it never tested.
- **Overreach flags:** "zero latency" (the hook adds a softmax and 2× top-k); "showed … fixes this norm drift" for r>k (not in source); the gist omits the paper's Gemma4 "destructive" result and the Olmoe N/A result. Both matter as guards.
- **Steelman:** the r=16, α>1 rule *is* the natural extension of "retain the training-time normalizer". It is a no-op at r=k and costs nothing to screen with a KLD-vs-A/A gate.

## 6. Derived-Actionables Ledger

| ID | Action | Owner | Posture |
|---|---|---|---|
| D01-A1 | Env-gated token-α patch (§3) on an experimental branch. KLD vs k_train baseline plus an A/A floor for r ∈ {4,6} on Qwen4-35B-A3B / Q38FN (CPU), comparing plain reduction vs token α, with a tg A/B. Also patch or disable `qwen4exp-fused.cpp`. | `handoffs/active/cpu-decode-roofline-program.md` | cheap-screen-now |
| D01-A2 | MI210 HIP: confirm the topk-moe fusion survives at r==k_train (identity) and with α on; B=1 tg128 cost at k=8/12/16 on gfx90a. | MI210 GPU inference handoff (main to resolve path) | cheap-screen-now (after A1 compiles) |
| D01-A3 | k > k_train (12/16) + token α as a quality arm | same as A1 | monitor: only after A1's KLD harness exists; promoter evidence is underpowered |
| D01-A4 | DS41F sigmoid+bias variant (unbiased-mass ratio over biased selection) for CPU decode k-reduction | `cpu-decode-roofline-program.md` | knowledge-only until `expert_weights_norm` on the DS41 GGUF is checked and A1 is positive |
| D01-A5 | Global α grid search | — | decline: the paper shows token α ≈ global α with no tuning; global α needs a calibration set |
| D01-A6 | Add the renormalization-overshoot caveat and a token-α pointer to `docs/chapters/02-moe-optimization.md` (expert reduction section, lines ~25–152) | chapter 02 | knowledge-only (after A1 result) |
| D01-A7 | Hard guard: never apply token α to ℓ1+RMSNorm MoEs (Gemma4) or to non-renormalizing ones (`norm_w=false`) | folded into A1 patch | primitive-now (in patch) |
| D01-A8 | Do not port the community hook verbatim (softmax-on-logits and unbiased top-k are wrong for DS-style routers) | — | decline |

## 7. Dive-Surfaced Sources (observed in fetched files only)

| URL / ID | What it settles | Bearing | Rec. | Observed in |
|---|---|---|---|---|
| arXiv:2509.02753 (LExI, layer-adaptive active experts) | Per-layer k allocation; we already have `n_expert_used_il` | intake-3977 | ingest-and-dive | 01 html refs |
| arXiv:2508.10925 (gpt-oss model card) | softmax-over-top-k = ℓ1 renorm (App. B) | intake-3977 | decline | 01 html refs |
| arXiv:2405.04434 (DeepSeek-V2) | non-renormalizing gating example (not evaluated) | intake-3977 | decline | 01 html refs |
| arXiv:2505.09388 (Qwen3 tech report) | model under test | intake-3977 | decline | 01 html refs |
| arXiv:2607.02770 (Gemma 4 tech report) | ℓ1+RMSNorm architecture | intake-3977 | decline | 01 html refs |
| arXiv:2401.04088 (Mixtral) | App. I top-2 case | intake-3977 | decline | 01 html refs |
| arXiv:2402.17762 (Massive activations) | norm-analysis background | intake-3977 | decline | 01 html refs |
| arXiv:2411.07191 (Super weight) | norm-analysis background | intake-3977 | decline | 01 html refs |
| https://aclanthology.org/2026.emnlp-main.2389/ | Venue version of 2612.13386 | intake-3979 | decline (same paper) | 03 gist |

Alloc-MoE (Liu et al., ACL 2026), NAEE and AdapMoE are cited without arXiv IDs in the fetched text, so they are not listed.

Artifact audit: clean
