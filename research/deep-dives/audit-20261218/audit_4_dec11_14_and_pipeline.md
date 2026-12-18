# Dec 11–14 research depth/artifact audit and pipeline repair specification

Audit date: 2026-12-18. Result: confirmed systematic coverage and expansion gaps, but several suspected drops are narrower than their labels suggest. Passing substring anchors and a large Stage-3 plan did not establish sufficient Stage-2 reading.

## Scope and evidence boundary

Read the named reports, their four README model manifests, the current index records for all 42 requested IDs, selected corresponding Stage-3 mappings, the complete retained HTML for link/heading/caption inspection, relevant temporary worker JSON, the supplied GVR README, and the specified pipeline/skill files and sibling script/reference surfaces. Dec12 d12 StepJEPA/TransLatent is excluded from findings and scan statistics below. Historical reports are evidence of what they recorded, not proof that the current running stack matches their source/binary claims. No inference, benchmark, install, upstream fetch, repository edit, commit or handoff filing was performed. No prohibited ceremony documents were opened. Every shell command was prefixed with nice -n 19 taskset -c 44-47.

This is an audit and exact repair design, not an implemented repair. Proposed functions/files/exit behavior below do not exist merely because this report names them. “No own link found” means the inspected retained snapshot, not the live internet or all versions. The audit ran no semantic reread of every sentence in every paper; it scanned complete HTML bytes, then inspected relevant source headings, captions and link contexts against the archived conclusions. Raw SHA/path/byte evidence for every selected anchored entry is in audit_4.json.

Audit scan inventory: 86 source records (62 arXiv records), 81 anchored retained artifacts, plus the separately retained ReWiND ar5iv source. Missing anchor artifacts for inline/blocked/PDF-only entries are explicitly represented, not counted as inspected full paper HTML.

## Part A — findings by date

Report sizes are UTF-8 bytes; line counts are physical lines and are not an adequacy metric by themselves. Raw table counts include equation layout tables. Data-table counts below use LaTeXML ltx_table containers; an implementation must deduplicate nested containers and also count uncaptioned native data tables. Figures matter even when there is only one data table.

### December 14

**intake-4017 — QiMeng-KernelAgent: Closing the Feedback–Action Loop for High-Performance Kernel Generation** [severe-undercoverage]. 1,908,634 bytes/35 data tables, two claims/two anchors, shared d06 7,201 bytes/33 lines. Mechanism prose is useful but leaves the tri-gate realization stages, FPA ranking validation, representation/feedback/lowering ablations, token efficiency, denominator and per-operator MLU portability unaccounted for. FULL cannot be inferred from these anchors. No own-code href found in the retained complete HTML; source absence is bounded to that snapshot.

**intake-4018 — KVCC: Compiling KV Cache Optimizations into Production Inference Engines** [false-positive-own-repo]. 922,932 bytes/12 data tables. R-KV (a329f29), vortex_torch (ab9ac68/SGLang fork), TriAttention (a4bc3c8) and CacheBlend (55ad026) are separately named bibliography/benchmark integrations, not KVCC code. “No repository URL appears anywhere” is literally false; replace with “no own-KVCC implementation URL found in this retained version.” “No public repository exists” exceeds the snapshot evidence.

**intake-4030 — Beyond the Gate: Contribution-Aware Expert Skipping for MoE LLMs** [severe-undercoverage]. 598,487 bytes/14 data tables, two claims/two anchors in d06. Report preserves saliency/diagonal Gram/outlier estimator, fixed-budget versus adaptive distinction and token-alpha controls. Complete HTML additionally has Multimodal Extension, A.7/A.8 multimodal benchmarks, A.9 approximation guarantees, A.12 fused Triton kernel, load balancing, renormalization and oracle fidelity. Missing these is substantive; stack vision consumers rule out a text-only dismissal.

**intake-4031 — Routers Route Routers: Your MoE’s Internal Router Is Secretly an External LLM Router** [severe-undercoverage]. 941,470 bytes/15 data tables, two claims/two anchors in d06. Hellinger features and callback costs are retained, but standalone three-hop cascade, zero-label onboarding, model-style bias controls, cost ledger and readout latency/scaling need separate coverage. Code-and-benchmark-availability section must be reviewed; no own GitHub/HF link found in this snapshot. No numerical deployment promise follows from feature extraction alone.

**intake-4032 — MinCPSD: Distillation of a Black-Box Model into a Thinking Model with Minimal Contrastive On-Policy Self-Distillation** [thin-with-numbers-retained]. 569,830 bytes/five data tables, four claims/four anchors; d08 only 2,444 bytes/34 lines for paper+repo. It does retain placebo logits, hard-set/single-seed/forgetting confounds and explicit code companion. Reopen table/ablation coverage and distinguish variant transfer from held-out generalization. “Fits one 80GB card” is an inference, not a memory receipt.

**intake-4033 — jimmylihui/MinCPSD** [small-repo-not-link-missed]. 14,841-byte retained README text, three claims/three anchors, mr_epoch.py inspected. Own code was already ingested, so this is not a stripped-own-link case. Preserve forward-pass accounting, rollout/training costs, checkpoint/data provenance, exact license-file status and teacher terms independently of the held pilot.

**intake-4036 — Guess-Verify-Refine: Data-Aware Top-K for Sparse-Attention Decoding on Blackwell via Temporal Correlation** [missed-own-supplement]. 524,152 bytes/15 data tables, five claims/seven anchors; useful original algorithm dive and score-dump proposal survive. Own supplementary repo occurs at 16.61% and again at 40.23%; TensorRT-LLM PR12385 at 40.33%. The 7,319-byte supplied gvr.md documents phase timestamps, parser and preIdx ablation, four five-sample prompt buckets and alternating real-prompt E2E scripts. These are concrete saved implementation work; CUDA/TEP8 paths require adaptation, not disappearance.

**intake-4037 — TableTune: Measured, Self-Correcting Draft-Length Tables for Dynamic Speculative Decoding** [own-link-known-not-expanded]. 198,734 bytes/two data tables, five claims/five anchors. w1b explicitly names github.com/asm582/tabletune; retained HTML repeats it at 49.70%. URL only occurs inside paper entry, no own intake row. Existing coarse np curves and a dropped replay are legitimate prior evidence but do not evaluate online acceptance/stale-table recovery. Require explicit per-link skip rationale or expand controller and profiling code.

**intake-4038 — ROCm InferaSim: Cut LLM Serving Trial Costs and Deploy the Best Configuration** [invalid-build-cost-veto]. 687,284 bytes/21 data tables, five claims/six anchors; w1b is 3,532 bytes/29 lines for two papers. Camera-ready artifact promise is explicit and own repo is absent in this snapshot. MI355X-only calibration and paper CC BY-NC-ND are real limits, but “wrong GPU/no code/GPU-only” are not technical exclusion proofs. Preserve fixed-plus-divisible step model, anchor transfer, simulator/search and component checks as separately testable adaptation candidates.

**intake-4039 — Pushing the Limits of LLM Quantization via the Linearity Theorem (HIGGS)** [false-full-depth]. 705,916 bytes/eleven data tables, three claims/three anchors. Entry says FULL while notes admit abstract and sections4-6 only. Need theorem assumptions/validity range, scaling-coefficient estimation, grid/error model checks and per-layer DP, as well as FLUTE constraints. No own repo link was found; HQQ/AutoGPTQ/abnormal-floats links are baselines. Missing ROCm/CPU executor is a build estimate, not a decline warrant.

**intake-4040 — Purified OPSD: On-Policy Self-Distillation Without Losing How to Think** [false-full-depth]. 251,303 bytes/one data table plus many result/ablation figures; three claims/three anchors. FULL conflicts with explicit “I did not verify exact accuracy deltas from tables; claims ... abstract/figure text.” Require figure-level coverage of PMI centering/clipping/beta, reference-component diagnosis and reflective-marker trajectories. Held training pilot is a valid scheduling restriction, not an evidence substitute.

**intake-4041 — CATS: Contextually-Aware Thresholding for Sparsity in LLMs** [missed-own-code-and-unsupported-noise]. 300,661 bytes/five data tables, two claims/two anchors. Own github.com/ScalingIntelligence/CATS at 8.33% is absent from entire index. “15% ... below noise” has no local noise estimate; “quantized gather negates benefit” is a hypothesis requiring a cost model/probe. CASE successorship and CUDA implementation do not erase CATS kernel, masks, finetuning and dense-model baseline value.


### December 13

**intake-3978 — [Feature][MoE] Support test-time TopK norm calibration (Watch Your Norms, Eq. 4 token_alpha) for dynamic num_experts_per_tok** [not-silent-drop]. High relevance, monitor. Same actor as 3979/3980, not independent replication. D01-A3 maps above-trained-k quality arm to M4; token-alpha itself is integrated through 3977/P1 CPU and MI210 screens. Require a semantic coverage link instead of using disposition!=integrated as automatic evidence of a lost technique.

**intake-3979 — Watch Your Norms token alpha SGLang MoE TopK hook + Qwen4-35B-A3B-NVFP4 benchmarks (gist)** [not-independent-evidence]. High relevance, knowledge_only, two claims/two anchors over 17,646 bytes. Vendor/community NVFP4 gist numbers are not independently corroborated by the same actor issue/hook. Keep controls/implementation lessons mapped to P1 or an explicit evidence-limit outcome. Does not warrant three separate deployment tasks.

**intake-3980 — alexandria sglang_norm_topk_hook.py (Watch Your Norms TopK hook)** [narrow-port-decline]. High relevance, declined, two anchors over 3,148 bytes. D01-A8 rejects a verbatim SGLang hook port because graph and sigmoid+bias semantics differ. Correct to avoid a literal port; P1 retains the underlying correction. The ledger should explicitly bind this companion to the surviving implementation and preserve relevant semantic tests.

**intake-3989 — Long-Context Drafting Does Not Require Long-Context Drafters** [relevant-artifact-explicitly-declined]. Retained ar5iv HTML exists: 620,266 bytes, SHA 89abcc01c8fa50645fa0577b053effb327b86a72a2736653126ff8a34754c8c4. d04 reads it and retains target-conditioned drafting, bounded draft KV and batched caveats; stage1-unverified reflects custody policy, not irrelevance. AMD-AGI/ReWiND.git is surfaced from companion 3988 but declined as vLLM-only/mechanism understood; URL absent from current index. Inspecting its window/rebase tests is a valid expansion cost. No own repo href was found in the ar5iv paper itself; HF Inferact/RadixArk links are evaluated drafters.

**intake-3999 — Drex Max v2 (Nace.AI blog)** [blocked-source-valid]. nace.ai HTTP429/Vercel checkpoint; unread and stage1-unverified. Do not invent blog claims or bypass a challenge. DeepInfra companion remains usable for its own claims. Missing source is an explicit evidence gap, not a reason to synthesize vendor corroboration.

**intake-4000 — nace-ai/drex-max-v2 model card (DeepInfra)** [thin-with-scope-correction]. 373,231-byte card; d07 3,220 bytes/44 lines spans four entries. It corrects price to $0.06 and disclaims 171 ms not on the card. API-only unpublished FP4 weights preclude a current local reproduction, but calibrated 255-option readout remains a routing comparator; separate serving limitation from relevance.

**intake-4001 — Drex Max v2 as repo-scan classifier (@superalesha relay)** [quarantine-valid]. Inline promoter relay; 171 ms/repo-scan claims unverified and price contradicted by card. No precision/recall. Keep unverified status; do not transfer these results into deployment evidence.

**intake-4002 — alesha-pro/claude-memory-bridge** [small-source-real-action]. 16,862-byte source, four claims/four anchors. d07 inspects TypeScript MCP registration, field-weight BM25F and harvest/dream routines. P7 retains BM25F screen; a short combined report is a batch-risk signal, not proof this small source is starved. Need distinct retention/rollback/external-runner costs covered.

**intake-4006 — Magnitude benchmarks page (v0.3.20, Dec 7, 2026)** [stripped-link-warning]. 109,550-byte benchmark page and 2,626-byte/33-line w1a. Absolute tok/s and workload caveats are retained; no comparator or AMD evidence. The raw page includes structured sameAs github.com/magnitudedev, so “no URLs ... extracted page text” cannot establish no raw links. Organization link is not a new paper repo; main Magnitude source is already intake-1979. NVFP4 lacks native MI210 arithmetic, but conversion/emulation is a cost and mixed CPU/SSD serving still has consumers.


### December 12

**intake-3913 — Qwen4-35B-A3B MTP Q8_0 engine relayout** [monitor-with-build-cost]. Three anchors retain source-row hash/byte-preserving relayout and omitted shared tensors. d02 is 21,407 bytes and distinguishes the absent target-only arm. M5 monitor is explicit. Engine-specific format is a consumer implementation cost; provenance checks and a no-execution fixture can be assessed independently of hardware performance.

**intake-3914 — Inkling 2 Mini experimental rot-lut packs** [monitor-with-build-cost]. Four anchors correct misleading dense-head filename, missing declared head stage and absent MTP route. No Inkling device receipt/quality verdict. M5 retains pack monitoring. wave64 and AVX-512 executor work must be estimated, rather than used as a categorical relevance veto; do not conflate this publisher with unrelated excluded checkpoint lineages.

**intake-3923 — NanoQuant: Efficient Sub-1-Bit Quantization of Large Language Models** [overbroad-decline]. Full v3 paper read is documented; five claims over 747,216 raw bytes/15 data tables. Rejecting a weight-only popcount implementation for floating activations is justified. Stage3 K2 additionally cites unmatched quality and unsafe loaders to decline the entire sub-1-bit direction. The dive itself proposes a one-block Colab feasibility screen. Preserve that narrower signed-floating low-rank screen and distinguish unmatched quality evidence from a matched Qwen4 result.

**intake-3924 — SamsungLabs NanoQuant implementation and CUDA kernels** [overbroad-decline]. Apache-2.0 implementation was inspected at a9e0a430881ff80d83b622c3129e330dc33c04f5. Hardcoded WARP_SIZE=32 and mma.sync/cp.async are concrete wave64/MFMA port costs; remote-code and torch.load fallback require isolated loading, not automatic technical dismissal. K2 collapses these separate concerns into a whole-technique decline.

**intake-3926 — GPTQModel pinned triangular-solve documentation** [index-thin-not-unread]. Three claims over 288,260 raw bytes. Pinned triangular-solve source and raw markdown companion were read in d04 and revisited in w2b. Preserve the <=32 FP32/FP64 capacity, NF12 special 64-row BF16-storage/FP32-solve path, dense versus fused warmup/iteration protocols, and separate RTX4090/gfx1201 timing attribution. No gfx90a performance is established. This needs richer per-mechanism/table coverage, not an assertion that the whole source went unread.

**intake-3934 — Blackwells Matter: Bare-Metal NVIDIA Blackwell Notes** [decline-scope-check]. 35,543-byte publication site; d07 (8,867 bytes) finds an admitted polling-confounded shared-memory experiment and absent probe sources. Declining these as verified hardware evidence is justified; declining all portable probe design is not. Stage3 K3 explicitly absorbs probe discipline into P6, which is an important positive control.

**intake-3935 — blackwellsmatter publication repository** [decline-scope-check]. Publication clone contains Markdown rather than underlying CUDA/PTX/SASS probes. MIT applies to the publication repo; it does not prove a linked external probe license or validate NVIDIA mechanism claims. Unsafe sudo instructions were not executed. Retain the negative-control/timer-placement lessons and assess external repositories separately.

**intake-3938 — HC-Cascade v4.0 — Phase-Gated MoE Cascade Adapter for Qwen4-35B-A3B** [batch-too-dense]. d09 covers four distinct papers/cards in 4,444 bytes/37 lines. HC-Cascade entry has ten claims but only five anchors. It reports real negative quality/wall-time results and names uninspected cascade_v4.py (75 KB); FULL over the card does not mean code was audited. Require explicit read scope, code expansion decision, and separate retained KV, phase-gating, dual-graph and expert-budget mechanisms.

**intake-3939 — MixLoop: Mixed-Depth Serving of Looped Language Models via Model-System Co-Design** [partial-depth]. 709,612 bytes, two data tables, six claims/three anchors. Notes admit abstract/intro/design/eval-header read and skipped proofs. Missing a complete section/table inventory prevents closure. Preserve per-iteration scheduling, per-sequence LoRA and iteration-indexed KV independently of HC-Cascade quality; a sibling negative result cannot decide this paper.

**intake-3940 — LoopBit: Low-Bit Looped LLMs Whose Loops Learn to Refine** [partial-depth]. 731,268 bytes, eleven data tables, six claims/three anchors. Notes explicitly skip appendices. Ternary shared core, per-pass LoRA, token gate, accuracy recovery and R=3 slowdown need separate coverage. A 1.4 GB model exceeding L3 is an estimate about traffic, not a local measured impossibility.

**intake-3941 — LoopExit: Prefill Early Exit with Cache Sharing for Looped Transformers** [wrapper-vs-paper]. 44,236-byte retained artifact is an arXiv abstract wrapper; d09 says the full PDF was read. Keep PDF depth separate from HTML anchoring. Require PDF digest/page completeness for midpoint KV sharing, tail attention and prefill-only graph claims. Do not treat the small wrapper as a complete paper or use it to lower the paper-depth floor.

**intake-3943 — soketlabs/loop — Rust agent harness (Loop-Harness v0.7.1, Apache-2.0)** [thin-but-patterns-retained]. d11 is 4,404 bytes/32 lines across repo, PDF and NeuDecide. Entry has nine claims/five anchors. It inspected truncate.rs and runtime/probe docs; crash safety overlaps existing journal, while tail-spill and fail-closed decision-record behavior are retained operationally. Need claim-to-section coverage, not wholesale redo of the correct overlap analysis.

**intake-3944 — Loop-Harness: A Resource-Efficient Runtime for AI Agents (Soket AI technical report)** [unverified-pdf-depth]. PDF-only technical report stays stage1-unverified with zero anchors and zero Stage3 numeric proof. d11 says all 17+ pages read but appendices skimmed; FULL must not be inferred. Its design patterns can remain with explicitly weaker source custody, without laundering companion-repo anchors into proof of PDF numbers.

**intake-3945 — neuphonic/neudecide — 55M speech-to-tool-call model** [thin-with-real-speech-consumer]. Nine claims/five anchors. d11 identifies three ONNX CPU sessions, constrained decoding, unpinned HF downloads, English-only/no-transcript limitations, and a bounded fast-command niche. Current speech handoff has VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1 DROP recorded, so non-text work is an actual consumer and later result exists. This audit does not independently reproduce that runtime result.

**intake-3973 — Understanding Data Movement in AMD Multi-GPU Systems with Infinity Fabric** [missed-own-repo]. 154,465 bytes/two data tables/three claims. At 20.93% the source says code and benchmark scripts are released at github.com/KTH-ScaLab/multi-gpu-comm. URL occurs zero times in current index. w3a retains pinning/NUMA/coherence/engine controls and D06 integration, but misses the implementation expansion. MI250X Infinity Fabric numbers remain non-transferable to PCIe MI210.

**intake-3975 — llama.cpp PR #31004: CUDA graph shape keying to prevent graph thrashing (draft)** [thin-with-useful-corrections]. w3b is 2,513 bytes/23 lines for two repos/PRs. It distinguishes pointer+shape graph key, bounded admission/eviction and NVIDIA evidence, corrects unsupported 331/313-node story and inspects local code. Pinned diff/shape/cache mechanisms still need per-claim anchors (six claims/four anchors). Historical local symbols were not revalidated as deployed binaries in this audit.

**intake-3976 — cv700/ashiba-verify: batched Freivalds GEMM verification + JSONL traces** [thin-with-useful-corrections]. Seven claims/five anchors. Source-backed w3b describes batched Freivalds residual tolerance, three skinny matmuls, JSONL fields and measured size-dependent overhead. Correctly distinguishes probabilistic tolerance from bit-exactness. Preserve seed/k/tolerance/residual and event-schema details; do not claim signed receipts. This is a positive control for a late-link expansion that did occur.


### December 11

**intake-3886 — amazon-science/ammo** [under-extracted]. Two claims cover only license and CUDA, although the 7,464-byte d06 report inspects executable validation and deployment gates. CC BY-NC 4.0 is real (README and LICENSE.txt); it constrains code reuse, not independent adaptation. Preserve validation-gate recomputation, campaign evidence and profiler integration as separate mechanisms; P4 already carries adaptation. This is a narrow index/coverage failure, not proof the report ignored AMMO.

**intake-3893 — Bash-only tool surface for local Qwen4-35B in the bone agent harness (@vinrambone, author claims)** [quarantine-valid]. Inline n=8/n=5 anecdote has no retained primary logs/repo. stage1-unverified and zero quantitative use are correct. K2 explicitly rejects a new bash-only arm while P7 adopts empirical A/A sizing. Keeping the tool-surface hypothesis as a bounded potential arm is distinct from citing its percentages; lack of public logs alone must not erase the hypothesis.

**intake-3903 — On Randomness in Agentic Evals** [missed-own-artifacts]. Inference, Analysis and Data hrefs point to ASSERT-KTH/agentic-evals-lab, ASSERT-KTH/vestige and HF datasets/ASSERT-KTH/agentic-evals-artifacts at 11.40%, 11.57%, 11.72% of retained HTML. None occurs anywhere in the current intake index. P7 integrates power-gating ideas but does not expand these three reproducibility artifacts. Six anchors do not establish artifact completeness.

**intake-3907 — KernelBench: Can LLMs Write Efficient GPU Kernels?** [thin-but-substantive]. 5,434 bytes/33 lines, Terra low per README. Report and pinned clone inspect tolerances, strict fast_p, trial counts and static integrity checks. HIP backend is present; documented architectures gfx942/gfx950 omit gfx90a. P4 integrates randomized checks and canaries. Keep these corrections; do not classify missing gfx90a allowlisting as an inherent impossibility.

### Size/depth evidence, without assuming short means wrong

| Report (relative to research/deep-dives/) | Bytes | Lines | Historical tier | Audit implication |
|---|---:|---:|---|---|
| intake-20261214-dec14/d06.md | 7,201 | 33 | Terra | 3 large papers, only 2 claims/anchors each |
| intake-20261214-dec14/d08.md | 2,444 | 34 | Sonnet | paper+repo, useful caveats but no full coverage receipt |
| intake-20261214-dec14/w1b.md | 3,532 | 29 | Sonnet | TableTune implementation unresolved; InferaSim build-cost veto |
| intake-20261214-dec14/w1c.md | 5,172 | 24 | Sonnet | 3 papers; HIGGS/OPSD explicit partial read despite FULL |
| intake-20261213-dec13/d07-drex-max-and-memory-bridge.md | 3,220 | 44 | Sonnet | 4 sources; blocked and inline sources must remain distinct |
| intake-20261213-dec13/w1a-magnitude-benchmarks.md | 2,626 | 33 | Sonnet | legitimate narrow benchmark-page audit, raw link inventory absent |
| intake-20261212-dec12/d09-hc-cascade-mixloop-loopbit-loopexit.md | 4,444 | 37 | Sonnet | 4 papers/cards; 2 admit skipped proof/appendix |
| intake-20261212-dec12/d11-loop-harness-and-neudecide.md | 4,404 | 32 | Sonnet | repo+PDF+speech source; useful patterns retained |
| intake-20261212-dec12/w3b-llamacpp-31004-and-ashiba-verify.md | 2,513 | 23 | Sonnet | 2 sources; useful corrections, thin claim coverage |
| intake-20261211-dec11/w3b-kernelbench-repo.md | 5,434 | 33 | Terra low | selected code inspected; backend caveat correct |

The historical tier labels above are recorded in the four README manifests. They establish routing, not that model identity alone caused a particular omission. Dec14 d06 is more technically useful than its two-claim index summaries suggest. Dec12 d04/d02 are substantive larger reports even though some index entries remain thin.

### Confirmed own artifacts and late-HTML controls

| Parent | Exact own URL | Position in full retained HTML | Existing treatment / required correction |
|---|---|---|---|
| 3903 | https://github.com/ASSERT-KTH/agentic-evals-lab | 11.40% | No index occurrence; expand inference harness |
| 3903 | https://github.com/ASSERT-KTH/vestige | 11.57% | No index occurrence; expand analysis implementation |
| 3903 | https://huggingface.co/datasets/ASSERT-KTH/agentic-evals-artifacts | 11.72% | No index occurrence; inspect trial/task artifacts and schema |
| 3973 | https://github.com/KTH-ScaLab/multi-gpu-comm | 20.93% | No index occurrence; inspect benchmark controls/placement code |
| 4036 | https://github.com/longcheng-nv/GVR_TopK_supplementaty_materials | 16.61%, repeated 40.23% | No index occurrence; supplied README independently confirms useful artifacts |
| 4036 | https://github.com/NVIDIA/TensorRT-LLM/pull/12385 | 40.33% | Main implementation companion, not just generic TRT-LLM citation |
| 4037 | https://github.com/asm582/tabletune | 49.70% occurrence | Known in paper record/report, no independent repo entry or expansion receipt |
| 4041 | https://github.com/ScalingIntelligence/CATS | 8.33% | No index occurrence; own code missed |
| 3915 | https://github.com/dsc-chiba-u/uma-moe | 86.65% | Already expanded as 3916: positive control for full-tail extraction |
| 3971 | https://github.com/cv700/ashiba-verify | 56.87% | Already expanded as 3976: another positive control |

Positions are character offsets in decoded UTF-8 HTML, not reading percentages or time measurements. Complete scanning found own artifacts well beyond 30%; GVR also has a repeated late reference. A bibliography URL is never automatically an own artifact: KVCC's four named implementations, HIGGS's HQQ/AutoGPTQ/AF baselines, and Transformer-FSQ's NeedleInAHaystack benchmark must be classified by relationship. Existing own_missed.json labels NeedleInAHaystack and the KVCC baselines as unseen own links; those labels are not reliable ground truth. Magnitude structured JSON contains an organization sameAs link; it is a link-retention test, not a new implementation discovery.

ReWiND's ar5iv artifact was read separately in full for GitHub/HF link discovery: its HF Inferact/RadixArk references identify evaluated drafters. The AMD-AGI/ReWiND repository is explicitly surfaced from the companion blog and then declined, so this failure is an overbroad skip decision rather than an undiscovered paper href. Native arXiv HTML failure did not make the paper irrelevant or unread.

### Disposition findings that a size gate alone cannot catch

1. Watch Your Norms is operationally retained in P1 through 3977; companion records need explicit shared-mechanism coverage, not three duplicate implementation tasks. M4 and D01-A8 are visible outcomes, not silent omissions.
2. NanoQuant K2 bundles a valid objection to popcount-only execution with build/security costs and unmatched quality claims. Require separate outcomes for a particular incorrect executor, whole-format adoption and a one-block feasibility screen.
3. Blackwells Matter K3 rejects source-less hardware claims as verified evidence while P6 retains probe discipline. Keep that distinction. MIT publication licensing neither validates hardware claims nor licenses unknown external code.
4. InferaSim's wrong-GPU/no-code rationale and CATS's unsupported local-noise assertion require correction. A local benchmark is not necessary to identify those unsupported inferences; a future bounded experiment would be needed to claim local benefit/futility.
5. A held pilot can prevent scheduling training without preventing source analysis, code expansion, or preserving a transferable mechanism. Kernel/stack activation remains outside this audit.

## Part B — root causes grounded in actual files

All project paths in this section are relative to /mnt/raid0/llm/views/epyc-root-main unless written absolute. They are edit targets for a future writable lane, not authorization to modify this view.

| Current surface | Observed behavior | Minimal repair location |
|---|---|---|
| .claude/skills/research-intake/SKILL.md:22–38 | Stage2 defaults Sonnet medium; prose allows cheaper workers | Replace Stage2 routing row with enforced execution policy below |
| SKILL.md:383–390 | FULL requires whole-source reading, PARTIAL is allowed with scope | Retain honest enum; add machine coverage receipt, do not equate fetch success with FULL |
| SKILL.md:508–524 | Expansion list depends on worker surfacing/operator selection; four-wave ceiling exists | Auto-discover own links, honor already-granted sweep scope, require all-link decisions |
| .claude/skills/research-intake/scripts/validate_intake.py:validate_index(), 694–712 | One nonempty marked anchor suffices; no raw-size/table/figure or report budget | Call shared Stage2 quality validator for current session; do not globally rewrite historical entries |
| validate_intake.py:check_anchors(), 778–840 | Correctly documents containment is not entailment; only some errors enter errs | Retain containment logic; Stage2 preflight treats missing/unavailable source as unavailable, never PASS |
| .claude/skills/research-intake/scripts/dive_preflight.py:preflight() | Only checks lane identity and lag | Keep lane check; separate quality preflight |
| sibling at_risk_list.py | Empty anchors, stage1 and broad depth keyword tests | Reuse real quality findings rather than regex depth keywords for session closure |
| references/intake-schema.md + session-persistence.md | No declared expansion_decisions/coverage/quality receipt schema | Add only current-run schema fields specified below |
| scripts/vidya/machine_anchor.py:_extract_text(), _extractor_sha256() | HTML tag removal discards hidden href values; extractor source participates in identity | NO CHANGE to these functions, EXTRACTOR_ID or SUPPORTED_MEDIA_TYPES |
| /mnt/raid0/llm/tmp/dive-20261218/DIVE_CONTRACT.md:17,63–64 | 0–2 candidate cap; anchored=true forces FULL; PDF-only forced PARTIAL irrespective of read completeness | Remove candidate cap for machine-discovered artifacts; separate custody, depth and expansion decision |
| /mnt/raid0/llm/tmp/dive-20261218/run_s2_claude.sh:run_one(),21,23,30,39–45 | max-turns28; 4 full papers+3 re-encounters on d07 Sonnet; final echo masks rc; checks only print | Enforce allowed execution config and exact nonzero exit propagation |
| /mnt/raid0/llm/tmp/dive-20261218/run_s2_codex.sh:run_one(),23,30,39–45 | Terra low allowed; final echo masks rc; missing/unequal anchors do not fail | Same shared dispatch/quality functions; no low fallback |
| /mnt/raid0/llm/tmp/dive-20261218/fetch_all.py:fetch_pdf_url(),104;process_one(),115 | First18 PDF pages/70k chars, diff60k chars; unresolved arXiv silently defaults v1; full anchored HTML has no sidecar | Retain full artifacts; sidecar; explicit unresolved-version status |
| /mnt/raid0/llm/tmp/dive-20261218/build_stage3.py (top level) | Reads ledger/known count and builds plan without quality gate | Call require_stage2_quality() before ledger load or any plan/session/README write |

The 69KB skill already contains strong prose. Adding more repeated prose will not fix a launcher whose validation never affects exit status. The least implementation is one independent sidecar module, one shared auditor, one capability inventory, and thin caller hooks. Existing anchor identity and historical intake schema remain intact.

### 1. Independent lossless discovery sidecar

NEW scripts/vidya/html_sidecar.py: HTMLSidecarParser(HTMLParser), extract_html_sidecar(raw, source_url), write_sidecar(raw_path, source_url, entry_id, out_dir). Use the standard HTML parser, not a regular-expression tag stripper or an HTML summary. Decode once; parse 100% of retained bytes. Store <run>/meta/<id>.json with schema_version=1, raw_sha256, raw_bytes, effective_url, arxiv_base/version, parser_id, parser_sha256, parse_complete, article identity, and arrays:

- links: original href, resolved URL via urljoin (including <base>), normalized identity, label, DOM/section ID, character and UTF-8 byte offsets, containing paragraph text, bibliography item identity, relationship=own|baseline|dependency|benchmark|organization|chrome|unknown, and supporting context offset/hash. Preserve all first; classify separately. Parse embedded JSON-LD URLs (Magnitude), Markdown links and GitHub embedded README JSON; record provenance channel. Filter site chrome only by explicit DOM region, never substring “github”. Do not fetch any arbitrary href merely because it was parsed.
- tables: distinct logical data tables, caption, heading, headers, cells/text and source range/hash. Exclude equation/alignment-only tables, deduplicate nested ltx_table/ltx_tabular containers. Also preserve raw_table_count for diagnostics.
- figures: caption, alt text, linked asset URL, heading and range/hash; mark raster-only or unreadable separately. headings: every article heading and range; equations: labeled equation IDs/ranges for coverage.

fetch_all.py:process_one() calls write_sidecar() after fetch_document() returns retained bytes; use vidya.raw_anchor_store.read_raw_bytes rather than fetching again. Markdown/plain source gets a typed companion sidecar; PDF gets page/count/figure-missing metadata and links from complete PDF text/annotations, never pretend it is HTML. Failure to build/verify a required sidecar is hard FAIL. Do not modify _extract_text, wrap/decorate it, or add sidecar output to _extractor_sha256(). Regression test hashes inspect.getsource(_extract_text), the extractor identity tuple and representative extracted outputs before/after; exact equality is required. Sidecar metadata has its own identity.

Any unknown GitHub/HF candidate requires a relationship decision with source context; it cannot be ignored. This conservative rule catches links without pretending lexical matching can prove authorship. KVCC controls must resolve as baseline/dependency with the quoted bibliographic title/commit, not own. Preserve HF datasets/spaces/collections as artifact types, not only model weights.

### 2. Scaled, non-gameable depth and claim floors

NEW .claude/skills/research-intake/scripts/audit_stage2_quality.py defines check_depth_budget(entry, meta, receipt, report_section). Use one policy implementation, imported by validate_intake.py; no duplicated thresholds in shell or prose.

For each full research paper, let B=raw HTML bytes, T=deduplicated data-table count, F=distinct result/ablation figures (not logo/pipeline diagram). For PDF fallback use full PDF-extracted UTF-8 text bytes if HTML is an abstract/challenge wrapper, plus actual page/table/figure inventory. Unknown content kind/table count is an input failure, never zero. Define:

    size_tier = 0 if B<=100000 else 1 if B<=500000 else 2 if B<=1000000 else 3
    C_min = min(16, 3 + 2*size_tier + ceil(T/5) + ceil(F/8))
    report_bytes_min = 1200 + 500*size_tier + 80*min(T,30) + 60*min(F,20)
    report_words_min = 180 + 75*size_tier + 12*min(T,30) + 9*min(F,20)

These are conservative review floors, not scientific constants or throughput measurements; version them as stage2-quality/v1. Both prose bytes and words must pass, excluding quotes, copied source, raw tables, JSON dumps, templates and repeated text. Do not use line count as the hard gate. A paper with 1.9MB/35 tables requires at least16 distinct reviewed claims; even F=0 gives 5,100 report bytes/765 prose words for that paper. CASE with 598KB/14 tables needs at least10 claims; MoER 941KB/15 at least10. Actual F can only raise these floors. One anchor on a 1.7MB paper fails immediately.

Repository/blog/model-card budgets use content bytes from the README/article/files actually assigned, not the 300KB GitHub chrome envelope: C_min=2 for <=20000 content bytes, 3 for 20001..100000, 5 above100000; prose floors are: small 800 bytes AND120 words; medium1200 bytes AND180 words; large1800 bytes AND270 words. Every materially distinct assigned source gets its own delimited section/claim record; paper+repo does not count as one source. Add300 bytes AND45 words per light, unchanged, previously deep re-encounter; mandatory rereads pay full source budget. Worker report total must meet the SUM of its per-entry minima, with no paragraph counted twice.

All original key_claims require review rows with CONFIRMED|OVERTURNED|PARTIAL|NOT-FOUND status. Each retained affirmative quantitative/implementation claim needs a verified anchor to that same entry/revision; compounds split into atomic claims or every component receives evidence. NOT-FOUND uses a complete-search receipt/scope, not a fabricated positive quote. Meet C_min with distinct substantive mechanism/result/limitation claims, not duplicate paraphrases. Every table and result figure has a review record (source ID/hash, conclusion, whether it changes verdict, linked claim IDs or scoped exclusion). Every heading has read or explicit not-read scope. A full-depth receipt covers 100% of article section/chunk inventory and all claim-bearing tables/equations/figures; PARTIAL is honest but cannot silently close an assigned full deep dive.

Python-batched reads through a small read_sources_batch() helper in the auditor emit bounded chunks (<=24000 Unicode characters each), source/chunk hashes and start/end offsets into worker input receipts. 100% non-overlapping chunk coverage is necessary for FULL; fetched-on-disk is not read. A receipt proves delivery, not cognition. Thresholds do not certify understanding or truth. Semantic support still needs review; acceptance must never be sold as an automatic entailment proof.

Hard FAIL: below budget, missing claim reviews, false FULL, missing assigned IDs, uncovered quantitative tables/figures, or stale/forged receipt. WARN-with-waiver only: genuinely short complete source with fewer substantive claims than C_min, inaccessible figure, or approved narrow PARTIAL scope. Waiver binds the exact deficit, source digest, unavailable section/pages, fallback search, retained/excluded claims and a falsifiable reason. Unverified sources retain zero affirmative quantitative use; inaccessible content cannot earn FULL by waiver.

### 3. Negative-claim and disposition contradiction scanner

In the same auditor implement check_negative_claims(entry, report_text, meta, capabilities) and check_disposition_coverage(). Scan key_claims, corrections, notes, reader conclusion, report AND ledger/expansion decisions, not only one field. Emit structured negative_assertions for no/not/without/unavailable/missing/none/not applicable, including scope (own/baseline/public/local/evaluated/measured), subject and source range. Handle “not yet” promises separately.

Rules (all unresolved matches hard FAIL):

- no code/repo/weights/checkpoint + own/unknown GH/HF artifact: NEG_ARTIFACT_CONTRADICTION. A baseline does not prove own-code availability; force relationship classification. An org URL triggers classification, not a false own-code assertion. “No repository URL anywhere” contradicts any relevant repository href; “no own repo in this snapshot” may pass after all candidates resolve.
- no hardware/latency/benchmarks/numbers + unreviewed result table/figure, hardware token and numeric unit ms/us/µs/ns/GB/GiB/tok/s/tokens/s/throughput: NEG_METRIC_CONTRADICTION. Table presence alone is a candidate, not proof that the claimed specific metric exists. Require correction or evidence showing wrong metric/scope. “No G4-hours” does not contradict A100 device count; “no measured memory” does not contradict a model parameter count.
- no license + LICENSE/COPYING/NOTICE file/link, SPDX field or license badge: NEG_LICENSE_CONTRADICTION. Inspect pinned contents; distinguish code/data/model/paper licenses. CC BY on arXiv does not establish a code license. Unavailable license text permits only “license unresolved,” never “no license exists.”
- no non-text/multimodal/vision/audio/speech/layer-split workload + inventory supported|experimental|planned consumer: NEG_CAPABILITY_CONTRADICTION. Specific unsupported APIs must be scoped precisely. A planned consumer establishes relevance, not deployed capability.
- high/medium relevance or adopt_patterns plus terminal decline: require one mechanism outcome per source (adopt/monitor/covered/decline), target consumer and evidence. forbidden sole reasons are absent port/kernel/library/feature/weights, wrong vendor, no native FP4, hold, unsafe installer, or “already exists” without symbol+revision+test/evidence mapping. Mark these BUILD_COST_NOT_CONSTRAINT. Unsupported “below noise” or “port negates benefit” requires matched noise/cost evidence; otherwise rewrite as hypothesis. A real narrow mathematical counterexample, matched failed experiment, or explicit operator exclusion can decide only its bound scope. Preserve the existing valid safety restrictions; do not execute external code to satisfy the audit.

NEW checked-in .claude/skills/research-intake/references/stack_capabilities.yaml: schema_version, checked_at, consumer_revision, and capabilities[] with id, modality, state, consumer, path, symbol/config, source_sha256, probe/evidence path (when available), limits and holds. Initial inventory must include text serving, vision image/chat routes, whisper STT, voice-turn/TTS path, CPU ONNX command pre-router, CPU/GPU layer/tensor split and prospective training/Colab consumers. Verify actual symbol/config existence and pin repository revision; distinguish current support from planned and from frozen activation. Current orchestrator route files voice.py, vision.py, chat_vision.py and vision_serving.py exist; speech-and-multimodal.md records real speech/vision consumers. No stack_capabilities.yaml existed in this view during audit. Do not infer the final runtime status merely from handoff historical prose.

Missing inventory, missing capability evidence, source hash drift or no current consumer revision = hard FAIL on a capability-based dismissal. Refresh relevant evidence whenever consumer HEAD differs; wall-clock age alone is not freshness. Inventory review is not an implicit authorization to activate a held capability.

Ambiguous lexical matches become WARN only AFTER a typed evidence-backed resolution is attached (scope_mismatch, baseline_only, not_yet_released or unrelated_license). check_waivers() verifies cited bytes/paths and exact issue binding; free-text “not relevant” is insufficient. Residual semantic error remains possible: conservative escalation/explicit evidence makes omissions visible, it does not mechanize scientific judgment.

### 4. Multi-wave own-artifact expansion closure

Implement check_expansion_closure(manifest, sidecars, worker_outputs, session). Persist expansion_decisions in each wave output and session state. One row per normalized candidate identity, including unknown candidates, with from_entry, discovered_wave, relationship, source digest/context, decision, target_entry/target_wave OR skip_reason, evidence locator and checkable closure predicate.

For worth_investigating/adopt_patterns (and adopt_component if supported), every unseen own-paper GH/HF link must be assigned to Wave k+1, or carry a falsifiable typed skip_reason. Also apply discovery to high/medium relevant entries before a coordinator downgrade, so changing verdict cannot bypass it. A seen URL is not “expanded”: require existing matching revision, adequate prior depth and an actual outcome. Dedupe normalized GH .git/trailing slashes/tree paths cautiously; keep repo identity separate from a subpath that needs additional inspection. HF datasets/weights and a GitHub code repo remain different identities.

Valid skip reasons: already_expanded (target ID/revision/quality receipt); baseline_or_dependency (source bibliography/paragraph evidence); duplicate_alias (canonical target); unavailable (retained HTTP/clone result and exact observation time, no invented absence); outside_authorized_scope (quote authorization boundary); wave_cap_reached (session wave counter=4, with unexpanded artifacts explicitly excluded from proof); concrete_technical_nontransfer (mechanism-specific evidence plus retained transferable outcomes). Wrong GPU, new port needed, low tier budget or parent already integrated are invalid skip reasons by themselves. Schema requires an observable predicate, expected value and recheck condition; prose-only rationale fails.

Use a single session field stage2b_max_waves=4, populated from recorded operator authorization. Here initial Stage2 is k=0 and expansion sweeps are k=1..4; store the convention explicitly to avoid README W1/W2 naming ambiguity. When any eligible own link is unresolved at k<4, saturation is FALSE and Stage3 is blocked. Run the next wave automatically within already authorized scope; no new operator selection ritual. Four is a ceiling, not a requirement to launch empty waves. At cap, every remaining link still gets an explicit skip record, never auto-decline by disappearance. Further expansion is optional new authorization, while the plan can close with bounded missing evidence.

Remove DIVE_CONTRACT's 0–2 expansion-candidate limit for the machine inventory. Optional human recommendations can remain top2, but expansion_decisions must cover every discovered artifact. The current skill's operator-selects prose must explicitly distinguish initial selection from already-authorized up-to-four sweeps; do not pretend a blanket new authorization exists in every session.

### 5. Worker tier, batching, retries and exit propagation

Implement check_worker_contract(dispatch_record, manifest) in the shared auditor and call it in both run_one() functions BEFORE launch, again after completion from coordinator-written execution receipts. Stage2/2b depth workers allow only resolved gpt-6.1-sol at effort medium|high (or higher) and Opus at high (medium allowed for bounded nontechnical source review); technical multi-paper deep dives use Opus high. Sonnet/Terra/Haiku and any low effort are rejected for these depth workers. Cheap stages can still do discovery/clerical work; a Haiku “second reader” cannot stand in for source-completeness validation.

Cap each worker at3 full papers and3 full-depth source units total (repo companions and mandatory reencounter rereads count as units). Light unchanged reencounters cap at3 and still pay their own report budget; a batch can also fail the summed byte budget. Dec18 d03/d05/d07 must be split into bounded sub-batches rather than preserving an overfull dive label. Coordinator merges per-entry outputs deterministically; no worker writes intake IDs/index/handoffs. Read source chunks via Python batches, not repeated shell cat/line polling or huge single-line output.

Change run_s2_claude.sh to --max-turns70 for Opus. A budget-exhausted/incomplete attempt is a failure requiring same-tier/same-or-higher effort continuation with receipts; never silently retry at low or switch to a prohibited tier. Record attempt ID, actual resolved model/effort, argv, max_turns, assigned IDs, exit status, completion/stop reason and output digests outside worker control. Provider metadata absence is an execution-evidence failure. Do not let a worker self-declare its own dispatch identity.

Both launchers use set -euo pipefail and preserve return codes explicitly:

    rc=0
    <pinned worker command> || rc=$?
    printf 'DONE %s rc=%s\n' "$d" "$rc"
    if (( rc != 0 )); then return "$rc"; fi
    <pinned Python audit_stage2_quality.py --worker "$d" ...>

The current final echo makes run_one succeed after a failed model command. “MISSING; continue” and printing ok/total must become hard failures. Wait for every captured child PID once, collect every exit, and fail the run if any fails. Do not convert failed checks to a success with exit $fail computed before the validator. A successful worker process alone never means successful research.

### 6. Re-encounter/version freshness

Implement check_reencounters(current_manifest, prior_index, retained_meta). Resolve all arXiv versions in one API batch before dispatch; record prior_version/current_version/source digests. fetch_all.py must replace bid+'v1' fallback with version_resolution='unresolved'; unresolved mandatory reread/closure is hard FAIL or scoped evidence-unavailable waiver with no claim promotion, not assumed v1.

Mandatory FULL reread if current_version>prior_version, OR prior_anchor_count<=2 AND prior raw_html_bytes>100000, OR prior FULL lacks a valid quality/read receipt or contradicts explicit skipped sections. Count substantive distinct anchor locations, not repeated identical quotes. A stale input checksum also invalidates its old read receipt. The version trigger and shallow-prior trigger are independent OR conditions. v1->v3 cannot become a “not re-read, already integrated” note. Version downgrade or unknown prior version must be resolved, never silently accepted. A changed repo commit or model-card revision gets a scoped diff/read decision, and expanded artifact status is re-evaluated.

Every reencounter_notes row records prior/current version+digest, prior anchors/raw bytes, reread_required+reason, performed read receipt, changed mechanisms/claims and outcome binding. Unchanged adequately read source may retain prior evidence with a light delta note. Prior unseen artifact expansion is still mandatory even when the paper itself is unchanged.

### 7. Coordinator Stage3 preflight, exact exits and waiver boundary

The shared auditor main() runs these functions in this order: load_and_verify_inputs(), check_worker_contract(), check_reencounters(), check_depth_budget(), check_negative_claims(), check_disposition_coverage(), check_expansion_closure(), check_waivers(). It calls existing check_anchors() for every current-session cited source and rejects unknown/unavailable custody for affirmative verification. No global legacy backfill is required.

Exit0 = PASS, or WARN_WITH_WAIVER only when every warning has a validated issue-bound waiver. Exit1 = quality FAIL including any unwaived warning. Exit2 = malformed JSON/schema/config/arguments, missing manifest/inventory, unresolved parser/version input, or unreadable/hash-mismatched retained artifact. Exit3 = actual worker execution failure/incomplete attempt. Precedence2 >3 >1 >0; JSON includes every finding irrespective of selected exit. Existing validate_intake.py retains its public exit0/1 contract, mapping any nonzero quality return to1 and preserving typed codes in its findings. No --ignore-quality/--force bypass.

Hard failures cannot be waived: mismatched hash/extractor identity; missing assigned output; disallowed model/effort; overfull batch; forged/unbound receipts; unsatisfied mandatory version reread; unresolved eligible expansion below cap; contradiction without evidence; invalid/recycled claim anchor. Repair and rerun. Warnings can be waived only for short genuinely complete sources, inaccessible figures/explicitly scoped unavailable content, or resolved lexical false positives. A structured skip at wave cap is a visible bounded-closure warning, not a fabricated expansion pass.

waivers[] fields: issue_id, rule_id, entry_id, source_sha256, exact deficit/scope, reason_code, evidence[{path,sha256,locator,expected}], excluded_claim_indices, resolution_predicate, recheck_condition. Unknown/empty “not applicable” reasons fail. The coordinator can file evidence-backed waivers inside the authorized scope; no operator approval is needed for routine resolution. Claims lacking evidence remain excluded. An operator exclusion, when actually present, must point to retained instruction evidence rather than a worker's assertion.

require_stage2_quality() is an importable function in audit_stage2_quality.py. Insert its call at the top level of /mnt/raid0/llm/tmp/dive-20261218/build_stage3.py immediately after BASE/WT definition and BEFORE loading ledger, assigning recommendations, constructing stage3-plan.md, or writing .research-session.json/README. It runs validation from current inputs every invocation; a stale green file is insufficient. Persist quality-report.json with status, policy digest, input digests (manifest, outputs, reports, sidecars, inventory, dispatch receipts, prior snapshots, expansion decisions), warnings/waivers and exit. Bind the plan to this receipt digest. Any later input change invalidates it. Add validate_intake.py --stage2-run <dir> in main(), calling the same implementation; make the stage-specific caller mandatory rather than another optional printed suggestion. The filing validator should also reject a plan referencing a mismatched receipt.

The auditor is read-only except its requested report output. It does not write anchor marks, revise index verdicts, edit historical entries or file handoffs. Existing anchor-mark writer retains custody. Fixing quality does not grant production promotion authority.

### Mechanical acceptance fixtures (required before enabling the gate)

| Fixture | Required result |
|---|---|
| Existing extractor source/identity/output compared before and after independent sidecar addition | exact equality; any change hard FAIL |
| GVR own repo appears with opaque label at40.23%; TableTune own href at49.70%; UMA repo86.65% | all extracted with context, no30% truncation |
| KVCC R-KV/vortex/TriAttention/CacheBlend; FSQ Needle benchmark; Magnitude JSON-LD org | relationship resolution required; none auto-classified as own paper code |
| 1 anchor on1.7MB paper; QiMeng2/35 tables; CASE2/14; MoER2/15 | exit1 depth/claim floor failure |
| 4 full papers+3 required reencounters summarized in18 lines | exit1 batching and summed prose/coverage failures |
| HIGGS/Purified FULL with explicit skipped sections/unchecked results | exit1 false FULL |
| no code while own href present; no latency despite a numeric ms result; no license despite pinned LICENSE | exit1 contradiction unless corrected/evidence-bound resolution |
| no G4-hours with A100 count only | scope_mismatch may resolve to WARN_WITH_WAIVER/exit0; no invented contradiction |
| no speech/non-text workloads against voice/vision inventory | exit1 contradiction |
| CUDA-only/FP4-only/no-code as sole decline; unsupported below-noise assertion | exit1 disposition-evidence failure |
| Watch Your Norms companion maps to surviving P1 mechanism and explicit narrow decline | covered mapping allowed; no forced duplicate task |
| unseen eligible own repo left after Wave1/2/3 | exit1; next-wave assignment or valid skip required |
| Wave4 residual with exact cap record and excluded proof claims | WARN_WITH_WAIVER/exit0; no phantom Wave5 |
| Sonnet/Terra/Haiku/low retry;4-paper assignment | exit1 before launch |
| worker exits nonzero then prints DONE; budget hit with partial JSON | exit3; cannot be hidden by echo |
| missing JSON, hash-mismatched sidecar, unknown table count/inventory | exit2; no zero-filled pass |
| arXivv1->v3 or prior2anchors/>100KB marked not re-read | exit1; unresolved version input exit2 |
| source unanchorable but full retained PDF actually delivered | truthful full read separate from stage1-unverified custody; no numeric proof promotion |
| change an output/waiver/manifest after green receipt, call plan builder directly | revalidation fails before any plan/session write |

These are proposed deterministic regression requirements, not tests claimed to have run. The audit verified current evidence counts, source hashes and output serialization; implementing and running this fixture suite belongs to the repair change.

## Minimal repair sequence and practical limit

Implement sidecar and inventory; centralize auditor/schema; repair fetch completeness/version handling; enforce dispatch/read receipts; hook the plan builder and intake validator; finally replace contradictory skill/contract prose with references to the executable policy. Keep code/comment changes out of machine_anchor's extractor identity surface. Make one policy version govern both launchers and coordinator. Reaudit the flagged entries against the recovered inventories before accepting a new Stage3 plan; do not silently relabel old reports as complete.

No finite size floor or lexical scanner can guarantee every future scientific misinterpretation is caught automatically. The proposed conservative gates catch every observed structural failure class here and require auditable resolution for ambiguous cases; they cannot prove that a delivered chunk was understood, a skip justification is scientifically persuasive, or a code port will be useful. That limit must stay explicit rather than becoming another false verification claim.

Next: intake-pipeline maintainer — implement the sidecar/shared preflight in an authorized writable lane, then rerun the listed Stage2 corrections and acceptance fixtures before rebuilding Stage3.
