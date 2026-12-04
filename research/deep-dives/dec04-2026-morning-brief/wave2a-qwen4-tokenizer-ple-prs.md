# Wave 2A — Qwen4 Reference Forward, Tokenizer Security & llama.cpp PLE PRs (2026-12-04)

lane_head `5c00afcea55ad5593770f39084647bcb210fd2de` · wave `wave2` · shard `wave2a` · JSON: `/mnt/raid0/llm/tmp/dive-dec04-2026/wave2_shards/wave2a.json`
Anchors: 21/21 pass `check_quote.py` (exit 0, found + numeric_ok). Read depth FULL for all 4 entries.

## Verdicts

| id | source | verdict | nov/rel/cred | bears_on |
|---|---|---|---|---|
| intake-3471 | transformers PR #51678 "Add qwen4" (merge e5f7ee36) | adopt_component (golden oracle) | med/high/4 | 3431, 3433 |
| intake-3472 | Qwen4 README §Tokenizer | adopt_patterns | med/high/4 | 3431 (SEC-ART-4) |
| intake-3473 | llama.cpp PR #33380 PLE conv simplify (merge 7dca4a8d) | adopt_component | low/high/4 | 3433 |
| intake-3474 | llama.cpp PR #31185 external PLE loading (merge 5f490d7b) | adopt_component | med/high/4 | 3433, 3431 |

## Per-entry findings

**intake-3471: transformers #51678.** This is a reference forward with no kernels. `qwen4` (dense, e.g. Qwen4-27B) is Qwen4Exp with PLE and MoE removed: GDN + QSA + 4-stream hyper-connections + dense SwiGLU, `intermediate_size` 12288. `qwen4_moe` is an empty subclass of `qwen4_exp`, and `conversion_mapping` maps `qwen4_moe_text -> qwen4_exp_text`. So Qwen4-MoE GGUFs belong in the existing llama.cpp `qwen4exp` graph. The MoE class defaults (512 experts, top-10, indexer 4x256, hc_lowrank 320) are **not** the shipped 35B-A3B shape. The checkpoint config overrides them to 256 / 8 / 4x128 / 256, which matches intake-3431. Both qwen4 types map to `Qwen3_5Tokenizer` (the conventional tokenizer), **not** the tiktoken reference.

**intake-3472: tokenizer drift, settled for SEC-ART-4.**
- Control-token IDs do not drift. Both paths emit `248045 <|im_start|>`, `248046 <|im_end|>`, and generation-prompt `248068 <think>`.
- The drift is confined to control-looking text inside content. For user `<think>`:

| path | tokens |
|---|---|
| reference | `[361 ' <', 26003 'think', 29 '>']` |
| compat + `sanitize_control_tokens=True` | `[220 ' ', 13314 '<th', 741 'ink', 29 '>']` (safe but off-distribution) |
| compat without sanitize | not printed in the README; presumed to map content `<think>` to control ID 248068, which is the injection risk. PARTIAL: must be measured. |

**intake-3473: #33380 is where `{k,1,hc_dim}` comes from.**
- `ple_conv1d` is now 3D `[kern,1,hc_dim]` with `TENSOR_ALLOW_RESHAPE`, so old 2D GGUFs still load (same nelements). The op map changes `SSM_CONV -> MUL_MAT`.
- The per-tap loop (roughly 28 nodes) becomes `im2col` + batched `mul_mat` (roughly 7 nodes).
- #33626 already shows the 3D line as context, so #33380 is its ancestor.
- Our fork @32a68f07a still has the 2D shape, the SSM_CONV op map and the per-tap loop (qwen4exp.cpp L211, llama-arch.cpp L873).
- **OVERTURNED:** the PR body says "no permute/cont is required". The merged diff keeps `ggml_cont(ggml_permute(y,2,1,0,3))`.

**intake-3474: #31185 adds `--shard`/`--ple` and `--ple-only`/`--no-ple`.**
- The loader appends extra shards after the numbered backbone.
- A shard holding only `per_layer_token_embd.weight` can override the backbone's table and relaxes split-order checks. A backbone split holding only that tensor can be missing from disk.
- **The brief's premise is NOT in the source.** #31185 touches no buffer placement and no mmap or offload policy. Host residency under GPU offload comes from code that already existed:
  - `per_layer_token_embd` is `LAYER_INPUT`/`GET_ROWS`, and `llama-model.cpp` L1423 always keeps the input layer on CPU.
  - Our fork adds `TENSOR_READ_LAZY` row-on-demand mmap for it (qwen4exp.cpp L148).
- Qwen4exp is not in the PR's model list. It should work, because the fork uses one flat table and asserts a single PLE layer, but this is untested.
- Integration risk: lazy byte ranges are tracked "per file index" (loader.h L194), and #31185 decouples `file_idx` from the split index.

## Performance principles & Dual-HW applicability

| item | EPYC 9655 (Zen 5, AVX-512, NPS4) | MI210 (gfx90a, wave64, 64 KB LDS, no FP8/FP4) |
|---|---|---|
| HC 4-stream residual (3471) | 4x residual bytes per token, negligible for bandwidth; 2 tiny mix ops per block are fusion candidates | launch-bound without HIP graphs; fewer nodes helps capture |
| Dense Qwen4-27B (3471) | all ~27B params read per token, so bandwidth-bound like Qwen3.5-27B | fits HBM at Q8_0; standard GEMV path |
| PLE conv im2col+mul_mat (3473) | decode is ~8192 4-element dots, trivial; node-count cut reduces thread barriers | K=4 batched GEMV wastes most of a wave64 reduction; a custom dilated depthwise kernel (one lane per channel) is better if the conv is >1% of decode |
| External PLE (3474) | ~20B-param table under lazy mmap gives random 256–512 B row reads; prefault on the serving NPS4 node | table stays on CPU by design; ~16 rows/token is ~4–8 KB/token over PCIe, negligible vs 24 GB/s; HBM holds only the backbone |
| Tokenizer (3472) | hardware-independent; binds every llama-server lane through llama-vocab 'qwen4' pre | same |

## Claim ledger

| entry | idx | status | note |
|---|---|---|---|
| 3471 | 0–3 | CONFIRMED | merge 2026-12-03T13:03:23Z; +6977/−0, 24 files, 20 commits; label "New model"; body has no rationale |
| 3472 | 0,1,2,3,4,6 | CONFIRMED | tiktoken + trust_remote_code; Qwen3.5 BPE; reference 3 tokens vs compat 4 tokens; control IDs identical; typed tool args need tools= (5.24.0) |
| 3472 | 5 | PARTIAL | unsanitized compat output not shown in source |
| 3473 | 0,1,2,4 | CONFIRMED | 2 files +11/−27; 3D ALLOW_RESHAPE; im2col+mul_mat; no PLE perf data |
| 3473 | 3 | **OVERTURNED** | permute+cont remains |
| 3474 | 0,1,2,4 | CONFIRMED | 16 files +313/−93; --shard; ple-only/no-ple conversion; aliases |
| 3474 | 3 | PARTIAL | Qwen4exp not listed; inferred from tensor naming |

## Derived actionables

| ledger_id | action | disposition |
|---|---|---|
| D4-W2A-01 | transformers e5f7ee36 BF16 golden-logit oracle for the qwen4exp KLD gate (sandboxed, CPU 24T) | immediate |
| D4-W2A-02 | registry: Qwen4 dense ≠ Qwen4-MoE graph (no PLE / dense FFN) | knowledge_only |
| D4-W2A-03 | SEC-ART-4 token-ID diff gate. PASS = no ID ≥248044 from content AND `<think>` → [361,26003,29] | immediate |
| D4-W2A-04 | orchestrator applies schema typing to tool args itself (older parsers return strings) | monitor |
| D4-W2A-05 | cherry-pick #33380 before #33626; 2D/3D GGUF load + KLD + test-backend-ops IM2COL/MUL_MAT on CPU & gfx90a | immediate |
| D4-W2A-06 | MI210 PLE-conv microbench: old vs im2col vs custom wave64 depthwise kernel | monitor |
| D4-W2A-07 | backport #31185; --no-ple Q4_K_M + --ple-only Q8_0 KLD; skipped-split + lazy-read test; verify CPU buffer with -ngl 99 | immediate |
| D4-W2A-08 | EPYC quarter-box PLE NUMA prefault vs cold (24T, np1, ctx4k, tg128) | monitor |

## Dive-surfaced sources

| url | settles | bears_on | recommend |
|---|---|---|---|
| github.com/huggingface/transformers/tree/main/src/transformers/models/qwen4_exp | exact PLE n-gram hash + HC math inherited by qwen4_moe | intake-3433 | ingest-and-dive |
| huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/encoding_qwen4.py | reference control-token handling for the SEC-ART-4 gate (read, do not execute unsandboxed) | intake-3431 | ingest-and-dive |

Artifact audit: clean
