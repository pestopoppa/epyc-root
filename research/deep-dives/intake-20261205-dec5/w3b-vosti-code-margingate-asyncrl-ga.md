# W3-B: Vosti code, MarginGate, async-RL landscape, TRL OpenEnv harness, Gather-and-Aggregate (Stage-2b, new entries)

Lane head `d6f22d3`. JSON: `/mnt/raid0/llm/tmp/dive-dec05-2026/wave3_shards/wave3b.json`. Scripts: `/mnt/raid0/llm/tmp/dive-w3b/{anchors.py,build.py,md.py}` (anchors checked with `check_quote.py`, all found and numeric_ok). Prior dives read first: `w2b-vosti-racer.md`, `w2c-asyncgrpo-rollout-allocation-notes.md`, `w2d-photon-critique-hybrid-distillation.md` (only the first two bear on these entries). Clone read-only at `/mnt/raid0/llm/tmp/dive-dec05-2026/repos/Vosti` @ 866ba33. Adversarial pass: 3 standard searches in total (MarginGate/LLM-42, G&A on GDN hybrids, async RL on llama.cpp/ROCm); no independent replication or criticism found for any paper (provisional).

## Verdicts
| Entry | Verdict | Relevance | Credibility | Read |
|---|---|---|---|---|
| intake-3561 Vosti | adopt_patterns | medium | None | PARTIAL |
| intake-3560 MarginGate: Sparse Margin-Triggered Verification for Batch-Invariant L | worth_investigating | medium | 1 | PARTIAL |
| intake-3563 Keep the Tokens Flowing: Lessons from 16 Open-Source RL Libraries | adopt_patterns | medium | None | FULL |
| intake-3564 OpenEnv Integration for Training LLMs with Environments | worth_investigating | medium | None | FULL |
| intake-3565 Understanding the Skill Gap in Recurrent Language Models: The Role of  | worth_investigating | medium | 1 | PARTIAL |

## Bottom lines
1. **Vosti has no split-KV.** One Triton program per (sequence, head, q-block) walks all KV tiles in order (`fattn_paged.py:198` @ 866ba33; grid at `:481`). The split count is 1 by construction, so it cannot depend on batch, thread or partition. Order is pinned by a tile config chosen only from head_dim (`:22-38`, page size 64 at `constants.py:7`). Price: at decode only B x H programs exist.
2. **The harness is a good template, not a drop-in.** Shape: seeded token-id prompts, four relations, full float32 logits row hashed and byte-compared, witnesses required else INVALID (not PASS). CUDA/Python workers do not port; the relation and witness design does (D5-W3B-01).
3. **MarginGate is not a receipt mechanism.** Calibrated sequence-level determinism (97.5% at 4.14% trigger, 100% at 18.56% on Llama-3.1-8B), greedy dense BF16 only, and it is slower than always-on LLM-42 on DSR1-Distill-Qwen-7B. It does not address rollout/trainer mismatch.
4. **No surveyed async RL library takes llama.cpp rollouts, and the survey never mentions ROCm.** HarnessAsyncGRPOTrainer needs vLLM with NCCL weight transfer plus a hosted sandbox. Keep the w2c conclusion: synchronous GRPO with trainer-side rescoring for the pilot.
5. **G&A concentration is shown on Zamba2 hybrids, not Gated DeltaNet.** Identification is cheap per-head ablation on short KV-retrieval prompts; a probe on the 27B's 16 global layers is feasible but needs head-mask tooling (monitor).

## Operator-claim check
| Claim | Status | Evidence |
|---|---|---|
| Vosti attention uses split-KV with a fixed split count | OVERTURNED | fattn_paged.py:198 sequential tile loop; grid (B,H,cdiv(q,BLOCK_M)) at :481 @ 866ba33; no split dimension, no atomics (kernels/README.md:469). |
| The split/reduction order is independent of batch, thread and partition count | PARTIAL | Independent of batch by construction (single program per sequence-head) and verified relationally; thread and partition count are not in Vosti's contract (README: no equality across kernel plans or hardware). |
| Vosti's logit-invariance harness is reusable as a template for an EPYC llama.cpp full-logit hash probe | PARTIAL | Shape reusable: protocol.py:271-308 byte-compare, logits_observer.py:76-81 float32 row bytes + sha256, report_plan.py:11-18 lengths/budgets, report_suite.py:96-124; but workers are CUDA/Python (vosti_worker.py) so only the relation design and witness rules port. |
| MarginGate gives bit-exact or guaranteed determinism usable for INF-70 receipts | OVERTURNED | intake-3560 Table 7: 97.5% sequence determinism at 4.14% trigger; target is sequence-level token identity vs a reference, not bitwise logits. |
| MarginGate addresses RL rollout/trainer mismatch | OVERTURNED | Paper addresses batch-shape non-determinism in greedy BF16 decode only; limitations exclude sampling. |
| Some async RL libraries accept a non-vLLM rollout backend (SGLang, OpenAI-compatible HTTP, llama.cpp) | PARTIAL | SGLang: AReaL, Atropos, MILES, NeMo-RL, ROLL, SkyRL, SLIME, Tunix, verl; OpenAI endpoint: Atropos only (overview table); llama.cpp: 0 hits in intake-3563. |
| Async RL libraries support AMD/ROCm | NOT-FOUND-IN-SOURCE | intake-3563 has 0 mentions of ROCm or AMD; vendor docs found by search for verl, ROLL, slime (restatement). |
| HarnessAsyncGRPOTrainer works without vLLM | OVERTURNED | intake-3564 Requirements: vllm serve with processed_logprobs, return-tokens-as-token-ids and NCCL weight transfer; same server for rollouts and weights. |
| G&A heads were shown on hybrid models | CONFIRMED | intake-3565 Sec 5.3 and 6.2: Zamba2-2.7B and 7B; not Gated DeltaNet. |
| Only a few heads matter | CONFIRMED | intake-3565 Table 2: 10-20 heads in Llama; one head in pruned model; Zamba2-7B nine heads. |

## Pilot table: async RL libraries (rollouts on EPYC llama.cpp, trainer on one MI210 PyTorch ROCm, LoRA r=32, 1.7B-class)
Source: intake-3563 overview, Axis 3, Axis 6 and 7 tables (March 2026 doc/code read by the authors; not tested here). ROCm column: the blog says nothing; "vendor docs" = AMD pages seen in a search result (restatement, MI3xx class, MI210 not named).

| Library | Rollout engine(s) listed | Non-vLLM path | LoRA (adapter-only sync) | Single-GPU / colocated | Weight sync | ROCm | Pilot fit |
|---|---|---|---|---|---|---|---|
| AReaL | vLLM, SGLang | SGLang | yes, FSDP2 only (yes) | not stated | NCCL chunked or filesystem safetensors | not stated | no: GPU engine assumed |
| ART | vLLM | none | yes, primary design (yes) | Unsloth single-GPU; shared or dedicated GPU | LoRA adapter swap | not stated | closest LoRA/single-GPU design, vLLM-bound, CUDA-oriented stack |
| Atropos | vLLM, SGLang, OpenAI | SGLang, OpenAI endpoint | yes, disaggregated (yes) | single-GPU PyTorch trainer | FS checkpoint + vLLM restart | not stated | only shim candidate (HTTP env server) |
| MILES | SGLang | SGLang | yes, both (yes) | both | NCCL or CUDA IPC | not stated | no |
| NeMo-RL | vLLM, SGLang, Megatron | SGLang | partial, DTensor only (no) | both | NCCL, CUDA IPC-ZMQ or HTTP | not stated | no |
| OAT | vLLM | none | yes, both (yes) | both | NCCL per-param + ZeRO-3 gather | not stated | no |
| open-instruct | vLLM | none | not wired into RL trainer (no) | not stated | NCCL | not stated | no |
| PipelineRL | vLLM | none | yes, non-colocated (full sync) | non-colocated | NCCL + HTTP notify | not stated | no |
| PRIME-RL | vLLM | none | yes, disaggregated (yes) | disaggregated | filesystem safetensors + HTTP or NCCL | not stated | no |
| ROLL | vLLM, SGLang | SGLang | partial, DeepSpeed only (no evidence) | not stated | NCCL | vendor docs | no |
| SkyRL | vLLM, SGLang | SGLang | yes, both (yes) | both | NCCL | not stated | no |
| SLIME | SGLang | SGLang | no | not stated | NCCL | vendor docs | no |
| TorchForge | vLLM | none | no | not stated | torchstore + shared memory | not stated | no |
| Tunix | vLLM, SGLang, JAX | SGLang | yes, both (yes) | both | JAX cross-mesh | TPU-primary | no |
| verl | vLLM, SGLang | SGLang | yes, most complete (yes) | both | NCCL + checkpoint-engine buckets | vendor docs (vLLM and SGLang examples) | no |
| verifiers-rl | vLLM | none | yes via prime-rl, disaggregated (yes) | not stated | PyNCCL broadcast | not stated | no |

Readout: none lists llama.cpp; every library manages its own GPU inference engine; LoRA adapter-only sync (10 of 16) would make our CPU-to-GPU weight path a file copy, but only through a shim. Our no-NCCL constraint is addressed only by later HF posts (surfaced below).

## Per-entry findings

### intake-3561 Vosti
Read PARTIAL. Categories benchmark_methodology, inference_serving, hardware_optimization; novelty medium; verdict adopt_patterns.

**Dive corrections.** 2026-12-05: Settled from code at 866ba33. (1) Attention is NOT split-KV. fattn_paged.py:481 launches grid (B, H, cdiv(max_seqlen_q, BLOCK_M)); each program loops all KV tiles of its sequence sequentially (fattn_paged.py:198, tl.range over cdiv(causal_k_end, BLOCK_N)) with online-softmax state in registers (fattn_paged.py:193-195 init, 248-250 update) and no cross-program reduction. The split count is therefore 1 by construction, independent of batch, thread or partition count, rather than 'fixed to a chosen N'. (2) The remaining order-determining choices are the tile shape (BLOCK_M/BLOCK_N/num_warps/num_stages) picked statically from head_dim only (CONFIG_INDEX_BY_HEAD_DIM and select_config, fattn_paged.py:22-38; CONFIGS :9-17) and PAGE_SIZE=64 (constants.py:7); a missing launch config raises 'requires a sealed launch config' (fattn_paged.py:474). (3) Cost of this choice is parallelism: at decode q_len=1 the grid is B*H programs, so low-batch decode cannot use more CUDA blocks than B*H; the paper's decode slowdowns vs default modes are the price (w2b). (4) This overturns the Stage-1/w2b framing that fixing a split count is the mechanism; Vosti removes the split axis entirely and pins tiles.

**Conclude.** Cite Vosti for (a) the design rule 'no reduction across programs, tile config pinned from model only' and (b) the four-relation full-logit float32 byte-equality harness shape. Do NOT carry: that Vosti supports thread-count or CPU determinism, that it fixes a split-KV count, or that its guarantee covers GDN/MoE/hybrids.

**Notes.** Dual-HW: GPU principle (no cross-program KV reduction; tile config sealed from head_dim) is portable to HIP FA on gfx90a with wave64 tile re-tuning; Triton verifier not portable (CUDA/Triton, tile IR+Z3). CPU: the principle maps to a fixed KV chunk size independent of nth (cost: fewer parallel units at decode; unmeasured on Zen 5). Read at 866ba33: README, scripts/determinism_tests/{README.md,protocol.py:271-308,logits_observer.py,report_plan.py,report_suite.py:46-124}, kernels/triton_kernels/fattn_paged.py:1-60,140-300,440-530, kernels/README.md:455-475, constants.py. Not read: Rust engine, proof.rs/spec.rs, other kernels, vllm/sglang workers. Harness-for-llama.cpp port is a design (unverified): replace the Vosti worker by a small C++/Python harness that dumps the full float32 logits row per position and hashes it.

### intake-3560 MarginGate: Sparse Margin-Triggered Verification for Batch-Invariant LLM Inference
Read PARTIAL. Categories inference_serving, benchmark_methodology; novelty medium; verdict worth_investigating.

**Dive corrections.** 2026-12-05: MarginGate is a probabilistic, calibrated gate, not a bit-exactness guarantee. (a) Its determinism target is sequence-level token identity against a deterministic reference; logits are never required to be bitwise equal, and below the calibrated threshold determinism drops (97.5% at 4.14% trigger on Llama-3.1-8B). (b) A missed low-recall flip changes the suffix; the paper concedes the tail 'arises from missed branch points'. (c) Limitations exclude sampling, beam search and speculative decoding (our MTP/DFlash2 lanes). (d) It addresses batch-shape non-determinism, not train/inference numerical mismatch, so it does not bear on RL rollout-vs-trainer logprob gaps. (e) Versus fixed-config determinism (batch-invariant ops, Table 6): +143% overhead for the global fix against +29.0% here, but on this paper's own DSR1 case the selective gate costs more than always-on LLM-42. The honest INF-70 reading: for receipts, a fixed-config byte-equal probe (D5-W3B-01) is the proof and MarginGate adds nothing; its useful piece is the diagnostic that near-tie margins mark flip risk.

**Conclude.** Cite MarginGate only for the measurement that batch-induced flips are sparse (0.3-1.3%) and cluster at near-tie top-1/top-2 margins, and for the cost table. Do NOT cite it as a determinism guarantee, as a replacement for fixed-config bit-exact receipts, or as evidence about RL train/inference mismatch.

**Notes.** Dual-HW: technique is engine-level (logit margin + verifier replay), no kernel content. CPU llama.cpp: margin is free (top-2 of logits already computed) but a deterministic verifier path needs a second fixed-config decode (cost unmeasured on Zen 5); MI210: same, via a second fixed-plan HIP decode; no ROCm-specific blocker. Read: full text through Limitations and references start; appendices A-C not read (truncated source after refs). Adversarial pass: 1 search (standard); no independent replication or criticism found (provisional); LLM-42 is intake-2843.

**Reported results (this source).** Table 1: batch-induced token flips 0.3-1.3% of synchronous decode steps across 5 models and MATH500/GSM8K/HumanEval; Table 6 (A6000, bs=8): Llama-3.1-8B BF16 12.27 s; overhead +143% batch-invariant ops, +354.3% LayerCast, +64.6% LLM-42, +29.0% MarginGate; Table 7: Llama-3.1-8B tau=4.0 trigger 18.56% seq. determinism 100%; tau=0.5 trigger 4.14% seq. determinism 97.5%; DSR1-Distill-Qwen-7B tau=16.0 trigger 49.50%, +84.5% vs LLM-42 +72.0%

### intake-3563 Keep the Tokens Flowing: Lessons from 16 Open-Source RL Libraries
Read FULL. Categories training_distillation, agent_architecture, inference_serving; novelty medium; verdict adopt_patterns.

**Dive corrections.** 2026-12-05: Answers to the five questions, all from the blog text on disk (grep: ROCm 0 hits, AMD 0, llama.cpp 0, Ollama 0). (1) Non-vLLM rollout backend: SGLang is accepted by AReaL, Atropos, MILES (SGLang only), NeMo-RL, ROLL, SkyRL, SLIME (SGLang only), Tunix, verl; Atropos additionally lists an OpenAI endpoint. No library lists llama.cpp. (2) AMD/ROCm: the blog never mentions it; an independent search found AMD documentation for verl (vLLM server rollout, RCCL weight broadcast, plus an SGLang fully-async example), ROLL and slime on Instinct GPUs (restatement of vendor docs, MI3xx-class, MI210 not named). (3) LoRA: supported with adapter-only sync in AReaL, ART, Atropos, MILES, OAT, PRIME-RL, SkyRL, Tunix, verl, verifiers-rl; partial in NeMo-RL (DTensor only, no adapter-only sync) and ROLL (DeepSpeed only); absent in SLIME and TorchForge; not wired into the RL trainer in open-instruct; PipelineRL syncs full weights. (4) Single-GPU/colocated: ART (Unsloth single-GPU, shared+dedicated GPU), Atropos (single-GPU PyTorch trainer), MILES, NeMo-RL, OAT, SkyRL, Tunix, verl list 'Both' colocated and disaggregated; the blog says true async overlap is disaggregated-only. (5) Logprob/weight sync: sync is NCCL broadcast for 10 of 16 (some also filesystem/HTTP/CUDA-IPC); logprobs are the sampler's (token_ids, logprobs, finish_reason) tuple, with staleness handled by version rejection, depth bounding or IS correction. Net for the pilot: none of the 16 takes a CPU llama.cpp rollout server as shipped; every one assumes it manages a GPU vLLM/SGLang engine. Atropos (HTTP, environment-server pattern, single-GPU trainer) is the least coupled and the only candidate for a shim.

**Conclude.** Cite for the design vocabulary (buffer depth, version tagging, adapter-only sync, sampling-mask mismatch) and for the finding that no surveyed library supports llama.cpp or documents ROCm. Do NOT cite the 50 MB sync figure or treat the survey table as tested capability (it is a March 2026 doc/code read; the blog's own '8 of 13' LoRA sentence disagrees with its 16-row tables).

**Notes.** Dual-HW: no kernel content. EPYC: CPU llama.cpp rollout lanes act as the disaggregated inference pool; MI210: trainer pool, PyTorch ROCm, no FP8, LoRA r=32 on a 1.7B-class model fits easily, so adapter-only sync is a file copy, not NCCL. Read all text through section 6 and the start of comments; skipped avatar/comment JSON. Adversarial pass: 1 search for llama.cpp/ROCm async RL; found only vendor ROCm docs (restatement), no llama.cpp rollout precedent.

### intake-3564 OpenEnv Integration for Training LLMs with Environments
Read FULL. Categories tool_implementation, agent_architecture, training_distillation; novelty medium; verdict worth_investigating.

**Dive corrections.** 2026-12-05: HarnessAsyncGRPOTrainer does not work without vLLM as documented. It requires a vLLM server started with tool-calling flags, processed_logprobs, token-ids-as-tokens and NCCL weight transfer, and rollouts plus weight updates must use the same server (w2c already established AsyncGRPOTrainer has no colocate mode). Sandbox demand: an OpenEnv Harbor server with MAX_CONCURRENT_ENVS >= max_concurrent_rollouts+1 and a sandbox-backend credential (E2B example); one isolated sandbox and one capture session per rollout; the agent runs to completion and the task verifier scores. What is reusable: the TrainingTrace schema (per turn node_id, prompt_token_ids, completion_token_ids, per_token_logps, loss_mask over prompt+completion; zeros kept as context) is an inference-engine-neutral data contract, and the capture-proxy idea (record exact engine tokens instead of re-tokenizing) fits a llama-server adapter. Not found in the page: any statement on non-vLLM backends, ROCm, or CPU engines.

**Conclude.** Cite for the TrainingTrace data contract and the capture-proxy pattern as the model for the harness adapter's rollout logging. Do NOT claim the trainer runs on llama.cpp or ROCm; as documented it needs vLLM with NCCL and a hosted sandbox.

**Notes.** Dual-HW: no kernel content. EPYC CPU llama-server can emit token ids and logprobs in principle (not verified here; build cost to estimate); sandbox could be a local container instead of E2B (needs an OpenEnv server shim, not read). MI210: trainer side only; docs list no ROCm. Read: the whole page including Harbor section and TOC. No search used (page is documentation; adversarial value low) - one search shared with intake-3563 returned no llama.cpp or ROCm precedent.

### intake-3565 Understanding the Skill Gap in Recurrent Language Models: The Role of the Gather-and-Aggregate Mechanism
Read PARTIAL. Categories ssm_hybrid, kv_cache, context_management; novelty medium; verdict worth_investigating.

**Dive corrections.** 2026-12-05: (1) Identification protocol: per-head ablation (zero the head's output projection) on a synthetic KV-retrieval prompt, scored by answer log-probability over the candidate values (no generation), ranking heads by accuracy drop; 20-30 key-value pairs suffice with the no-trailing-space prompt variant (A.5). Cost scale: one forward per (head, prompt) over a short prompt; paper uses 55 configurations x 1,000 samples for validation, far above what screening needs. (2) How few: Transformers lose most retrieval after 10-20 heads (Table 2); a single head suffices on pruned Llama-3.1-8B (L16H22 gather, L17H24 aggregate); SSMs need more weaker heads. (3) Hybrids: shown on Zamba2-2.7B and 7B with shared attention blocks (nine heads, 64.3% to 34.9% MMLU) and the claim that hybrids 'delegate the role of Aggregate Heads to attention'. NOT shown: Gated DeltaNet hybrids (our 27B has 16 global layers and GDN elsewhere), layer-placement results are for Llama/Falcon, and the paper warns the two-layer interaction 'does not always occur in consecutive layers' so pruning-based search can miss it (Sec 3.6). Search: a follow-up (arXiv 2602.11374) reportedly converts a Transformer to a hybrid by keeping retrieval-critical heads ranked by KV-retrieval (search-result snippet, 'about 2% of heads keep over 95%'; not read). No G&A study on Qwen3-Next-style GDN found. (4) Smallest probe for EA: see D5-W3B-06.

**Conclude.** Cite for: per-head ablation on short KV-retrieval prompts is a cheap head-importance probe, and in hybrids retrieval concentrates in attention heads. Do NOT carry: that the same few heads govern a GDN hybrid's long-context recall, or any head count for our 27B; the paper's hybrid evidence is Zamba2 only.

**Notes.** Dual-HW: probe is forward-only ablation; MI210 PyTorch ROCm can host a 27B bf16 (about 54 GB, tight in 64 GB HBM, unmeasured) or a Q8_0 GGUF through a head-mask patch; EPYC CPU can run it via llama.cpp only with a per-head output mask (not present, build cost). Per-head EA budgets would need per-head KV selection in llama_kv_compress (not known to exist; unread). Read: abstract, Secs 3.4-3.6, 4, 5, 6.2 (Table 2 start), A.5-A.6 intro; Table 1/4/5 bodies and Sec 6.3 not read. In-house: 16 global layers cited at long-context-program.md:L217 @ d6f22d3; EA-POOL-SCREEN at long-context-program.md:L207-212 @ d6f22d3 has no per-head arm; reference hook 'qwen35.cpp with 24/4 constants' at :L259 (meaning unverified, likely 24 query / 4 KV heads). Adversarial pass: 1 search (standard); no GDN replication.

**Reported results (this source).** Llama-3.1-8B pruned: one G&A head sufficient for over 66% MMLU; disabling one drops 66% to 25%; Llama-3.1-Minimal keeps 98% of MMLU with one Aggregate head; Llamba-8B-Minimal 95% with two; Falcon-Mamba-7B-Minimal 86% with four; Zamba2-7B: nine heads zeroed, MMLU 64.3% to 34.9%, knowledge about 70% stable; Llamba-8B: replacing layer 17 lifts MMLU 33% to 50%; swapping only L17H24 gives 44%; Table 2: Llama-8B MMLU 68.1 to 61.9 (10 heads) to 38.1 (20 heads); Llamba-8B stays 58.1 after 30 heads

## Performance principle x hardware
| Principle | MI210 gfx90a | EPYC Zen 5 | Cost / value |
|---|---|---|---|
| No cross-program KV reduction, tile config sealed from model (Vosti) | Portable to HIP FA (wave64 tile retune); Triton verifier not usable | Fixed KV chunk independent of nth; lowers decode parallelism, unmeasured | Small to test / medium |
| Full-logit float32 hash relations (batch, chunk, prefill/decode, cache) | Reusable with HIP build | Reusable as CPU receipt harness (D5-W3B-01) | Small / high |
| Margin-gated verification (MarginGate) | Needs second fixed-plan decode; no ROCm blocker | Margin free, verifier cost unmeasured | Not worth for receipts |
| Adapter-only LoRA sync | Trainer writes small adapter | llama-server reload or merged Q8_0 (runtime --lora disables repack paths per w2c) | Small |
| Per-head ablation probe (G&A) | PyTorch ROCm head masks, 27B bf16 tight in 64 GB | Needs per-head mask in llama.cpp (absent) | Medium |

## Per-claim verdicts
| Entry | # | Claim | Status |
|---|---|---|---|
| intake-3561 | 0 | Vosti guarantees per-request output agreement across batching, chunking, cache reuse and scheduling for a fixe | CONFIRMED |
| intake-3561 | 1 | The guarantee excludes numerical correctness, progress, and cross-kernel-plan or cross-hardware equality. | CONFIRMED |
| intake-3561 | 2 | Supported scope is dense text only: multimodal, MoE and linear attention are unsupported. | CONFIRMED |
| intake-3561 | 3 | Sliding-window layers keep the full causal KV prefix; window-local KV eviction is not proved. | CONFIRMED |
| intake-3561 | 4 | make verify and make test (proofs and CPU regressions) run without a GPU or checkpoint. | CONFIRMED |
| intake-3560 | 0 | MarginGate verifies only low top-1/top-2 margin steps and repairs the current K/V column on a confirmed mismat | CONFIRMED |
| intake-3560 | 1 | It restores 100% sequence-level determinism on Llama-3.1-8B and Qwen2.5-14B with 18.56% and 15.05% verifier tr | CONFIRMED |
| intake-3560 | 2 | On an A6000 at batch size 8, Llama-3.1-8B overhead over BF16 is +143% (batch-invariant ops), +354.3% (LayerCas | CONFIRMED |
| intake-3560 | 3 | On DSR1-Distill-Qwen-7B MarginGate overhead (+84.5%) exceeds always-on LLM-42 (+72.0%). | CONFIRMED |
| intake-3560 | 4 | Determinism is a calibrated frontier: Llama-3.1-8B at threshold 0.5 triggers 4.14% of steps but reaches only 9 | CONFIRMED |
| intake-3563 | 0 | Ray is the orchestration backbone of half the libraries surveyed. | CONFIRMED |
| intake-3563 | 1 | Atropos (HTTP microservices) is the only surveyed library described as inference-server agnostic. | PARTIAL |
| intake-3563 | 2 | Async overlap needs inference and training on separate GPU pools; colocated mode cannot overlap. | CONFIRMED |
| intake-3563 | 3 | Adapter-only sync at LoRA rank 32 is about 50 MB, claimed sub-millisecond. | PARTIAL |
| intake-3563 | 4 | Top-p/top-k truncation at sampling versus full-vocabulary training breaks the importance-sampling identity; no | CONFIRMED |
| intake-3564 | 0 | HarnessAsyncGRPOTrainer is an experimental black-box path built on AsyncGRPOTrainer, driving an OpenEnv sessio | CONFIRMED |
| intake-3564 | 1 | The path requires openenv>=0.7.0 (first release with the TrainingTrace capture API). | CONFIRMED |
| intake-3564 | 2 | Every model call of the agent goes through a capture proxy to the vLLM server, which records token ids, logpro | CONFIRMED |
| intake-3564 | 3 | The rollout server must be vLLM exposing tool calling, token ids and NCCL weight sync; rollouts and weight upd | CONFIRMED |
| intake-3564 | 4 | The Harbor/OpenEnv server owns sandboxes (E2B in the example) and MAX_CONCURRENT_ENVS must be at least max_con | CONFIRMED |
| intake-3565 | 0 | Disabling one Gather or Aggregate head in a pruned Llama-3.1-8B cuts MMLU from 66% to 25%. | CONFIRMED |
| intake-3565 | 1 | Heads are identified by per-head ablation (zero the output projection) on a synthetic KV-retrieval task scored | CONFIRMED |
| intake-3565 | 2 | The diagnostic needs only 20-30 key-value pairs in the prompt (no trailing space variant). | CONFIRMED |
| intake-3565 | 3 | Zeroing the aggregation row of nine attention heads in hybrid Zamba2-7B cuts MMLU from 64.3% to 34.9%. | CONFIRMED |
| intake-3565 | 4 | In Transformers, disabling only 10-20 heads steeply degrades retrieval-heavy tasks while knowledge accuracy st | CONFIRMED |

## Derived actionables
| id | action | disposition | owner |
|---|---|---|---|
| D5-W3B-01 | Build the EPYC llama.cpp full-logit hash probe from Vosti's harness shape on an experimental CPU build (never the frozen v11 store): seeded token-id prompts (BOS first, no special ids), lengths straddling page/chunk boundaries (Vosti uses 33 lengths 17..8193 for batch, ubatch budgets 64..1024, prefill/decode lengths 257/8192/32768, 128 output tokens), relations batch (np slots, companions, fresh process singleton), chunk (-ub), prefill-vs-decode (teacher-forced prefill of prompt+y[:i]), cold vs warm prompt cache; add the EPYC axes nth 24/48/96 and split-KV chunk on/off. Compare every float32 bit of the full vocabulary row (sha256 per row, byte compare), require witnesses (positive cached-token count, observed batch>1, real chunking) else mark INVALID not PASS. Metric: matched pairs / total, higher better. Stop on first mismatch family; all-match at kv>=512 overturns the code-read chunk=ceil(kv_active/nth) claim. | immediate | `handoffs/active/cpu-decode-roofline-program.md#track-cpu-decode-roofline-program` |
| D5-W3B-02 | Add near-tie margin logging to the D5-W3B-01 probe at zero extra runs: at every step where the paired logits rows differ, record top1-top2 margin of the reference row and whether argmax changed, then report mismatches by margin bucket. This tests the MarginGate premise on our stack without adopting its policy. | immediate | `handoffs/active/cpu-decode-roofline-program.md#track-cpu-decode-roofline-program` |
| D5-W3B-03 | For the pilot, record the following in the pilot spec: sample rollouts with temperature only (top_k=0, top_p=1, no min_p) or log the truncation mask, because the blog's Source-2 mismatch makes the importance ratio undefined for masked tokens; and have the trainer rescore old-policy logprobs itself (llama.cpp Q8_0 CPU sampler logprobs and PyTorch bf16 trainer logprobs differ), carrying an explicit per-sample policy-version tag. | immediate | `handoffs/active/harness-program.md#track-opencode-shell-integration` |
| D5-W3B-04 | Do not adopt any of the 16 libraries for the 2-day pilot. Keep Atropos (HTTP environment-server, single-GPU PyTorch trainer, peft LoRA adapter-only sync) as the only shim candidate; estimate, do not build, the llama-server adapter. | monitor | `handoffs/active/harness-program.md#track-opencode-shell-integration` |
| D5-W3B-05 | Write the harness adapter's rollout log in TrainingTrace shape (node_id, prompt_token_ids, completion_token_ids, per_token_logps, loss_mask) so pilot data is portable to HarnessAsyncGRPOTrainer or a custom GRPO loop later; do not adopt the trainer for the pilot. | monitor | `handoffs/active/harness-program.md#track-opencode-shell-integration` |
| D5-W3B-06 | Smallest G&A probe for the 27B (analysis only, no EA change): forward-only head ablation on the 16 global layers using 64 seeded KV-retrieval prompts of 20-30 pairs (no-trailing-space answer scoring). Stage 1 layer screen: ablate whole layer, 16 configs. Stage 2: per-head ablation inside the top 4 layers (about 96 heads if 24 query heads per layer, count unverified). Output: per-head accuracy drop table. Then add ONE arm to a future EA-POOL-SCREEN-style row: protect top-k G&A heads from eviction (or give them a larger keep budget) vs uniform, on the AM-PORT-2B 60-item harness. Futility look: if the top 4 layers' heads each drop accuracy less than 5 points when ablated, G&A concentration is absent on the GDN hybrid and the arm is dropped. | monitor | `handoffs/active/long-context-program.md#track-attention-matching-kv-compaction` |

## Dive-surfaced sources
| Source | Bears on | Recommend | Reason |
|---|---|---|---|
| arxiv:2609.38981 | intake-3561 | decline | Duplicate of dived entry intake-3550. |
| arxiv:2601.17768 | intake-3560 | decline | Already in the index as intake-2843. |
| title only (seen in the blog's 'More Articles' list, URL not seen): Async GRPO with LoRA across HF Jobs: a bucket, a proxy, and no NCCL | intake-3563 | ingest-and-dive | Directly matches the CPU-rollout/GPU-trainer weight-sync constraint. |
| title only (same list, URL not seen): Shipping a Trillion Parameters With a Hub Bucket: Delta Weight Sync in TRL | intake-3563 | ingest-and-dive | Same constraint. |
| https://rocm.blogs.amd.com/artificial-intelligence/verl/README.html | intake-3563 | ingest-and-dive | Vendor restatement; MI355X not MI210; low priority. |
| https://github.com/openenv/OpenEnv.git | intake-3564 | ingest-and-dive | Repo read would settle the capture-proxy backend question. |
| arxiv:2602.11374 | intake-3565 | ingest-and-dive | Seen in a search result only; independent follow-up using the KV-retrieval ranking. |
| https://github.com/goombalab/Gather-and-Aggregate | intake-3565 | ingest-and-dive | Source of the head-ranking script for D5-W3B-06. |

Artifact audit: clean
