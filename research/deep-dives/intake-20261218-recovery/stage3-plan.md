# Stage-3 recovery filing — 2026-12-18

Approved scope: 21 recovery entries, monitor/cross-reference pointers and Quest G7 correction; zero new tasks, zero Colab G4-h.

## Grounding and scope

Source-first scan covers the 21 verified worker records and the eight existing owner handoffs at 5be34650a. CPU and MI210 execution paths remain under their existing gates. Seven Stage-2 workers are retained from the quality receipt; this filing uses one haiku low claim re-audit and no new depth workers. No exhaustive corpus-coverage claim is made.

Version-2 coverage accepts empty actionable additions, but a recommendation mapping requires a nonempty table and matching ledger; this plan retains 21 monitor recommendations with zero proposed checkbox tasks.

## Monitor packets

| Packet | Source | Owner | Disposition |
|---|---|---|---|
| M1 | Ocyroe: Learning and Verifying Draft Trees | handoffs/active/speculative-decoding.md | monitor |
| M2 | Ocyroe Hugging Face checkpoint collection | handoffs/active/speculative-decoding.md | monitor |
| M3 | LuckySpec: CoPrune and DriftGuard | handoffs/active/speculative-decoding.md | monitor |
| M4 | GVR Top-K Supplementary Materials | handoffs/active/long-context-program.md | monitor |
| M5 | TensorRT-LLM PR 12385: Temporally-Correlated Heuristic-guided Indexer TopK | handoffs/active/long-context-program.md | monitor |
| M6 | Quest: Query-Aware Sparsity for Efficient Long-Context LLM Inference | handoffs/active/long-context-program.md | monitor |
| M7 | AlphaQ: FARMS spectral MoE bit allocation | handoffs/active/quantization-and-low-bit.md | monitor |
| M8 | Rev-gen1 collection: decision models and GGUF/MLX variants | handoffs/active/routing-program.md | monitor |
| M9 | FTQ CUDA decoder: warp mapping, LUT fusion and HIP port boundary | handoffs/active/quantization-and-low-bit.md | monitor |
| M10 | LeJEPA: Lean Joint-Embedding Predictive Architecture (SIGReg reference implementation) | handoffs/active/memory-program.md | monitor |
| M11 | Platonic Reasoning: Open-World Multimodal Reasoning Without Training on Paired Data | handoffs/active/memory-program.md | monitor |
| M12 | Proving and Improving the Platonic Representation Hypothesis with JEPAs (prh-proof) | handoffs/active/memory-program.md | monitor |
| M13 | LeWorldModel: Stable End-to-End JEPA from Pixels (code) | handoffs/active/speech-and-multimodal.md | knowledge_only |
| M14 | Short Hops, Long Plans: Training-Free Long-Horizon Planning with JEPA World Models (code) | handoffs/active/routing-program.md | monitor |
| M15 | Counterfactual World Models: JEPAs That Reason About What If (code) | handoffs/active/colab-training-program.md | monitor |
| M16 | LeJEPA Features Are Not Isotropic, and Should Not Be | handoffs/active/memory-program.md | monitor |
| M17 | Shared Geometry As A Rosetta Stone:Cross-Modal Alignment Without Paired Data | handoffs/active/memory-program.md | monitor |
| M18 | 🌀 Implicit Neural Tokenizers (INTs) | handoffs/active/model-evaluation-queue.md | monitor |
| M19 | Platonic captioner: photographs (galilai-group/platonic-captioner-photo) | handoffs/active/speech-and-multimodal.md | knowledge_only |
| M20 | Platonic search: photographs from words (galilai-group/platonic-search-photo) | handoffs/active/speech-and-multimodal.md | monitor |
| M21 | Platonic Views of Wikipedia (10M sentences) (datasets/galilai-group/platonic-views-wikipedia-10m) | handoffs/active/speech-and-multimodal.md | knowledge_only |

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| R01 | intake-4279 | Retain intake-4279 as monitor and cross-reference its existing consumer. | M1 |
| R02 | intake-4280 | Retain intake-4280 as monitor and cross-reference its existing consumer. | M2 |
| R03 | intake-4281 | Retain intake-4281 as monitor and cross-reference its existing consumer. | M3 |
| R04 | intake-4282 | Retain intake-4282 as monitor and cross-reference its existing consumer. | M4 |
| R05 | intake-4283 | Retain intake-4283 as monitor and cross-reference its existing consumer. | M5 |
| R06 | intake-4284 | Retain intake-4284 as monitor and cross-reference its existing consumer. | M6 |
| R07 | intake-4285 | Retain intake-4285 as monitor and cross-reference its existing consumer. | M7 |
| R08 | intake-4286 | Retain intake-4286 as monitor and cross-reference its existing consumer. | M8 |
| R09 | intake-4287 | Retain intake-4287 as monitor and cross-reference its existing consumer. | M9 |
| R10 | intake-4288 | Retain intake-4288 as monitor and cross-reference its existing consumer. | M10 |
| R11 | intake-4289 | Retain intake-4289 as monitor and cross-reference its existing consumer. | M11 |
| R12 | intake-4290 | Retain intake-4290 as monitor and cross-reference its existing consumer. | M12 |
| R13 | intake-4291 | Retain intake-4291 as knowledge_only and cross-reference its existing consumer. | M13 |
| R14 | intake-4292 | Retain intake-4292 as monitor and cross-reference its existing consumer. | M14 |
| R15 | intake-4293 | Retain intake-4293 as monitor and cross-reference its existing consumer. | M15 |
| R16 | intake-4294 | Retain intake-4294 as monitor and cross-reference its existing consumer. | M16 |
| R17 | intake-4295 | Retain intake-4295 as monitor and cross-reference its existing consumer. | M17 |
| R18 | intake-4296 | Retain intake-4296 as monitor and cross-reference its existing consumer. | M18 |
| R19 | intake-4297 | Retain intake-4297 as knowledge_only and cross-reference its existing consumer. | M19 |
| R20 | intake-4298 | Retain intake-4298 as monitor and cross-reference its existing consumer. | M20 |
| R21 | intake-4299 | Retain intake-4299 as knowledge_only and cross-reference its existing consumer. | M21 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-4279",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: Apache-2.0; third-party notices apply.",
        "Verified recovery finding: Ocyroe combines full-trajectory dual-head soft distillation with prefix-suffix decomposed tree verification.",
        "Retain as monitor under the existing speculative-decoding consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4280",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: Collection does not specify checkpoint licenses; inspect individual model cards.",
        "Verified recovery finding: The collection describes draft-tree speculative checkpoints for Qwen3-4B, Qwen3-8B, and Qwen3-14B.",
        "Retain as monitor under the existing speculative-decoding consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4281",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: Apache-2.0 declared for code (retained LICENSE has wording variants); CC-BY-4.0 manuscript.",
        "Verified recovery finding: CoPrune exact matching uses the pruned window verifier rather than the unpruned target distribution.",
        "Retain as monitor under the existing speculative-decoding consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4282",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: Apache-2.0.",
        "Verified recovery finding: The supplementary workflow decomposes selection into Guess, Verify, Collect, and Refine phases.",
        "Retain as monitor under the existing long-context-program consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4283",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: Apache-2.0 (new kernel source headers and integration-test SPDX in supplied diff).",
        "Verified recovery finding: The PR describes adaptive threshold search with a 2048-bin parallel histogram.",
        "Retain as monitor under the existing long-context-program consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4284",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: MIT.",
        "Verified recovery finding: Quest estimates query-dependent page criticality from minimum and maximum key values.",
        "Retain as monitor under the existing long-context-program consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4285",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: NO LICENSE file in repo (assigned finding); fetched README and metadata provide no reuse grant; clean-room pattern route only.",
        "Verified recovery finding: AlphaQ obtains expert-importance signals from weight spectra using heavy-tailed self-regularization.",
        "Retain as monitor under the existing quantization-and-low-bit consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4286",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: Unresolved at collection scope; inspect individual model-card licenses and derivative provenance.",
        "Verified recovery finding: Rev-gen1 is described as returning order-independent probabilities for binary, ordinal and nominal decisions.",
        "Retain as monitor under the existing routing-program consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4287",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: AGPL-3.0-only; additional attribution term references NOTICE; separate commercial terms unresolved in supplied packet.",
        "Verified recovery finding: The decoder explicitly computes logical warp and lane with a shift by 5 and mask 31.",
        "Retain as monitor under the existing quantization-and-low-bit consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4288",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: CC-BY-NC-4.0 (LICENSE file at HEAD); conflicts with any MIT label recorded elsewhere.",
        "Verified recovery finding: LeJEPA introduces SIGReg, an objective that constrains learned embeddings to an isotropic Gaussian distribution to minimise downstream prediction risk.",
        "Retain as monitor under the existing memory-program consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4289",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: MIT (code); models/datasets per release/cards.",
        "Verified recovery finding: A Platonic JEPA trained on text alone is aligned with a frozen modality encoder by a single linear map whose output feeds a text decoder or generalist reasoner.",
        "Retain as monitor under the existing memory-program consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4290",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: MIT.",
        "Verified recovery finding: Two separately trained JEPA encoders learn the same embedding up to one rotation when positives are two observations of the same world state.",
        "Retain as monitor under the existing memory-program consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4291",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: MIT (LICENSE file, copyright 2026 Lucas Maes).",
        "Verified recovery finding: LeWM trains end-to-end from raw pixels with only two loss terms: a next-embedding prediction loss and a Gaussian-latent regularizer.",
        "Retain as knowledge_only under the existing speech-and-multimodal consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4292",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: MIT (LICENSE file, copyright 2026 Tal Oved, Lior Wolf).",
        "Verified recovery finding: On PushT, hop planning raises HamJEPA success at 50 steps from 29% to 70% and at 75 steps from 15% to 63%.",
        "Retain as monitor under the existing routing-program consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4293",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: MIT code (LICENSE file, copyright 2026 Randall Balestriero) except THIRD_PARTY_NOTICES files; MAE-B weights CC-BY-NC 4.0; DINOv3-B gated.",
        "Verified recovery finding: The counterfactual latent for an alternative action is z_cf(a') = z_next + mu(z, a') - mu(z, a), using only the factual world model.",
        "Retain as monitor under the existing colab-training-program consumer; this filing adds cross-references only, no new task or compute allocation.",
        "Retained repository LICENSE is MIT for code, except third-party files; MAE-B weights have separate CC-BY-NC 4.0 terms."
      ]
    },
    {
      "id": "intake-4294",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: CC-BY-4.0.",
        "Verified recovery finding: At dimension 64 and batch 256, SIGReg accepts all rank-48 alternatives and 90% of rank-32 alternatives.",
        "Retain as monitor under the existing memory-program consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4295",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: CC-BY-4.0.",
        "Verified recovery finding: GeoWarP recovers coarse correspondence using unpaired embeddings without class labels or shared reference anchors.",
        "Retain as monitor under the existing memory-program consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4296",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: Apache-2.0.",
        "Verified recovery finding: A byte-prefix BFS reconstructs a finite vocabulary, contextual segmentation scores, and predicted normalizer.",
        "Retain as monitor under the existing model-evaluation-queue consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4297",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: Apache-2.0 (decoder, Qwen2.5-7B fine-tune); MIT (rotation, text JEPA, corpus embeddings); anchors under DINOv2 Apache-2.0 and DINOv3 License (fetched separately); decoder training text includes Flickr30k non-commercial-research captions.",
        "Verified recovery finding: Decoder is a fine-tuned Qwen2.5-7B with 7.62B parameters in bf16, conditioned by a 131M-parameter soft-prompt MLP (768 -> 3584 -> 10 x 3584).",
        "Retain as knowledge_only under the existing speech-and-multimodal consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4298",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: MIT (text JEPAs, maps, corpus directions, code); anchors DINOv2 Apache-2.0 and DINOv3 License (copied as LICENSE-DINOv3.md, governs map use).",
        "Verified recovery finding: The query side uses three BERT text JEPAs trained on text only.",
        "Retain as monitor under the existing speech-and-multimodal consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    },
    {
      "id": "intake-4299",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "License boundary: CC BY-SA 4.0 (Wikipedia sentences, share-alike propagates to derivatives); generator Qwen2.5-7B-Instruct Apache-2.0.",
        "Verified recovery finding: The dataset holds 10,000,000 English Wikipedia sentences, each with two imagined photograph descriptions.",
        "Retain as knowledge_only under the existing speech-and-multimodal consumer; this filing adds cross-references only, no new task or compute allocation."
      ]
    }
  ],
  "opportunity_reviews": {
    "M1": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/speculative-decoding.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4279 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "Promising target-trained verification and draft-training pattern; establish ROCm exactness and target feature contracts before performance claims."
    },
    "M2": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/speculative-decoding.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4280 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "Four Qwen3 model artifacts are inventoried, not proven drop-in drafts for Qwen4 or DS41F."
    },
    "M3": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/speculative-decoding.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4281 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "Useful MoE traffic and probe mechanisms with explicit approximation semantics; matched quality and completion time govern adoption."
    },
    "M4": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/long-context-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4282 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "Reuse profiling, input freezing, and paired replay design in the existing GVR task; the README supplies workflow evidence rather than MI210 performance."
    },
    "M5": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/long-context-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4283 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "Port pass-elimination and layout principles with exact recovery, wave64 collectives, and the current consumer baseline; upstream tests and B200 microbenchmarks do not establish bit-exact MI210 gains."
    },
    "M6": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/long-context-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4284 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "Retain Quest as a matched-budget offline baseline; correct the obsolete GQA-gap claim and require full channel-level capture evidence before scoring its consumer impact."
    },
    "M7": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4285 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "Prioritize an independent offline FARMS allocation probe at equal realized storage; source reuse requires an explicit grant."
    },
    "M8": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/routing-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4286 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "Fetch nano and nano-GGUF plus micro-lite details, then evaluate isolated decision probabilities and permutation stability before routing integration."
    },
    "M9": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4287 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "Use this detailed source map to scope an experimental gfx90a port with preserved logical warp semantics and numeric invariants; fetch helper/NOTICE evidence before component reuse."
    },
    "M10": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/memory-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4288 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "Reimplement the sliced Epps-Pulley statistic (17 points, 1024 slices) as a CPU-side MemRL embedding-geometry diagnostic for J1; treat the repo as CC-BY-NC reference and adapt from the published math rather than vendoring."
    },
    "M11": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/memory-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4289 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "The one-linear-map-on-few-pairs bridge is the transferable mechanism for J2 embedding-upgrade continuity; the reasoner pattern is a monitor item for non-text seams."
    },
    "M12": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/memory-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4290 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "prh-proof supplies MIT-licensed, CPU-testable rotation alignment and Davis-Kahan geometry code that maps directly onto J2 (migrate-by-rotation screen) and J1 (subspace-angle drift alongside SIGReg isotropy)."
    },
    "M13": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4291 as knowledge_only and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "LeWM is a clean, MIT, ~15M-param pixel JEPA whose value to us is as the substrate for rec-14 and as reference knowledge; hyperparameter values must be diffed against the paper via config YAMLs in a later fetch."
    },
    "M14": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/routing-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4292 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "Adopt the saturation diagnostic pattern for J5 (largest-cell occupancy gate on routing embeddings); the planner code itself does not transfer."
    },
    "M15": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/colab-training-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4293 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "The two-call residual-transfer rule is a cheap, zero-training counterfactual estimator worth trialling on routing logs, valid only under an additive action-invariant disturbance assumption."
    },
    "M16": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/memory-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4294 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "SIGReg alone is an insufficient finite-batch isotropy certificate; adopt independent falsification controls and retain PolarReg training, confidence, and paired-transfer mechanisms as concrete local probe candidates."
    },
    "M17": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/memory-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4295 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "Unpaired geometry can bridge compatible encoders coarsely, but paired validation, strong identity baselines, and exact-event controls remain necessary before using a map for memory or action grounding."
    },
    "M18": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/model-evaluation-queue.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4296 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "INT learns tokenizers neurally but serves a materialized static vocabulary with cached contextual Viterbi; investigate reconstruction fidelity and matching embedding contracts before adapting a live model."
    },
    "M19": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4297 as knowledge_only and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "A well-documented proof that a 768-d text JEPA (BERT-base class) plus one rotation can caption photos, but the deployable artifact is a 7.62B decoder plus about 33 GB of DINO encoders scoring CIDEr 93.0 against 130+ for paired VLMs; keep the rotation and consensus patterns as knowledge, request zero G4-hours."
    },
    "M20": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4298 as monitor and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "The actionable pattern from the Platonic set is the CSLS hubness-corrected, z-score-fused scoring rule, a cheap CPU-side rerank worth an offline A/B on our EmbeddingGemma-2/CLIP retrieval; the DINO+JEPA engine itself is research-grade."
    },
    "M21": {
      "project_objective": "Preserve verified recovery evidence for existing CPU and MI210 consumers.",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "gap": "Primary-source companion evidence and corrected claim scope were missing from the intake index.",
      "operational_change": "Retain intake-4299 as knowledge_only and cross-reference its existing consumer.",
      "benefit_direction": "Improve provenance and interpretation; no measured throughput or quality improvement asserted.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Cross-reference filing now; CPU/MI210 probes and any training require their existing task gates.",
      "closure_basis": "A clean, well-documented 4.34 GB CC BY-SA corpus of 10M Wikipedia sentences with two LLM-imagined photo views each; reference material for J2/J3/J4, with a small sample possibly useful as a CSLS hub corpus or text probe set."
    }
  },
  "actionable_additions": [
    {
      "ledger_id": "R01",
      "source": "intake-4279",
      "action": "Retain intake-4279 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "R02",
      "source": "intake-4280",
      "action": "Retain intake-4280 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "R03",
      "source": "intake-4281",
      "action": "Retain intake-4281 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "R04",
      "source": "intake-4282",
      "action": "Retain intake-4282 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "R05",
      "source": "intake-4283",
      "action": "Retain intake-4283 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "R06",
      "source": "intake-4284",
      "action": "Retain intake-4284 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M6"
    },
    {
      "ledger_id": "R07",
      "source": "intake-4285",
      "action": "Retain intake-4285 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M7"
    },
    {
      "ledger_id": "R08",
      "source": "intake-4286",
      "action": "Retain intake-4286 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M8"
    },
    {
      "ledger_id": "R09",
      "source": "intake-4287",
      "action": "Retain intake-4287 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M9"
    },
    {
      "ledger_id": "R10",
      "source": "intake-4288",
      "action": "Retain intake-4288 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M10"
    },
    {
      "ledger_id": "R11",
      "source": "intake-4289",
      "action": "Retain intake-4289 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M11"
    },
    {
      "ledger_id": "R12",
      "source": "intake-4290",
      "action": "Retain intake-4290 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M12"
    },
    {
      "ledger_id": "R13",
      "source": "intake-4291",
      "action": "Retain intake-4291 as knowledge_only and cross-reference its existing consumer.",
      "terminal_mapping": "M13"
    },
    {
      "ledger_id": "R14",
      "source": "intake-4292",
      "action": "Retain intake-4292 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M14"
    },
    {
      "ledger_id": "R15",
      "source": "intake-4293",
      "action": "Retain intake-4293 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M15"
    },
    {
      "ledger_id": "R16",
      "source": "intake-4294",
      "action": "Retain intake-4294 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M16"
    },
    {
      "ledger_id": "R17",
      "source": "intake-4295",
      "action": "Retain intake-4295 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M17"
    },
    {
      "ledger_id": "R18",
      "source": "intake-4296",
      "action": "Retain intake-4296 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M18"
    },
    {
      "ledger_id": "R19",
      "source": "intake-4297",
      "action": "Retain intake-4297 as knowledge_only and cross-reference its existing consumer.",
      "terminal_mapping": "M19"
    },
    {
      "ledger_id": "R20",
      "source": "intake-4298",
      "action": "Retain intake-4298 as monitor and cross-reference its existing consumer.",
      "terminal_mapping": "M20"
    },
    {
      "ledger_id": "R21",
      "source": "intake-4299",
      "action": "Retain intake-4299 as knowledge_only and cross-reference its existing consumer.",
      "terminal_mapping": "M21"
    }
  ],
  "steering_reconciliation": [],
  "opportunity_scan": [
    {
      "scan_id": "S01",
      "source_ref": "intake-4279",
      "implementation_ref": "handoffs/active/speculative-decoding.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "Ocyroe combines full-trajectory dual-head soft distillation with prefix-suffix decomposed tree verification.",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Retain intake-4279 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R01"
      ],
      "basis": "Promising target-trained verification and draft-training pattern; establish ROCm exactness and target feature contracts before performance claims."
    },
    {
      "scan_id": "S02",
      "source_ref": "intake-4280",
      "implementation_ref": "handoffs/active/speculative-decoding.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "The collection describes draft-tree speculative checkpoints for Qwen3-4B, Qwen3-8B, and Qwen3-14B.",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Retain intake-4280 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R02"
      ],
      "basis": "Four Qwen3 model artifacts are inventoried, not proven drop-in drafts for Qwen4 or DS41F."
    },
    {
      "scan_id": "S03",
      "source_ref": "intake-4281",
      "implementation_ref": "handoffs/active/speculative-decoding.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "CoPrune exact matching uses the pruned window verifier rather than the unpruned target distribution.",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Retain intake-4281 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R03"
      ],
      "basis": "Useful MoE traffic and probe mechanisms with explicit approximation semantics; matched quality and completion time govern adoption."
    },
    {
      "scan_id": "S04",
      "source_ref": "intake-4282",
      "implementation_ref": "handoffs/active/long-context-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "The supplementary workflow decomposes selection into Guess, Verify, Collect, and Refine phases.",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Retain intake-4282 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R04"
      ],
      "basis": "Reuse profiling, input freezing, and paired replay design in the existing GVR task; the README supplies workflow evidence rather than MI210 performance."
    },
    {
      "scan_id": "S05",
      "source_ref": "intake-4283",
      "implementation_ref": "handoffs/active/long-context-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "The PR describes adaptive threshold search with a 2048-bin parallel histogram.",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Retain intake-4283 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R05"
      ],
      "basis": "Port pass-elimination and layout principles with exact recovery, wave64 collectives, and the current consumer baseline; upstream tests and B200 microbenchmarks do not establish bit-exact MI210 gains."
    },
    {
      "scan_id": "S06",
      "source_ref": "intake-4284",
      "implementation_ref": "handoffs/active/long-context-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "Quest estimates query-dependent page criticality from minimum and maximum key values.",
      "consumer": "handoffs/active/long-context-program.md",
      "application": "Retain intake-4284 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R06"
      ],
      "basis": "Retain Quest as a matched-budget offline baseline; correct the obsolete GQA-gap claim and require full channel-level capture evidence before scoring its consumer impact."
    },
    {
      "scan_id": "S07",
      "source_ref": "intake-4285",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "AlphaQ obtains expert-importance signals from weight spectra using heavy-tailed self-regularization.",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Retain intake-4285 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R07"
      ],
      "basis": "Prioritize an independent offline FARMS allocation probe at equal realized storage; source reuse requires an explicit grant."
    },
    {
      "scan_id": "S08",
      "source_ref": "intake-4286",
      "implementation_ref": "handoffs/active/routing-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "Rev-gen1 is described as returning order-independent probabilities for binary, ordinal and nominal decisions.",
      "consumer": "handoffs/active/routing-program.md",
      "application": "Retain intake-4286 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R08"
      ],
      "basis": "Fetch nano and nano-GGUF plus micro-lite details, then evaluate isolated decision probabilities and permutation stability before routing integration."
    },
    {
      "scan_id": "S09",
      "source_ref": "intake-4287",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "The decoder explicitly computes logical warp and lane with a shift by 5 and mask 31.",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Retain intake-4287 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R09"
      ],
      "basis": "Use this detailed source map to scope an experimental gfx90a port with preserved logical warp semantics and numeric invariants; fetch helper/NOTICE evidence before component reuse."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-4288",
      "implementation_ref": "handoffs/active/memory-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "LeJEPA introduces SIGReg, an objective that constrains learned embeddings to an isotropic Gaussian distribution to minimise downstream prediction risk.",
      "consumer": "handoffs/active/memory-program.md",
      "application": "Retain intake-4288 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R10"
      ],
      "basis": "Reimplement the sliced Epps-Pulley statistic (17 points, 1024 slices) as a CPU-side MemRL embedding-geometry diagnostic for J1; treat the repo as CC-BY-NC reference and adapt from the published math rather than vendoring."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-4289",
      "implementation_ref": "handoffs/active/memory-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "A Platonic JEPA trained on text alone is aligned with a frozen modality encoder by a single linear map whose output feeds a text decoder or generalist reasoner.",
      "consumer": "handoffs/active/memory-program.md",
      "application": "Retain intake-4289 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R11"
      ],
      "basis": "The one-linear-map-on-few-pairs bridge is the transferable mechanism for J2 embedding-upgrade continuity; the reasoner pattern is a monitor item for non-text seams."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-4290",
      "implementation_ref": "handoffs/active/memory-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "Two separately trained JEPA encoders learn the same embedding up to one rotation when positives are two observations of the same world state.",
      "consumer": "handoffs/active/memory-program.md",
      "application": "Retain intake-4290 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R12"
      ],
      "basis": "prh-proof supplies MIT-licensed, CPU-testable rotation alignment and Davis-Kahan geometry code that maps directly onto J2 (migrate-by-rotation screen) and J1 (subspace-angle drift alongside SIGReg isotropy)."
    },
    {
      "scan_id": "S13",
      "source_ref": "intake-4291",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "LeWM trains end-to-end from raw pixels with only two loss terms: a next-embedding prediction loss and a Gaussian-latent regularizer.",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "Retain intake-4291 as knowledge_only and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R13"
      ],
      "basis": "LeWM is a clean, MIT, ~15M-param pixel JEPA whose value to us is as the substrate for rec-14 and as reference knowledge; hyperparameter values must be diffed against the paper via config YAMLs in a later fetch."
    },
    {
      "scan_id": "S14",
      "source_ref": "intake-4292",
      "implementation_ref": "handoffs/active/routing-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "On PushT, hop planning raises HamJEPA success at 50 steps from 29% to 70% and at 75 steps from 15% to 63%.",
      "consumer": "handoffs/active/routing-program.md",
      "application": "Retain intake-4292 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R14"
      ],
      "basis": "Adopt the saturation diagnostic pattern for J5 (largest-cell occupancy gate on routing embeddings); the planner code itself does not transfer."
    },
    {
      "scan_id": "S15",
      "source_ref": "intake-4293",
      "implementation_ref": "handoffs/active/colab-training-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "The counterfactual latent for an alternative action is z_cf(a') = z_next + mu(z, a') - mu(z, a), using only the factual world model.",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "Retain intake-4293 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R15"
      ],
      "basis": "The two-call residual-transfer rule is a cheap, zero-training counterfactual estimator worth trialling on routing logs, valid only under an additive action-invariant disturbance assumption."
    },
    {
      "scan_id": "S16",
      "source_ref": "intake-4294",
      "implementation_ref": "handoffs/active/memory-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "At dimension 64 and batch 256, SIGReg accepts all rank-48 alternatives and 90% of rank-32 alternatives.",
      "consumer": "handoffs/active/memory-program.md",
      "application": "Retain intake-4294 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R16"
      ],
      "basis": "SIGReg alone is an insufficient finite-batch isotropy certificate; adopt independent falsification controls and retain PolarReg training, confidence, and paired-transfer mechanisms as concrete local probe candidates."
    },
    {
      "scan_id": "S17",
      "source_ref": "intake-4295",
      "implementation_ref": "handoffs/active/memory-program.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "GeoWarP recovers coarse correspondence using unpaired embeddings without class labels or shared reference anchors.",
      "consumer": "handoffs/active/memory-program.md",
      "application": "Retain intake-4295 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R17"
      ],
      "basis": "Unpaired geometry can bridge compatible encoders coarsely, but paired validation, strong identity baselines, and exact-event controls remain necessary before using a map for memory or action grounding."
    },
    {
      "scan_id": "S18",
      "source_ref": "intake-4296",
      "implementation_ref": "handoffs/active/model-evaluation-queue.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "A byte-prefix BFS reconstructs a finite vocabulary, contextual segmentation scores, and predicted normalizer.",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "Retain intake-4296 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R18"
      ],
      "basis": "INT learns tokenizers neurally but serves a materialized static vocabulary with cached contextual Viterbi; investigate reconstruction fidelity and matching embedding contracts before adapting a live model."
    },
    {
      "scan_id": "S19",
      "source_ref": "intake-4297",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "Decoder is a fine-tuned Qwen2.5-7B with 7.62B parameters in bf16, conditioned by a 131M-parameter soft-prompt MLP (768 -> 3584 -> 10 x 3584).",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "Retain intake-4297 as knowledge_only and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R19"
      ],
      "basis": "A well-documented proof that a 768-d text JEPA (BERT-base class) plus one rotation can caption photos, but the deployable artifact is a 7.62B decoder plus about 33 GB of DINO encoders scoring CIDEr 93.0 against 130+ for paired VLMs; keep the rotation and consensus patterns as knowledge, request zero G4-hours."
    },
    {
      "scan_id": "S20",
      "source_ref": "intake-4298",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "The query side uses three BERT text JEPAs trained on text only.",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "Retain intake-4298 as monitor and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R20"
      ],
      "basis": "The actionable pattern from the Platonic set is the CSLS hubness-corrected, z-score-fused scoring rule, a cheap CPU-side rerank worth an offline A/B on our EmbeddingGemma-2/CLIP retrieval; the DINO+JEPA engine itself is research-grade."
    },
    {
      "scan_id": "S21",
      "source_ref": "intake-4299",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md at worktree baseline 5be34650a; existing task boundaries preserved.",
      "mechanism": "The dataset holds 10,000,000 English Wikipedia sentences, each with two imagined photograph descriptions.",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "Retain intake-4299 as knowledge_only and cross-reference its existing consumer.",
      "disposition": "context-only",
      "ledger_ids": [
        "R21"
      ],
      "basis": "A clean, well-documented 4.34 GB CC BY-SA corpus of 10M Wikipedia sentences with two LLM-imagined photo views each; reference material for J2/J3/J4, with a small sample possibly useful as a CSLS hub corpus or text probe set."
    }
  ],
  "outcome_reviews": {
    "R01": {
      "required_outcome": "Retain intake-4279 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "Promising target-trained verification and draft-training pattern; establish ROCm exactness and target feature contracts before performance claims. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R02": {
      "required_outcome": "Retain intake-4280 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "Four Qwen3 model artifacts are inventoried, not proven drop-in drafts for Qwen4 or DS41F. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R03": {
      "required_outcome": "Retain intake-4281 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "Useful MoE traffic and probe mechanisms with explicit approximation semantics; matched quality and completion time govern adoption. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R04": {
      "required_outcome": "Retain intake-4282 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "Reuse profiling, input freezing, and paired replay design in the existing GVR task; the README supplies workflow evidence rather than MI210 performance. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R05": {
      "required_outcome": "Retain intake-4283 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "Port pass-elimination and layout principles with exact recovery, wave64 collectives, and the current consumer baseline; upstream tests and B200 microbenchmarks do not establish bit-exact MI210 gains. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R06": {
      "required_outcome": "Retain intake-4284 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "Retain Quest as a matched-budget offline baseline; correct the obsolete GQA-gap claim and require full channel-level capture evidence before scoring its consumer impact. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R07": {
      "required_outcome": "Retain intake-4285 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "Prioritize an independent offline FARMS allocation probe at equal realized storage; source reuse requires an explicit grant. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R08": {
      "required_outcome": "Retain intake-4286 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "Fetch nano and nano-GGUF plus micro-lite details, then evaluate isolated decision probabilities and permutation stability before routing integration. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R09": {
      "required_outcome": "Retain intake-4287 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "Use this detailed source map to scope an experimental gfx90a port with preserved logical warp semantics and numeric invariants; fetch helper/NOTICE evidence before component reuse. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R10": {
      "required_outcome": "Retain intake-4288 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "Reimplement the sliced Epps-Pulley statistic (17 points, 1024 slices) as a CPU-side MemRL embedding-geometry diagnostic for J1; treat the repo as CC-BY-NC reference and adapt from the published math rather than vendoring. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R11": {
      "required_outcome": "Retain intake-4289 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "The one-linear-map-on-few-pairs bridge is the transferable mechanism for J2 embedding-upgrade continuity; the reasoner pattern is a monitor item for non-text seams. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R12": {
      "required_outcome": "Retain intake-4290 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "prh-proof supplies MIT-licensed, CPU-testable rotation alignment and Davis-Kahan geometry code that maps directly onto J2 (migrate-by-rotation screen) and J1 (subspace-angle drift alongside SIGReg isotropy). Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R13": {
      "required_outcome": "Retain intake-4291 as knowledge_only and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "LeWM is a clean, MIT, ~15M-param pixel JEPA whose value to us is as the substrate for rec-14 and as reference knowledge; hyperparameter values must be diffed against the paper via config YAMLs in a later fetch. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R14": {
      "required_outcome": "Retain intake-4292 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "Adopt the saturation diagnostic pattern for J5 (largest-cell occupancy gate on routing embeddings); the planner code itself does not transfer. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R15": {
      "required_outcome": "Retain intake-4293 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "The two-call residual-transfer rule is a cheap, zero-training counterfactual estimator worth trialling on routing logs, valid only under an additive action-invariant disturbance assumption. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R16": {
      "required_outcome": "Retain intake-4294 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "SIGReg alone is an insufficient finite-batch isotropy certificate; adopt independent falsification controls and retain PolarReg training, confidence, and paired-transfer mechanisms as concrete local probe candidates. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R17": {
      "required_outcome": "Retain intake-4295 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "Unpaired geometry can bridge compatible encoders coarsely, but paired validation, strong identity baselines, and exact-event controls remain necessary before using a map for memory or action grounding. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R18": {
      "required_outcome": "Retain intake-4296 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "INT learns tokenizers neurally but serves a materialized static vocabulary with cached contextual Viterbi; investigate reconstruction fidelity and matching embedding contracts before adapting a live model. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R19": {
      "required_outcome": "Retain intake-4297 as knowledge_only and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "A well-documented proof that a 768-d text JEPA (BERT-base class) plus one rotation can caption photos, but the deployable artifact is a 7.62B decoder plus about 33 GB of DINO encoders scoring CIDEr 93.0 against 130+ for paired VLMs; keep the rotation and consensus patterns as knowledge, request zero G4-hours. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R20": {
      "required_outcome": "Retain intake-4298 as monitor and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "The actionable pattern from the Platonic set is the CSLS hubness-corrected, z-score-fused scoring rule, a cheap CPU-side rerank worth an offline A/B on our EmbeddingGemma-2/CLIP retrieval; the DINO+JEPA engine itself is research-grade. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    },
    "R21": {
      "required_outcome": "Retain intake-4299 as knowledge_only and cross-reference its existing consumer.",
      "review_status": "closed-with-basis",
      "review_basis": "A clean, well-documented 4.34 GB CC BY-SA corpus of 10M Wikipedia sentences with two LLM-imagined photo views each; reference material for J2/J3/J4, with a small sample possibly useful as a CSLS hub corpus or text probe set. Operator authorized monitor/cross-reference filing only; zero tasks and zero compute allocation.",
      "task_refs": []
    }
  },
  "proposed_tasks": []
}
```
