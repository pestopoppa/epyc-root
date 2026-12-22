# Path 1: Hybrid latent steering + ultra-short plain text for fleet handoffs

Date: 2026-12-22. Pins: llama.cpp `b50185a545b9a21511a828424ae4be5f69121d56` (verified via `git rev-parse HEAD`). Read only: no repo or handoff edits, no GPU jobs, no server restarts. All commands were pinned with `nice -n 19 taskset -c 24-29`. GGUF headers were read with a throwaway gguf-py script, since deleted.

## 0. Bottom line

- **Two separate tasks have been mixed together.** (a) *Exact, high-entropy recall* through a latent channel is dead: our own screen got 3.0% with full rotation against 86.0% for 3-shot. (b) *Coarse mode or state steering* is real but small. Our own evidence also shows that most of that gain does not depend on content (see §1), so nothing yet shows that a latent can carry a **problem-specific** dead end.
- **"llama_adapter_cvec is already shipped" is false for the two Qwen nodes.** `src/models/qwen4exp.cpp` never calls `build_cvec`; line 531 only mentions it in a comment. :8070 (Qwen4-35B-A3B) and :8083 (Q3.8-Flash-Next) are both `qwen4exp`, so a `--control-vector` loaded there is a **silent no-op**. `deepseek41.cpp:1839` does apply it, so :8074 works.
- **The server has no per-request control vector.** The control vector is applied once at startup and is context-global (`common/common.cpp:1442-1457`, `llama_context::set_adapter_cvec` → `sched_need_reserve=true`). It would hit all 4 slots on :8070 (`-np 4`) and would not reach the DFlash draft. The server does support per-request **LoRA** (`server-context.cpp:2728`, :8070 runs `--lora-init-without-apply`), but LoRA is input-dependent, so it cannot stand in for an additive vector.
- **Recommendation:** run Phase 0A (same-model, Colab HF, ≤1.5 G4-h) as a *hard gate*. My prior for passing it against the plain-text-bullet control is about 15-25%. Mechanism (iii), the soft prefix, is DROP now for frozen readers. Mechanism (iv), the trained projector, is DEFER and should only be revisited if 0A shows a problem-specific signal with a poor transfer ratio.

## 1. Separating the two tasks

| | (a) Exact high-entropy recall | (b) Coarse reasoning state / dead-end steering, with exact symbols in text |
|---|---|---|
| Evidence | COLAB-PLATONIC-RECALL-SCREEN-1 (`attempt2/receipt.json`): Qwen4-35B-A3B, same-model 0-shot→3-shot state, layer 36, n=200 eval. Strict accuracy: full_rotation 3.0% (p=0.29), rank_64 8.0%, mean_shift 10.0% (+9.0 pp, p=7.6e-6), 3-shot 86.0%. Screen `passed=false` (`held_out_non_improvement`). | TransLatent (d12): steering transfer is 97% supervised and 120% unsupervised **relative to within-model steering**, and the 93.5% figure is *next-token loss-gap* recovery, not task accuracy. Plato's Key median is 41%, but on facts. |
| What the evidence actually shows | Nothing high-entropy survives a d-dim affine patch at one position. | Steering works when the effect is a **direction-level attribute** that the receiver already represents. |
| Hidden caveat (new reading of our receipt) | `substr_acc` is 0.42 for identity, 0.44 for full rotation, 0.46 for mean_shift and 0.505 for rank-64. The 0-shot model already "knows" about 42% of answers, so the strict metric is mostly a **format/answer-first** metric. | **shuffled_pairs = +5.5 pp (p=0.0074)**, about 60% of mean_shift's +9.0 pp, from a rotation fitted on *mismatched* pairs. Most of the "steering" gain is therefore a content-free mode shift. TransLatent likewise scores attribute steering, not instance information. |
| Verdict | Do not route exact symbols through latents. Symbols, identifiers, numbers and file paths **must** go in verbatim text. | Plausible only for a *coarse, low-bit* signal such as "approach family A is exhausted", "be skeptical / verify", or a difficulty or confidence prior. The **problem-specific** dead-end payload is unproven, and Phase 0 has to test exactly that against a shuffled-vector control. |

So the hybrid design follows from the evidence: put the ultra-short text first (task, symbols, and one line naming approach A), and treat the latent as an optional, low-bit "mode" nudge. The burden of proof is on the latent beating 30-100 tokens of plain-text bullets, and those cost about 30-100 ms of prefill on :8070.

## 2. Fleet facts (GGUF headers read with gguf-py; running args from `ps`)

| Port | Model | arch | d_model | layers | hc streams | vocab | Size on disk | Control vector in graph? | Embedding-batch input? |
|---|---|---|---|---|---|---|---|---|---|
| :8070 | Qwen4-35B-A3B Q4_K_M (`-np 4`, DFlash spec n_max 7, per-request LoRA) | qwen4exp | 2048 | 40 | 4 (low_rank 256) | 248320 | 82G | **NO** (missing `build_cvec`) | Partial: PLE substitutes the image token id (`qwen4exp.cpp:1780-1787`); MTP asserts token input (`:580`) |
| :8083 | Qwen3.8-Flash-Next EXL3 3.05bpw | **qwen4exp** (not a qwen3.x arch) | **2560** | **48** | 4 (low_rank 320) | **248320** (same tokenizer, PLE eos 248044) | 74G (≈190B total params) | **NO** | Same as :8070 |
| :8074 | DeepSeek-V4.1-Flash-1214 AD-MXFP4 (+ LoRA) | deepseek41 | 5120 | 40 | 4 (sinkhorn 20) | 129280 | 404G | YES (`deepseek41.cpp:1839`, after `build_hc_post`) | **NO**: `llama-dsv41-engram.cpp:832` asserts on a token batch |

Consequences:

- **Qwen4 → Q38FN is "same family" in the strong sense.** Both models share the arch and the tokenizer, so hidden-state pairs align token-for-token and text handoffs are exact. The map is 2048→2560, a semi-orthogonal 2560×2048 matrix.
- **Qwen ↔ DS41F needs pairing at the sentence or pooled level.** The tokenizers differ, which is how TransLatent fits it on web docs.
- **Only Qwen4 fits a G4 in HF bf16.** Qwen4 bf16 is about 70 GB, as the Platonic screen showed. Q38FN (about 190B) and DS41F (404G even at MXFP4) **cannot** run in HF on Colab. Their Phase 0 must use llama.cpp on the CPU.

## 3. Comparing the four mechanisms

On the steered state: in the hyper-connection archs, the residual is `hc×d` wide. An `n_embd` vector added with `ggml_add` broadcasts into all 4 streams. I infer that it is ≈4× effective after the hc-mean or head collapse, which is not measured, so α has to be calibrated per arch.

| | (i) 1-D per-layer additive vector (control-vector style) | (ii) Procrustes / TransLatent rotation `R(h_src−μ_src)+μ_tgt`, injected or α-blended | (iii) K-vector soft prefix via `llama_batch.embd` | (iv) Trained low-rank projector (Colab) |
|---|---|---|---|---|
| Same-model 8070→8070 | Mean dead-end direction or per-instance diff `d_i = h(task+traceA) − h(task)`. Needs the `build_cvec` fix plus a per-seq vector. **Note:** a server slot fork or prefix cache already gives the *full history* at near-zero prefill cost. A latent only pays off if the history is meant to be *dropped*. | R = I, so this reduces to (i) | Frozen reader: intake-3891 reports input-embeddings-only stall near the 20% no-context floor and recover only with reader adaptation (73.5%) | Overkill |
| Qwen4↔Q38FN | Vectors are not shared (d 2048 vs 2560). Each receiver needs its own vector, or a vector mapped through (ii). | 2560×2048 fp32 = 20 MiB. Fit on token-aligned pairs on CPU in seconds. | Same 20% floor; PLE sees fake image tokens | Only if the (ii) transfer ratio is <50% while within-model signal exists |
| Qwen4↔DS41F | DS41F receiver: works today, but only one vector per server process, set at startup | 5120×2048 = 40 MiB each way; pooled pairing | **Impossible without engram surgery** (assert at :832) | Needs DS41F activations: CPU capture only, which is slow |
| Per-handoff host cost | ~0 | One GEMV of 4-21 MFLOP, **host-side numpy, <1 ms**. The rotation **never enters the graph**: rotate offline, then inject as an additive vector through (i). | Encoder pass plus K rows | One projector forward |
| Per-token receiver cost | One add of `hc·d` per steered layer: Qwen4 4·2048·40 ≈ 0.33 M adds/token, against ≈6 GFLOP/token for 3B active (≈0.005%). The cost is noise on Zen 5 and on MI210 gfx90a (elementwise). | Same as (i) | K extra prefill positions | Same as (i) |
| Tensor size | Qwen4 39×2048×4 B = 312 KiB; Q38FN 47×2560×4 = 470 KiB; DS41F 39×5120×4 = 780 KiB per vector set | 16/20/40 MiB, host-only | K·d·4 B (K=32, Qwen4: 256 KiB) | MBs |
| Verdict | **Primary test vehicle** | **Use as a host-side mapper into (i)** | **DROP** for frozen readers; monitor only with a reader-LoRA (the per-request LoRA plumbing exists) | **DEFER** (~120 problems would overfit; 1-3 G4-h only after 0A or 0B passes) |

## 4. Runtime audit: what exists vs the exact diff

What exists:

- `llama_set_adapter_cvec` is a public C API (`include/llama.h:764`).
- `llama_adapter_cvec::apply_to` does a `ggml_add` of one `[n_embd]` per layer for layers 1..n-1, with a layer range (`llama-adapter.cpp:22-29`).
- Setting it triggers a scheduler re-reserve.
- The CLI flags are `--control-vector[-scaled]` and `--control-vector-layer-range`.
- Server per-request `lora` is in `server-task.cpp:107/171`. LoRA-aware slot equality is at `server-context.cpp:973` and `:2548`.
- The embedding-batch path in the server exists only through mtmd. `zos2_overlap_eligible` bails on `embd` at `:6698`.

Required C++, roughly 150-250 LOC, **only after Phase 0 GO**:

1. **`qwen4exp.cpp` ~L530:** add `res_hc = build_cvec(res_hc, il);` before `cb(res_hc,"l_last",il)`. This is one line, and it is the *only* change Phase 0B needs, built in a scratch worktree and never on production. Verify the shape broadcast and calibrate the 4-stream scale.
2. **Per-sequence vectors.** Add a resident table `[n_embd, n_layer, n_slots]` (Qwen4: 312 KiB/slot) and an I32 per-token slot index as a graph input. Per steered layer do `ggml_get_rows → [n_embd,T]`, then `ggml_add`. That is about 80 extra graph nodes for 40 layers and needs no re-reserve per request. API: `llama_set_adapter_cvec_seq(ctx, seq_id, data, len, n_embd, il0, il1, scale)`.
3. **Server.** Add a task field `"steer": {id|b64, scale, layers}`. Include the steer hash in the slot, prefix-cache and fork equality, the same way `are_lora_equal` works.
4. **Spec decode.** The DFlash and MTP drafts are unsteered, so acceptance can drop. Measure it, or steer the draft too.
5. **Source-side capture.** The server cannot export a mid-layer final-token state; only the last layer is available via `want_last_layer_inp`. Add a route, or use the `cb_eval` capture on "l_last".

## 5. Phase 0: falsifiable screen with zero production C++

**Dataset.** 120 multi-path problems with *verifiable dead ends*: 80 code problems (LiveCodeBench/Codeforces-style, where the natural first approach TLEs or WAs on hidden tests) and 40 math problems with a known trap approach. Generate the source trace on :8070 off-peak with thinking ≤4k tokens. Keep only items where attempt A **fails verification** (tests, or exact answer). Tag each item's approach A with a fixed taxonomy (e.g. brute-force/greedy/DP-over-subsets/…), using an LLM judge plus a 50-item manual audit (target κ≥0.7).

Split the data:
- 40 calibration items (layer, α, and mean-vector fitting only).
- 80 evaluation items, frozen with hashes.
- A 30-item *no-dead-end* set where attempt A was correct, used as the corruption control.

**Arms for the receiver.** The receiver always gets the same ultra-short text: task plus exact symbols (≤40 tokens of handoff).

| Arm | What the receiver gets |
|---|---|
| T0 | Text only |
| T1 | T0 plus 30-100 tokens of **plain-text dead-end bullets** ("Tried A: why it failed") — **the bar to beat** |
| L1 | T0 plus the instance vector `α·d_i` |
| L2 | T0 plus the mean vector `α·d̄` (generic mode) |
| L3 | T0 plus a **shuffled** `α·d_j`, j≠i |
| L4 | T0 plus a norm-matched random vector |
| L5 | T1 plus `α·d_i` |
| F | Full history |

**Metrics** (all per-item and paired):
- Dead-end repetition rate: the receiver's first approach equals A, by tag.
- pass@1 (hidden tests / exact answer), greedy, with 3 seeds for the stochastic check.
- Thinking tokens to the first correct answer or to the cap, and total receiver tokens.
- Wall-clock ms end-to-end, including capture and rotation.
- Corruption rate on the no-dead-end set.

**Phase 0A (Colab G4, HF bf16 Qwen4, ≤1.5 G4-h, same model only).**
- Capture the final-prompt-token state at L ∈ {16, 20, 24, 28, 36}.
- Steer the generated positions with α ∈ {2, 4, 8}·σ_layer, swept on calibration only.
- Cap thinking at 2k tokens. Approximate load: 8 arms × 80 × 2k ≈ 1.3M tokens.
- Stop at 1.5 G4-h, or at any nonfinite output or identity mismatch (L0 with α=0 must be bit-identical to T0).

**Phase 0B (EPYC CPU, only if 0A is GO).**
- Scratch-worktree llama.cpp with the one-line `qwen4exp` fix.
- A single-process driver calls `llama_set_adapter_cvec` per item; the public API means no server changes.
- Fit Procrustes on CPU from 20k token-aligned pairs (Qwen4↔Q38FN) and 5k pooled-sentence pairs (Qwen↔DS41F) on a shared web or code corpus.
- DS41F as receiver uses its existing `build_cvec` and a mmap-shared GGUF in a separate `-np 1` process. Confirm RAM headroom before launch; do not touch :8074.
- The cross-model arms reuse the 0A arm set plus `R·d_i` against the receiver-native `d_i`.

**GO/DROP rules** (paired bootstrap 95% CI, plus McNemar, on n=80):

1. **Instance signal gate (0A).** L1 must cut dead-end repetition vs T0 by ≥15 pp, **and** beat L3 (shuffled) by ≥10 pp with CI-low >0. If it fails, the effect is a generic mode shift (as in the Platonic receipt). **DROP Path 1 entirely**, including (ii)-(iv), because there is no instance payload to transfer.
2. **Beat-text gate.** L1 or L5 must have dead-end repetition ≤ T1 **and** pass@1 ≥ T1 − 2 pp, **and** use ≥10% fewer total receiver tokens than T1, or L5 must give a pass@1 gain over T1 with CI-low >0. Otherwise **DROP**: text wins, it is already shipped, and it costs about 30-100 ms.
3. **Corruption gate.** On the no-dead-end set, pass@1 must not fall more than 3 pp below T0 at the chosen α. Otherwise reduce α once, then DROP.
4. **Cross-model gate (0B).** The transfer ratio, (effect of `R·d_i`) / (effect of the receiver-native `d_i`), must be ≥0.5 **and** must beat the shuffled `R·d_j`. Run Qwen4→Q38FN first and DS41F only if that passes. If the ratio is below 0.5 while gates 1-2 hold, consider (iv) at ≤3 G4-h; otherwise DROP the cross-model pairs and keep same-model only.
5. **Production gate.** Build items 2-5 from §4 only if gates 1-3 pass. Promotion additionally requires DFlash acceptance to stay within −5% of baseline.

**Out of scope / not verified here.** These were not checked: HF qwen4exp hc-stream semantics; the exact ggml broadcast shape at `res_hc`; MI210 residency of any of these models; and the DS41F second-instance RAM headroom. TransLatent's steering numbers come from attribute steering, not reasoning tasks.
