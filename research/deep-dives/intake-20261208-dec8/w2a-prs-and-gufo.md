# Wave 2a: PRs, Gufo, Parakeet and research-depth
Date: 2026-12-08 · lane_head: 204d5bb540ca46a5484b8304b159790418ef9de5

1. What decision could change? Which draft-capture contract, numerical optimization, STT checkpoint or intake refinement merits a bounded local probe?
2. What transfers to MI210/Zen5? Weight reuse, explicit feature contracts, contiguous head access and falsifiable evidence; backend timings require fresh measurement.
3. What could overturn the headline? Final PR revisions removing earlier features, nonzero combined KL, missing FlashHead implementation evidence or CPU results diverging from A100 claims.

## Sources and scope
- intake-3734 ← intake-3682 (`discovered_via: expansion`): https://github.com/ggml-org/llama.cpp/pull/33695
- intake-3735 ← intake-3696 (`discovered_via: expansion`): https://github.com/mw00/project-maya/pull/1579
- intake-3736 ← intake-3705 (`discovered_via: expansion`): https://github.com/gufo-org/gufo
- intake-3737 ← intake-3695 (`discovered_via: expansion`): https://huggingface.co/nvidia/parakeet-tdt_ctc-110m
- intake-3738 ← intake-3718 (`discovered_via: expansion`): https://github.com/vtrivedy/skills/blob/main/skills/research-depth/SKILL.md

Only assigned raw extractions and read-only local repository context were inspected. FULL denotes the entire fetched text, not unprovided PR diffs, repository files or checkpoint weights. No benchmark was run.

## Per-source verification

| Claim | Verdict | Exact Locator & Evidence |
|---|---|---|
| intake-3734: The PR originally combines Qwen4-tokenizer draft export with mixed-attention-input capture for the RadixArk drafter. | CONFIRMED | Overview / author, Dec 4; raw_text/intake-3734.txt, chars 2889:3010: “Use the Qwen4 tokenizer during draft export and capture the mixed attention inputs expected by the Qwen4-35B-A3B drafter.” |
| intake-3734: The discussion identifies the trained feature source as a property of the draft, with mean-trained and attention-mix-trained drafts requiring different taps. | CONFIRMED | vmfu comment, Dec 6; raw_text/intake-3734.txt, chars 25794:25874: “which collapse a drafter expects is a property of the draft , not of the target.” |
| intake-3734: An intermediate revision documents dflash.target.feature_source metadata and normalizes post_next_hc_mix and attn_in_next to attn_mix. | CONFIRMED | Outdated docs/speculative.md review hunk, Dec 7; raw_text/intake-3734.txt, chars 41403:41591: “The converter reads ` dflash_config.feature_source ` or the top-level ` feature_source ` from the draft configuration. It writes ` post_next_hc_mix ` and ` attn_in_next ` as ` attn_mix ` .” |
| intake-3734: The latest visible force-push is 197fb06, titled as a layer-capture-only scope change; earlier conversion/metadata hunks are not proof of final-head contents. | CONFIRMED | Final visible branch event, Dec 7; raw_text/intake-3734.txt, chars 49407:49525: “n-belokopytov force-pushed the qwen4-dflash2-from-source branch from d8cc3cf to 197fb06 Compare December 7, 2026 20:23” |
| intake-3735: The author reports double-buffered cp.async, ldmatrix and mma.sync grouped MoE prefill for sm_80+. | CONFIRMED | Summary / Ampere grouped MoE prefill; raw_text/intake-3735.txt, chars 3306:3415: “Double-buffered cp.async , ldmatrix , and mma.sync.aligned.m16n8k16 grouped MoE prefill pipeline for sm_80+ .” |
| intake-3735: Dense prompt GEMM uses an implementation called split-precision FP22; the capture does not define its numerical decomposition. | CONFIRMED | Summary / dense GEMM; raw_text/intake-3735.txt, chars 3943:4094: “512-thread Ampere split-precision FP22 cp.async + ldmatrix + mma.sync tiles with L2 output-block grouping, preserving exact FP22 arithmetic ( KL = 0 ).” |
| intake-3735: Speculative parity work keeps single-token FP32 reductions in Q6_K and HC normalization across verification windows. | CONFIRMED | Commit cb670a1 summary; raw_text/intake-3735.txt, chars 9419:9510: “Keep single-token FP32 reductions in Q6_K and HC normalization across verification windows.” |
| intake-3735: The reported combined 8K result is not globally bit-exact: row0_KL is 1.60e-2 despite 32/32 greedy matches. | CONFIRMED | Verification / combined logits; raw_text/intake-3735.txt, chars 7747:7841: “UD-IQ4_XS 8K: 32/32 greedy match, row0_cos = 0.984539 , row0_KL = 1.60e-2 , all logits finite.” |
| intake-3736: Gufo describes itself as a Strix Halo gfx1151 engine for up to 128 GiB unified memory. | CONFIRMED | README / introduction; raw_text/intake-3736.txt, chars 4236:4401: “Gufo is an open-source inference engine for one machine: AMD Strix Halo, the Ryzen AI MAX+ 395 with its Radeon 8060S ( gfx1151 ) and up to 128 GiB of unified memory.” |
| intake-3736: The README distinguishes MIT engine code from publisher-specific model-weight terms. | CONFIRMED | README / Models; raw_text/intake-3736.txt, chars 5779:5894: “Gufo's own code is MIT; the weights keep their publishers' terms. Extensions add more models without changing Gufo.” |
| intake-3736: The quickstart serves a Qwen3.8 Flash-Next GGUF with DFlash2 speculation. | CONFIRMED | README / Quickstart; raw_text/intake-3736.txt, chars 7165:7259: “--speculative dflash2 --dflash-model /models/flash-next/Qwen3.8-Flash-Next-DFlash2-Q4_K_M.gguf” |
| intake-3736: The README says every model has a quality report comparing it against an independent reference. | CONFIRMED | README / Principles; raw_text/intake-3736.txt, chars 8376:8507: “Every model has a quality report that compares it with an independent reference; an optimization that changes the output isn't one.” |
| intake-3737: The model card states that use of the public released model is covered by CC-BY-4.0. | CONFIRMED | Licence; raw_text/intake-3737.txt, chars 7068:7245: “License to use this model is covered by the CC-BY-4.0 . By downloading the public and release version of the model, you accept the terms and conditions of the CC-BY-4.0 license.” |
| intake-3737: The card attributes joint development to NVIDIA NeMo and Suno.ai and describes a roughly 114M-parameter Hybrid FastConformer TDT-CTC model. | CONFIRMED | Model introduction; raw_text/intake-3737.txt, chars 2406:2565: “This model is jointly developed by NVIDIA NeMo and Suno.ai teams. It is a Large version of Hybrid FastConformer [1] TDT-CTC [2] (around 114M parameters) model.” |
| intake-3737: Training data totals 36K hours, including 27K private English speech hours and 9K public PnC hours. | CONFIRMED | Datasets; raw_text/intake-3737.txt, chars 4786:4987: “The model was trained on 36K hours of English speech collected and prepared by NVIDIA NeMo and Suno teams. The training dataset consists of private subset with 27K hours of English speech plus 9k hours” |
| intake-3737: The card says decoding defaults to TDT with CTC selectable; input is 16000 Hz mono WAV. | CONFIRMED | Transcribing many audio files; raw_text/intake-3737.txt, chars 3775:3885: “By default model uses TDT to transcribe the audio files, to switch decoder to use CTC, use decoding_type='ctc'” |
| intake-3738: Before starting, the skill asks for one idea, the strongest known result and the result that would move the boundary. | CONFIRMED | Before starting; raw_text/intake-3738.txt, chars 2986:3108: “Where is the edge? Name the strongest known result and what nobody has shown yet. What single result would move that edge?” |
| intake-3738: During work, it prioritizes going deeper on the same question and reading to identify where closest work stops. | CONFIRMED | While working; raw_text/intake-3738.txt, chars 3123:3212: “Go one layer deeper before going wider. Every next step should sharpen the same question.” |
| intake-3738: It calls for experiments, bounds or counterexamples and lets negative evidence falsify an idea. | CONFIRMED | While working; raw_text/intake-3738.txt, chars 3414:3551: “Run the experiment, derive the bound, or find the counterexample, and let a negative result falsify the idea instead of rationalizing it.” |
| intake-3738: Reports should lead with new knowledge and evidence and disclose the remaining boundary if the edge was not reached. | CONFIRMED | When reporting; raw_text/intake-3738.txt, chars 3629:3702: “Lead with what is now known that was not before, and the evidence for it.” |
| 3734: Current head still contains the historical converter and metadata implementation. | PARTIAL | Final event 197fb06 scopes to layer capture; metadata docs are marked Outdated and explicitly requested deleted. A current diff is absent. |
| 3735: Long-horizon Q8 KL protocol and rejected optimization history are established. | NOT-FOUND-IN-SOURCE | Verification covers 2K/8K prompts, row0 KL and finite serving windows; Q8 refers to KV. No long-horizon protocol or rejection log. |
| 3735: FP22 is a fully specified format or a native MI210 capability. | NOT-FOUND-IN-SOURCE | Dense GEMM says split-precision FP22 without decomposition, rounding or error specification. |
| 3735: Native MTP rollback correctness follows from mode parity. | PARTIAL | 12 serving cases and 48 verification-window cases are reported; rejected-suffix state restoration algorithm is absent. |
| 3736: Gufo makes FlashHead ROCm code and cluster gathering public. | NOT-FOUND-IN-SOURCE | Entire captured README has no FlashHead/cluster/centroid/gather implementation. Public engine availability does not settle that question. |
| 3737: All training data or a pinned tstt export are public/reproducible. | OVERTURNED | Datasets explicitly include 27K private hours; no checkpoint revision or tstt artifact supplied. |
| 3738: Actual skill body is unavailable as in the parent directory capture. | OVERTURNED | This blob extraction includes Before starting, While working, When reporting and Check before finishing. |
| 3738: The exact six operator proposals can be recovered here. | NOT-FOUND-IN-SOURCE | Neither raw skill nor local d12 supplies original wording; d12 labels its six proposals candidate mappings. |

## Revision-aware findings

**intake-3734 / comparison with #33879.** The original target-type rule picks attention mix for Qwen4-35B-A3B DFlash2. vmfu objects because draft training selects the tap: mean-trained Flash-Next and an announced mean-trained Qwen4 draft differ from RadixArk. The quoted #33879 proposal uses draft GGUF metadata plus an override and an approximately two-second teacher-forced startup selector. Intermediate #33695 revision f83b812 adopts declared feature source, with historical docs aliasing `post_next_hc_mix`/`attn_in_next` to `attn_mix` and retaining the Radix target-type fallback when absent. These are evolving alternatives, not permanently disjoint designs. After maintainer scope objections, the branch is force-pushed to 197fb06 titled “keep the DFlash2 change scoped to layer capture”; without that diff, metadata and conversion survival are unverified. Separate target/MTP exports from drafter conversion: 440318f fixed one tokenizer path but broke native target vocabulary export; later shared-BPE handling is reported to repair both. Retain independent conversion gates.

**intake-3735.** Component KL=0 and within-candidate mode parity coexist with combined nonzero main-versus-candidate KL. The 8K row0 KL=1.60e-2 and 32/32 greedy match cannot establish long-horizon distribution preservation. No rejected-change history or FP22 arithmetic definition appears. Native MTP rollback must be tested with forced rejected suffixes and comparison to clean replay, rather than inferred from the finite SHA-logit tests. The merged revision is a0753e0; HIP toolchains were unavailable.

**intake-3736.** A public MIT gfx1151 runtime is confirmed; a public FlashHead implementation remains unresolved. The capture contains no cluster dimensions, packing, centroid layout, row-ID map, gather strategy or ROCm dispatch to extract. A missing README mention is not a technical rejection or evidence the code does not exist.

**intake-3737.** CC-BY-4.0 is a model-card statement for the released checkpoint, jointly developed by NVIDIA NeMo and Suno. The 36K-hour corpus includes 27K private hours. Pin revision, exact weights, exporter and attribution before evaluating a tstt derivative; no immutable export was examined. A100 RTFx is not CPU evidence.

## Hardware & Local Codebase Grounding

**Read-only local anchors.** llama.cpp HEAD `32a68f07aa52a7ece99bcccd365119071bb7feea` (`32a68f0`): `src/models/qwen4exp.cpp:362` exports the HC mean in-loop, `:419` exports the final-layer mean; `common/speculative.cpp:1680` validates layer IDs and `:1688` requests the existing boolean layer capture. These establish the current mean path and final-layer boundary. The root lane `204d5bb` local d01 dive supplies secondary #33879 analysis; it is not substituted for an authorized raw PR capture. `scripts/coordination/churn/filing.py:6` @ lane `204d5bb` describes single-winner atomic filing, relevant to retaining evidence-to-action ownership.

| Source | MI210 gfx90a / CDNA2 | Zen5 EPYC 9655 |
|---|---|---|
| 3734 | Wave64, 64 KB LDS, 64 GB HBM2e: export the existing mixed tensor; check whether output marking blocks HC fusion, GPU-resident injection and added copy bytes. No native FP8/FP4 is assumed. | AVX-512 VNNI/BF16: selecting the correct feature contract transfers directly; avoiding an extra HC mean reduction is secondary to acceptance. Preserve NPS4 placement and baseline target. |
| 3735 | Rebuild Ampere cp.async/ldmatrix/mma staging as wave64 cooperative loads and gfx90a MFMA. Budget double buffers, quant LUTs and accumulator registers under 64 KB LDS; begin one tile/format at a time. Header-only absmax bounds and paired verify-column weight reuse are portable ideas, not a mechanical instruction translation. | Use contiguous quant blocks, AVX-512 unpack/VNNI/BF16 only where the numerical contract permits, and two independent FP32 accumulator chains sharing decoded weight rows. Bound register pressure; batch-1 decode remains bandwidth-bound at 96T/192T and NPS4. |
| 3736 | Once code exists, compare centroid scoring plus cluster-contiguous gathered rows against random HBM gathers; account for ID remapping, duplicate/padded rows and wave64 access. Discrete 64 GB HBM differs from gfx1151 128 GiB UMA. | Prefer cluster-contiguous weight storage and an explicit token map for AVX-512 streams; compare duplicate-head memory and gather/cache cost against full-head bytes. All are proposed designs, not Gufo-extracted layouts. |
| 3737 | Encoder BF16/FP16 batching may map to MFMA; include TDT host/device synchronization, convolution and decoder latency. No FP8/FP4 dependency or speed claim. | Prioritize 114M encoder footprint, AVX-512 BF16 where correct, int8 VNNI only after WER checks, and explicit TDT versus CTC decoder cost. Use fixed 16 kHz mono inputs and NPS4 placement. |
| 3738 | Workflow improvement only: require draft/GPU evidence with residency sampled during a run; no kernel speedup follows from a research skill. | Workflow improvement only: baseline/error checks and bounded trials precede long CPU runs; record thread/placement effects without inferring results. |

## Six refinement mappings for /research-intake

The exact operator wording is not supplied. The following maps the six explicitly provisional categories in local d12; it does not claim to reconstruct six operator decisions.

| Candidate refinement | Actual skill support | Concrete intake mapping |
|---|---|---|
| 1. Three framing questions | Direct: one idea, strongest known result, single boundary-moving result. | Preserve required decision/transfer/falsifier questions and name the closest baseline in each dive. |
| 2. Claim-to-source verification | Indirect: state known facts and avoid shaky baselines; no quote/locator schema. | Keep exact anchors and per-claim corrections as a local extension; do not attribute that schema to the skill. |
| 3. Depth and scope control | Direct: go deeper before wider; every step sharpens the same question; park tangents. | One falsifiable question per expansion; park surfaced sources with a bearing entry and stop once the question is answered. |
| 4. Adversarial review | Direct for negative evidence/counterexamples; no mandated second reviewer. | Identify an overturning case and test it before a broad sweep; label absence of source evidence explicitly. |
| 5. Local implementation grounding | Indirect: strongest baseline and where closest work stops; hardware/code requirements absent. | Keep file:line@SHA and MI210/Zen5 screens as EPYC additions; use them to specify the actual implementation gap. |
| 6. Actionable conversion | Partial: run experiment/derive bound/find counterexample and report new evidence; no task owner/budget schema. | Translate each question into a bounded probe with owner, baseline and stop rule; retain the actionable ledger even when shortening prose. |

## Bounded probe gates

These are proposals, not executed results or changes to measurement policy. Reuse valid baseline evidence first. For capture selection, use fixed target/draft artifacts, same prompts and depth, paired mean/mix order and plain/MTP controls; require unchanged mean-trained output and defined final-layer behavior before timing. Stop if the tensor contract is wrong or acceptance does not improve enough to cover capture overhead.

For Maya-derived work, first verify quant-unpack/component bit-exactness on a small fixture, then target tests and forced-rejection rollback; only then time the same shapes. Recover FP22 arithmetic before reproducing it. A long-horizon numerical probe should use identical teacher-forced tokens, named teacher/candidate artifacts, checkpoint rows at increasing context, KL direction and greedy agreement, repeatable controls and saved incremental outputs; define tolerances from a valid baseline before running, rather than inventing a long-horizon protocol from this PR.

For Gufo/FlashHead, the cheap gate is actual source provenance followed by full-head token containment on saved draft hidden states; stop if containment or gather cost erases the bytes saved. Keep the verify head exact. For Parakeet, use a small clean/noisy/long-clip correctness set against NeMo before latency trials, then paired repeated clips until uncertainty resolves the CPU latency question; preserve transcripts and report audio duration, thread count, placement, batch, n, WER normalization and end-to-end RTF. No performance number here is a local measurement.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-W2A-1 | intake-3734 | INF-50 (intake routing; proposed, not filed) | probe: Prepare per-draft mean/mix selection, final-layer bounds and target/MTP/draft converter parity; reacquire final diff before porting. | MI210 + Zen5 |
| A-W2A-2 | intake-3735 | INF-50 (intake routing; proposed, not filed) | probe: Port one quant-weight staging/paired-column idea; gate component bitwise output and rejected-suffix replay before timings. | MI210 MFMA + Zen5 AVX-512 |
| A-W2A-3 | intake-3735 | INF-50 (intake routing; proposed, not filed) | probe: Recover exact FP22 decomposition and define long-horizon fixed-token KL checkpoints with repeatable and rollback controls. | MI210 + Zen5 |
| A-W2A-4 | intake-3736 | INF-50 (intake routing; proposed, not filed) | probe: Obtain pinned Gufo FlashHead source evidence; prototype cluster-contiguous versus gather layout only after resolving code provenance. | MI210 wave64 + Zen5 AVX-512 |
| A-W2A-5 | intake-3737 | INF-50 (intake routing; proposed, not filed) | probe: Pin Parakeet checkpoint/export provenance; compare TDT/CTC parity, WER and CPU latency on fixed clips before GPU batching. | Zen5 first; MI210 second |
| A-W2A-6 | intake-3738 | INF-50 (intake routing; proposed, not filed) | probe: Pilot explicit question, boundary, counterexample and result-first evidence with six provisional refinement mappings. | MI210 + Zen5 research workflow |

No handoff was edited; ledger rows are proposed intake work for the owning session to apply.

## Dive-Surfaced Sources

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://gist.github.com/mercant1982/7c30f0463acb8d1f8ee95e95a76814a7 | intake-3734 | Exact paired mean/mix requests, counters and order controls. | ingest-and-dive |
| https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2 | intake-3734 | Pinned draft configuration feature_source and target layer semantics. | ingest-and-dive |
| https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF | intake-3734 | Matching target metadata and conversion provenance. | ingest-and-dive |
| https://arxiv.org/abs/2305.05084 | intake-3737 | Encoder architecture and efficient attention details for CPU/GPU exports. | ingest-and-dive |
| https://arxiv.org/abs/2304.06795 | intake-3737 | TDT duration decoder semantics for tstt parity. | ingest-and-dive |

Only literal source URLs and observed arXiv identifiers are listed. #33879 is discussed above as a PR reference, not fabricated as a literal observed URL. No Gufo FlashHead code URL appears in the supplied capture.

Artifact audit: clean
