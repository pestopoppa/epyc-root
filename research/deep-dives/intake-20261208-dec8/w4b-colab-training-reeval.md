# Wave 4 — Colab training re-evaluation

Date: 2026-12-08. Task: `w4b-colab-training-reeval`. Planning reassessment; no training or inference was run.

The operator lifts the November 24 training deferral for **Colab-compatible jobs only**. Local MI210/EPYC training remains deferred. Qwen4 own-harness RL remains **BLOCKED** by the measured pilot NO_GO (−8.00 pp); compute availability does not satisfy its quality gate.

Use the operator-confirmed 2,000 monthly units as approximately **200 G4-hours** (estimated range 180–220), alternatively ~110 H100-hours, never additive. NVIDIA/CUDA only; single GPU, no serving, no reserved allocation, 24-hour session cap. Check actual device, VRAM and unit burn each allocation. The “+ 00/mo” Google Cloud credit amount is ambiguous: no Cloud spillover is budgeted. No new public-plan verification is claimed.

## Ranked monthly allocation

All hours are **ESTIMATES**, not timed Colab results. These are bounded pilots, including teacher generation/scoring, setup and export smoke; local inference and engineering time are separate. High estimates are ceilings, not mandatory spending. Zero reservation means conditional follow-up.

| Rank | Item | Colab fit | Estimated G4-h | Share of 200h | Month-1 ceiling |
|---|---|---|---|---|---|
| 1 | DF2-FT-1 | YES | 8–16 | 4–8% | 16h |
| 2 | FLASHHEAD-CLUSTERS | YES | 2–6 | 1–3% | 6h |
| 3 | DF2-BLOCK16 | CONDITIONAL | 16–32 | 8–16% | 32h |
| 4 | DWC-OBJECTIVE | CONDITIONAL | 8–16 | 4–8% | 16h |
| 5 | STOPD | CONDITIONAL | 4–8 | 2–4% | 8h |
| 6 | PHOTON-FROZEN-KV | CONDITIONAL | 12–24 | 6–12% | 24h |
| 7 | CD-OPD | CONDITIONAL | 16–32 | 8–16% | 32h |
| 8 | SPLICE-SFT | CONDITIONAL | 4–12 | 2–6% | 12h |
| 9 | LOOPD | CONDITIONAL | 8–16 | 4–8% | 16h |
| 10 | LOOPAHEAD | CONDITIONAL | 12–24 | 6–12% | 24h |
| 11 | RECURLOOP-ADAPT | CONDITIONAL | 16–32 | 8–16% | 0h |
| 12 | RECURLOOP-PRETRAIN | NO | 2000–10000 | 1000–5000% | 0h |
| 13 | DF2-FT-2 | CONDITIONAL | 16–32 | 8–16% | 0h |
| 14 | MTP-REALIGN | CONDITIONAL | 8–16 | 4–8% | 0h |
| 15 | SELECTOR-FIT | CONDITIONAL | 4–12 | 2–6% | 0h |
| 16 | LSA-DISTILL | CONDITIONAL | 8–24 | 4–12% | 0h |
| 17 | QWEN4-OWN-RL | NO | 8–16 | 4–8% | 0h |

**186h pilot ceilings + 14h contingency = 200h.** Execute only after dependencies pass, in rank order; return unused hours to the pool. At a realized 180h allowance, remove contingency and reduce/postpone 6h from the lowest eligible allocation. Rows after LoopAhead wait for released hours or next month. First 0.5–1h of each ceiling times peak memory, steps/tokens per second and checkpoint upload, then fixes sample/step cap. No direct MI210/A100-to-G4 speed conversion is assumed.

Recurloop full pretraining receives NO for the monthly single-GPU scope, while released-model adaptation remains CONDITIONAL. Its 2,000–10,000h figure is a rough scale warning, not a corpus-specific FLOP projection. No source or technique is dismissed as irrelevant; missing runtime support is build cost.

## Checkpoint/resume prerequisite

- **session:** Run <=20 GPU-h/session, flush and verify remote checkpoint before hour22; hard cap24h. No reserved GPU or guaranteed identical next allocation.
- **persistence:** Every <=30min at completed optimizer boundaries plus arm/shard boundaries: atomically publish SHA256-verified manifests to persistent Drive/object storage; retain two complete generations. VM-local disk is not persistence.
- **state:** weights and frozen-base revision/hash, optimizer/scaler and scheduler, global step/curriculum, Python/NumPy/torch CPU/CUDA RNG, sampler/shard/record/anchor cursor and accumulation boundary, tokenizer/token-ID map, dataset/split/source/environment hashes, GPU type, unit consumption and training logs
- **test:** Interrupt 20-step smoke after10; restart from persistent copy; compare steps11-20 with uninterrupted data order, LR, losses and weights within declared CUDA determinism tolerance. Corrupt/missing state fails closed.
- **code_gap:** Read train_df2.py lines233-249,308-322: optimizer/global_step resume exists, weights load via model.init_dir, but saves occur only at normal completion; RNG/data cursor are absent and iterator restarts. Periodic complete-state resume must be implemented/tested before paid DF2 runs. A folded SpecZip export is not the unfurled resumable train checkpoint.

## Local MI210 and Zen 5 validation

- **status:** Proposed bounded screening contract, not measured results, not a MEASUREMENT.md amendment or production approval. Existing task-specific rules below override generic thresholds.
- **baseline:** Pin target GGUF/base/tokenizer/drafter and binary/store SHA+argv. Include incumbent and untrained conversion-roundtrip controls. Qwen4 first needs side-by-side new1207 MTP baseline; old-head results are not its baseline.
- **correctness:** CPU primitive/roundtrip and exact token-ID map first, then targeted CPU/HIP backend tests, then model A/B. For speculative paths require zero greedy output differences from no-spec target and separate distributional sampling correctness. Full-vocabulary frozen-verifier KLD mean/p95/max must stay inside independently measured A/A numerical band; restricted-KL training loss is not this gate.
- **devices:** MI21064GiB: experimental HIP build, full offload where it fits, np1/4. Zen5 EPYC9655: CPU-only24T then48T,np1/4; compare local vs --interleave=all after E22 preflight. CPU timing runs require preflight_membw.sh and DIMM<85C. MI210 requires verify_ggml_linkage.sh, manifest/source-bound binary, nonzero VRAM and KFD process count DURING run.
- **shape:** Default: contexts1K/32K,256 output tokens,12 DF2-4 prompts+>=36 disjoint agentic turns,3 paired ABBA cycles,fresh servers per arm. Fixed sampler/seeds, complete error denominator, same within-pair threads/slots/context. Report weighted acceptance=sum accepted/sum drafted,accepted tokens/verify,prefill prompt tok/s,decode generated tok/s,wall aggregate tok/s,TTFT,p95. Tok/s/acceptance higher is better; KLD/latency lower is better.
- **decision:** Generic screen: decode>=1.05x incumbent and prefill>=0.98x on EACH device separately; paired95%CI excludes no decode gain. A/A before A/B; if uncertainty cannot resolve useful effect within max5 paired cycles, INCONCLUSIVE. Stop immediately on correctness/non-finite loss; do not rerun failed smoke unchanged. No promotion from tiny training smoke.
- **boundary:** Only local inference validation is planned; MI210/EPYC training remains deferred. All ports/builds use experimental trees; frozen production is unchanged. No deployment authorized.

Full-vocabulary KLD below refers to frozen target verification unless explicitly identified as student/continuation KLD. Restricted K16 loss cannot replace it. The thresholds are proposed bounded screening rules; no measurement-policy edit, validated gain or deployment is claimed.

## Per-item job, return artifact and exact gate

### 1. DF2-FT-1 — YES

**Colab fit:** Offline target features avoid resident27B teacher in backward. Conservative ~31 GB drafter state+~5.1 GB frozen embed/output before activations is plausible on96 GB subject to peak-memory smoke. Py Torch CUDA/SDPA; no ROCm install.

**Bounded job:** Warm-start1.9B drafter;0.8-1.2M completion tokens with2048prefix windows; H=hard CE, K=forward KL T1, second Kseed. Frozen served-quant target.61,440B/token feature contract is49-74 GB decimal in rolling shards. Authorized local inference captures may supply features; a cloud teacher must prove feature/logit parity first.

**Prerequisites:** Rebind historical C14/C25 dump ABI to an available manifest-proven library. Existing CUDA trainer needs tested checkpoint persistence. Historical13 MI210-hours total is not16 G4-hours measured.

**Return locally:** df2-ft1-H-Q8_0.gguf; df2-ft1-K-seed1-Q8_0.gguf; df2-ft1-K-seed2-Q8_0.gguf; matching HF safetensors/config, optimizer checkpoints, feature/split/hash manifests, per-step logs, untrained-roundtrip GGUF.

**24h resume:** H, Kseed1, Kseed2 separate persisted directories, shared16h ceiling. Retain arm-specific RNG/data cursor and checkpoint before next arm; no record-zero restart. Common persistence/restart contract applies.

**Local gate:** Preserve FT1: C4 untouched, two held-out ABAB reps at exact :8083 argv plus12 DF2-4 prompts. Weighted acceptance>=incumbent+0.05 on BOTH reps, decode>=1.08x, DF2-4 acceptance>=incumbent-0.02, coherence clean, DF2-6 greedy pass count not lower. K-H>=0.02 both reps+seed2 same sign chooses KL; |K-H|<0.01 chooses hard labels. Gain+0.02..+0.05 permits only one separately budgeted<=1M fresh-token extension;<+0.02 stop. CPU gets independent common KLD/correctness and prefill/decode gate; serving claim remains MI210-specific.

### 2. FLASHHEAD-CLUSTERS — YES

**Colab fit:** Frozen-head centroid clustering is small single GPU calibration, not full-model fine-tuning; CPU fitter is also possible.

**Bounded job:** Draft-only independent fit: V248320, cluster size16,15520centroids, probe128/256/512. Fit Qwen4 MTP and DFlash layouts separately; compare full/top65536 containment using hidden captures.

**Prerequisites:** Fresh1207-head baseline first;3705 vendor used DFlash2, not MTP. Source Flash Head code unavailable in dive; independent fitter/layout is build cost. Sidecars are not claimed existing supported GGUF tensors.

**Return locally:** qwen4-mtp-clusters.safetensors; dflash-clusters.safetensors; centroids, cluster-contiguous head rows, cluster offsets, inverse token-ID map and quant scales; base/head SHA association and native/GGUF sidecar format spec.

**24h resume:** Two<=3h fits; persist centroid iteration, row IDs, assignment RNG and partial layouts each iteration. Common persistence/restart contract applies.

**Local gate:** Offline dense draft top-token containment>=99% on holdout; weighted acceptance loss<=0.01 absolute. Frozen dense verify KLD inside A/A. Experimental indexed-head primitive parity first, then common>=1.05xdecode/>=0.98xprefill on both devices. MI210 must pass dispatch/gather cost microgate before live port; old top K MI210 losses remain evidence.

### 3. DF2-BLOCK16 — CONDITIONAL

**Colab fit:** No new parameters; extra noncausal MASK rows perturb slots1-7 and raise block attention cost. Same offline CUDA fit after memory smoke.

**Bounded job:** E0 untrained B16 extrapolation, then B8/B16 curriculum: first15%50:50, remainder20:80; D-PACE valid_tokens. Winning FT1 objective vs B8. Config15600 steps is not a measured runtime or automatic full run authorization.

**Prerequisites:** FT1 valid data/roundtrip pipeline first, not necessarily positive FT1 result. Handoff has prep references but no standalone open BLOCK16 paragraph; referenced old spec.draft.json absent; present YAML supplies sweep.

**Return locally:** df2-block16-Q8_0.gguf with explicit dflash.block_size=16; B8-control.gguf; HF safetensors,curriculum/global-step checkpoint,per-position acceptance.

**24h resume:** Two<=16h sessions; immutable per-session shards and global curriculum step; keep training checkpoint distinct from folded Spec Zip export. Common persistence/restart contract applies.

**Local gate:** B8 nmax7 vs B16 nmax7/11/15 at1K/32K, np1/4, both devices. Slots1-7 acceptance loss<=0.02; report weighted acceptance AND accepted/round. Verifier KLD inside A/A, greedy parity; decode>=1.05x best B8, prefill>=0.98x. Stop if extra acceptance cannot amortize measured round cost; historical MI210 pp8->pp16 verify cost+60.2% warns against assuming gain.

### 4. DWC-OBJECTIVE — CONDITIONAL

**Colab fit:** 1.7B-class student+4B BF16 teacher plausible96 GB with sequential scoring/rollout and capped v LLM arena. CUDA upstream lock is advantage, not installation proof.4B/8B full state recipes need separate low-memory design.

**Bounded job:** Explicit consumer: <=2B tokenizer-compatible Qwen3-family draft candidate or small tool model, not silently Qwen4 drafter. Equal-data full-rollout pilot:dense reverse KL, sampled-token reverse KL, K16 restricted forward KL,3 small seeds before windowing. Fixed sample cap from timing.

**Prerequisites:** Install/test CUDA/verl/v LLM pins; actor still uses full logits+dense head gradients. Do not copy40%v LLM arena alongside all optimizer state. Same-vocabulary requirement is explicit.

**Return locally:** student-K16-Q8_0.gguf; student-dense-rKL-Q8_0.gguf; student-sampled-rKL-Q8_0.gguf; HF checkpoints,shared token map,full-vocab evaluation logs.

**24h resume:** Nine micro-arms (3objectives x3 seeds) each <=2h within16h total; independent optimizer/RNG and deterministic shared split; persist full-rollout caches. Common persistence/restart contract applies.

**Local gate:** Full-vocab teacher->student held-out KLD improves>=5%relative vsuntrained and is no worse than dense control within paired uncertainty; K16loss insufficient. As drafter:acceptance>=incumbent+0.02, common decode/prefill gates, exact shared IDs and frozen-verifier KLD inside A/A. As tool model:150paired held-out tasks, adopt only if pass@1 CI lower>0, no tool-format regressions; acceptance diagnostic only.

### 5. STOPD — CONDITIONAL

**Colab fit:** Random cutoff/IPW fits sequential single GPU student loop; no whole asynchronous DWC runtime needed.

**Bounded job:** After objective pilot, hold loss/student/data/length/seeds fixed; full rollout vs random cutoff rounded128,3bounded seeds. Log lagged normalizer, IPW variance, all rollout/re-prefill costs.

**Prerequisites:** DWC objective comparison first; not blind composition with causal selection.

**Return locally:** student-stopd-Q8_0.gguf; full-rollout-control.gguf; HF optimizer checkpoint,cutoff/IPW/normalizer logs.

**24h resume:** All arms within8h; checkpoint cutoff RNG, lagged normalizer, rollout cursor and model state at each cohort boundary. Common persistence/restart contract applies.

**Local gate:** DWC small-model KLD/acceptance/quality gates plus>=1.10x CUDA end-to-end training throughput at matched quality. Both local devices common decode/prefill gates for drafter use. Unnormalized gradient sum unbiased; applied normalized gradient only up to lagged scale. Dec7 51.75vs53.41 confounded, not a rejection.

### 6. PHOTON-FROZEN-KV — CONDITIONAL

**Colab fit:** Independent small chunker/reconstructor trains on offline KV/features on one GPU; teacher scored sequentially. Native PHOTON pretraining is different. Qwen hybrid global-attention KV only; recurrent state stays exact.

**Bounded job:** Ratios2/4/10, exact tail+landmarks; train-only split for chunker, reconstructor, restore selector. Separate exact KV/compressed-only/compressed+raw.4Bgeometry smoke then frozen served27B/35B feature fit. License-text review before Lux/Rebuilt code reuse.

**Prerequisites:** 3731unverified paste:12.53Mparams vs2.9MBexport unresolved;15min/100step not used for cost.3714trained hierarchy;3715needs raw restoration(compressed-only16K0%);3716byte-preserved base not quality proof.

**Return locally:** qwen-kv-compressor.safetensors; qwen-kv-reconstructor.safetensors; per-layer/head geometry,scales,normalization,tail/landmark policy; raw-backing retrieval/index format,baseGGUF SHA and native sidecar/GGUF-extension spec.

**24h resume:** Two<=12h sessions; checkpoint compressor AND reconstructor/selector, basehash/raw-index schema; separate extraction and optimizer cursors. Common persistence/restart contract applies.

**Local gate:** Both devices:continuation full-vocabularyulary KLD mean<=0.02nats/token vs exact KV, PPL<=1.01x, no sentinel loss, retrieval loss<=2pp.32K/128K, np1 and feasible np4,>=32disjoint long-code/multi-needle/late-instruction prompts x256output,3ABBAcycles;256K only after pass. Decode>=1.05x, total prefill INCLUDING compression>=0.98x. Count HBM+CPUbacking+metadata+host-link bytes/restores/p95; draft acceptance loss<=0.02. Post-prefill compression is not prefill-memory relief.

### 7. CD-OPD — CONDITIONAL

**Colab fit:** Paper one A10040 GB;<=2Bstudent/8Bteacher plausibly sequentialized96 GB. Full rollouts+counterfactual calibration cost remains; absent code is build work.

**Bounded job:** Budget-matched bounded comparison vs strongest DWC/STOPD objective, same tasks,3small seeds, capped failed trajectories/repair continuations. Named small tool-model or token-compatible drafter consumer. Reported61.5 A100-hours is not32 G4-hours equivalent.

**Prerequisites:** CUDA memory/checkpoint smoke and DWC objective pilot. New implementation budget included; paper evidence still PARTIAL.

**Return locally:** student-cdopd-Q8_0.gguf; HF student or mergedLoRA weights; selector/calibration state,counterfactual caches,complete rollout/repair cost and token-map manifests.

**24h resume:** Two<=16h sessions; persist counterfactuals bytrajectory ID, selector/SVD calibration, complete failed-trajectory denominator and learner checkpoint. Never recalibrate on holdout after reconnect. Common persistence/restart contract applies.

**Local gate:** Budget-matched control:held-out full-vocabulary student KLD no worse within uncertainty;150paired tool-task pass@1 CI lower>0 for task adoption. Drafter adoption independently acceptance+0.02, decode>=1.05x, prefill>=0.98x on both devices, frozen-verifier KLD inside A/A. Track causal label repeatability and successful-update fraction;56.8%source top1agreement is not causal-root certainty.

### 8. SPLICE-SFT — CONDITIONAL

**Colab fit:** <=7Beditor Lo RA/QLo RA plausible96 GB with activation checkpointing. Small dedicated editor preferred; this is SFT, not Qwen4 own-harness RL.

**Bounded job:** P5offline greedy replay must beat best suffix-v5/tuned-ngram by>=5%fewer verify passes first. Then matched data ordinary SFT vs Splice-conditioned SFT, no RL.

**Prerequisites:** P5offline replay remains gate. Source matched SFT42.4% exceeded Splice41.3%; offline pass count not wall time. Merge export offline:runtime--lora disables CPU fusions.

**Return locally:** editor-splice-merged-Q8_0.gguf; editor-matched-sft-merged-Q8_0.gguf; adapter_model.safetensors,adapter_config.json; template/tokenizer/cursor-floor policy manifest.

**24h resume:** All<=12h; checkpoint adapter+optimizer and source/edit/cursor dataset cursor; export merged weights separately from resumable Lo RA state. Common persistence/restart contract applies.

**Local gate:** >=36held-out ordinary/repetitive whole-file edits, both devices, np1/4,1K/32K,256output,3ABBAcycles. Compare none/MTP/best suffix-ngram/Splice. Same trained-editor verifier KLD inside A/A and greedy parity; changed editor policy evaluated separately. Edit correctness>=matched SFT within uncertainty, no malformed-write regression; acceptance>=best copy arm, decode>=1.05x, prefill>=0.98x best incumbent. CPU gain cannot override MI210 MTP win.

### 9. LOOPD — CONDITIONAL

**Colab fit:** Rank64Lo RA+mask embedding on1.4B loop model fits reduced single GPU pilot; recurrence/autograd and mask-state interface need work.

**Bounded job:** Eligible existing1.3-1.4Bloop model, reduced fixed-shard training first. Paper24080 sequences x3 epochs not automatically authorized. Compare training free Loop Spec/fixed depth; no Qwen4 recurrence conversion implied.

**Prerequisites:** Compatible base/tokenizer, per-pass KV/Short Conv state and converter are build costs. Existing Looped Qwen38K0DEFER not lifted by Colab access.

**Return locally:** loopd-lora.safetensors; loopd-mask-embedding.safetensors; merged loop-model HF checkpoint; loopd-Q8_0.gguf only after architecture converter; otherwise native loop-state/graph schema.

**24h resume:** One<=16h chunk; persist Lo RA AND mask embedding, loop curriculum/data cursor; optimizer state required for both tensors. Common persistence/restart contract applies.

**Local gate:** CPU/HIP state isolation+greedy identity first; full depth verifier KLD inside A/A. Width1/2/4/8, fixed recurrence,1K/8K, np1,>=36 prompts x256output,3ABBAcycles. Acceptance>=Loop Spec, decode>=1.05x best fixed, prefill>=0.98x on both devices. Stop if addedcolumns cost more than accepted-token gain.

### 10. LOOPAHEAD — CONDITIONAL

**Colab fit:** Lightweight drafter can train on early-loop captures with frozen full depth teacher; model-specific scheduling/branch-state memory unmeasured.

**Bounded job:** Fit LAD on fixed early-loop states of eligible base; compare Loop Spec/Loop D before branch scheduling. Bounded pilot, not reproduction of7.82xheadline.

**Prerequisites:** Eligible loop model and Loop Spec baseline; gate before spending reserved24h. Missing converter is build cost.

**Return locally:** loopahead-LAD.safetensors; early/deep tap IDs,branch-feedback config; GGUF drafter/head only after converter/graph;otherwise native tensor-layout spec.

**24h resume:** Two<=12h chunks; persist early/deep feature captures, branch labels, learner/optimizer/RNG and trace cursor. Common persistence/restart contract applies.

**Local gate:** Loop D local workload/gate on both devices; additionally branch rollback/sibling KV/recurrent-state isolation, pruned/unpruned identity, total scheduler cost. Full-depth verifier KLD inside A/A, acceptance>=Loop Spec, decode>=1.05x best fixed, prefill>=0.98x.

### 11. RECURLOOP-ADAPT — CONDITIONAL

**Colab fit:** Released1.3B adaptation plausible96 GB via microbatches/activation checkpointing; two-stream architecture and2x Parallel KV require memory smoke. Not full pretraining.

**Bounded job:** Small role/task adaptation or draft-head fit on released weights; establish FP32->BF16 baseline and named consumer.

**Prerequisites:** Released-weight license/code audit, actual consumer, new architecture port and released/next-month budget; implementation costs, not source dismissal.

**Return locally:** recurloop-adapted-HF-safetensors; two-stream/per-passKV architecture metadata; LoRA ifused;Q8_0GGUF only after new architecture converter.

**24h resume:** Two<=16h sessions; save all two-stream tensors, recurrence/KV config, optimizer and data state. Common persistence/restart contract applies.

**Local gate:** CPU/HIP reference parity, cross-token/per-pass state isolation first. Independent model KLD toown baseline diagnostic; paired held-out task quality must improve. Drafter needs compatible IDs, acceptance>=bestloop, decode>=1.05x, prefill>=0.98x, both devices under Loop Dshape. Report2x KV.

### 12. RECURLOOP-PRETRAIN — NO

**Colab fit:** NO for full paper-scale pretraining within200 G4-hours monthly single GPU scope.2000-10000h is rough order-of-magnitude planning envelope, not corpus-specific FLOP projection; adaptation above remains eligible. Illustrative estimate only: 100B training tokens at assumed effective 3k–15k tokens/s implies about 1,850–9,260 GPU-hours, rounded to 2,000–10,000h with overhead. Neither token target nor throughput is verified for the paper; time a reduced pilot before costing any actual full run.

**Bounded job:** No full run allocation; only separately bounded tiny-scale smoke could establish tokens/FLOPs estimate.

**Prerequisites:** Dataset token count and timed throughput required for credible full run estimate. Resumability does not make monthly budget sufficient.

**Return locally:** hypothetical fullHF model+two-streamconfig;none scheduled.

**24h resume:** Hypothetical>=100 sessions at20h; complete-state checkpoint + data cursor every30min. No sessions scheduled. Common persistence/restart contract applies.

**Local gate:** No localrun scheduled. Future checkpoint must pass Recurloop adaptation quality, KLD, acceptance, prefill/decode gates before adoption.

### 13. DF2-FT-2 — CONDITIONAL

**Colab fit:** 3-5M offline-feature tokens shardable on one GPU; scale follows FT1 success, not kernel parity.

**Bounded job:** Fresh role-matched on-policy tokens; historical5-10 MI210-hours capture+<=8 MI210-hours train not CUDA measurements.

**Prerequisites:** FT1PROMOTE+released/next month budget; registry/production promotion remains operator decision.

**Return locally:** scaled-dflash2-Q8_0.gguf; HFcheckpoint,freshshard manifests; unchangedC4+newroleholdout reports.

**24h resume:** Two<=16h sessions; rolling<=60 GBrawshards, immutabletoken/shardcursor and global schedule; C4 never trained. Common persistence/restart contract applies.

**Local gate:** Existing FT2:acceptance>=incumbent+0.05, DF2-4>=incumbent-0.02, coherence/DF2-6clean, SL2verify steps/s, np1/4/8aggregate decode,>=5ABABpairs, calibratednp4floor declaredbefore run. CPUcommon prefill/decode gate; verifier KLD inside A/A.

### 14. MTP-REALIGN — CONDITIONAL

**Colab fit:** Frozen-trunk head training uses captures;1207 released head provides zero-training baseline first.

**Bounded job:** FT1 winningobjective on served-quant hidden states.8–16 G4-hours EACH for Qwen4 or Flash-Next; both together 16–32h(8-16%pool).

**Prerequisites:** 1207re-gate, successful objective pipeline, released/next month budget.

**Return locally:** qwen4-mtp-realigned-Q8_0.gguf or flash-next-mtp-realigned-Q8_0.gguf; headHFweights,tap/quant/baseSHAmanifest.

**24h resume:** Each head<=16h; independentbase-bound feature and optimizer/RNG checkpoints; do not share state across architectures. Common persistence/restart contract applies.

**Local gate:** Full/top K variants againstnew1207baseline, depth2/3/4, pmin sweep, common 1K/32K, np1/4, prompt/3 ABBA gate. Acceptance+0.02, decode>=1.05x, prefill>=0.98x, no think/tool-tag leaks; verifier KLD inside A/A.

### 15. SELECTOR-FIT — CONDITIONAL

**Colab fit:** Frozen-trunk reselector is small single GPUwork; DF2LAT holdout oracleheadroom0.274, LB950.217 is measuredpotential, not realizedgain.

**Bounded job:** Fit candidate/context/pairhead oncapturedtop16lattices. Full-vocab Domino GRUcorrection needs separate co-training/latencyestimate, not included here.

**Prerequisites:** Original SPEC1/DCOCO sourcegate retained, latticesplit+portgate, released budget.

**Return locally:** selector.safetensors; projection/layoutmetadata; experimentalGGUFselectorextension+Q8_0drafter afterconverter.

**24h resume:** One<=12hchunk; persistlattice IDs, selector weights+optimizer andcandidate vocabulary map. Common persistence/restart contract applies.

**Local gate:** Offline replay exactlymatches liveacceptedcounts beforefitting. Heldout actual acceptance+0.02, decode>=1.05x, prefill>=0.98x on both; verifier KLD inside A/A. Gain mustrepaynew projection cost.

### 16. LSA-DISTILL — CONDITIONAL

**Colab fit:** Frozen-teacher scorerfit cantrain offlineon one GPU;8-24h boundedpilot only, full distillation unknown until timed extraction.

**Bounded job:** Long-context LSA-MOE1:per-head/GQA/Ro PE-free capture, PCA, boundeddistillationpilot; notdense target training.

**Prerequisites:** Existing 27B quality/fast-path gates+consumer/released budget remain; no stale blanket training deferral.

**Return locally:** A3B PCA/scorer .pt+LSAMAP1; distilledscorerweights iftrained; base/layermap,capturemanifest.

**24h resume:** Two<=12hchunks; persistcapturecursor, PCAstatistics, scoreroptimizer andheld-outsplit. Common persistence/restart contract applies.

**Local gate:** Existing27B LSA-QUALITY-32K KEEP+one 27Bfastpath KEEP prerequisite. Exact GQA/Ro PE-free geometry, centered/raw PCA check; existing sentinel/no-extra-failurequalityrules retained. Proposedfull-vocabularyulary KLD<=0.02nats, PPL<=1.03x;32Kthen128K, np1, common paired protocol; decode>=1.05x, prefill>=0.98xvsdense, acceptance loss<=0.02 on both.

### 17. QWEN4-OWN-RL — NO

**Colab fit:** BLOCKED by HARNESS-ADAPTER-LOCAL-PILOT-1NO_GO, not hardware/kernel parity. Hypotheticalcloudfit conditional; no paidrun eligible.

**Bounded job:** NO TRAINING.6.76h/120 steps is LOCALsplit loop projectionfrom 1.5Bpilot, not measured G4duration.8-16 G4-hours hypotheticalenvelope only ifspecificallyreopened.

**Prerequisites:** Explicitoperator override of this specific NO_GO or independently approved efficacy redesign. Colab deferral lift is NOTthat override.

**Return locally:** none scheduled;hypotheticalmergedQwen4adapterGGUF+LoRA/HFstate.

**24h resume:** No sessions scheduled. Hypothetical<=20hchunk requires rollout/logprob/loss mask, reward/task state, adapter optimizer/RNG/cursor checkpoint before continuation. Common persistence/restart contract applies.

**Local gate:** Pilotbase79/150=52.67%, trained67/150=44.67% => -8.00pp,95%CI[-14.67,-1.33]. Existing GO>=+10pp ANDCI_lower>=+5pp FAILED. Explicitfuture reopening mustsatisfythat efficacy gate; thenfull-vocabularyulary KLD, MTP/DF2acceptance loss<=0.02, prefill/decode>=0.98x on bothdevices. Throughput cannot overridequality failure.

## Revised verdicts and evidence limits

- DF2 tooling is present under `/mnt/raid0/llm/epyc-inference-research/scripts/speculative/dflash2_ft/`: read `README.md`, `train_block16.yaml`, and `train_df2.py`. The YAML exposes CUDA/SDPA intent, block curriculum and unverified Automodel keys. Code confirms the incomplete preemption-safe resume. Existing conversion/roundtrip and D-PACE/SpecZip test results are historical evidence, not tests re-run here.
- The supplied speculative handoff contains DF2-BLOCK16 prep references but no standalone open BLOCK16 paragraph; the referenced historical `spec.draft.json` is absent. Current YAML supplies the first sweep. The provided relative research-repo link is absent in this worktree; the actual shared repo above was inspected read-only.
- FlashHead clustering returns centroids/layout; MTP re-alignment is a separate job. D06’s MI210 top-K losses and CPU acceptance drop remain warnings. New 1207 MTP is the baseline; no old-head gain is inherited.
- PHOTON 3714 is a trained hierarchy; Lux 3715 relies on raw restoration (compressed-only 16K quality 0%); Rebuilt 3716 calibrates a sidecar and preserves base bytes; 3731 is an unverified inline learned-compressor claim. Independent frozen-Qwen chunker/reconstructor fitting is the candidate here. Full license text is required before reusing Lux/Rebuilt code. The inline 15-minute claim is not a cost forecast.
- DWC K16 forward KL is biased relative to full KL; actor full logits and dense optimizer costs remain. STOP-D preserves the unnormalized gradient sum in expectation, not an unconditional normalized-gradient guarantee. Dec7 STOP-D vs DWC comparison changes objectives/data and does not refute STOP-D. CD-OPD retains full rollouts and adds counterfactual work; do not compose these methods without controls.
- Existing Looped-Qwen3.8 K0 DEFER remains: T3 −4.17 pp overall and slower wall time, while zero-shot DF2 alpha 0.583 already skips drafter training. Colab access does not overturn that result. LoopSpec, FlashLoop and BanditSpec are training-free, so no training allocation is needed; their runtime/quality gates remain separate. Content-recycling copy-rate census/request-class prior is a cheap control before learned routing.
- Related FT-2, MTP re-alignment, selector and LSA follow-ups are explicitly included to remove stale blanket deferrals. Full Domino correction co-training and native PHOTON/Ark/MARCH from-scratch monitors require separately timed scale proposals; absent support is implementation cost, not a decline reason. Recurloop adaptation and full pretraining are separately assessed.

- **intake-3727: Decline training under blanket kernel-parity ruling → CONDITIONAL_COLAB_PILOT.** Colab-only deferral lifted. Budget-matched causal/distillation pilot eligible; paper evidence stays PARTIAL, no new speed/causality verification.
- **intake-3728: Resource note only; tier units unresolved → OPERATOR_CONFIRMED_RESOURCE_ENVELOPE.** Operator Ultra20x2000units/month and approximate200 G4-hours planning envelope accepted. Not a fresh public-plan verification or GPU availability guarantee. CUDA only, no serving, no reservations,24hcap. Addendum Cloud-credit “00/mo” amount ambiguous; excluded.
- **intake-3729: Monitor approximateGPUhours/contestedtier → ACTIONABLE_ESTIMATED_COLAB_CAPACITY.** Operator180-220 G4-hours or~110H100h alternatives, notadditive. Measure actualunitburn.24hcap stands;10daysuninterrupted remains OVERTURNED.

## Source audit

Read all three assigned handoffs and six assigned dives. These local sources supply evidence; no upstream refresh or new measurement is asserted.

- [speculative-decoding.md](/mnt/raid0/llm/tmp/wt-intake-dec8-20261208/handoffs/active/speculative-decoding.md)
- [long-context-program.md](/mnt/raid0/llm/tmp/wt-intake-dec8-20261208/handoffs/active/long-context-program.md)
- [harness-program.md](/mnt/raid0/llm/tmp/wt-intake-dec8-20261208/handoffs/active/harness-program.md)
- [d06-qwen4-mtp1207-flashhead.md](/mnt/raid0/llm/tmp/wt-intake-dec8-20261208/research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md)
- [d08-looped-lm-speculation.md](/mnt/raid0/llm/tmp/wt-intake-dec8-20261208/research/deep-dives/intake-20261208-dec8/d08-looped-lm-speculation.md)
- [d10-photon-basalt-hc-overlap.md](/mnt/raid0/llm/tmp/wt-intake-dec8-20261208/research/deep-dives/intake-20261208-dec8/d10-photon-basalt-hc-overlap.md)
- [d11-splice-recycling-cdopd-colab.md](/mnt/raid0/llm/tmp/wt-intake-dec8-20261208/research/deep-dives/intake-20261208-dec8/d11-splice-recycling-cdopd-colab.md)
- [w2d-loop-and-drafter-routing.md](/mnt/raid0/llm/tmp/wt-intake-dec8-20261208/research/deep-dives/intake-20261208-dec8/w2d-loop-and-drafter-routing.md)
- [d09-dwc-and-stopd-distillation.md](/mnt/raid0/llm/tmp/wt-intake-dec8-20261208/research/deep-dives/intake-20261207-dec7/d09-dwc-and-stopd-distillation.md)

Only the two requested artifacts were written. No checkpoint utility was invoked because it would create extra files. No handoffs, history, production kernels or serving processes were changed.

Next: training implementation owner prepares the CUDA checkpoint/restart smoke and exact served-feature manifest for DF2-FT-1; inference owner executes the local validation gates after an artifact returns.

Artifact audit: clean
