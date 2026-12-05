# W4-A: no-NCCL LoRA adapter sync (3568) and delta weight sync (3569) (Stage-2b, new entries)

lane_head `d6f22d341b7830db458b517f1aaf3f8b1913129d`. JSON: `/mnt/raid0/llm/tmp/dive-dec05-2026/wave4_shards/wave4a.json` (38 anchors, all passed check_quote found + numeric_ok against the anchor quote). Builder: `/mnt/raid0/llm/tmp/dive-w4a/build.py`; arithmetic: `/mnt/raid0/llm/tmp/dive-w4a/blocks.py`. Context: w2c, w3b (AsyncGRPO needs vLLM + NCCL + sampler logprobs).

## Bottom line

1. **The no-NCCL path is a file path plus an HTTP call.** Trainer saves the adapter to `<output_dir>/.vllm_lora/trl-policy-v{N}`, publishes by atomic rename, POSTs the path to vLLM `/v1/load_lora_adapter`; rollout servers read the same path (shared FS; on HF Jobs a Storage Bucket FUSE mount). TRL v1.14, PR #7017. TRL decides adapter-only mode by reading `lora_config` from `/server_info`; DoRA, `modules_to_save` or rank above `--max-lora-rank` fall back to merged-weight sync.
2. **Rollout servers must still be vLLM as shipped** (`VLLM_ALLOW_RUNTIME_LORA_UPDATING=1`, `VLLM_SERVER_DEV_MODE=1` for `/pause /resume /server_info`, `--logprobs-mode processed_logprobs`, `--max-loras = max_staleness+2`, vLLM pinned v0.27.1).
3. **llama-server cannot serve the adapter-load call as shipped.** `POST /lora-adapters` only sets scales of adapters loaded at startup with `--lora` (`tools/server/README.md:1126-1165`, routes `server.cpp:280-281`, startup-only `common/arg.cpp:2971,2986`, all `@ 32a68f0` = production-consolidated-v11). Per-request `lora` selects by id (`server-context.cpp:2774-2802`). No load-by-path endpoint. The orchestrator forbids `--lora` in pinned serving (`epyc-orchestrator src/typed_decisions/decision_backend_pin.py:50-51`; test `tests/unit/test_td19_provenance_and_graft.py:178`), and `handoffs/active/harness-program.md:437 @ d6f22d3` records that runtime `--lora` disables QKV concat, SwiGLU fusion and Zen 5 repacking. Lane worktree and orchestrator grep found no "lora-adapters" endpoint usage.
4. **Verdict on "rollouts on EPYC llama.cpp + trainer on MI210".** Partly supported pattern, partly build. Supported: the sync contract (versioned adapter dir, atomic publish, load by path, bounded staleness, versioned names) is engine-neutral and needs no NCCL, no second GPU, no cross-node network; adapter is a local file. Not supported: the TRL AsyncGRPO class itself (vLLM endpoints, `processed_logprobs`), and llama-server load-by-path. Shim cost = (a) rollout server reload per version: either restart llama-server with a converted GGUF LoRA (`convert_lora_to_gguf.py` exists) or, cheaper for CPU speed, merge to Q8_0 offline (also the harness-program.md:437 policy), or an experimental-branch load-by-path patch (production is FROZEN; experimental only); (b) logprob and token-id capture; (c) importance-ratio and staleness bookkeeping in the trainer. This stays consistent with w2c's recommendation (synchronous GRPO with trainer-side rescoring first, AsyncGRPO as semantic reference); sync GRPO makes the reload cost per iteration, not per async step.
5. **What must still be built regardless:** llama-server exposes `n_probs` (top-N logprobs, optionally `post_sampling_probs`), `return_tokens` (raw ids) (`README.md:510-591`), so capture is plumbing not kernels; but ratio~1 in 3568 was measured on vLLM serving vs trainer, and the post is not evidence that llama.cpp CPU logprobs match a bf16/fp32 PyTorch ROCm forward. Trainer-side rescoring against the saved tokens is the safe design; measure the gap before RL.
6. **Delta weight sync (3569) is for full-weight sync only and is not needed for LoRA.** ~99% of bf16 weights bit-identical per step (never below 98%) is a property of bf16-cast weights under Adam at RL learning rates, from PULSE (arXiv 2602.03839). It does not carry to Q8_0 serving: a Q8_0 block is 32 elements, so at independent 1% (2%) element change about 27.5% (47.6%) of blocks change (blocks.py; independence assumed, clustering lowers it), cutting the payload gain to ~3.6x (~2.1x) before requantization, and llama.cpp has no sparse load path. Measure real block-change fraction before any shim.

## Operator-claim check table

| Claim | Status | Evidence |
|---|---|---|
| No-NCCL adapter sync exists for AsyncGRPO | CONFIRMED | 3568 "sends its path to vLLM's /v1/load_lora_adapter endpoint"; shared filesystem |
| Rollout servers must be vLLM | CONFIRMED (as shipped) | 3568 launch block; TRL reads `/server_info` |
| llama-server can hot-load a new adapter by path | OVERTURNED | `/lora-adapters` sets scale only; adapters added only at startup |
| ~99% bf16 bit-identical between steps | PARTIAL | 3569 headline; bf16 cast weights only; not Q8_0 blocks |
| Sync size/latency | CONFIRMED with caveat | few MB adapter vs ~3 GB; whole sync 30.8 s / 8.5 s (min 6.6, max 9.2), column labels (mean vs p50) lost in extraction; bucket FUSE, 2-3 attempts |
| Staleness / ratio numbers | CONFIRMED | ratio 0.9993-1.0004; staleness mean 1.5 (max 4), final run 2 |
| Run time / cost | CONFIRMED | 3 h 27 min to 53 min, 500 steps; ~$20/h (trainer h200x2 + 2 vLLM h200; 3rd replica added in later runs). By arithmetic ~$69 and ~$18 per run: ours, not stated |
| Model sizes | CONFIRMED | Qwen2.5-Math-1.5B rank-1 LoRA (3568); Qwen3-0.6B payload figure and Qwen3-1.7B L4 Space run (3569) |
| TRL version / PR | CONFIRMED | 3568 PR #7017, TRL v1.14; 3569 PR huggingface/trl#5417 (branch delta-weight-sync, status not verified), vLLM #40096 in flight |

## Per-entry findings

**intake-3568 (FULL, credibility null; HF blog, commercial-ish, single run per config, no independent replication).** Beyond sync: a Python asyncio proxy broadcasts adapter loads all-or-nothing (retry only "No adapter found" for mount lag, otherwise unload everywhere) and routes rollouts by KV-prefix affinity with block hashes seeded by adapter name (84.5% affinity, 14.2% unmatched vs 12.5% theoretical minimum, 1.3% spill; counters from the post, not claim-anchored). Versioned names avoid vLLM prefix cache serving KV from the previous policy. Speed work (packing, no gradient checkpointing, in-flight 384) is trainer-side: step 22.9 s to 4.8 s, MFU 3.9% to 23.5%. Reward 0.145 to 0.438 (run 1) and 0.416 (run 5): equal within noise, n=1 per run. Same-family caveat: ratio~1 is a vLLM vs trainer comparison on an easy math set.

**intake-3569 (FULL, credibility null).** Sparse safetensors deltas (indices + bf16 values) plus anchors every 10 syncs in an HF Bucket (Xet dedupe); trainer-side CPU bf16 snapshot diff via optimizer hooks (mask prediction from Adam m,v had ~30% recall); vLLM side a worker extension with a second CPU snapshot. Sample log: total 9.4 s, inference paused 1.1 s (one line, not a benchmark). Real run: Qwen3-1.7B on an L4 Space; example Dockerfile still passes `--weight-transfer-config backend nccl` (control path nuance). Trillion/405B figures are extrapolation. Adversarial search: only PULSE restatements; a secondary summary says BF16 + Adam-style assumed and FP32 removes the sparsity (restatement, not verified in paper text).

## Performance-principle x hardware

| Principle | MI210 gfx90a | EPYC Zen 5 |
|---|---|---|
| File-based versioned adapter sync, no NCCL | Trainer writes local file; PEFT/PyTorch ROCm; no cross-GPU path needed | Reader needs GGUF LoRA or merged Q8_0; llama-server restart or branch patch |
| Atomic publish + versioned name vs prefix cache | n/a | llama.cpp clears slot cache when per-request lora changes (`server-context.cpp:2793-2796`); a restart clears all |
| KV-prefix-affinity routing across replicas | n/a | Maps to our 4x24T quarter lanes; unmeasured; llama-server slot cache reuse differs |
| Sparse bf16 delta sync | bf16 snapshot diff fine | Q8_0 requantization kills most of the sparsity; no sparse load path |
| Trainer step packing / no checkpointing | Plausible; MFU unmeasured on gfx90a | n/a |

## Per-claim verdicts

3568: claims 0, 2, 3, 4 CONFIRMED unaffected or narrowed; claim 1 PARTIAL (column labels). 3569: claims 0 PARTIAL-narrowed (conditions), 1, 3 CONFIRMED, 2 PARTIAL (single log line), 4 PARTIAL (extrapolation). No claim fully overturned; operator premise "llama-server could serve the adapter-load call" overturned. Anchor rows and sha256 in JSON.

## Derived actionables

| ID | Action | Disposition | Owner |
|---|---|---|---|
| D5-W4A-01 | Adopt the file-based sync contract with a llama-server shim (restart-per-version or merged Q8_0), not TRL AsyncGRPO; estimate cost first | monitor | `handoffs/active/harness-program.md#track-opencode-shell-integration` |
| D5-W4A-02 | Capture token ids and logprobs from llama-server (`n_probs`, `return_tokens`) and measure rescoring ratio vs MI210 trainer on a fixed set before any RL step | immediate | same |
| D5-W4A-03 | Adopt rollout_wait / backpressure / queue-occupancy bottleneck diagnostics | knowledge_only | same |
| D5-W4A-04 | Measure real Q8_0 block-change fraction on consecutive checkpoints if a full-weight run is proposed | monitor | same |

## Dive-surfaced sources

| Source | Bears on | Recommend | Note |
|---|---|---|---|
| arXiv:2611.13306 (Train High, Ship Low: LoRA sync) | 3568 | ingest-and-dive | search result title only |
| https://github.com/AmineDiro/hfjobs-lora-buckets | 3568 | ingest-and-dive | seen verbatim; proxy reuse |
| arXiv:2602.03839 (PULSE) | 3569 | ingest-and-dive | seen verbatim; conditions of the 99% |

Not read: TRL PR #7017 and #5417 diffs, repo code of hfjobs-lora-buckets, PULSE paper. Adversarial pass: 1 search for 3568, 1 for 3569; no independent replication or failure report surfaced (provisional).

Artifact audit: clean
