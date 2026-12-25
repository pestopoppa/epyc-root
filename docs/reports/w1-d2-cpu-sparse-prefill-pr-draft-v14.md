> **STATUS: INTERNAL PR STAGING DRAFT (v14@3be46ad2a, 2026-12-25) — DO NOT SUBMIT UPSTREAM WITHOUT OPERATOR FINAL TEXT SIGN-OFF**
> **AI-Assisted Disclosure (mandatory per operator Round-2 policy):** This internal PR staging draft and its source reconciliation were drafted with AI assistance under human operator direction, verification, and final review.

# W1 / D2 CPU sparse final attention for DSA prefill

Generic DSA for DeepSeek-V3.2 landed in [llama.cpp #23346](https://github.com/ggml-org/llama.cpp/pull/23346). The D2 handoff distinguishes top-k selection in prefill and decode from the cost of final attention over the full KV cache with a dense mask. The former GLM-5.2 target was dropped in the 2026-10-29 audit. Select an available DSA model supported by the upstream baseline and candidate before specifying model runs. [D2 handoff](../../handoffs/completed/llama-cpp-dsa-contribution.md).

## Fork source at `3be46ad2a`

- `src/llama-graph.cpp:3362–3365` attaches top-k indices and the base mask to flash attention when available. `ggml_cpu_try_flash_attn_ext_sparse_topk` in `ggml/src/ggml-cpu/ops.cpp` uses selected KV rows for eligible inputs. The default-on `GGML_CPU_FA_SP_PREFILL` tiles more than 64 query rows in tiles of up to 64, bounded by scratch space. Setting it to 0 restores the row-cap decline.
- In `ggml/src/ggml-cpu/ggml-cpu.c:4511–4575`, default-on `GGML_CPU_QSA_MASK_ELIDE_PREFILL` extends planner mask elision above 64 rows when sparse prefill is enabled and the node passes the type, shape and mask-chain checks. Setting it to 0 restores the planner cap. If sparse dispatch declines, `ops.cpp:19489–19496` rematerializes any elided mask before fallback.
- The 2026-11-19 handoff describes a separate upstream candidate that routes hinted CPU nodes to an existing row path via `n_kv_max`. Check current upstream HEAD for an equivalent optimization and confirm where the CPU gap remains before choosing the smallest upstream patch. The fork findings are source-only. Upstream HEAD profiling, benchmarks and correctness runs remain pending.

## Evidence and submission checklist

- [ ] Pin clean upstream HEAD and verify the remaining gap. With an approved supported model, profile one prefill batch and one single-token decode at fixed `indexer_top_k` across KV lengths. Confirm path engagement and isolate final-attention cost.
- [ ] Compare CPU outputs against a dense masked oracle on identical selected rows. Cover the row-cap boundary, tiling, and dense fallback after mask elision in `test-backend-ops`, including cross-backend consistency. Check bit-exact perplexity as required by D2, run `llama-bench` for prefill and decode at 32K/64K/128K, and record versions, shapes, threads, and repeats. Run full local CI before submission.
- [ ] Confirm MIT-compatible provenance and retain required notices. Apply author `Signed-off-by` trailers if DCO applies. Confirm the current requirement before submission. Search for duplicates, discuss the feature with maintainers as appropriate, and scope the initial PR to CPU. [MIT license](https://github.com/ggml-org/llama.cpp/blob/master/LICENSE) · [Contribution guidelines](https://github.com/ggml-org/llama.cpp/blob/master/CONTRIBUTING.md) · [PR template](https://github.com/ggml-org/llama.cpp/blob/master/.github/pull_request_template.md).
- [ ] Daniele reviews the evidence, authors the external text in his own words, completes the upstream template’s Requirements and AI usage disclosure, and gives final text sign-off before submission.
