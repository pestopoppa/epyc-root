# d12 - Mubit PLE patch, Harness Leaderboard (Qwen4), Qwen4 sampling post
Dive date 2026-12-06. Lane head 5d731fe. JSON: out/mubit.json, out/harness.json, out/aestherml.json.

## 1. mubit (intake-3598) - HF MubitLabs/Mubit-Qwen4-35B-A3B-NGram-Memory-512, repo commit 393bac34

### Claim table
| # | claim | verdict | evidence |
|---|---|---|---|
| 0 | 9.74 MB sparse patch writes 512 facts into the n-gram table | PARTIAL, narrowed | Patch header (parsed, work/mubit/): 6,144 BF16 delta rows [6144,128] = 12 rows x 512 facts, plus four dense [2048,512] BF16 deltas for layers 36-39 (2 MiB each = 8 MiB of 9.73 MiB). Metadata: format mubit_q2_sparse_ngram_patch_v1, includes_tail_readout true, ple_one_indexed_layer_id 2, split_ngram_parts 128. |
| 1 | k=512: 100% canonical, 90.5% rephrase, 6/6, KL 0.00475/0.0313, 0 collisions; baseline 68.4/25.4/2-of-6 | CONFIRMED vs card | Card table; H200 BF16. n for rephrase/retention not given. |
| 2 | 50-fact unlearn 0.25 ms, 0 drift; baseline 94,107.8 ms | CONFIRMED vs card | Mechanism consistent with reverting 600 additive rows; baseline undefined. |
| 3 | author reply: shared experts edited, table-only 92% | PARTIAL | Not in card (operator-relayed). Header corroborates that a tail edit ships. |
| 4 | what is not evaluated | CONFIRMED | No benchmark n, multi-hop, k>512, quantized or non-H200 runs. |

### Metric definitions and n (all from the card)
- Canonical recall: edited fact's own prompt, 512/512; unseen-rephrase 90.5% (k=32: 82.8%, k=128: 85.2%). 90.5% and 82.8% are not integer fractions of 512 or 32, so rephrase denominators are not k (unpublished).
- Off-topic KL median/p95 over n=64 prompts; max logit diff 3.425 (baseline 27.625). Collisions: 0/64 off-topic, 0/62 retention canaries over k=32/128/512.
- Retention "6/6": 5 far-domain benchmarks (MMLU/GPQA, coding, IFEval 91.7%, CUAD, Safety) quoted as 100% or 91.7% with "0.0% drop vs base"; n and metric not stated. Baseline retains 2/6.
- Unlearning from k=512: deleted acc 0.0% (n=50), retained 100.0% (n=462), drift 0.000000; baseline 2.0% / 57.4% / 21.531, 94,107.8 ms.
- Baseline "standard additive weight editing": definition NOT-FOUND-IN-SOURCE. Hardware: 1x H200, BF16, transformers>=5.27, 56.8B params (113.65 GB incl. table).
- Patch mechanics (my parse): rows unique (no shared row among facts), shards 64-102 of 128, heads 8-12, global_row = shard*1,250,028 + local (6,144 of 6,144 rows satisfy it), delta abs mean 5.23, max 29.4, row absmax 10-29; tail deltas dense (1,048,576 nonzero of 1,048,576 for layer 36), abs mean 0.039, max 0.54. Probability a random non-fact n-gram hits an edited row is about 6,144 / 160,003,584 = 3.8e-5 per lookup (derived).
- Repo has no fact list, eval JSON, loader or edit code. Operator's "no pickle, trust_remote_code False": card says so.

SOURCE-QUARANTINE: url https://huggingface.co/MubitLabs/Mubit-Qwen4-35B-A3B-NGram-Memory-512, retrieved 2026-12-06 UTC, sha256 56ea038b8e70. Quoted only the card table rows listed in the JSON anchors.

### Performance principles and hardware (port assessment)
| principle | EPYC 9655 (Zen 5) | MI210 |
|---|---|---|
| Additive row-delta overlay on a host-resident PLE table (add delta in F32 after dequant at gather, keep base rows untouched, undo = drop deltas) | Works: rows already DRAM gathers; 6,144 x 128 deltas = 1.5 MiB, a hash/sorted-id lookup per gathered row. Port cost: loader + get_rows hook, about 1-3 days, needs a read of qwen4exp.cpp (host). | Works, no change while PLE stays on host (lane default: model-evaluation-queue.md:241 @ 5d731fe). If PLE becomes HBM-resident, a scatter-add on gathered rows; trivial, no MFMA need. |
| Direct quantized row write (alternative) | GGUF tensor is [128,160003584] (lane: model-evaluation-queue.md:236 @ 5d731fe), so one row = 128 elements = 4 Q8_0 blocks (136 B) or 4 IQ4_NL blocks (72 B); rows are block-aligned, a write is dequant+delta+requant of that row. Q8_0 error about absmax/254 per block vs delta mean 5.2: well under 1% (derived); IQ4_NL much coarser: measure. Not reversible unless base rows are saved (6,144 x 136 B = 0.8 MB). | Same. |
| Dense layer 36-39 tail deltas | Works with change: four ordinary Q8_0 tensors (shape matches shared-expert [2048,512]; which tensor exactly is not stated); swap in requantized copies, keep originals. | Same; GPU tensors loaded at startup, no kernel change. |
No technical blocker on either device. FP8/MFMA not involved.

### Smallest probe and independent ability check
Probe 1 (host only, no authors' data): apply overlay to Qwen4-35B-A3B Q8_0, arms tail-only / table-only / both, overlay vs requant-write; KLD and same-top-p vs unpatched on the existing 10,240-token run (baseline PPL 7.5375, lane line 236). Probe 2 (independent): paired McNemar on our pinned full198 suite plus an IFEval/code slice, patched vs unpatched, same seeds, n >= 198; stop on futility if any arm loses >2 points. Probe 3 (needs the 512 facts/prompts, not published): recall at Q8_0. Without Probe 3 only damage, not benefit, is testable.

### Derived-actionables ledger
1. Overlay loader + Probe 1/2: task, owner memory-program.md#memrl, behind QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 (model-evaluation-queue.md:233).
2. Ask Mubit for facts/baseline/table-only patch; read EngramEdit (arXiv 2610.10533): monitor.

### Surfaced sources
- https://rits.shanghai.nyu.edu/ai/engramedit-rewrites-llm-facts-by-editing-conditional-memory/ (restatement of EngramEdit; ingest-and-dive the arXiv paper).
Adversarial search (2026-12-06): no replication or criticism of Mubit found (provisional).

## 2. harness (intake-3599) - harness-hub/harness-leaderboard, Space v0.1.16 (df15407d), bucket release 0.1.16

### Claim table
| # | claim | verdict | evidence |
|---|---|---|---|
| 0 | 198 tasks (TB2.1 87 + DeepSWE 111 offline), 3 attempts, FP8, high effort, cheating = fail via atif-scan | CONFIRMED | Changelog v0.1.15: 11,880 scored attempts; endpoints 1x RTX PRO 6000, SGLang; 48 Qwen4 cheating passes counted as fails (47 on fix-ocaml-gc). cells.csv: n_tasks 111/87, n_scored 333/261. |
| 1 | per-harness macro rates | CONFIRMED | recomputed, table below |
| 2 | Vibe temp 0.2 failure | PARTIAL, narrowed | 16 of 48 resends hung (>600 s or >30k tokens) at 0.2 vs 2 of 48 at 1.0; 0.6 untested |
| 3 | 16 of 20 within noise | CONFIRMED, narrowed | 16 setups have rank 1 (recomputed); tie = paired 95% bootstrap CI covers 0; non-transitive |
| 4 | rank correlation 0.05 vs 0.29-0.59 | PARTIAL | text confirmed; my Spearman approximation 0.13 / 0.02 (Qwen4) vs 0.28-0.61 / 0.37-0.58 (others): direction reproduced, number not; tools/harness_rankcorr.py |

Recomputed per-harness table (tools/harness_qwen4.py on results/cells.csv; macro = mean of the two benchmark rates; this reproduces the board's setup_score to 0.01):
| harness | macro % | DeepSWE % | TB2.1 % | board setup rank |
|---|---|---|---|---|
| claude-code | 62.09 | 60.96 | 63.22 | 1 |
| openhands-sdk | 61.97 | 57.66 | 66.28 | 1 |
| deepseek-harness | 60.48 | 61.56 | 59.39 | 1 |
| grok-build | 60.34 | 59.76 | 60.92 | 1 |
| kimi-code | 59.88 | 51.95 | 67.82 | 1 |
| qwen-code | 59.76 | 57.06 | 62.45 | 1 |
| fx | 59.43 | 51.05 | 67.82 | 1 |
| zcode | 59.38 | 57.06 | 61.69 | 1 |
| openclaw | 58.82 | 58.26 | 59.39 | 1 |
| mini-swe-agent | 58.50 | 52.25 | 64.75 | 1 |
| hermes | 58.32 | 54.95 | 61.69 | 1 |
| oh-my-pi | 57.65 | 57.06 | 58.24 | 1 |
| cline | 57.61 | 48.95 | 66.28 | 1 |
| copilot-cli | 57.53 | 46.85 | 68.2 | 1 |
| antigravity | 57.43 | 51.65 | 63.22 | 1 |
| opencode | 57.18 | 53.45 | 60.92 | 17 |
| codex | 56.85 | 44.74 | 68.97 | 1 |
| reasonix | 56.27 | 48.95 | 63.6 | 17 |
| pi | 53.75 | 45.05 | 62.45 | 17 |
| mistral-vibe | 48.30 | 52.55 | 44.06 | 20 |

Setup 95% CIs are about 13 points wide (e.g. Claude Code 55.4-68.8).

Other facts: benchmark time limit and internet are the same for all harnesses; infra failures retried then excluded (Vibe 11 excluded, Cline 16, Antigravity 11, Hermes 11: n_infra in cells.csv). Sampling sent (docs/harness-settings.md table): most harnesses send no temperature or top_p (server default; the changelog says 1.0), Copilot CLI sends 1, Mistral Vibe 0.2. Vibe's loss is TB2.1 (44.06) rather than DeepSWE (52.55). The Space README still lists five other models and omits Qwen4; the operator's joelniklaus/ path is now harness-hub/.

SOURCE-QUARANTINE: url https://huggingface.co/spaces/harness-hub/harness-leaderboard, retrieved 2026-12-06 UTC, sha256 2af39d8db2ea (README); changelog sha256 81429ecb330b; settings table sha256 8389b680063b. cells.csv/index.json saved as src/hf-harness-cells.bin and hf-harness-index.bin (not anchorable).

### Principles and hardware
Measurement design (same model/effort, metering proxy enforcing effort per call, paired tie groups, cheating-as-fail) is hardware-independent: works on both. The board served FP8 on an NVIDIA RTX PRO 6000 with SGLang; MI210 has no FP8 hardware and our slot is GGUF Q8_0, so none of the board's numbers measure our serving. Reproducing the design on our harness needs only our orchestrator and a paired analysis script.

### Ledger and sources
1. Own paired harness x sampler A/B (task; see section 3). 2. Monitor board releases. Source to ingest: https://huggingface.co/spaces/harness-hub/harness-lens.

## 3. aestherml (intake-3600) - inline source, unverified, no anchors
Claims are author opinion with no measurements (NOT-FOUND-IN-SOURCE). Corroboration read from the official Qwen/Qwen4-35B-A3B card (raw README lines 115, 256; generation_config.json): thinking T=1.0, top_p 0.95, top_k 20, min_p=0.0, presence_penalty 0.0; non-thinking T=0.7, top_p 0.80, top_k 20, min_p 0.0, presence_penalty 1.5. So the author's "never min_p 0" contradicts the vendor; T 0.6 is below the vendor default. The board shows harm only at 0.2 (16/48 vs 2/48 hangs).

### Sampler A/B proposal (our harness tasks, Qwen4 GGUF Q8_0)
- Arms: A official (T1.0, top_p .95, top_k 20, min_p 0); B A + min_p 0.1; C T0.6 min_p 0; D T0.6 min_p 0.1; E T0.2 min_p 0 (known-bad control); optional F T0.2 min_p 0.1. Our current worker sampling (T 0.3, top_k 40, rp 1.1: autopilot-program.md:509) and EV-25's T0.7/T1.0 ladder (eval-tower-program.md:29) are the lane references.
- Design: paired, same >=100 distinct tasks (the 198 pinned suite preferred) x 3 seeded attempts per arm; same prompts and harness. Metrics: resolved rate, hang rate (call >600 s or >30k tokens), output tokens, wall-clock.
- Analysis: task-level paired bootstrap / McNemar on majority outcome plus attempt-level mixed model. Power: board CI about +/-6.7 at 594 attempts, so detect gaps above ~9 points; expect E vs A visible, B vs A not.
- Stop rule: abort arm E/F if hang rate >25% in the first 30 tasks; end when every contrast CI excludes 0 or at 198 x 3 per arm; "no difference" only if pooled CI half-width <4 points.
- Hardware: sampling is on the host CPU after logits; check that min_p>0 works on our MTP/DFlash sampler path (needs a host read; an NVIDIA forum post notes another engine lacks min_p with speculative decoding, restatement/hearsay).

Ledger: 1. Sampler A/B task. Sources: https://huggingface.co/Qwen/Qwen4-35B-A3B (ingest-and-dive), https://recipes.vllm.ai/Qwen/Qwen4-35B-A3B (decline, restatement).

Artifact audit: clean
