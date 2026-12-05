# W1-F: NoteTaker, code judges, CARAT (intake-3526/3540/3527/3528)

Lane head `d6f22d341b7830db458b517f1aaf3f8b1913129d`. Sources read from disk; 3 WebSearch queries (one per paper), no independent replication found for any.

## Operator-claim check

| Claim | Status | Evidence |
|---|---|---|
| (13) 33.6 -> 53.8 held-out success, 40-task streams, Qwen3.5-9B solving | PARTIAL | intake-3526 abstract + Table 2; 33.6 is the untrained 9B notebook in the minimal harness; per-benchmark-trained model |
| (13) beats prior memory harnesses | CONFIRMED | Table 1: AWM 32.1 / ReasoningBank 36.5 / ACE 34.5 vs 53.8 (untrained writers) |
| (13) transfers to held-out tools, longer streams, other task models | PARTIAL | Held-out AppWorld splits yes; 40-task streams yes (A.5); other task model = Qwen3.5-27B only (42.9->56.6); cross-benchmark transfer partial (Fig 3a) |
| (14) 1,450 problems; acceptance ~74% -> 78% | PARTIAL | Abstract: 74->78 is on the 1,057 public-pass tasks; all-task gain 3.05-3.47 pp |
| (14) judge picks accepted 87-97% vs 56-67% uniform | PARTIAL | Sec 4.3: 96.99%/87.06% on 127+22 hidden-label-defined mixed-pass tasks |
| (14) generator rule recovers 61-75% of judge gain | PARTIAL | Retrospective mixed pools only; one dominant generator |
| (14) unfiltered choice loses up to 17.45 pp | CONFIRMED | Sec 4.1 Athene-RM-70B, 16 cand, Python functions; worst case |
| (15) +5.0 to +6.1 avg over GRPO on 1.5B-7B | CONFIRMED | Sec 6.2 +5.00/+6.10/+5.83/+5.77 |
| (15) +1.6 to +2.1 over VIGOR/DUET at matched compute | PARTIAL | 1.58-2.07 is over DUET; matched wall-clock budget, not matched tokens |
| (15) GRPO accuracy reached 2.4-3.0x faster | PARTIAL | 2.41x R1-1.5B; 2.96x only at 8K cutoff; 1.10x efficiency at 1K |

## intake-3526 Learning to Learn Experiential Knowledge (NoteTaker) (read_depth PARTIAL)

**Verdict.** Real, well-controlled result but narrower than the operator's phrasing: 33.6 is the UNTRAINED 9B notebook model in the authors' own minimal harness (prior harnesses score 32.1-36.5), one model is trained PER benchmark, single training seed per condition, and training cost is ~70 h on 8 H200 per benchmark. Cite the credit-assignment idea and the 20.8->24.6 ablation; do not carry '53.8' as a generic memory gain or a plan to train on this hardware.

**Novelty.** Trains a small notebook-writer model (SFT on teacher rewrites, then RL) with a causal suffix-return credit: update k is credited only with position-matched leave-one-out rewards of tasks k..K it could influence.

**Dive corrections.** 2026-12-05: Operator claim 13 numbers all verified, but '33.6' is the minimal-harness untrained-9B baseline (coincidentally equal to MiniGrid test 33.6). README/paper mismatch on optimizer steps recorded under intake-3540. No independent replication found (3 searches; only unrelated ExpNote / Mistake Notebook Learning / 'Notes to Self').

**Notes.** Read: abstract, Sec 3.3-6.3, Tables 1-2, 7, App A.5-A.6, B (up to prompts). Not read: App C prompts, App D example notebooks, A.1-A.4 tables. Dual-HW: not applicable to MI210 training of a 9B at this recipe (BF16 Megatron, 8 GPUs, 32K-token rollouts); MI210 64 GB could hold a 9B LoRA notebook trainer only with a rewritten stack (cost, not decline). EPYC: the notebook-writer inference is a 16 KB output from a 9B, bandwidth-bound decode on a 24T quarter is feasible for an eval-only probe. Lane memory-program.md L212 @ d6f22d3 shows the P9 raw-log FTS5 hybrid landed 2026-12-04 (epyc-orchestrator@949aa48c).

**Conclude.** Cite: causal suffix-return credit with position-matched leave-one-out (formula Eq. 2) and the 20.8->24.6 ablation; the finding that a 9B writer cannot create notes without SFT (RL from base has near-zero reward variance). Do NOT carry: 53.8 as an expected memory gain for our stack, or any claim that the training recipe is affordable here (70 h x 8 H200 per benchmark).

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | Qwen3.5-9B task model, 40-task AppWorld/ALFWorld/MiniGrid streams: average held-out success 33.6 -> 53.8 with the trained 9B notebook model. | PARTIAL | Numbers exact (Table 2: 33.6 and 53.8 are the Average Test column). But 33.6 is the Qwen3.5-9B notebook model in the Minimal harness, not an incumbent system; 53.8 is a per-benchmark-trained model; single training seed per condition. |
| 1 | NoteTaker beats prior memory harnesses (AWM, ReasoningBank, ACE) paired with the untrained model; these score 32.1-36.5 test average on 9B. | CONFIRMED | Table 1: AWM 32.1, ReasoningBank 36.5, ACE 34.5 vs 53.8. Caveat: baselines are prompted harnesses on the untrained 9B and sit ~0 on all AppWorld splits, so the gap measures trained-writer vs untrained-writer, not harness design. |
| 2 | A separate notebook model is trained per benchmark and per size (4B, 9B) with one frozen size-matched task model. | CONFIRMED | Sec 4.3. Operator summary omitted that there is no single shared notebook model; cross-benchmark transfer is partial (Fig 3a, ALFWorld +7.6 to +9.7 total after RL on others). |
| 3 | Notebook model transfers to a different (27B) task model: 9B notebook 42.9 -> 56.6 on AppWorld. | PARTIAL | 42.9 -> 56.6 is AppWorld-only, vs SFT (not vs base), and the trained-on task model is a size-matched Qwen; 'other task models' = one larger Qwen. 'Held-out tools' = AppWorld Test-Challenge/Test splits with unseen apps. |
| 4 | Policy trained on K=8 update segments stays effective on 40-task streams. | CONFIRMED | Conclusion + A.5: advantage over SFT and base persists to task 40; A.6: continued updating beyond 8 helps mainly ALFWorld (+3.6 all-40), ~0 elsewhere. |
| 5 | Compute: one RL run on one benchmark takes about 70 h on 8 H200 GPUs. | CONFIRMED | Appendix B: SFT 4-5 h, full RL run ~70 h, both on 8 H200. |
| 6 | Causal accumulated reward beats trajectory-outcome reward: 20.8 -> 24.6 (9B) on AppWorld. | CONFIRMED | Sec 6.1; run on first seed, plus A.3 two seeds for the comparison; ablation sweeps capped for compute and are not convergence evidence. |

## intake-3540 notetaker GitHub README (chentong0/notetaker) (read_depth FULL)

**Verdict.** Training code only (README lists no released notebook-model weights). Needs an 8-GPU Slime/Megatron/SGLang node; the README disagrees with the paper on optimizer-step accounting. Reusable parts: rl/advantage.py logic and the CPU tests.

**Novelty.** Training code release: rollout/reward hooks on Slime+Megatron, SFT corpus builder, causal advantage module, CPU unit tests.

**Dive corrections.** 2026-12-05: Weights release NOT-FOUND in README; Stage-1 should not imply a downloadable trained notebook model. Repo code itself was not cloned/read (README only).

**Notes.** README read in full; repo code not read. Dual-HW: SGLang/Megatron on MI210 is a port-cost item (ROCm Slime exists upstream? not verified); EPYC irrelevant except task-model serving via an OpenAI-compatible endpoint (llama-server qualifies since llm.py is a generic chat client).

**Conclude.** Cite as code-availability evidence (training code only, 8-GPU Slime node). Do not cite the '16 steps of 256' figure.

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | Training code runs on Slime with Megatron; repo supplies rollout, reward/advantage and launch args. | CONFIRMED | README intro. |
| 1 | Training needs a Slime install on a node with 8 GPUs. | CONFIRMED | Setup section; AppWorld needs its own venv and one env server per parallel episode; task model served separately via vLLM on other GPUs. |
| 2 | Default scale: 32 groups x 16 trajectories x K=8 = 4,096 samples and '16 optimizer steps of 256 per rollout'. | OVERTURNED | Paper App B: global batch 512, 'eight optimizer steps per iteration'; README says 16 steps of 256. 4,096/512=8 vs 4,096/256=16. One of them is stale; do not quote either as the recipe. |
| 3 | Advantage = leave-one-out residual -> suffix sum -> 'group z-score'. | PARTIAL | Paper normalises with a single pooled std over all positions (sigma_R, divisor K(G-1)); README says 'group z-score'. Likely the same pooled-per-group quantity but unverified; code not executed. |

## intake-3527 What Do Code Judges Add Beyond Public Tests and Generator Priors? (read_depth PARTIAL)

**Verdict.** Credible, careful, self-critical paper whose headline is smaller than the operator's reading: gain ~+4 pp on public-pass tasks (+3 pp over all 1,450) with perfect-chooser headroom 3.8-4.8 pp, the predeclared joint test FAILED on headroom, and ~55-60% of the gain on mixed pools is timeouts. The 87-97% figure is a hidden-label-defined subset of 149 tasks, explicitly 'cannot serve as a routing rule'. Cite 'filter first, report headroom'; do not cite 87-97% as judge accuracy.

**Novelty.** Fixes the candidate pool, varies only the chooser, scores on hidden tests, and separates judge gain from public-test filtering, a free generator-identity prior and pool headroom.

**Dive corrections.** 2026-12-05: 87-97% and 17.45 pp are best/worst-case cells, not typical; headroom and failed joint test and time-limit dependence are the load-bearing caveats. Appendix tables partly read (App A-B); App F-K (prospective details, cost of judging App K, QA App J) not read. No independent replication found (3 searches; only unrelated code-judge papers).

**Notes.** Read abstract, Sec 1-7, App A-B. Dual-HW: judging = prefill-heavy short outputs; Sol/DeepSeek listwise costs ~2 calls/task vs pointwise ~10-20 (Table 4 Calls/task) so a local judge on EPYC prefill or MI210 is cheap in decode terms; the generator-prior and public-test filter cost zero model calls. Nothing is MI210/Zen5-specific.

**Conclude.** Cite: filter with deterministic checks first; always report headroom and a zero-call prior next to a judge's gain. Do NOT carry 87-97% as judge accuracy or 17.45 pp as the typical cost of unfiltered judging. Code-contest result; transfer to our EV suites is unmeasured.

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | Judge lifts acceptance from about 74% to 78% on the 1,057 public-pass problems of the 1,450-problem prospective study. | CONFIRMED | Sec 4.2: 73.20-74.41% -> 77.58-78.62%, +4.14-4.45 pp. Note the 1,450 headline is the study size; over all 1,450 the gain is 3.05-3.47 pp. |
| 1 | DeepSeek picks an accepted program 87-97% of the time vs 56-67% uniform where passers mix accepted and rejected. | PARTIAL | Real but conditional: 96.99% on 127 judged Codeforces tasks and 87.06% on 22 jury tasks, subset defined with hidden labels (not usable for routing); baselines 66.55-67.11 and 56.10-58.37. |
| 2 | Free generator-identity rule recovers 61-75% of judge gain on retrospective mixed pools. | PARTIAL | Only on retrospective mixed pools where one generator (Qwen3.6-Plus) is picked on 340/360 tasks; 'an advantage over this prior, not over every generator-aware rule'. |
| 3 | Unfiltered choice (full pool) loses up to 17.45 pp vs random public passer. | PARTIAL | 17.45 is the single worst case (Athene-RM-70B reward model, 16 candidates, Python functions); Sol listwise unfiltered loses 10.31 / 3.51-4.48; on mixed pools unfiltered judging is +5.5-6.9 (positive). 'Never worse' claim is for filter vs unfiltered, and lower bound across collections. |
| 4 | Part of the gain depends on the time limit: with deadline-only failures unresolved the prospective all-task gain is 0.36-4.91 pp. | CONFIRMED | Sec 4.5/6: 0.36-4.91 pp [-0.48, 5.77]; wrong-answer part alone ~2.2 pp of all tasks. |
| 5 | On 1,275 of 1,450 tasks no chooser could improve on the baseline (headroom). | CONFIRMED | Sec 4.3: perfect chooser adds only 3.83-4.78 pp over all tasks. |
| 6 | Predeclared joint test failed on the headroom criterion. | CONFIRMED | Sec 4.3/6: joint test fails on headroom (predeclared 10-30 pp). |

## intake-3528 CARAT: Contrast-Aware Token-Normalized Rollout Allocation (GRPO) (read_depth PARTIAL)

**Verdict.** Mechanism is sound and cheap, but evidence is single-turn math RLVR (25k prompts, B=128, G=8, 4xH100, vLLM) with remarkably regular tables, no code link, no independent replication. Savings are measured as wall-clock-to-accuracy (2.41x on R1-1.5B; 2.96x only at 8K cutoff) and token cut 56%. At 30 tasks x 8 rollouts the learned predictor and variable-group machinery do not have the data/room to show those numbers; the transferable part is the token-priced stopping/skip rule. Cite as hypothesis, test offline first.

**Novelty.** Prices GRPO rollouts in expected generated tokens (failed traces 2-3x longer) and values a group by concave effective contrast k(n-k)/n; multi-wave water-filling with a Beta-Binomial predictor and wave-causal baseline.

**Dive corrections.** 2026-12-05: Compute saving at matched accuracy = 2.41x wall-clock (R1-1.5B), 56.3% fewer tokens to target vs GRPO (Qwen3-4B), 56.1% avg across Qwen3 sizes. Abstract's 3.0x = 2.96x at 8K only. Credibility flags: no authors in extracted text, no code link, Table 1 gains monotone and near-uniform across 24 cells, 3-seed std 0.18-0.31 reported only in App Table 8. No independent replication found (1 search; unrelated rollout-allocation papers 2605.26606, 2610.37429). App C-E, G-H not read.

**Notes.** Pilot applicability (lane w1e-local-adapter-pilot-evidence.md L7,L32 @ d6f22d3: 8 rollouts/task, ~1.5k tokens/rollout, prompt-dominated ~14-17k logical tokens/attempt, AsyncGRPO <=4 policy versions stale). (1) Group size/prompts: CARAT allows n_i in {0}u[2,16]; with M=30 and G=8 the budget is 240 rollouts/step, so dispatch gain exists only if many of 30 tasks are degenerate; its MLP predictor needs 18-feature history over H_win=5 visits and was fitted on 25k prompts, so use only the Beta + conditional-length conjugate part (no MLP). (2) Needs from engine: per-rollout token count, success flag, truncation flag (free from llama-server), optional logprob/entropy for fork features (ablation worth ~1.3 pt; llama.cpp n_probs costs decode). Wave barriers conflict with AsyncGRPO. (3) Token pricing matters little when rollouts are prompt-dominated with prefix cache: cost is prefill + 1.5k decode, so token-price asymmetry is blunted; failed agent runs may instead be long (timeouts at 150-600 s) which is the lever. Probe: 30x8 baseline pass logged per task (success, completion tokens, wall-clock) on one 24T quarter, then offline Python simulation of 2-wave CARAT vs uniform on the logged outcomes, no GPU; MI210 stays free for the trainer. Hardware: allocator is CPU, <1.2 ms/wave; nothing needs gfx90a.

**Conclude.** Cite: token-priced allocation idea and outcome-length asymmetry as a measurable quantity (all-wrong groups 3.1-3.3x longer). Do NOT carry 5-6 pt or 2.4-3.0x as expected gains for a 30-task agentic pilot; none of it was measured on multi-turn agents, small prompt sets or async trainers.

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | +5.00 to +6.10 avg points over GRPO on four 1.5B-7B backbones at matched wall-clock. | CONFIRMED | Sec 6.2 (+5.00, +6.10, +5.83, +5.77) at matched wall-clock budgets of 2.8-8.4 h on 4xH100. |
| 1 | +1.58 to +2.07 over DUET (and larger over VIGOR) at matched compute. | CONFIRMED | 1.58-2.07 over DUET; over VIGOR gap is larger (~2.2-2.6). Operator's 'VIGOR/DUET' range 1.6-2.1 applies to DUET (the stronger). |
| 2 | Reaches GRPO's accuracy 2.4x faster (2.41x, R1-Distill-1.5B). | PARTIAL | 2.4x is R1-1.5B wall-clock to GRPO's 6.0 h accuracy (2.49 h); 'faster' is vs GRPO at G=8 with unit cost. |
| 3 | Speedup grows with cutoff, up to 2.96x at L_max=8K. | CONFIRMED | 2.96x at 8K only; at 1K the efficiency ratio is 1.10x (Fig 3b) so the 2.4-3.0x range depends on long cutoffs. |
| 4 | Setup: 4xH100, FSDP+vLLM, B=128 prompts, L_max=4096, G=8 baseline, math RLVR. | CONFIRMED | Setup anchors the transfer discussion. |
| 5 | Stated limitation: asynchronous disaggregated RL pipelines need streaming wave queues rather than synchronous step barriers. | CONFIRMED | Limitations para 2; applies directly to AsyncGRPO. |
| 6 | Allocator overhead under 0.4% of step time. | CONFIRMED | Limitations; Table in App F reports 0.3 s/step. |

## Performance-principle applicability

| Principle | MI210 gfx90a | EPYC Zen 5 |
|---|---|---|
| Causal suffix-return advantage (NoteTaker) | CPU function; BF16 trainer for a 9B needs ROCm Slime port (cost, not decline) | 24T-quarter decode of 16 KB notebooks for eval-only probe |
| Filter-then-judge, headroom, generator prior (code judges) | Judge prefill-bound; cheap | Zero-call prior + public filter on CPU; judge on quarter lane |
| Token-priced water-filling (CARAT) | Trainer unaffected; no gfx90a kernel work | Allocator <1.2 ms/wave CPU; rollouts via llama-server slots, per-rollout token logs free; wave barriers conflict with AsyncGRPO |

## Derived actionables

| ID | Action | Disposition | Owner |
|---|---|---|---|
| D5-W1F-01 | Offline probe: replay NoteTaker's suffix-return advantage (rl/advantage.py logic, ~30 lines) on existing orchestrator episodic logs (strategy_store / raw-log) to test whether 'later-task payoff' credit differs from next-task credit on our data; CPU only, no training. | monitor | handoffs/active/memory-program.md#track-memory-program |
| D5-W1F-02 | Do not schedule an SFT+RL notebook-writer run; record 70 h x 8 H200/benchmark as the cost anchor. | knowledge_only | handoffs/active/memory-program.md#track-memory-program |
| D5-W1F-03 | If D5-W1F-01 proceeds, clone read-only and port rl/advantage.py + tests/test_notetaker.py advantage cases; do not run the Slime stack. | monitor | handoffs/active/memory-program.md#track-memory-program |
| D5-W1F-04 | Smallest probe: take an existing EV/AutoPilot best-of-N pool with deterministic pass/fail labels, compute (a) public-filter-only choice, (b) per-generator pass-rate prior, (c) perfect-chooser headroom; only if headroom >= ~5 pp run the local-judge arm on a quarter lane. Report gain next to headroom. | immediate | handoffs/active/eval-tower-program.md |
| D5-W1F-05 | Add per-rollout (task, success, completion tokens, wall time, truncation) logging to the first 30x8 LFM3 pilot pass; run offline replay of uniform vs 2-wave token-priced allocation and report zero-gradient-group share and failed/success length ratio. Adopt a live allocator only if >=30% of groups are degenerate AND failure/success wall-clock ratio >=2. | immediate | handoffs/active/harness-program.md#track-harness-improvement-loop |

## Dive-surfaced sources

| Source | Bears on | Recommend | Reason |
|---|---|---|---|
| https://aclanthology.org/2026.findings-emnlp.2050/ (Notes to Self (Liu et al., Findings of EMNLP 2026)) | intake-3526 | ingest-and-dive | Seen only as a search snippet; not read. |
| arXiv:2606.11119 (TRACE: unified rollout budget allocation for agentic RL (Zou et al.)) | intake-3528 | ingest-and-dive | Cited in CARAT's related work; closer match to harness-adapter pilot. |
| arXiv:2605.26606 (Spend Your Rollouts Where It Counts: Rollout Allocation for Group-Based RL Post-Training) | intake-3528 | ingest-and-dive | Seen in search results; not read. |

## CARAT pilot applicability (LFM3-1.7B, 30 tasks x 8 rollouts)

See intake-3528 notes: group size 8 fits CARAT's baseline G but with M=30 prompts there is little to reallocate; use only the conjugate Beta + conditional-length head; engine needs per-rollout token count/success/truncation (free), optionally logprobs; paper's measured saving is 2.41x wall-clock / ~56% fewer tokens on single-turn math at 4096 cutoff, unmeasured for agentic prompt-dominated rollouts. Smallest probe is offline replay on logs of the first 30x8 pass (D5-W1F-05); no GPU, one 24T quarter for the baseline pass.

Artifact audit: clean