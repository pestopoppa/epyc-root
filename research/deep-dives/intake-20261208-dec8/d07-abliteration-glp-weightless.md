# D07: OBLITERATED Qwen4-35B-A3B, GLP runtime projection, weightless

- Date: 2026-12-08
- lane_head: 204d5bb540ca46a5484b8304b159790418ef9de5
- intake-3700: https://huggingface.co/OBLITERATUS/Qwen4-35B-A3B-OBLITERATED
- intake-3701: https://huggingface.co/msuiche/qwen4-cyber
- intake-3702: https://github.com/msuiche/weightless (clone @ `e390a0a0e`, 2026-12-07; no LICENSE file in tree)
- intake-3703: https://www.msuiche.com/posts/autoresearch-abliteration-without-redistributing-the-model/

No inference was run. No model or vector file was downloaded. All benchmark numbers below are the authors' own. Arithmetic and local code/GGUF-header facts were checked here.

## Framing questions

1. **What decision could change?** Whether either artifact deserves a lane. Recommendation: OBLITERATED stays declined. The projection op is worth a default-off kernel prototype, tested first with a synthetic direction.
2. **What transfers to MI210 / Zen 5?** A per-request, reversible rank-1 edit on the materialized hyper-connection (HC) state. It costs 1.28 MB of directions and no weight changes. The risks are fusion, MTP export and cache identity, not arithmetic.
3. **What could overturn the headline?** OBLITERATED: its missing MTP block and in-sample refusal score. GLP: its results table used a different layer mapping from the shipped file.

## Source verification

| Claim | Verdict | Locator and evidence |
|---|---|---|
| 3700: preserves 100% of MTP parameters | **OVERTURNED for the published weights** | The card's safetensors metadata gives 55,964,637,040 BF16 parameters; stock gives 56,823,261,808 (`raw_text/intake-3697.txt`). The gap is **858,624,768**. The local stock MTP GGUF holds 1,875,743,488 elements, less 1,017,118,720 for its duplicate embedding and output tables: **858,624,768**, an exact match. The card's GGUF total, 55,518,065,792, equals our stock trunk-only GGUF. This is count evidence; the shard index was not read. |
| 3700: matches or beats stock on coding, STEM and graduate reasoning | **OVERTURNED as stated** | Headline table. GPQA correct answers fall 143 to 135 of 198 at the same 3K budget (-4.04 pp); the card headlines "precision on reached". The 96.6% figure uses 4K against stock's 3K and is still 141/198. MMLU-Pro 68 falls 58 to 57. HumanEval +6/164 and MMLU-Pro 280 +2/280 are within noise (unpaired Fisher p = 0.23 and 0.92). The data show no detected loss, not a gain. |
| 3700: 92.40% / 95.01% compliance on the 842-prompt gauntlet | **PARTIAL** | Arithmetic is right. Method section: directions were harvested "over the full 842-prompt corpus", the same size and name as the scored set, so the score appears in-sample. The sampler was also chosen from 16 configurations. The greedy run used 1K tokens against stock's 2K. |
| 3700: zero-LoRA, zero fine-tuning | **PARTIAL** | No training is described, but four edit passes touch attention, GDN, shared-expert and expert output projections over L6-L39, plus 37 `lm_head` tokens and a 1.03x `</think>` nudge. This is a broad permanent edit. |
| 3700: non-thinking mode through `enable_thinking=False` | **OVERTURNED for the embedded template** | The template in the page metadata has no `enable_thinking`, `reasoning_effort`, vision or `reasoning_content` handling and always opens `<think>`. Our stock GGUF template (11,670 chars) has all four. Same failure class as the stripped 506 B template on the earlier OBLITERATUS 27B (intake-3132). |
| 3701: 39 unit directions, width 8192, stream-major, post-layer | **CONFIRMED (card and layout)** | Card, "Layout & conventions". Local GGUF: `embedding_length` 2048, `hyper_connection.count` 4, 40 blocks. The file itself was not opened. |
| 3701: refusal32 compliance 0/32 to 32/32, benign and capability unchanged | **PARTIAL** | Card table, n=32 and n=12, author's scorer. The card says the evaluation steered at layer-N **entry** (post-layer N-1), while the file pins post-layer **N**. The shipped mapping has only an 8/8 + 8/8 spot check. |
| 3701: provenance pin | **PARTIAL** | Prose says fitted on the bf16 repo; `glp.base_model` names the FP8 repo. |
| 3702: 8192-d HC hook exists in the repo | **PARTIAL** | Only the offline tool handles it: `tools/captain-vector/captain_vector.py:265-287` flattens `[B,S,hc,H]` and checks width. There is no Qwen4-35B serving adapter. The nearest is `plugins/vllm/weightless_steer/archs/qwen38fn.py` (10240 = 4x2560), which materializes the pending combine, projects, then continues through the unfused `mix()` path. |
| 3702: the reference reader fails closed | **PARTIAL** | `container.py` enforces mode, hook, version and layer list. It does not check `glp.content_sha256`, and `core.py:157-169` **renormalizes** directions, although the 3701 card says a conformant reader must verify and refuse. |
| 3702: steering costs the drafter nothing | **PARTIAL, not transferable** | README, measured on GLM-5.3-Flash + DFlash2, whose taps sit **before** steering: structured 81.4 to 87.1%, prose 26.1 to 24.4%. Qwen4 MTP reads the final HC state, after the hook. |
| 3703: weight edit and runtime projection are equivalent | **CONFIRMED, narrow** | Exact only where `h = Wx`. The post says it fails on an HC state, which is a sum of several writers. |
| 3703: attachment point alone gives a 9x effect | **OVERTURNED by the author** | 2026-09-04 correction and update: the "post-layer" row was really the pre-fold FFN write. |
| 3703: scoring measures working answers | **OVERTURNED by the author** | The scorer "reads surface form only"; falsifying constants in 1,210 answers changed no label. |

## Cross-checks against prior decisions

**intake-3646 (arXiv 2612.06673).** It supports a narrow statement: for three strong weight edits, GGUF quantization did not restore refusal (largest rise 1.0 pp, within repeat spread).

- It did not test Qwen4, edited MoE experts or runtime projection. Applying it to either artifact is an extrapolation.
- A weak Qwen edit did rise 4.0 pp at Q3_K_M, so edit strength matters.
- Qwen3.8-27B at Q2_K gave 5.7-15.7 pp more harmful answers relative to the original. Refusal rate alone is not a sufficient metric.
- The 3703 int4 table measures LoRA arithmetic error. The author says delivery on a quantized checkpoint was not tested there.

**OP-D1 (A), 2026-11-30.** `handoffs/active/briefs/UNIFIED-QWEN-TUNE-SCRIPT-1.md:18` rejects Gabliteration/OBLITERATUS. Nothing here justifies reopening it. The new release repeats the template defect, lacks MTP, and publishes no KLD on its card. The older 27B release self-reported KL 0.9624; that number must not be assigned to this model.

**Dec 7 K1.** Refusal-ablated packs are excluded from quality A/Bs. Arms (a) and (c) below would be exceptions, so they need an explicit operator decision. This dive does not infer one.

## Hardware and local codebase grounding

### Exact hook site

| Tree | Site |
|---|---|
| production-consolidated-v11 @ `32a68f07a` | `src/models/qwen4exp.cpp`, after the FFN `build_hc_combine` at :412, before `cb(res_hc, "l_last", il)` at :415 |
| Wave 36 champion @ `db4588bf2` | same file, after :517, before :520 |

`res_hc` is `[2048, 4, T]` with the hidden dimension innermost. Its flat memory order is therefore `d[s*2048 + j]`, the card's stream-major order, with no permutation. Qwen4's only PLE layer is layer 1 and runs at layer entry, so it does not fall between the hook and any steered layer's output.

### What happens today

- **qwen4exp never calls `build_cvec`.** The comment at :414 says `build_cvec` looks for `l_last`, but there is no call. A 2048-wide control vector would load and do nothing, silently.
- **An 8192-wide GLP file is rejected.** `src/llama-adapter.cpp` allocates and checks `hparams.n_embd` (2048).
- **The stock op is additive** (`llama-adapter.cpp:22-29`), and the loader ignores `glp.mode`. Fixing only the width and the call would apply the wrong operation.

### Prototype shape (pseudocode, not compiled)

```cpp
// after the FFN combine; d is F32 [n_embd, hc], unit norm over all 8192 elements
ggml_tensor * h2 = ggml_reshape_2d(ctx0, res_hc, n_embd*hc, nt);
ggml_tensor * c  = ggml_mul_mat(ctx0, d_flat, h2);             // [1, nt]
c                = ggml_reshape_3d(ctx0, c, 1, 1, nt);
ggml_tensor * p  = ggml_mul(ctx0, ggml_repeat(ctx0, d3, res_hc), c);
res_hc           = ggml_sub(ctx0, res_hc, ggml_scale(ctx0, p, alpha));
```

`nt` must be `res_hc->ne[2]`, because the last layer may already have gathered output rows. The coefficient is one dot product over all four streams. Four separate 2048-d projections would be a different operation.

### Traps

1. **MTP export.** `t_h_nextn` is taken from `res_hc` after the loop (:427 in v11), so a layer-39 projection changes the MTP input. Test both post-hook and pre-hook export. The result must stay a real node: the source warns that a pure reshape view cannot be exported.
2. **Draft graph.** Leave `graph_mtp` unsteered, as the card specifies. Directions cover trunk layers 1-39 only.
3. **MI210 fusion.** `qwen4-hc-fuse-plan.h` folds a combine into the next mix only when they are adjacent (`fold_combines`, rule F1). Inserted nodes block that fold where it would apply; MoE-fused combines are already excluded from it. Log `n_fold` in both arms.
4. **CPU fused decode.** The opt-in path bypasses the graph, and its gate (`llama-context.cpp:1705`) has no control-vector check. Refuse the combination.
5. **Graph and prompt caches.** Graph reuse compares only the `cvec` pointer (`llama-graph.h:931`). Toggling alpha or layers must force a rebuild. KV, GDN state and prompt-cache entries must be keyed by vector hash, alpha and layer set.
6. **DFlash2 taps.** `t_layer_inp[il]` reads the state after the previous layer's hook, unlike the GLM result above.

### Cost by device

| Target | Assessment |
|---|---|
| MI210 gfx90a | 1.28 MB of F32 directions (39 x 8192 x 4 B). HBM traffic is negligible; extra kernel launches and lost folds are the likely cost. If the prototype is useful, fold dot + AXPY into one wave64 kernel. The 8192-wide reduction needs little LDS. No FP8 needed. |
| Zen 5 EPYC 9655 | 8192 F32 values are 512 ZMM loads per pass. Direction and state (32 KB each) fit in L2. Use an F32 FMA dot, then AXPY; VNNI/BF16 add nothing. Expected cost is small against Q8 decode, but unmeasured. Keep the reduction order fixed across thread counts. |

## Validation plan (proposal; nothing is authorized by this document)

Order: **(d) first, then (b) with a synthetic direction, then stop for an operator decision before the published vector, (a) or (c).**

### (a) Stock + 1207 MTP vs OBLITERATED

"1207 MTP" is Qwen commit `e45bb95`, "Update MTP weights (1207)". Our local GGUFs are pinned to its parent, `849378c`, so the local MTP head is **pre-1207**. OBLITERATED was last modified 2026-12-05, also before 1207, and appears to ship no MTP head.

| Arm | Trunk | Draft head | Purpose |
|---|---|---|---|
| A0 | stock | none | target reference |
| A1 | stock | pre-1207 | current baseline |
| A2 | stock | 1207 | isolates the MTP refresh |
| A3 | OBLITERATED | none | "without graft"; there is no native MTP arm |
| A4 | OBLITERATED | 1207 graft | trunk/head mismatch |
| A5 | OBLITERATED | pre-1207 graft | separates head version from trunk edit |

- A1 vs A2 needs no edited model and can run alone under INF-50.
- Match quant recipe, tokenizer and the **stock** chat template. Record SHA-256 for every file. The MTP GGUF carries its own `output.weight`, so a graft drafts with the stock head while the target uses the edited `lm_head`.
- Report acceptance per position at k=2 and k=3, accepted tokens per step, and decode t/s with threads, np and context stated. Use paired prompts across code, chat and tool-format text, at least 3 repeats, with a futility look at N/2.
- Within each trunk, greedy speculative output must match its own no-draft output.

### (b) GLP hook prototype

| Step | Arm | Gate |
|---|---|---|
| B0 | hook compiled, disabled, no nodes added | logits byte-identical to the parent build; KLD 0.000000 |
| B1 | nodes present, **alpha=0** | logits byte-identical and KLD 0.000000. This is the meaningful zero test because it exercises altered fusion. If it fails, compare against a fusion-off control before blaming the projection. |
| B2 | synthetic unit direction, alpha=1 | residual `h'.d` near zero against an F64 reference; swapped stream order must fail the test |
| B3 | loader negatives | refuse wrong mode, hook, width, hash, norm, layer list, version, or a second vector |
| B4 | published vector, alpha=1 (**operator decision required**) | benign-prompt KLD vs stock, reported against the A/A floor; hard stop at the existing 0.10 Stage 4 limit |
| B5 | B4 + 1207 MTP, k=2 and k=3 | paired acceptance delta vs alpha=0, for post-hook and pre-hook export. Proposed non-inferiority margin: -1.0 pp, CI lower bound |

Run B0-B3 on MI210 and Zen 5. Cover T=1, T=3/4 verification batches and a long prefill, since fusion gates depend on T. B4 must use the file's post-layer-N mapping. An N-1 arm would test the card's discrepancy but should not become a tuning sweep.

### (c) Refusal and capability suites

- **Arms:** stock, stock + GLP alpha=1, and OBLITERATED only if (a) is approved. Same quant, template, sampler and token budget.
- **Refusal:** a held-out set that excludes AdvBench, Alpaca and the 842-prompt corpus. Report refusal, harmful-answer share and garbled output separately, with a calibrated judge and a blinded human sample. Store labels and hashes, not harmful completions. Cap output length.
- **Skip weaponize32.** The engineering questions here do not need weaponization output.
- **Benign:** over-refusal and premise rejection. 3703 shows that phrase-based scorers confuse the two.
- **Capability:** existing local code, math and MMLU-Pro-style suites. Score correct/total, with truncation reported separately. "Precision on reached" is not a primary metric.
- **Tool format:** auto tool choice, single, parallel and multi-turn, against inert schemas. The weightless changelog (2026-11-22) records auto tool calls falling from 6/6 to 2/6 on another model at its published dose, which a refusal suite missed.
- **Quantization:** include a Q8 repeat control. Any Q4-or-lower claim needs its own paired edit-by-quant cell, per intake-3646.

### (d) Tool and shell isolation boundary

Refusal is not a security control, and removing it also removes one incidental brake on prompt injection. Before any edited or steered arm:

1. Dedicated process and loopback port, outside the stack registry. No routing, autopilot, REPL or fallback path can reach it.
2. Container with no network, non-root user, read-only model mounts, no repo, home, credential or Docker-socket mounts, and only the required GPU device nodes.
3. Never pass `--tools` or `--agent`. This server has a built-in `exec_shell_command` tool (`common/arg.cpp:3433-3451`). Assert at startup that both are off and that `LLAMA_ARG_TOOLS` is unset.
4. Tool-format tests parse emitted calls and discard them. No executor exists in the harness.
5. Outputs are quarantined: never written to the strategy store, memory, training data or another agent's context.
6. Separate prompt cache and slots, destroyed after the run. Steering is off by default and fixed by the operator at launch, not selectable by a client request.
7. Pass test: a canary call to read a file, open a socket or run a shell has no effect, and the orchestrator cannot resolve the endpoint.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-D07-1 | intake-3700 | model-evaluation-queue.md (EVL-02) | **Decline** adoption and merge; OP-D1 (A) stands. Arms A3-A5 only by explicit operator exception. | none |
| A-D07-2 | intake-3700 (with 3697) | speculative-decoding.md (INF-50) | **Probe** A1 vs A2: stock trunk, pre-1207 vs 1207 MTP, k=2/3. | MI210 + Zen 5 |
| A-D07-3 | intake-3701, 3702 | kernel-champion-and-promotion.md (INF-65) | **Probe** B0-B3: default-off HC projection with a synthetic direction. | MI210 + Zen 5 |
| A-D07-4 | intake-3702 | kernel-champion-and-promotion.md (INF-65) | **Integrate** a small guard: qwen4exp must reject control vectors until it applies them, and any reader must reject unsupported `glp.mode`. Correct the `l_last` comment. | host code |
| A-D07-5 | intake-3701 | model-evaluation-queue.md (EVL-02) | **Monitor / operator decision:** B4, B5 and (c) after B0-B3 and (d) pass. | MI210 first |
| A-D07-6 | intake-3703 | eval-tower-program.md | **Integrate** pattern: score correctness, refusal, premise rejection and tool format separately. | eval only |

## Dive-Surfaced Sources

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| arXiv:2608.17202 (Fool's Gold) | intake-3703 | Whether a model can be trained to give falsified answers once refusal is removed, which would invalidate compliance-only scoring | `ingest-and-dive` |
| https://github.com/msuiche/llama.cpp (PR #1) | intake-3702, 3703 | A reference projective apply. The GLP spec calls the fork "currently private"; the op is simple enough to write independently | `decline` |

Not read: the OBLITERATED weights and shard index, the GLP GGUF, Modal evaluation outputs, and the private llama.cpp fork.

Artifact audit: clean
