# D09: Distillation Without Completion (DWC), dwe-lab/DWC, STOPD

Entries: intake-3645 (arXiv 2612.07748v1), intake-3651 (repo @ `afd53fd`), intake-3648 (arXiv 2610.21337v6).
Lane head `5f735f71884b8264fe1e19ae07d430ff69336808`. Static read only: nothing trained, no repo tests run.

## Verdict
- Do not build anything now. No weight-distillation consumer was found: the three `*distill*` handoffs are all in `handoffs/completed/` (skillbank, swarm-dataset, autopilot-handoff-hint), and `model-evaluation-queue.md` has tune/merge rows (`UNIFIED-QWEN-TUNE-SCRIPT-1`) but no OPD row.
- DWC's reported STOPD deficit (51.75 vs 53.41) does not refute STOPD. The comparison differs from STOPD's own in loss, student, data and scale.

## 1. K-way restricted forward KL (verified in paper and code)
- Candidates: realized token `y_t` plus K-1 distinct tokens drawn without replacement from the actor's distribution (Gumbel top-k in `dwc/algorithm/kway.py`; K=16). Loss is `KL(q_C || p_C)`, both renormalized on C.
- Dense projections avoided on teacher and learner: the teacher runs its backbone only and hands hidden states to the learner, which holds a frozen copy of the teacher head and does a per-position `bmm` over K rows (`modeling/projection.py`, `modeling/kway.py`).
- Not avoided:
  - The actor still computes full logits, and with M=3 draws 4 full-vocabulary noise vectors plus top-k per token.
  - Backward allocates a dense V x d fp32 weight-gradient buffer (about 1.2 GiB at 151,936 x 2048; 3.8 GiB at 248,320 x 4096), and AdamW still updates every row.
- Vocabulary: the paper's runs are Qwen3, |V|=151,936, not 248K. 248,320 is the local Qwen4-35B-A3B config; DWC was not tested there.
- **Bias.** The paper proves only target consistency (Prop. 1: zero expected loss iff p=q, given connected candidates). It is not an unbiased estimator of full forward KL or reverse KL. Exact 5-token enumeration (`d09scratch/bias.py`): cosine of `E[p_C - q_C]` with `p - q` is 0.69 / 0.77 / 0.88 at K=2/3/4 and 1.0 only at K=V. A student that cannot reach q therefore has a proposal-dependent optimum. Toy numbers say nothing about the size of the effect at V=152k.
- **Variance.** The paper gives no variance expression or bound. What follows from Prop. 2: each logit-gradient coordinate is in [-1,1] and its L2 norm is at most sqrt(2), so there are no importance-weight spikes. A teacher-favored token with tiny student probability is rarely sampled, so it is learned slowly (inference from the proposal, not measured).
- Speed from K-way alone is small: A1 is +4.5% obs/GPU-s and slower end to end (5.93 h vs 5.36 h).

## 2. Windows and stopping vs STOPD
| | DWC | STOPD |
|---|---|---|
| Stop rule | hazard rho=0.1 at each 512-token boundary, plus sync-boundary kill | uniform cutoff drawn before generation, rounded to 128-token block |
| Correction | none | inverse-probability weight, max L/K (56 in DWC's run) |
| Objective | reweighted toward early prefixes (stopping and up to 4x reuse) | full-rollout gradient *sum* preserved in expectation |

- STOPD's guarantee is narrower than the intake claim says. The normalized gradient it applies has expectation `(N_k/C_k) g`, with C_k lagged from the previous batch (Eq. 10). The unnormalized sum is unbiased; the applied gradient is unbiased only up to that scale.
- For J=14 windows DWC keeps 55% of tokens in expectation (Prop. 3). Stopping is switched off once no prompts remain (`stopping.py`).
- "Zero cross-version KV rebuilds" is not zero re-prefill: full DWC still re-prefills 71.7M actor tokens against 28.2M fresh (Table 3).

## 3. Why 51.75 vs 53.41 and "comparable accuracy" can both be true
| | DWC's STOPD arm | STOPD v6 main math |
|---|---|---|
| Control it is compared with | **dense full-vocab** reverse KL | Vanilla with **sampled-token** reverse KL |
| Student | Qwen3-1.7B (base macro 34.45) | Qwen3-1.7B-Base (base 11.7) |
| Data, max length | DAPO-Math, 7,168 | Nemotron-Cascade-RL-Math, 16,384 |
| Batch, steps, warmup | 128, 100, 10 | 256, 250, 25 |
| Seeds | one training seed (42) | three |
| Eval | T=1.0, six sets incl. OlympiadBench | T=0.7, five sets |

- DWC's STOPD arm changes two things against its Full OPD at once: truncation and the loss estimator (dense to sampled-token). No sampled-token full-rollout arm exists, so the 1.66-point gap cannot be assigned to truncation.
- The reimplementation of Algorithm 1 looks faithful on reading (`stopd.py`, `cohorts.py`, `baseline.py`: IPW, lagged C_k, sampled-token estimator).
- B=128 is STOPD's noisiest setting (loss jitter 12.2% vs Vanilla 3.4%). Yet STOPD's own B=128 run at step 100 is at parity (28.4 vs 27.8), so batch size alone does not explain the gap.
- DWC's error bars are evaluation-round SE, not training-seed variance. Most of the gap is Minerva (36.35 vs 42.83).
- STOPD is **faster** than DWC end to end in DWC's own table: 3.06 h vs 3.32 h. DWC's 1.61x is against Full OPD only; STOPD gets 1.75x.
- DWC's quality gain is confounded the same way: every ablation A1-A5 switches reverse KL to restricted forward KL, and A1 already gives +1.08. A5 (55.02) is below A2 (55.65).

## 4. Repo audit and MI210 feasibility
- Apache-2.0, one "initial public release" commit, about 5.7k lines including tests. Recipes match the paper's table.
- Pins: Python 3.12, torch 2.13.0, transformers 5.16.1, vLLM 0.32.0, verl `7454326`. `scripts/install.py` describes a CUDA 13 lock and runs `uv sync` on verl's lockfile, so it would not produce a ROCm environment as written.
- Local host: one MI210, ROCm 6.2.0.
- ROCm unknowns (not tested): torch 2.13 against ROCm 6.2; vLLM 0.32 on gfx90a (the candidate hook uses vLLM internals); CUDA-IPC weight publication under HIP. `attention = "flash_attention_2"` is the default and would likely need `sdpa`.
- Memory, arithmetic estimate (about 2.0B parameters for "1.7B"): learner fp32 params, grads and AdamW state about 32 GiB, teacher 4B bf16 about 7.5 GiB, plus vLLM at 0.4 x 64 = 25.6 GiB. That exceeds 64 GiB before activations; lower `gpu_memory_utilization` to about 0.25 or less. **1.7B student: plausible after porting.**
- **4B student: no** with this recipe (about 60 GiB for learner state alone). **8-9B: no.** Both need optimizer offload, a low-memory optimizer or LoRA, none of which the recipes enable.
- Qwen3.5-and-later students: teacher and student must share token IDs (`cli.py`) and a linear output head; support in the pinned verl is unverified.
- Local assets: Qwen3-4B-Instruct-2507 safetensors are present. No Qwen3-1.7B HF weights were found in the two model roots listed, and `models/Qwen/Qwen3-8B` is 16 MB (no weights).

## Derived-actionables ledger
| ID | Action | Trigger | Status |
|---|---|---|---|
| D09-A1 | Amend intake-3645/3648: the STOPD contradiction is confounded (section 3); narrow 3648's "preserves the gradient" to the unnormalized sum | at intake merge | proposed |
| D09-A2 | If a distillation consumer appears, compare dense reverse KL, sampled-token reverse KL, restricted forward KL (K=16), each with full rollouts, at least 3 seeds, before any windowing | consumer exists | gated |
| D09-A3 | In that case take STOPD-style truncation first (a cutoff and per-token weights), not the DWC stack | consumer exists | gated |
| D09-A4 | ROCm gfx90a spike for dwe-lab/DWC | D09-A2 favors K-way | gated; not recommended now |

## Dive-surfaced sources (cited by the papers or the intake entry; not read)
- arXiv 2611.27131, Distillation with Errors (sparse unbiased backprop; same authors)
- arXiv 2610.06105, Flash-OPD
- arXiv 2606.24143, AsyncOPD
- arXiv 2608.14728, tail-aware top-k OPD
- arXiv 2610.04882, ResOPD
- arXiv 2604.13010, Lightning OPD (offline OPD; likely the cheapest local route)
- arXiv 2606.09471, KL Agreement Trap

## Anchors and audit
13 claim anchors (5 / 5 / 3) verified with `anchor_helper.build_verified_anchor`; stored in `wave1/d09.json`. They prove the quoted span is in the retained source, not that the claim is true. No `anchor_mark` written.

Artifact audit: clean
