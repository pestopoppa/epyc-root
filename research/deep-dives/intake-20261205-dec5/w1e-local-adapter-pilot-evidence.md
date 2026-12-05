# W1-E: small-model / local harness-adapter pilot evidence + RL rollout correctness

lane_head `d6f22d341b7830db458b517f1aaf3f8b1913129d`; clone read: `local-apple-harness-adapter @ 0d29fe4`. Generated figures: `/mnt/raid0/llm/tmp/dive-w1e/figs.py`; JSON builder (runs check_quote on every anchor): `/mnt/raid0/llm/tmp/dive-w1e/build.py`. JSON: `/mnt/raid0/llm/tmp/dive-dec05-2026/wave1_shards/wave1e.json`.

## Bottom line for the note-12 pilot

1. **Cost template (measured, M4 Max):** 50 groups x 8 rollouts = 400 rollouts, 45 updates, 7.2 h wall (518 s/group, 576 s/update); per group 283 s collection + 227 s optimization (mean of `results/lfm3-pi-breadth/training.jsonl`, 50 rows), 12,072 completion tokens/group (1,509/rollout), peak 35.464 GiB training / 15.941 GiB collection (MLX allocator, bf16, no gradient checkpointing). Plus 24 warmup rollouts (~19 min) and 376 shared screening attempts excluded from the 7.2 h.
2. **HF-scale template (2 GPUs, per adapter):** 598 steps / 78,114 samples / 167M tokens is the SUM OVER THREE training runs (blog: "Across the three training runs"), so ~199 steps, ~26.0k samples, ~55.7M tokens per adapter (derived, equal split assumed). Per step: 130.6 samples, ~279k tokens, ~2,138 tokens/sample. GPU-hours and wall-clock are NOT stated in the blog or card, so no GPU-hours/adapter can be derived; do not quote one.
3. **Is the 2-day in-house pilot realistic?** The *compute* is realistic: the template is 7.2 h on a single Mac; a 1.7B LoRA fwd+bwd on the MI210 and 8-way llama.cpp rollouts are plausibly the same order (estimate, unmeasured: rollouts are prompt-heavy ~14-17k logical tokens/attempt but prefix-cacheable; MI210 bf16 is not the constraint). The *schedule risk is plumbing*, not GPU time: Harbor-style sandboxed tasks with executable verifiers (30 train + >=100 held-out admissible), LFM3 hybrid-conv support in llama.cpp and in ROCm PyTorch (the HF run needed a patched `causal_conv1d.py` for vLLM; `torch` is not importable in `/mnt/raid0/llm/epyc-orchestrator/.venv`), and exact token-id + logprob capture from llama-server. Verdict: feasible only if those three preflights pass in the first hours; otherwise the 2 days go to plumbing. A smoke (8 rollouts x ~10 groups) should gate the full run.
4. **Held-out size:** the template used **150 held-out vs 30 training tasks** (5x; `examples/smoldataenvs/heldout.jsonl` 150 lines, `breadth.jsonl` 30). A >=100 held-out readout is directionally consistent but not equivalent: paired CI half-width scales ~ sqrt(150/n) from the HF card's +/-6.7, i.e. ~+/-8.2 pp at n=100 (derived), +/-5.8 at n=200.
5. **Go threshold vs CI:** LFM3-pi +10.7 +/- 6.7 (n=150) gives CI **+4.0 to +17.4 pp, which crosses the 10 pp go bar** (point estimate clears it by 0.7 pp). The local replication's CI (+10.27..+26.97) clears 10 only at its lower bound and carries an arm-order confound and 3 leaked-input tasks (overlap-excluded +17.01, CI +8.82..+25.00). A rule "go if gain >= ~10 pp" on n=100 would be coin-flip-sensitive; propose go only if point >= +10 and CI lower bound > 0 (or >= +5), stated in advance. The traj2envs result (-2.5 +/- 11.1, n=40) and Qwen3 zero-pass pilot warn that gains need base pass rate in a learnable band (here base 48-70%).
6. **Mismatch (note 12 constraint):** see intake-3537 below. For a 1.7B single-update pilot the in-source mitigation is intake-3525's design (trainer rescores sampled tokens; ratio `exp(l - sg(l))` so clipping is inactive; replay check at 0.2 nat) -- on MLX itself 972/2,017 turns (48.2%) exceeded 0.2 nat dense drift, yet the adapter still gained. llama.cpp Q8_0+F16-LoRA rollouts vs bf16 PyTorch trainer will have a systematic gap that must be MEASURED (smoke), not engineered away.
7. **120-step Qwen4 projection:** nothing here transfers a seconds/step: HF steps are ~130 samples/279k tokens at 27B; the pilot step is 8 rollouts/12k tokens. Qwen4 projection needs its own measured s/step from the pilot harness plus model-size scaling (not derivable from these sources).

## Operator-claim checks

| Claim | Status | Evidence |
|---|---|---|
| 9: per adapter 2x B200 (vLLM + trainer) | CONFIRMED | blog: "Each harness adapter was trained using NVIDIA 2xB200 GPUs, with one GPU allocated for the vLLM server and the other allocated for the training process." |
| 9: 598 steps / 78,114 samples / 167M tokens | PARTIAL | exact, but cumulative over three runs (~199 steps, ~26.0k samples, ~55.7M tokens each, derived) |
| 10: 70.0 -> 80.7 (+10.7 +/- 6.7), -37% tool calls | CONFIRMED (narrowed) | -37% only on 99 jointly solved tasks; CI +4.0..+17.4 crosses 10 pp |
| 10: traj2envs 15.0 -> 12.5 within noise | CONFIRMED | n=40, -2.5 +/- 11.1 |
| 10: 400 steps, r=32 all-linear, 2x H200 | CONFIRMED | alpha 64, lr 1e-5; three harness trainers share ONE H200 |
| 11: MLX native, one M4 Max 128 GB | CONFIRMED | card |
| 11: 100/150 vs 72/150, +18.67 (CI +10.27..+26.97) | CONFIRMED (caveated) | arm-order confound; one attempt; 97/147 overlap-excluded +17.01 |
| 11: 42.4% fewer tokens/success | CONFIRMED (narrowed) | prompt-dominated (33.8k prompt vs 2.6k generated/success base); completion tokens +3.5% overall |
| 11: 400 rollouts, 30 tasks, 45 updates, 7.2 h, 35.5 GiB | CONFIRMED | excludes warmup and 376 screening attempts; MLX allocator GiB |
| 12: mismatch risk | PARTIAL | 97.8% not in source; zero-mismatch-rl: IS peak 442.54x vs 1.50x with aligned kernels |

## Per-entry findings

**intake-3524 (LFM3-1.7B-pi card, FULL).** Recipe: AsyncGRPO, lr 1e-5, r=32/alpha 64 all linear, 8 rollouts/task at T=0.8, <=17 model calls/600 s, 4 micro-batches <=65,536 tokens/step, <=4 policy versions stale, reward correctness + 0.1 tool-efficiency bonus, 550+230 tasks. Ships F16 LoRA GGUF for llama.cpp, "not re-evaluated". One harness only. Verdict: recipe + effect prior, not go-threshold evidence.

**intake-3525 (local-apple, PARTIAL: src/*.py, gradient-audit, tests not read).** Config (`provenance.json`): lr 1e-5, 8 attempts, rank 32, max_turns 10, max_output 1024, max_context 6144, T 0.8, drift 0.2, gradient_checkpointing false (opt-in checkpointing commit at HEAD), agent timeout 150 s, container 2 CPU/2 GB. Deps: mlx 0.32.x, harbor 0.25.0, openenv, safeagents, Docker (ARM64, no network). 45/50 groups updated; 5 groups had all-zero effective rewards (no signal). Verifier pass 237/400 training rollouts (59%). No PEFT/TRL/CUDA: this is a bespoke MLX trainer, so nothing here pins PEFT/TRL versions; those come from intake-3539 (TRL extras `.[peft,vllm]`, Python 3.12, OpenEnv 0.15.0, vLLM >= 0.30.0).

**intake-3541 (MLX 30-task card, FULL).** Same project as 3525; holdout = 150 easy/medium tasks, 93 source datasets, paired seeds, 10 turns/6,144 ctx/1,024 out. Ties published HF adapter (100/150 each; 0.00 pp, CI -6.29..+6.62) with 12.95% more tokens. Not independent corroboration of 3524.

**intake-3539 (TRL async_grpo_harbor README, FULL).** Contract: engine-supplied token IDs/logprobs/loss masks, no re-tokenization, invalid captures stop training, LoRA-only sync (`--vllm-lora --lora-r 32`). vLLM-coupled; no ROCm/MI210, memory or timing statements. Script and launcher not in sources.

**intake-3537 (zero-mismatch-rl, FULL README; cases/skill not read).** Two gaps: weight lag (smooth, IS corrects) and kernel mismatch (spiky: IS peak 442.54x vs 1.50x). Fix = aligned/batch-invariant kernels on rollout and trainer, bitwise, at 2.3-17% rollout cost (Qwen4-35B-A3B 7.3% at c=32; end-to-end step parity 88.5 vs 91.3 s). All cases: vLLM + Megatron on GB200/GB300/H100; AMD only MI355X for DSV4-Flash. Applies to llama.cpp + PyTorch? **No as code; yes as principle.** Quantized llama.cpp kernels cannot bit-match PyTorch bf16; a 1.7B pilot should measure drift instead.

## Performance-principle x hardware applicability

| Principle | MI210 gfx90a | EPYC Zen 5 |
|---|---|---|
| LoRA r=32 RL trainer, bf16, no FP8 | Fits: 1.7B bf16 = ~3.4 GB; training peak 35.5 GiB (MLX, no checkpointing, 6,144 ctx) < 64 GB HBM; use checkpointing if headroom is needed. bf16 MFMA available; no FP8 needed (card/README show none). ROCm PyTorch+PEFT env and LFM3 conv fallback unverified | n/a |
| Many-rollout generation (8 parallel, prefix-reused prompts ~14-17k logical tokens) | MI210 rollouts possible but GPU is the trainer in the proposal | Fits bandwidth-bound decode on quarters; prefix cache matters (prompt-dominated); LFM3 arch support in experimental llama.cpp unverified; adapter via runtime `--lora` disables fused paths per in-house HARNESS-ADAPTER-MERGE-EVAL-1 note (merge offline) |
| Aligned (batch-invariant) kernels | Only MI355X evidence; gfx90a would need own deterministic GEMM/attn kernels; out of pilot scope | ggml CPU reduction order depends on thread/tiling; deterministic per fixed config but never equal to PyTorch bf16 |
| Trainer-rescored logprobs, ratio fixed to 1 | Free: trainer already computes them | n/a (rollout side only records tokens) |

## Per-claim verdicts

All 29 key claims across five entries CONFIRMED against disk text (every anchor passed check_quote; see JSON). Narrowed: 3524 c0 (CI crosses 10 pp; -37% conditional), 3525 c0 and c2 (arm-order confound; prompt-dominated token gain), 3537 c3 (large-MoE GB200 overheads).

## Derived actionables

| ID | Action | Disposition | Owner |
|---|---|---|---|
| D5-W1E-01 | 8-rollout x ~10-group smoke; measure s/group, tokens/group, llama-vs-torch drift vs 0.2 nat | immediate | handoffs/active/harness-program.md |
| D5-W1E-02 | Held-out 150 (not 100), paired seeds, source-cluster CI, pre-registered go rule on CI not point | immediate | handoffs/active/harness-program.md |
| D5-W1E-03 | Preflight LFM3 in llama.cpp, ROCm torch+PEFT env, token-id/logprob capture | immediate | handoffs/active/harness-program.md |
| D5-W1E-04 | Adopt TITO capture schema for in-house rollout recorder | monitor | handoffs/active/harness-program.md |
| D5-W1E-05 | No bitwise matching; log drift distribution | knowledge_only | handoffs/active/harness-program.md |

## Dive-surfaced sources

None (no searches run; no new URL seen beyond those already ingested).

## Caveats

In-house `inhouse_evidence.md` was not needed for these figures and its progress-file numbers were not re-verified in the lane worktree; harness-program.md existence and HARNESS-ADAPTER-MERGE-EVAL-1 were confirmed in the lane worktree. MI210 timing is an unmeasured estimate. Adversarial web search not performed.

Artifact audit: clean
