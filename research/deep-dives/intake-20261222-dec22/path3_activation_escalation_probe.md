# Path 3 (Option B): source-model residual activation probes for escalation and dead-end detection

Date 2026-12-22. Read-only dive. Nothing was run against live servers, and no repo or handoff file was edited.
Pinned reads: llama.cpp `b50185a54` (v13.1, 2026-12-13); the orchestrator `main` view; root `c20d6920b`.

## 0. Bottom line

- **The serving seam already exists and is free on 2 of 3 fleet models.** The "v10 exposes no per-layer hidden states"
  premise in the intake-1522 and intake-1526 verdicts is **stale**. The current build has the staging API
  `llama_set_embeddings_layer_inp` / `llama_get_embeddings_layer_inp` (`src/llama-ext.h:207,211`). DFlash2 already
  turns it on for the target's `target_layer_ids` (`common/speculative.cpp:976`) and reads it every process step
  (`:2069-2080`). Both `:8070` (Qwen4-35B-A3B, `--spec-type draft-dflash`) and `:8083` (Q38FN, `draft-dflash`) therefore
  **already copy layer-L residual rows to host on every prefill ubatch**. Returning the last prompt token's row means
  reading 8 KB that is already on the host, with no new graph output and no new D2H. `:8074` (DS41F-1214, CPU, no
  draft) supports the tap (`src/models/deepseek41.cpp:1756`, hc_mean), but it needs a launch-time enable.
- **The governance block is gone.** The TD-35 operator ruling of 2026-12-15 unfroze P1.5.2, TR-4, TR-5 and LRC
  (`handoffs/active/routing-program.md:118`).
- **The evidence is weaker than the plumbing.** intake-1522 reaches AUROC 0.64-0.91, falls with reasoning budget (0.78 to
  0.64 on gpt-oss), and is beaten or tied by TF-IDF or prompt length in several rows. It covers math and code only, has
  no agentic traffic, and has no probing during generation. intake-1526 shows that **foreign encoders do as well as or
  better than self**. That is the key threat: `:8198` KnowLine-4B is itself a foreign encoder. Treat Path 3 as a cheap,
  falsifiable add-on, not a replacement for KnowLine.

## 1. Three distinct problems (do not conflate)

| | (a) Pre-generation triage | (b) Mid-turn dead-end / loop / wrong-track | (c) Cross-model portability |
|---|---|---|---|
| Signal point | last prompt token of turn 1, layer L in roughly the mid-to-late 40-75% depth band (1522 Table 4) | last prompt token of **each** REPL turn k≥2 (prefill of history + tool output), optionally accepted-token rows during decode | the same vectors, rotated into a shared frame |
| Label | frontdoor answer fails, or the consultant flips it to pass (policy-specific) | trajectory is a dead end: no new passing test / same error class / eventual escalation within k more turns | as (a)/(b) |
| Payoff | skip a doomed frontdoor attempt (whole turn) | abort 4-6 wasted turns early; escalate or replan | no retraining per model swap |
| Evidence | 1522 / 1526: AUROC 0.7-0.88, math/code/QA | **none in literature for agentic multi-turn** (1522 §6 excludes "during generation") | TransLatent: 93.5% *next-token loss-gap* recovery, mid-depth, 20 std models; **no HC models, no probe-transfer result** |
| Competitor already live | KnowLine `ingress` / `thinking_tier` route (77.66% acc) | `generation_monitor` (entropy, repetition, perplexity heuristics, `src/generation_monitor.py:47-52`) + KnowLine `post_specialist` gate @0.68 | EG2 text-embedding probe (model-agnostic by construction) |

(b) is where the most turns are lost. It is also where a residual probe is most plausibly orthogonal: the model's state
after reading its own failed tool output, versus logprob entropy, which only sees surface uncertainty. It is
**unproven**, so the plan below runs (b) as a separate track and holds it to its own gate.

(c) The useful part of failure prediction that transfers is mostly prompt difficulty/consensus. 1526's "foreign ≥ self"
and the "Masked by Consensus" paper (2604.12373) both say so, and coarse ~10-100-PC geometry plausibly keeps that part
(Plato's Key / TransLatent). The policy-specific part, the disagreement subset where model A fails and model B passes,
is exactly what an orthogonal rotation fitted on generic text has no reason to keep. Caveats: qwen4exp and deepseek41
taps are `hc_mean` over hyper-connection streams (`qwen4exp.cpp:469`, `deepseek41.cpp:1756`). TransLatent tested no HC
model, and Q38FN/Qwen4 versus DS41F differ in width (2048 vs DS41F's not-yet-verified width; read `*.embedding_length`
from the GGUF). **Falsifier:** if the rotated probe does not beat an EG2@256 text probe, portability is moot, because
the text probe is already portable and costs nothing.

## 2. Honest comparison vs the live stack

- **KnowLine-4B-Gen5.5 + multitask r8 LoRA on `:8198`:** 77.66% test accuracy (+16.54 pp over zero-shot, 61.12%), macro-F1
  65.68%, Tier-3 71.65% accuracy, `T*=2.60` calibration (ECE 0.105), **p50 31.51 ms / p95 32.15 ms** on GPU
  (`routing-program.md:46-49`). It is one extra model call per gate on shared MI210 ROCm0, and it reads text only.
- **Residual probe:** costs zero extra model calls. The tap read is about 1 µs (8 KB memcpy), the dot product
  (2048 MAC) takes nanoseconds, and base64-f16 JSON takes about 10 µs. The latency saved is only about 32 ms per gate,
  which is not the selling point. It adds genuinely new signal only in three cases:
  1. **Policy-specific self-knowledge**, measured on the disagreement subset (rows where KnowLine's text view says "easy"
     but this policy fails).
  2. **Per-turn state after tool output** for (b), at no marginal cost per turn, where KnowLine would need one call per
     turn per transition.
  3. **Stacking:** KnowLine's calibrated score plus the probe score in a 2-feature logistic regression. If the stack
     gains less than 0.02 AUROC over KnowLine alone, the probe is a duplicate. **DROP.**
- **generation_monitor:** training-free entropy/repetition. RTG-ASK-1's existing convention (probe beats entropy-only
  by ≥0.05 AUROC, `routing-program.md:81-84`) is the bar for (b).

## 3. Exact llama.cpp serving seam (MI210 / Zen5)

**Existing symbols:**
- `llama_context::set_embeddings_layer_inp(lid, enable)` (`src/llama-context.cpp:1641`) sets
  `cparams.embeddings_layer_inp[lid]` (`src/llama-cparams.h:68`) and **`sched_need_reserve = true`** (:1649).
- The graph marks the tap as an output via `ggml_set_output(t_layer_inp[il])` (`src/llama-graph.cpp:1901-1905`). Models
  that populate `res->t_layer_inp`: qwen35moe, qwen3next, qwen4exp, deepseek41, qwen3 and others (16 files).
- `llama_context::extract_layer_inputs(res, token_offset, n_tokens)` (`src/llama-context.cpp:3587`) issues one
  `ggml_backend_tensor_get_async` of **all ubatch rows** into `embd_layer_inp[il]` and marks `sync_tracker`.
- `llama_get_embeddings_layer_inp(ctx, lid)` (`src/llama-context.cpp:5824`, exported in `src/llama-ext.h:211`) returns
  the host pointer after a sync.
- The graph-reuse key compares cparams (`src/llama-graph.h:948`).

**Server insertion point:** `tools/server/server-context.cpp` around **7505-7521**. This is the
`SLOT_STATE_DONE_PROMPT` → `SLOT_STATE_GENERATING` transition, after `maybe_create_end_checkpoint(slot)` and before
`common_speculative_begin`. The row index is `tok_idx = slot.i_batch - off` (:7521). Copy
`llama_get_embeddings_layer_inp(ctx_tgt, L) + tok_idx*n_embd` into a new
`server_task_result_cmpl_final::probe_vec` (`server-task.h:440`). Emit it in `to_json_oaicompat_chat()` only when the
request sets `"return_residual": L`. Sampling has already synchronized `ctx_tgt`, so no extra stall.

**DFlash2 / HIP-graph safety rules:**
1. **Never toggle per request.** Toggling forces `sched_need_reserve` and changes the graph-reuse key, which triggers
   reserve plus HIP-graph recapture. The comment at :1648 notes that DFlash acceptance dropped to zero without this
   reserve. Fix the tap set at launch (proposed env: `LLAMA_SERVER_PROBE_LAYERS`).
2. **Zero-cost path:** choose L ∈ the drafter's `target_layer_ids` (from the DFlash2 GGUF metadata). The tap is already an
   output and already copied D2H, so the graph is unchanged and the DFlash/HIP-graph risk is 0.
3. **Extra layer outside the DFlash set:** adds one more graph output (static, captured once) plus a D2H of
   `n_ub × n_embd × 4 B`. For ub=1024 and d=2048 that is 8 MB per prefill ubatch, about 0.3-0.5 ms over PCIe, which is
   under 1% of a prefill ubatch. It is about 8-56 KB per decode/verify step, which is negligible but nonzero. A
   last-row-only `ggml_get_rows` tap would cut this further, at the cost of a graph change.
4. **Do NOT use `cb_eval`.** `ggml_backend_sched` splits each graph at every "needed" node and calls
   `ggml_backend_synchronize` (`ggml/src/ggml-backend.cpp:2110-2141`). The existing `LLAMA_CB_EVAL_NODE_HASH` hook
   (`server-context.cpp:47-125`) is diagnostic only for this reason. It breaks HIP-graph batching and the GPU-ZOS
   overlap.
5. **`:8074` CPU:** there is no graph capture. The cost is an extra 2048 × d × 4 B memcpy per ubatch (a few ms at
   ub=2048), under 0.5% of a CPU prefill ubatch. It **requires a restart** (stack change).

**Risks to verify:**
- **(i)** that `token_offset` row order equals batch order under `-np 4` split_equal ubatching (DFlash asserts
  seq-contiguity only for dev-inject, `llama-context.cpp:3026-3034`);
- **(ii)** that dev-inject mode still populates the host `embd_layer_inp`;
- **(iii)** `qwen4exp` `layer_inp_attn_mix` semantics (:463).

## 4. Prototype and falsifiable test plan

**P0 (offline, no live endpoints):** extract vectors off-stack with the same build (a CPU `llama-server` or a small
`llama-ext` tool, `taskset 36-41`), using the same GGUFs. Parity check: the tapped vector must match a
standalone-decode vector with cosine ≥ 0.999.

**Corpora:**
- (a) Frozen DM-PER-TRANSITION dataset `EIR@00089b952` (5,090 rows, SHA `7e59226c…`), same 80/10/10 split; label =
  frontdoor-fail / escalation-needed.
- (b) Frozen E23 / routing failure trajectories. Dead-end label = no progress (new passing test, or a changed error
  class) within the next 3 turns, or eventual escalation after ≥4 turns. Labels are fixed *before* any activation is
  extracted.

**Probe:** a no-bias linear L2 logistic probe. Sweep (L ∈ DFlash taps ∪ {40, 55, 70%}, last 0-4 template tokens, α) on
val only, then Platt-scale.

**Arms on the identical test and Tier-3 rows:**
1. residual probe;
2. KnowLine r8 at `T=2.60`, using P(escalate) as the score;
3. text-only EG2@256 linear probe, plus length and TF-IDF;
4. **shuffled-label control**;
5. `generation_monitor` entropy-only (track b);
6. KnowLine + probe stack;
7. (c) Qwen4-trained probe rotated by the TransLatent Procrustes map into Q38FN and DS41F, versus native probes on
   those models.

Statistics: paired bootstrap, 2,000 samples, with 95% CIs.

**GO / DROP rules (pre-registered):**
- **Pipeline sanity:** the shuffled control must have AUROC ∈ [0.47, 0.53]. Otherwise the pipeline is invalid; STOP.
- **(a) GO** needs all of the following:
  - probe AUROC beats text-only EG2 by ≥ 0.03 (CI lower bound > 0);
  - the stack beats KnowLine alone by ≥ 0.02 (CI lower bound > 0);
  - disagreement-subset AUROC ≥ 0.60;
  - ECE ≤ 0.05 after Platt.

  Anything else is a **DROP**, recorded as "duplicates KnowLine".
- **(b) GO** needs ≥ 0.05 AUROC over entropy-only, **and**, at ≤ 5% false-abort rate on successful trajectories, a flag
  on ≥ 30% of dead ends by turn 2 with a median of ≥ 2 turns saved. Otherwise **DROP**.
- **(c) GO** needs the rotated probe to keep ≥ 80% of the native probe's AUROC − 0.5 margin **and** to beat EG2 text by
  ≥ 0.02. If the rotated probe is ≤ EG2 text, **DROP** and ship the text probe as the portable baseline.
- **Serving GO** (only after a or b passes):
  - cosine parity ≥ 0.999;
  - p50 latency delta ≤ 0.5 ms;
  - DFlash acceptance within ±1%;
  - unchanged HIP-graph capture count;
  - the change is a feature-flagged request field that is off by default.
