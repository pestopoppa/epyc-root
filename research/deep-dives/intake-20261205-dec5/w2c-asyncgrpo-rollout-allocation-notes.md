# W2-C: AsyncGRPO trainer, rollout-allocation papers, Notes to Self (Stage-2b, new entries)

lane_head `d6f22d341b7830db458b517f1aaf3f8b1913129d`. JSON: `/mnt/raid0/llm/tmp/dive-dec05-2026/wave2_shards/wave2c.json` (33 anchors, all passed check_quote found + numeric_ok). Builder with the checks: `/mnt/raid0/llm/tmp/dive-w2c/build.py`. Context: wave-1 dives `w1d`, `w1e`, `w1f` in this folder (pilot: LFM3-1.7B, 30 tasks, ~400 rollouts in groups of 8, LoRA r=32, rollouts on EPYC llama.cpp, trainer on MI210 PyTorch ROCm, 2 days).

## Bottom line for the pilot

1. **AsyncGRPOTrainer is bound to vLLM and cannot take llama.cpp rollouts as shipped.** Docs: generation "always runs on a separate vLLM server ... There is no colocate mode"; the server must run `--logprobs-mode processed_logprobs` and the trainer "raises an error" otherwise; weights go to the server over NCCL (dev-mode endpoints); the server must be on different GPUs from the trainer. So: yes it needs sampler logprobs; no, a llama.cpp / OpenAI-compatible server is not a supported backend. This is build cost, not a decline: `generate_one_turn(prompt_ids)` and `filter_prompt` are documented override points, but weight sync and logprob capture are not listed as overridable (code not read). On one MI210 plus CPU rollouts the contract is broken at the GPU-split requirement too.
2. **What one "step" is:** `gradient_accumulation_steps` micro-batches, each one packed row (several samples, token-budgeted) per process. A step is therefore token-sized, not "N rollouts"; 400 rollouts (50 groups of 8, default `num_generations=8`) map to an unpredictable, small step count. Groups with all-equal rewards are dropped after generation is paid. `max_staleness=4`, importance ratio clip [0.5, 5.0], `score_centering=True`, trainer dtype default float32.
3. **Supported ingredients that do match:** PEFT LoRA r=32/alpha 64/all-linear (docs example), ROCm attention kernel `aiter-flash-attn` via the Hub kernels library, LFM2 short convs with transformers>=5.22.0 (LFM3 not named, gfx90a not named).
4. **Rollout allocation (3552, 3553) does not help at 30 x 8.** Smallest budgets tested: 1024 trajectory units on 256-512 prompt pools (TRACE, 8B/14B, 16 GPUs) and n=16 rollouts per prompt with batch 128 (Pilot-Commit; "margin narrows", pilot 8 of 16). Neither is agentic at small scale with a CPU rollout engine; Pilot-Commit is math only. The cheap equivalent is already in reach: use base-model screening pass rates to drop pass-rate 0/1 tasks (`filter_prompt`) and log `frac_zero_std_groups` as a futility look.
5. **Recommended trainer path for the 2-day pilot:** minimal synchronous GRPO with trainer-side rescoring (w1e / intake-3525 design) rather than a vLLM-protocol shim; keep AsyncGRPO as the semantic reference for staleness/importance ratio.

## Operator-claim check table

| Claim | Status | Evidence |
|---|---|---|
| AsyncGRPO can use a non-vLLM rollout server | OVERTURNED | 3551 "Generation always runs on a separate vLLM server"; processed_logprobs check; NCCL sync |
| Requires logprobs from rollout engine | CONFIRMED | sampler logprobs are the old policy; top-8 requested |
| LoRA r=32, groups of 8 | CONFIRMED | docs LoraConfig r=32; `num_generations` default 8 |
| Trainer on MI210 ROCm | PARTIAL | ROCm kernel named; gfx90a, LFM3 NOT-FOUND-IN-SOURCE |
| Allocation helps at 30 x 8 | NOT-FOUND-IN-SOURCE | min scale 1024 units / n=16, batch 128 |
| Allocation saves compute at matched accuracy | PARTIAL | 3553: 1.5-1.9x fewer cumulative rollouts vs GRPO on math but 1.21x slower per step; 3552: equal-budget accuracy gains only |
| Notes to Self relates to NoteTaker | OVERTURNED | different authors and method; only name similarity |

## Per-entry findings

**intake-3551 (TRL docs, FULL, no credibility score).** Architecture: background rollout worker keeps up to `max_concurrent_rollouts` (512) requests in flight, scores whole groups, queues samples; weights sync every `weight_sync_steps` (1) over NCCL; samples older than `max_staleness` (4) are dropped; one importance ratio vs sampler logprobs covers mismatch and staleness, tokens outside [0.5, 5.0] masked. Adapter-only sync (about 160 MB at r=32) needs vLLM `--enable-lora`; otherwise merged weights are sent. Logprob serialization costs under 3% throughput with 8 API servers on vLLM, 20-40% on vLLM 0.31 (their measurement, vLLM). Referenced but unread: HarnessAsyncGRPOTrainer ("Training on harnesses", OpenEnv guide) for Harbor-style sandboxes.

**intake-3552 (TRACE, FULL, credibility 2).** Tree rollouts from turn-level prefixes; a Qwen3-0.6B critic predicts mixed-outcome probability. Gains: effective ratio 26.8% to 60.6% (DeepScaler, 8B), accuracy 70.0 to 71.1; HotpotQA budget 1024 48.8 to 49.7 vs TreePO. Overhead 3.2% (8B) of runtime. verl/vLLM async, 2 nodes x 8 GPUs. No matched-accuracy compute saving is reported.

**intake-3553 (Pilot-Commit, FULL, credibility 2).** Up to 1.9x fewer cumulative rollouts than GRPO, 4.0x than DAPO (ample n=64/128); limited n=16: 1.3-1.4x at 4B/8B, comparable at 1.5B/14B. Qwen3-14B per step: GRPO 248 s, PC 299 s, DAPO 453 s. Binary verifiable rewards only. GRPO is better per consumed prompt.

**intake-3556 (Notes to Self, PARTIAL: abstract and metadata only, credibility 3).** Abstraction library from solution traces (teacher or self), used by retrieval or by RL on abstraction-augmented prompts; improves math and logic reasoning, self matches teacher, transfers. No numbers read. Not NoteTaker (intake-3526). `memory-program.md` has no mention of it (grep); nearest owner is the memory-program track.

## Performance-principle x hardware table

| Principle | MI210 gfx90a | EPYC Zen 5 |
|---|---|---|
| Async rollout/train overlap with staleness cap and importance ratio | Trainer side feasible (ROCm kernel listed); needs a second GPU for vLLM, absent | Rollouts on llama.cpp CPU lanes; need token-id + logprob capture and LoRA reload, not provided |
| Tree packing of shared prefixes (2.8-3x on H100) | Plausible with aiter kernel; unmeasured | n/a |
| Allocation / pass-rate pre-screen | Scheduling only, no kernel | CPU bookkeeping; screening reuse costs zero extra rollouts |
| Adapter-only weight sync | Small (~160 MB at r=32) but vLLM-specific | Merged Q8_0 serving preferred (runtime --lora disables repack paths, harness-program.md:437 @ d6f22d3) |

## Per-claim verdicts

All 33 claims CONFIRMED against source except: 3551 claim 0 OVERTURNED (operator premise), 3551 ROCm and LFM2 claims PARTIAL; effects "narrowed" for 3553 claims 0 and 2 (rollouts not step time; math only) and "reattributed" for 3556 claim 4. Full rows with locators and sha256 in the JSON.

## Derived actionables

| ID | Action | Disposition | Owner |
|---|---|---|---|
| D5-W2C-01 | Record: use synchronous GRPO with trainer-side rescoring for the pilot, AsyncGRPO as reference only | knowledge_only | `handoffs/active/harness-program.md#track-opencode-shell-integration` |
| D5-W2C-02 | Cost-estimate (not run) a generate_one_turn + llama-server logprob/LoRA-reload shim | monitor | same |
| D5-W2C-03 | Do not build tree allocation into the pilot; revisit if >50% zero-variance groups | monitor | same |
| D5-W2C-04 | Drop pass-rate 0/1 tasks from base screening; log zero-std group fraction as futility look | immediate | same |
| D5-W2C-05 | Fetch the Notes to Self PDF; use as retrieval-only baseline beside D5-W1F-01 | monitor | `handoffs/active/memory-program.md#track-memory-program` |

## Dive-surfaced sources

| Source | Bears on | Recommend | Note |
|---|---|---|---|
| TRL OpenEnv guide "Training on harnesses" (no URL in source) | 3551 | ingest-and-dive | HarnessAsyncGRPOTrainer, Harbor sandboxes |
| https://huggingface.co/blog/async-rl-training-landscape | 3551 | ingest-and-dive | search result only |
| arXiv:2602.11767 (TSR) | 3552 | ingest-and-dive | search result only |
| arXiv:2602.01601 (VIP allocation) | 3553 | ingest-and-dive | search result only |
| https://aclanthology.org/2026.findings-emnlp.2050.pdf ; arXiv:2607.20372 | 3556 | ingest-and-dive | PDF not on disk; code URL conflict in search |

Adversarial pass: 1 WebSearch per entry (4 total); no independent replication or failure report surfaced (provisional); search snippets are restatement.

Artifact audit: clean
