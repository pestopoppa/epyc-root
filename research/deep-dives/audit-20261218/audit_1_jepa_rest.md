# Audit 1 — remaining Dec 16 JEPA papers (4156–4160) + Dec 12 d12 (StepJEPA 3946/3947, TransLatent 3950/3951)

Date 2026-12-18. Auditor: Opus 5.5, read-only on views/epyc-root. Method: Python extraction over the full-text snapshots in
`jepa_rest/`, the repo READMEs in `ext_readmes/`, `jepa/repos/hf_galilai_models.json`, `intake_index.yaml` entries, and
`href` links/`<table>` counts parsed directly from the raw HTML anchors in `state/vidya/raw-anchors/sha256/`.
Baselines being audited: Dec 16 `d08.md` (one gpt-6.1-terra low worker, 7 papers, one anchor each, "No Stage-2b
expansion recommended") and Dec 12 `d12-stepjepa-and-translatent.md` (sonnet, 39 lines).

## 0. Cross-cutting findings

1. **d08 removed every code link.** The `.txt` snapshots turn HTML anchors into bare words ("Website Code", "Code: GitHub").
   The raw-HTML hrefs show that **4 of 5 papers ship code** and the 5th points to weights:
   | ID | Links found in raw HTML / README | License | d08 said |
   |---|---|---|---|
   | 4156 | levjepa.github.io; HF `galilai-group/LeVJEPA-1.5-Large`, `LeVJEPA-VideoMix-Large` (transformers `custom_code`) | **CC-BY-NC-4.0** weights | "monitor for a supported video encoder" (the weights already exist) |
   | 4157 | github.com/kevinghst/H-JEPA; HF `jepa-world-models/h-jepa` (84 ckpts, 9.7 GB, plus a dataset repo); h-jepa.com | MIT | not mentioned |
   | 4158 | **none.** The text says "released implementation"/"portable release" but gives no URL. The only zenodo link (10845026) is the Galaxy10 DECaLS dataset citation | — | not mentioned |
   | 4159 | github.com/galilai-group/counterfactual-WM (CI tests), rbalestr-lab/stable-pretraining @9aa93f8b, HF space `galilai-group/cwm_demo` | MIT (MAE-B weights NC) | not mentioned |
   | 4160 | github.com/TalOved1/Short_Hops_WM (`HopPlanner` subclasses stable-worldmodel `CEMSolver`) | (README has no license section; check LICENSE file) | not mentioned |
2. **No non-vision experiments in any of the five.** Every result is pixel/sim control (PushT, Cube, Reacher, TwoRoom, AntMaze,
   FourRoom, DROID), video SSL, or image classification. None has an LLM, text, audio or agent-trace experiment, so every
   transfer to our stack below is an *analogy that needs its own measurement*. No claim here is a measured gain for our stack.
3. **Compute is NVIDIA only**: H200/H20 (H-JEPA, SADL), H100/H200 at about 150 GPU-h (CWM, CUDA 13 R580+ required), A100 (Short
   Hops), RTX 5080 16 GB (LeVJEPA ViT-Tiny). None tests ROCm. The methods themselves (SIGReg, residual reuse, Dijkstra hop
   graph, SADL log-det/CCA) are plain PyTorch math with no custom kernels, so porting them to MI210 should be possible. That is
   unverified. None gives kernel, quant or layout guidance for gfx90a or Zen 5. (d08 is correct on this point.)
4. **d08 missed a cross-paper tension:** Short Hops (4160) Tab. 7 runs on H-JEPA's own PushT protocol, using Zhang et al.'s
   released code and checkpoints. A training-free hop planner on the *flat* LeWM gets **56.0%**. H-JEPA-2 gets **39.3%**
   (task-level p=0.005), and HWM-2 gets 50.7% (p=0.43). On that protocol, graph search over recorded data matches or beats a
   trained hierarchy.
5. **The intake_index entries carry a single claim each** (4156/4158/4159/4160 `key_claims` hold one sentence that duplicates
   `techniques`). 4159 is `relevance: low` with `cross_references.intake_entries: []`. It should cross-reference 4257 (CoMO); see §4.

---

## 1. intake-4156 — LeVJEPA (arXiv 2608.27395, CC BY 4.0 paper)

**Abstract and method.** A single shared encoder with a projector. The loss is MSE between local-view [cls] and global-view
[cls] plus SIGReg (random 1-D projections, each tested for normality). There is no EMA target, predictor, stop-gradient or
pixel decoder, and one hyperparameter. **95% uniform random patch-token dropping** works as an augmentation: IN-1K attentive
probe rises from 33.9% (all tokens) to 47.6% (95% dropped). Per-frame tokenization (τ=1) beats τ=2 on IN1K (50.7 vs 47.4)
and SSv2 (30.4 vs 28.8) (Tab. 1). **Block-causal attention** (bidirectional within a frame, causal across frames) has no probe
penalty, so each frame's representation depends only on the past. That suits streaming without re-encoding.
Outline: §4 ablations (token dropping, local-view budget, temporal aggregation, causal attention), §5 comparisons
(5.6–20.8× less pretraining compute than V-JEPA 2 at matched epochs, ViT-S/B/L; +7.6 IN-1K at matched FLOPs), §5.3 consumer
hardware, §5.5 emergent patch-level semantics.
**Compute:** ViT-Tiny trained for 12 h on one RTX 5080 16 GB with 8 Walking-Tours videos (about 620k frames) reaches IN-1K
25.2% (8.9% at init). It runs batch 128 in under 8 GB, whereas V-JEPA at the same size saturates the card at batch 28.
**Weights:** `LeVJEPA-1.5-Large` (video-classification, arXiv-tagged, 269 downloads) and `LeVJEPA-VideoMix-Large` (827
downloads, 37 likes). Both are **CC-BY-NC-4.0** and use transformers `custom_code`, so remote code would need an artifact audit
before loading.

**What d08 missed.** (a) Public weights exist, so the line "monitor for a supported video encoder" is factually wrong. (b) The
block-causal / streaming property. This is the one feature that could matter to a screen-stream consumer. (c) The NC license.
(d) That training fits on one consumer GPU, so it would fit on one MI210 (64 GB HBM) or a Colab G4 slot. That is unverified
on ROCm.

**Applicability.** Freefall macOS screen+voice is the only plausible consumer: a causal per-frame embedding for screen-history
segmentation, change detection or "what was on screen" retrieval. Qwen3-VL/LightOnOCR already cover semantic reading of
frames. LeVJEPA would add only a cheap motion/appearance embedding, and no current workload has a metric that needs one. Pixel 9
Pro: ViT-L is too heavy for on-device use, and a ViT-Tiny would need our own pretraining. Not relevant to text, routing or
speculation.

**Verdict: KEEP MONITOR, relevance low, with a factual correction** (weights exist, NC, custom_code).
Trigger: a Freefall screen-history retrieval or segmentation workload with labelled queries.
**Stage-2b to ingest:** HF model cards `galilai-group/LeVJEPA-1.5-Large` and `galilai-group/LeVJEPA-VideoMix-Large` (license,
remote-code files, input spec), and `https://levjepa.github.io/` (to resolve the GitHub training repo, which is not in the
snapshot).
**Tasks:** none.

## 2. intake-4157 — H-JEPA (arXiv 2610.06805v2)

**Method.** A hierarchy of action-conditioned JEPAs. Each level ℓ>1 predicts farther ahead in its own latent, with macro-action
embeddings that carry their own SIGReg (weight 0.005 on DROID). Planning runs top-down. Level ℓ's first predicted state
becomes the subgoal cost for level ℓ−1: C⁽¹⁾ = ‖E⁽²⁾(ẑ⁽¹⁾) − ẑ⁽²⁾‖². Visual AntMaze rises from 18% to 73% success (3 levels)
with less planner compute. Tab. 1 is a cost-space ablation: scoring in a more abstract latent helps on its own, apart from the
temporal decomposition. DROID is scored offline with a Fréchet-fidelity metric and needs an inverse-dynamics (IDM) loss.
**Theory in Appendix L, missed by d08.** Proposition 1: *no regularizer defined on the marginal law of z (SIGReg, VICReg
variance, and so on) can exclude slow-feature collapse.* An encoder that copies episode-constant nuisance can reach both zero
prediction loss and zero regularizer. Inverse dynamics, or another term that reads transitions, is required. This applies in
general to any temporal or trajectory embedding trained with only a distribution-shape regularizer.
**Repo:** MIT. Training and planning code for AntMaze, FourRoom, Cube, PushT and DROID. 84 pretrained checkpoints (9.7 GB),
a 91 GB DROID shard corpus, SLURM scripts. Built on LeWM and stable-worldmodel. Trained on H200; DROID configs use 2 GPUs × 128.

**What d08 missed.** The MIT code and checkpoints, the Appendix L impossibility result, and the Short Hops Tab. 7 result that
undercuts the claim that a hierarchy is needed (§0.4).

**Applicability.** Low. We have no pixel/action world model. The App. L lesson transfers only as a **design rule**: if we ever
train a trajectory or state embedding (for example AutoPilot state, or SkillBank episode embeddings), a marginal regularizer
alone is insufficient. Pair it with an inverse-dynamics or action-prediction head.
**Verdict: KEEP K1.** Add App. L as a key_claim, and add a contradicting_evidence entry that cites 4160 Tab. 7.
**Stage-2b to ingest:** `github.com/kevinghst/H-JEPA` (MIT, code audit), `huggingface.co/jepa-world-models/h-jepa` (model
card only, no download), `github.com/galilai-group/stable-worldmodel` (shared substrate for 4157/4158/4160).
**Tasks:** none.

## 3. intake-4158 — SADL: Demand-Supply Geometry of Representation Collapse (arXiv 2611.21596)

**Code URL check.** Done, as requested. Text snapshot: 16 external URLs, all citations. The single zenodo link is
*Galaxy10 DECaLS (Leung & Bovy 2024)*. Raw HTML hrefs: only LaTeXML and zenodo. Mentions of "released implementation",
"portable release" and "Appendix J portable-release timing" appear with **no link**. **There is no SADL code URL.**

**Mechanism (§3.1).** For a batch-normalized projector Z=P(H), adding the same vector c to every row of H leaves Z unchanged.
So the shared component 𝟏cᵀ lies in null(J_P), and no loss computed on Z (task or Demand Regularizer such as SIGReg) can
correct it. Measured at init, sample variation is **0.01%** of H's energy. After one epoch with SIGReg only it is 3–5%, against
30–42% in Z. erank(H) is 15–17, and the mean sample cosine of H is about **0.96**. The JVP along the shared direction is about
1e-13.
**The three measurement functions (all training-free, closed form):**
- Excitation `F_exc(U) = logdet(I + γΣ_U/e_U) / (m_U·log(1+γ d_U/m_U))`, in [0,1], with **e_U = uncentered energy**. It
  falls when a large batch mean dominates *or* when variance concentrates in a few directions. One score covers both failure
  modes.
- Transmission `F_tr(H,Z)`: ridge-regularized CCA between H and Z, computed with Cholesky whitening, log-det on the smaller
  Gram. It measures whether the variation in H reaches Z.
- Simple fixed probes used in Tab. 1: `f = tr(Σ)/(d·e)` (fraction of energy that is sample variation), effective rank, mean
  sample cosine.
**Regularizer.** Demand q = √(F_reg(sg Z)·F_exc(sg Z)). Supply k = min(F_exc(H), F_tr(H, sg Z)). One-sided penalty
`S = [log((q+ε)/(k+ε))]₊²`, so the loss is L_task + λ_D·D(Z) + λ_S·S. It adds no parameters, and it is zero whenever supply
meets demand.
**Results.** LeWM/INTACT collapse rate over 10 seeds falls from 50% to 0%. Encoder erank is 3.4–6.4× higher after one epoch.
Latent prediction error falls to 1/20–1/303. INTACT exceeds 95% search-free success. Image tasks (ViT-Tiny/S on ImageNet-LT,
Galaxy10, CIFAR-10, Imagenette) gain +1.56–8.91 points early, but the CIFAR-10 gain is within seed noise (own Limitations). It
can repair near-collapsed checkpoints (App. D.6). Overhead (Tab. 51, H200 BF16): native SIGReg+SADL step time is about
equal to SIGReg-only (931.8 vs 934.9 ms on LeWM/PushT). The "portable" implementation runs at 149 ms and 12.4 vs 21.7 GiB, a
separate rewrite and not a SADL effect. 154 `<table>` tags / 51 numbered tables, including the robustness, ablation and
gradient-audit appendices.
**Scope limits (own Limitations).** The null-space argument is **specific to BN projectors**. Other normalizations are not
analysed. F_tr captures only second-order association. Models are ViT-Tiny/S.

**What d08 missed.** d08 framed SADL only as a regularizer to consider "if JEPA training is commissioned". It missed that the
**diagnostics are standalone, training-free and cheap** (a d×d covariance and a log-det on CPU), and that the failure they
detect is a shared mean component dominating cosine similarity. That failure applies to any frozen embedding store where
similarity is cosine/dot-product based.

**Applicability (answering the special question).**
- *Embeddings (EmbeddingGemma-2 episodic rows in MemRL; the REPL-EMB retrieval corpus; tool_selector cosine ranking):*
  **diagnostic applies directly.** If `f` is small or mean cosine is high, a shared component is eating the cosine margin, and
  the cheap fix to test is store-mean centering or whitening. That is an inference-time change with no training. SADL's
  *regularizer* does not apply because we do not train these encoders.
- *Learned selectors/routers (MEMRL-VENN-BILINEAR-HEAD-1 rank-16 BilinearHead; ROUTE-MOER-SHADOW-1 router-logit features;
  the MLP learned-routing controller):* `F_tr(input, head-projection)` checks whether a low-rank head transmits the input
  variation or collapses onto a few directions. `F_exc` on the extracted router-logit features shows whether they are
  dominated by a shared component. Both are pre-training sanity checks.
- *LoRA / GDN / LLM hidden states:* **no regularizer recommendation.** Transformers use per-token RMSNorm/LayerNorm, not batch
  BN, so the mechanism's null space does not exist in that form. As a monitoring probe, erank and F_exc on pooled LoRA-adapter
  activations would be a stretch: no paper evidence, and no consumer has asked for it.
**Verdict: UPGRADE** MONITOR to **worth_investigating, relevance medium, scoped to the diagnostic (not the regularizer)**.
Add key_claims for the BN null-space mechanism, the 0.01% / 0.96 mean-cosine measurements, the F_exc definition, and the
BN-only limitation.
**Stage-2b to ingest:** no repo exists. Action: a one-shot search for an author repo (Junhan Sun et al.). If none exists,
record `code: unreleased` in the index. Reference implementations of the diagnostics are about 40 lines from Eqs. 3–4 plus the
App. B Cholesky trick, so the probe below does not depend on any release.

**Proposed task T1 — `SADL-EMB-GEOMETRY-PROBE-1`** (CPU-only, offline, `nice -n 19 taskset -c <free cores>`, ≤1 h)
- Inputs (read-only copies): EmbeddingGemma-2 rows from the MemRL episodic store, and the REPL-EMB probe45 / real-trace corpus.
  Optional: ROUTE-MOER-SHADOW-1 extracted features, and BilinearHead projections once trained.
- Compute per store: `f = tr(Σ)/(d·e)`, mean pairwise cosine, erank, F_exc (γ=1, m=min(d,N−1)), on n≥2k rows with a
  bootstrap CI. For BilinearHead also compute F_tr(input, rank-16 projection).
- If `f < 0.2` **or** mean cosine > 0.5, run a paired A/B on the frozen REPL-EMB rule (k=5, n≥120, ≥75 real-trace rows if
  available): raw cosine vs cosine after subtracting the train-split store mean (optionally also ZCA-whitening fit on train
  only). Metric: recall@5 / MRR, paired bootstrap CI.
- **Acceptance:** a receipt in harness-program.md / memory-program.md with the geometry table (shape stated: model, dim,
  quant, n, store), plus a GO/DROP for centering with CI. No live-store or config change. Any adoption goes through the
  normal stack gates.
- **Stop rules:** (1) if `f ≥ 0.3` and mean cosine ≤ 0.3 on all stores, close as "no shared-component problem" and skip the A/B.
  (2) If the centering delta CI includes 0 at n≥120, DROP. (3) Futility look at n=60: stop if the point estimate is ≤0 and the
  upper CI is below +1 pt.
- Why high ROI: about 1 CPU-hour, no GPU. It either clears a hidden anisotropy risk in every cosine consumer we have or finds a
  zero-training fix.

## 4. intake-4159 — Counterfactual World Models (arXiv 2611.24778)

**Core.** Thm. §2.2: **no world model trained on factual transitions identifies individual counterfactuals, whatever its data
or capacity.** Factual marginals leave the coupling free. Residual reuse (Def. 3.1): `ẑ(a') = z_obs + μ(H,a') − μ(H,a)`, two
predictor calls and one addition. When action and disturbance act as separate additive forces, the error is O(h²) relative to
the disturbance variance. A matching minimax lower bound holds for unpaired data. Failures are characterised and measured:
discontinuities and contacts (PushT block contact gives R² of 5.6 / −15.5 / −44.4%, below the no-outcome baselines),
multiplicative or command-scaled faults (λ=1 falls to 6–11%), coordinate folds, and spatially varying currents. Results:
counterfactual R² rises from 38–46% to 86–96% on 4 simulators, reaching 90–94% on BlueROV2 with 16× data. Frozen encoders
(DINOv2/v3, MAE, SigLIP 2, CLIP, EVA-02) reach 81–95%. Hindsight planning finds the right action 35–69% of the time, against
14–23% for an outcome-blind oracle. 16 numbered tables (the 125 `<table>` tags are mostly layout and appendix grids). The
"Assumptions at a glance" table sets out 7 assumptions: two causal-contrast (action independent of the disturbance), three
small-interaction, and two coordinate assumptions.
**Repo:** MIT. `cwm/counterfactual.py` holds the rule. CPU pytest suite (about 1 min). Five-stage reproduce pipeline. About 150
GPU-h on H100/H200. Needs CUDA 13 / EGL rendering, so it is not runnable on ROCm as-is, though the rule itself is device-agnostic.

**Connection to CoMO (4257), answering the special question.** CoMO's leave-one-out peer-reward credit is an
*interventional, paired* estimator: it re-scores the reward with one agent's message removed or replaced in the same round.
CWM's theorem says this pairing is **necessary**. Counterfactual credit cannot be recovered from factual logs alone without an
extra structural assumption. Consequences:
- (a) Any plan to compute CoMO-style or "what if we had routed / prompted differently" credit **offline from existing AutoPilot
  or agent traces** needs either paired reruns (as CoMO does) or an explicit additive-separability assumption plus an
  interaction check.
- (b) Our outcomes are mostly pass/fail or discrete. CWM's own evidence (contacts, multiplicative faults) predicts that
  residual reuse fails there. It is plausible only for **continuous, additive-ish metrics** (tokens, latency, q-score) where a
  task's "difficulty disturbance" shifts both arms roughly additively.
- (c) Hindsight-planning framing for AutoPilot: "which config would have passed *this* task" can be answered credibly only
  where the additive-interaction check passes.

**What d08 missed.** The MIT repo, the tests, the demo; the 4257 link (CoMO was ingested 12-18, after d08, so this is a
cross-reference gap rather than a d08 error); and the explicit failure taxonomy as a **guardrail** for offline counterfactual
claims.
**Verdict: KEEP K1**, but raise relevance low → medium as a *governance/theory* source. Add a cross_reference to intake-4257,
and add key_claims for the identifiability theorem and the failure taxonomy.
**Stage-2b to ingest:** `github.com/galilai-group/counterfactual-WM` (code audit of `cwm/counterfactual.py`, tests,
THIRD_PARTY_NOTICES), `github.com/rbalestr-lab/stable-pretraining` @9aa93f8b (shared substrate), HF space `cwm_demo` (metadata only).

**Proposed task T3 — `CWM-RESIDUAL-REUSE-PAIRED-REPLAY-1`** (CPU-only, offline, uses existing paired ABBA logs, ≤2 h; medium-low ROI)
- Data: existing paired headline ABBA cells (for example Wrap-Up #189 Wave 35A–D 21-cell vs 184b8c93f), where each task has
  outcomes under both arms A and B.
- Predict per-task B outcome three ways, on grouped-CV held-out tasks: (i) copy: y_A; (ii) μ-only: μ(x,B), from a simple
  per-arm regressor on task features or the arm mean; (iii) residual reuse: y_A + μ(x,B) − μ(x,A). Also compute CWM's
  interaction ratio from the paired data.
- Metrics: R² per metric (tokens, wall-time, q-score) and Brier for pass/fail, with a paired bootstrap CI.
- **Acceptance:** a table in the autopilot-program receipt, with a GO only for metrics where (iii) beats both (i) and (ii) by
  ≥0.05 R² with CI>0. GO means "single-arm logs may pre-screen candidate configs for that metric, advisory-only".
- **Stop rules:** pass/fail is reported but **never** GO, because the paper predicts failure in that regime. If (iii) ≤ (i)+0.02
  on every continuous metric, DROP and record in the 4159 entry that "residual reuse does not transfer to agent eval outcomes".
  Do not run new evals for this; existing paired logs only.
- Also attach a one-line guardrail to the 4257 CoMO pilot box: "offline credit from factual logs is not identifiable (4159
  §2.2); require paired reruns or a passed interaction check."

## 5. intake-4160 — Short Hops, Long Plans (arXiv 2612.11606, cs.RO, Tel Aviv)

**Diagnosis.** HamJEPA PushT success falls from 92% to 31% / 17% as the goal moves from 25 to 50 / 75 steps (500 episodes).
Short horizons make no progress. Long horizons compound errors and the planner exploits them. More planning budget and model
averaging do not help.
**Method (training-free).** Encode the offline dataset once (about 1 GB of latents for 4000 PushT episodes). Graph nodes are
dataset states. Edges are recorded transitions (cost 1 per block) plus latent kNN neighbours (cost **φ=2**, 91% of which cross
episodes). Run Dijkstra each replanning step. CEM plans only a short hop (h=5 blocks) toward the waypoint. A margin m=2 and a
model veto (keep the direct plan if its predicted final cost is ≤ d₁²) protect near-goal cases.
**Key finding, generalisable: latent distances saturate.** The median within-episode distance reaches about 90% of the
random-pair distance after 3 blocks (HamJEPA PushT) or 6 (LeWM PushT). On LeWM TwoRoom, one block is already 88% of the way
(Tab. 3 "sat."). Summed latent distance therefore says far goals are close (3.8 blocks estimated for a 10-block goal).
**Hop counts, not summed distances**, fix this: the estimate becomes 10.1 blocks and a waypoint is proposed 95% of the time.
**Results.** HamJEPA PushT@50 rises from 29% to 70%, and @75 from 15% to 63% (200 paired episodes, 3 seeds). It transfers to
LeWM and Sub-JEPA with no significant drop in any cell. It beats H-JEPA-2 on H-JEPA's own protocol (Tab. 7). Cost is 1.47–1.67×
the CEM calls, +20–29% A100 wall-clock. Matching that compute for direct planning does not help (App. K).
**Repo:** small (README 2 KB). `short_hops/solver.py` `HopPlanner` is a drop-in CEM replacement over stable-worldmodel.
Settings: hop=5, margin=2, phi=2, veto_blocks=1.

**Applicability to MemRL / SkillBank / AutoPilot / T5 planning (answering the special question).**
- The *JEPA world-model* part does not transfer: we have no action-conditioned latent dynamics model for agent tasks.
- The **planner pattern does** transfer conceptually, and it is SPTM-style (Savinov 2018): plan over a graph of *recorded
  successful transitions*, link states by embedding kNN, score paths by **hop count**, and hand the local policy (LLM agent)
  only a short-hop waypoint. For FactorioBench T5 (long-horizon factory building), recorded save states from successful runs
  become nodes. SkillBank/MemRL episodes become edges, and the LLM gets "reach waypoint X" sub-goals instead of the far goal.
  This is a design hypothesis with **no evidence in our domain**. It is gated on EVAL-FACTORIO-T5-VERIFIER-PILOT-1 existing
  first, since T5 rollouts are explicitly not run until the pilot passes.
- The **saturation lesson transfers now and costs little to test**. Any component that uses embedding distance as a
  *progress, cost or "how far"* signal (as opposed to a "which is nearest" signal) is suspect if EmbeddingGemma-2 distances
  saturate within 1–3 steps of an agent episode. kNN retrieval ranking is fine. Summing or thresholding distances as a
  value proxy is not.
**What d08 missed.** The repo; the saturation law and Tab. 3 (the generalisable part); Tab. 7 against H-JEPA; the compute
cost; and that the method is entirely training-free and drop-in.
**Verdict: UPGRADE** relevance low → **medium (design pattern)**, verdict worth_investigating. Keep the disposition MONITOR for
the T5 planner, and add a concrete diagnostic.
**Stage-2b to ingest:** `github.com/TalOved1/Short_Hops_WM` (license file plus `short_hops/solver.py` audit), and
`github.com/tmz-lab/hjepa` (HamJEPA, the reproduced base model; this is *not* 4157's H-JEPA). Optionally SPTM (Savinov et al.,
ICLR 2018) and the "test-time graph search for GCRL" paper (arXiv 2510.07257, ref [15]) as the non-JEPA lineage.

**Proposed task T2 — `HOPS-EMB-SATURATION-PROBE-1`** (CPU-only, offline, ≤1 h; ROI depends on step 0)
- Step 0: grep the orchestrator and AutoPilot for embedding distance used as a progress, cost or threshold value signal (not
  ranking). If none is found, record "no consumer" and **stop**, filing only the saturation table for future planners.
- Step 1: on recorded multi-step episodes (MemRL episodic rows with step order, AutoPilot journal shards (read *all* shards),
  and later T5 save-state sequences), embed each step with EmbeddingGemma-2. Compute the median within-episode distance at gap
  k=1..10 divided by the random-pair distance (the paper's "sat." metric), with a bootstrap CI.
- **Acceptance:** a saturation curve per source in memory-program.md. For each step-0 consumer, a verdict "safe / must switch
  to hop-count".
- **Stop rules:** if sat(k=1) < 0.3 and the curve rises roughly linearly to k=5, the embedding is a usable distance and we
  close. If sat(k≤3) ≥ 0.8, flag every step-0 consumer and open a follow-up box. No live change.
- Follow-up (only after the T5 pilot passes): `T5-HOP-WAYPOINT-PILOT` gives the agent a recorded-state waypoint chosen by
  Dijkstra over hop counts, compared with the direct goal, on the pilot's two worlds. Paired success, with a futility look at
  N/2.

---

## 6. Dec 12 d12 — StepJEPA (3946/3947) and TransLatent (3950/3951): dismissed prematurely?

**File quality.** Thin (39 lines), but the content is **accurate and well-corrected**: FULL read, narrowed claims with
contradicting rows (CoT wins Sym. Deduction 7–8 hop 99.9 vs 85.3; 1B GSM8k +15.3 CoT), and the A100-fp32 / 124M scope of the
3.2× NFE claim. The index entries carry claim_corrections and anchors. The raw HTML has 25 tables (StepJEPA) and 78
(TransLatent). StepJEPA's only code-ish links are the project page and an HF papers page. **Code is still "awaiting
institutional approval."** TransLatent links `github.com/poloclub/TransLatent`, already ingested as 3951 (MIT, commit 3ce7836c).

**StepJEPA, what d12 missed (minor).**
- App. F(i) negative result: a **REINFORCE router that alternates between text and latent thinking** traced only a modest
  accuracy–token Pareto frontier and did not improve OOD depth. This is a useful data point for our thinking-budget and
  adaptive-reasoning work: a learned text/latent switch is not a free win.
- §2.3: RoPE "horizon-free positioning", because naive sequential latent-step indexing causes OOD rotary phase drift. This is
  relevant if we ever do latent or multi-slot drafting on RoPE models. Its K-slot inner "draft passes" are *refinement* passes
  inside the target, not a speculative draft model. **There is no speculative-decoding transfer.** Latent steps are still
  sequential, bandwidth-bound decode passes (d12 is correct).
- MSE prediction mode-averages on open-ended continuations (own Limitations). This counts against any use as a drafter for
  diverse chat output.
**Verdict: KEEP not_applicable / monitor. Not prematurely dismissed.** Add App. F(i) as a key_claim.
Trigger: code release, or any result above 7B. Watch `afz225.github.io/stepjepa/`.

**TransLatent, what d12 missed (moderate).**
- **Cross-modal translation** (§4.2.3): multimodal sources (Qwen3.5 9B, Ministral 3 8B, Gemma 4 12B) project image-token
  residual states into text-only receivers, which caption them. Top-1 retrieval is 29% (top-10 58%), against ridge 18% and
  loss-trained stitch 23%. Per-pair range is 2–64%.
- **Fit recipe:** 125 docs / about 46k paired positions per pair, plus 233,786 passage states and 12 Procrustes sweeps. The
  joint frame raises held-out cosine from 0.48 to 0.52 (tokens) and from 0.60 to 0.73 (passages). A **frozen shared SAE
  dictionary generalises to held-out models** (§4.3.2).
- The model families overlap ours (Qwen3.5, Gemma 4). Fitting is one SVD per model, which is trivial on CPU.
- Possible use, unproven: one shared frame/dictionary would let a single router, selector or probe read mid-depth states from
  several of our served models (Qwen4 / DS41F / Q38FN) without per-model heads. But it needs a residual tap per model (cf.
  ROUTE-MOER-SHADOW-1's device-side tap work), and the paper reports loss-gap recovery and steering, not routing accuracy.
**Verdict: KEEP reference_only, relevance low → low-medium. Not prematurely dismissed for serving** (d12 is right that it gives
no decode gain). Add the cross-modal and shared-SAE claims, and a forward pointer: "candidate feature frame if
ROUTE-MOER-SHADOW-1 shows hidden-state features beat router logits".
**Stage-2b:** none new (3951 is already ingested). Watch for the StepJEPA code release.
**Tasks:** none.

---

## 7. Summary table

| ID | d08/d12 disposition | Audit verdict | Relevance | Stage-2b missing | Task |
|---|---|---|---|---|---|
| 4156 LeVJEPA | MONITOR | KEEP MONITOR + factual fix (weights exist, CC-BY-NC, custom_code) | low | 2 HF model cards, levjepa.github.io → repo | — |
| 4157 H-JEPA | K1 | KEEP K1 + App. L claim + 4160 Tab. 7 contradiction | low | kevinghst/H-JEPA, HF jepa-world-models/h-jepa, stable-worldmodel | — |
| 4158 SADL | MONITOR | **UPGRADE → worth_investigating (diagnostic only)** | **medium** | none exists; one-shot author-repo search | **T1 (high ROI)** |
| 4159 CWM | K1 | KEEP K1, relevance ↑, xref 4257 + guardrail | low → medium | counterfactual-WM, stable-pretraining@9aa93f8b, cwm_demo | T3 (med-low) |
| 4160 Short Hops | MONITOR | **UPGRADE → worth_investigating (pattern + saturation probe)** | low → **medium** | Short_Hops_WM, tmz-lab/hjepa (HamJEPA), opt. SPTM/2510.07257 | T2 (gated by step 0) |
| 3946/3947 StepJEPA | not_applicable/monitor | KEEP (not premature); add App. F(i) | low | code unreleased; watch page | — |
| 3950/3951 TransLatent | reference_only | KEEP; add cross-modal + shared-SAE claims, forward pointer | low → low-medium | none | — |

Priority order: **T1 > T3-guardrail line on 4257 (free) > T2 step 0 > T3 replay**. All are CPU-only and offline, need no GPU
or Colab G4-h, and make no stack or config changes. Any adoption goes through the normal stack-change gates.
