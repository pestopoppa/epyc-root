# W1-D: Qwen4 + Inkling-2-Mini harness adapters (Stage-2 dive, 2026-12-05)

lane_head `d6f22d341b7830db458b517f1aaf3f8b1913129d`. JSON: `/mnt/raid0/llm/tmp/dive-dec05-2026/wave1_shards/wave1d.json` (46 anchors, all passed check_quote found+numeric_ok). Generating scripts: `/mnt/raid0/llm/tmp/dive-w1d/calc.py` (api/state arithmetic), `build.py` (JSON + anchor checks). No WebSearch adversarial pass was run (no independent replication sought; all evidence is the vendor's own cards/telemetry, i.e. restatement chain 3521 -> 3542).

## Per-entry findings

**intake-3521 (Codex adapter card, FULL, dive-verified).** Every operator number is literal in the card. Narrowings: efficiency deltas (-42% reasoning, -33% output, -16% tools/turns) are on the 13 tasks both models always solve; minutes (-22%) on 10 tasks (3 dropped for base-model HTTP 530 tunnel drops; card's own retry-corrected figure is -20% [-28,-13]); TB2.1 on 31 tasks. pass@3 +8.0 +/- 12.3 has a CI crossing 0 (7 gained, 3 lost = net +4/50 tasks); only avg@3 (+14.0 +/- 9.9) excludes 0. TB2.1 accuracy is flat (+1.3 +/- 8.3). Steps 121-200 were a resume from step 120 with a code change (context compaction), so "about 7 min/step" is an approximate average without timestamps. Size anomaly is in 3542.

**intake-3522 (Qwen4 api/state, FULL).** Real, complete telemetry (snapshot 2026-12-05 16:06:06 UTC): model Qwen/Qwen4-35B-A3B, pool UltraTerminal-Hard train split n=1103, max_steps 300, xhigh. Per-run live step: pi 300 (finished), hermes 99, opencode 199, codex 183, oh-my-pi 201, dsh 89. Series fields: step, n_rollouts, n_solved, solve_rate, tool_calls, out_tokens, reward, groups, zero_std, samples. No eval/checkpoint series (checkpoints, recent, decisions empty), no per-step time field, no GPU count. pi out_tokens is null for steps 1-100.

**intake-3535 (inline thread, stage1-unverified).** Config claims corroborated; posted progress (pi 103, Hermes 87, OpenCode 64, oh-my-pi 92, DSH 71, Codex 58) OVERTURNED as current state (and not reproducible: hermes/codex/oh-my-pi/dsh `started_at` is after the 12-04 11:59 UTC post, series restart at step 1). Early pi eval numbers NOT-FOUND-IN-SOURCE. The "gains after ~120 steps (~1k tasks)" sizing is consistent with pi `groups` mean 8.58 x 120 = 1030 tasks. Telemetry shows only pi, oh-my-pi improving in solve_rate/reward; codex solve 0.326->0.314 and reward 0.339->0.291 (first10 -> last10, step 183).

**intake-3523 (collection, FULL).** Stage-1 "superseded" is wrong. Companion index: adapters for pi, Hermes, Codex plus three GGUF repos "merged Q8_0 + F16 LoRA". Re-score: low novelty, real routing value, monitor.

**intake-3538 (TRL recipe, FULL).** The decisive document for note 12: GA semantics ("at 16, a step trained on 3-5 groups", effort-none preset), pi-adapted preset (1,431 tasks, GA 16, 96 rollouts in flight, 4xB300 = vLLM 2 + trainer 2), attention-only LoRA, vLLM serves quantized / trainer BF16-dequantized. No Codex preset on the page.

**intake-3542 (Codex GGUF card, FULL).** Restates 3521; conversion recipe via llama.cpp `convert_lora_to_gguf.py` + `llama-export-lora` + `llama-quantize` (merge in BF16 before Q8_0; fits the no-runtime-`--lora` rule). "Merged Q8_0 about 28 GB" is inconsistent with a 276B-total model (~290 GB at Q8_0; index records 276B/12B at `research/intake_index.yaml:58405 @ d6f22d3`); the 27 MB LoRA matches 13.4M params x 2 B. Unresolved from sources.

## Note-12 derivation (build adapters in-house?)

| input | source value | anchor | matches note 12? |
|---|---|---|---|
| tasks per step 16 | "gradient accumulation 16"; recipe: at GA 16 "a step trained on 3-5 groups" | 3521 Batch row; 3538 differences list | NO. GA is not tasks/step. Documented: 3-5 groups = 24-40 rollouts. Qwen4: `groups` mean 4.5-8.6/step |
| rollouts per task 8 | 8 per task | 3521 Rollouts row | YES |
| output tokens 8.6k-14.3k | output tokens on SOLVED training rollouts, first 10 -> last 10 steps (14.3k -> 8.6k), solved share 0.56 -> 0.64 | 3521 training prose | PARTIAL. Values exact, but solved-only, per rollout, training pool; NOT per task and not the eval 34.7k (base) / 23.4k per solved eval task |
| tokens/step 1.1-1.8M | 16x8x8.6k = 1.10M; 16x8x14.3k = 1.83M | calc.py | arithmetic yes, premise no. With 24-40 rollouts: 0.21-0.57M. Supportable range 0.2-1.8M, no measured value |
| steps | 200 (121-200 resumed from 120) | 3521 Steps row | YES |
| minutes/step | about 7 | 3521 Hardware row | YES (approximate) |
| GPUs | 4x B300 (vLLM 2, trainer 2) | 3521, 3538 | YES |
| B300-h per adapter | 200 x 7 min = 23.3 h wall; x 4 GPUs = **93.3 B300-h** | derived | new; excludes eval, failed attempts, the step-120 resume |
| Qwen4 rollouts/step | n_rollouts = 100 on every step of all six runs; samples mean 52.9-81.8; groups mean 4.5-8.6 | 3522 series | differs from 128 (100 is not a multiple of 8: probably a window/cap, semantics undocumented) |
| Qwen4 tokens/step | 100 x mean out_tokens: pi 8.8k, opencode 10.2k, codex 11.4k, oh-my-pi 11.6k, hermes 13.8k, dsh 17.4k => 0.88-1.74M/step (if out_tokens is a per-rollout mean) | 3522; calc.py | overlaps 1.1-1.8M; metric definition not in source. Cross-check: solved-weighted 0.26-0.69M/step |
| Qwen4 wall/step | pi 8.3 min (41.6 h / 300 steps); codex 8.3; oh-my-pi 8.1; opencode 9.9; hermes 15.2; dsh 16.1 | (updated_at - started_at)/step | GPU count not in source, so Qwen4 B300-h not computable (pi at 4 GPUs would be 166 B300-h) |

Bottom line for note 12: the "1.1-1.8M" is arithmetic on an unsupported 16 tasks/step times a solved-only per-rollout token average. Defensible statement: 0.2-1.8M output tokens/step (Inkling, unmeasured), ~93 B300-h per adapter at 4xB300. Neither is reachable on MI210 (64 GB, no FP8) for a 276B-total model; Qwen4-35B-A3B training hardware is unstated.

## Operator-claim check

| claim | status | evidence |
|---|---|---|
| SBP pass@3 66.0->74.0 (+8.0 +/- 12.3), avg@3 46.7->60.7 | CONFIRMED (narrowed: CI crosses 0) | 3521 |
| reasoning -42%, output -33%, tools -16%, minutes -22% | CONFIRMED (13/10-task always-solved subsets) | 3521 table |
| TB2.1 64.6->65.8, reasoning -50% | CONFIRMED (flat accuracy, 31 tasks) | 3521 |
| AsyncGRPO LoRA r32 q/k/v/o, 989 tasks, bonus + length penalty | CONFIRMED | 3521 Training |
| 200 steps, 4xB300, ~7 min/step | CONFIRMED (approx; resume at 120) | 3521 |
| Apache-2.0 | CONFIRMED | 3521 front matter |
| Qwen4 six harnesses x 300 steps | CONFIRMED | 3522 |
| early pi TB4.1 -37%, SBP -12% | NOT-FOUND-IN-SOURCE | no eval series in api/state |
| progress pi 103/300 etc. | OVERTURNED as current; not reproducible | 3522 snapshot |

## Per-claim verdicts
Full per-claim verdict tables, anchors and corrections are in the JSON (`claim_verdicts`, `claim_anchors`). Summary: 3521 claims 0-6, 8 CONFIRMED/narrowed, claim 7 PARTIAL (GA 16 != 16 tasks); 3522 claims 0-2 CONFIRMED, claim 3 PARTIAL (derived); 3535 claim 0 CONFIRMED, 1 OVERTURNED, 2 NOT-FOUND, 3 PARTIAL; 3523 both CONFIRMED; 3538 all CONFIRMED (claim 1 reattributes GA); 3542 claim 0 PARTIAL (size), 1-2 CONFIRMED.

## Dual-HW applicability

| principle | MI210 gfx90a | EPYC 9655 Zen 5 |
|---|---|---|
| Attention-only LoRA r32, merge into BF16 offline then quantize | Feasible: merge is CPU work; serve merged Q8_0 (no runtime LoRA) | Required: runtime `--lora` disables QKV-concat/repack paths (`handoffs/active/harness-program.md:437 @ d6f22d3`); merged Q8_0 keeps bandwidth-bound decode on the repack path |
| RL training of the adapter (AsyncGRPO, vLLM + trainer) | Not portable for 276B: 64 GB HBM, no FP8 MFMA; 2+2 B300 layout assumed | Not applicable (training) |
| Efficiency shaping (tool bonus, length penalty) | Reward-side only, hardware independent; fewer output tokens directly cuts decode-bound time on either device | Same: 33-44% fewer output tokens is a 1.5-1.8x wall-clock lever on bandwidth-bound decode |
| Q8_0 vs lower-bit drift | Card: lower-bit quants "drift further" from trained behavior | Same caveat; ties to the project no-Q4-on-key-roles rule |

## Derived actionables

| id | action | disposition | owner |
|---|---|---|---|
| D5-W1D-01 | Answer note 12: adopt-published-adapter + BF16-merge over in-house training; cost 93 B300-h/adapter, tokens 0.2-1.8M/step range | knowledge_only | `handoffs/active/harness-program.md#track-opencode-shell-integration` |
| D5-W1D-02 | Verify Q8_0 file size (28 GB vs ~290 GB) via HF file listing before any planning | immediate | same |
| D5-W1D-03 | Re-poll Qwen4 api/state for eval/checkpoint series; hold 3535 eval numbers as author claims | monitor | same |

## Dive-surfaced sources

| url / id | what it settles | recommend |
|---|---|---|
| `harness-hub/inkling-livestream` (named in 3538) | real per-step rollouts/tokens/time for Inkling | ingest-and-dive |
| https://huggingface.co/docs/trl/main/en/async_grpo_trainer (linked in 3521) | GA / max_staleness meaning | ingest-and-dive |
| https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted (linked in 3521) | second build-cost data point | ingest-and-dive |

Artifact audit: clean
