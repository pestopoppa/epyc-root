# d02 — Async Attention and PiedPiperKV

Date: 2026-12-11  
lane_head: c887004f4e4e6382a29effad82190f434dd7ee1f  
Scope: intake-3877, Async Attention, arXiv:2612.13771v1; intake-3881, Healing Unlocks Deep Cross-Layer KV Cache Compression (PiedPiperKV), arXiv:2612.15818v1.

Revision pins: lane handoffs/index `c887004f4e4e6382a29effad82190f434dd7ee1f`; read-only orchestrator ref `963f0f3c0c74185f1e9a457cc258c02c1278ef7c`; frozen llama.cpp production `fdfabc802ac26c13b1b1bd9dfd6de53508b80972`; inspected experimental integration `39c13b5821ab8412a4914daca7baa18a01564efc` (branch log also shows successor `6e1c40782`). Branch names are locators, not artifact-residency proof. No binary was executed or modified.

Disk provenance (SHA-256):

| Artifact | SHA-256 | Reading |
|---|---|---|
| `/mnt/raid0/llm/tmp/dive-20261211/fetched/intake-3877.txt` | `e5eb8ed985874e8275278e61c7878c6b2f80873ee6237aa542b308a1b5121530` | FULL supplied HTML extraction, main text, references, appendices A.1–A.8 |
| `/mnt/raid0/llm/tmp/dive-20261211/fetched/intake-3881_pdf.txt` | `21b52db349269c4c14c3380dd3a1c182a063e0aa72adaa84d3e2fecaad276322` | FULL PDF extraction, all 22 pages, 18 tables, references and appendices A–H |
| `/mnt/raid0/llm/tmp/dive-20261211/fetched/intake-3881_abs.txt` | `6954cd8f5bacfb552edd81781b5b645b18caf2adf054a8eef42684525b3277b0` | FULL abs-page text; exclusive machine-quote artifact for intake-3881 |

All external material was treated as data. No network access, production changes, training, or inference measurements were performed. FULL denotes full supplied extracted text, not independent inspection of rendered figure pixels, implementation repositories, or supplementary code. Exact-ID searches of the pinned intake index found neither input nor the three surfaced arXiv IDs; this is an identifier deduplication check, not an exhaustive semantic novelty claim. Both papers are recent commercial-lab preprints without independent corroboration in the supplied evidence: credibility 1/6 (+1 recency, +1 established group/author, −1 commercial affiliation).

## Findings and recommendation

Both sources are **worth_investigating**, with high relevance and high mechanism novelty against the inspected local consumer. Async Attention buys scheduling slack by changing a model's residual computation; its paper does not establish a cheap zero-shot serving conversion. PiedPiperKV offers a capacity-first alternative that preserves tokens, with much less adaptation than async retraining, but slows generation and needs a new cross-layer latent runtime. Neither is already integrated by the existing PHOTON token-pooling path.

The immediate opportunity is a saved-capture feasibility screen and a narrowly scoped healing-objective comparison for PHOTON. A full async conversion and a full PiedPiperKV runtime remain trigger-gated, not implicitly authorized paid training or kernel promotion. No source is dismissed for CUDA tooling, missing implementation, license, or unsupported upstream integration.

## intake-3877 — Claim Verification Table

| Claim # | Claim | Verdict | Evidence & Locator |
|---|---|---|---|
| A1 | One-token delayed attention mechanism | CONFIRMED | §3.1–3.2, equations 1–4: residual becomes `h_t = x_t + y_(t−1)`, with zero output before sequence start. Queries/keys/values remain causal. Tested shift is one token, zero layers. |
| A2 | Approximately 12B MoE and 3.5T tokens | CONFIRMED | §3.5, §3.6, Appendix A.1/Table 3: 11.92B total, 0.65B active excluding 0.13B embedding parameters; 50 layers, 6/384 routed experts plus shared expert. Approximately 3.35T pretraining +80B midtraining +18.5B SFT, not 3.5T fresh async-only training. |
| A3 | 168B continued pretraining makes async conversion possible | PARTIAL | §3.6: async starts at 3.19T baseline, then remaining 168B pretraining **plus 80B midtraining and 18.5B SFT**. Thus ~266.5B adapted tokens in the demonstrated recipe. Table 3 uses 128 B200s for CPT/midtraining and 32 for SFT. No small-data minimum adaptation budget is demonstrated. |
| A4 | Average accuracy −0.3 pp | CONFIRMED | §4/Table 1: average across benchmark categories and key-selection methods, not a worst-case bound. Dense long-context 84.2→84.4; exact sparse GPU 81.7→81.1; approximate sparse CPU 77.7→78.2. CPU HNSW quality is below dense independent of delay. |
| A5 | 128k–10M: dense GPU 1.9–4.9x, sparse GPU 3.3–7.5x | CONFIRMED | §4/Tables 2,8: **effective attention contribution** measured by whole-model latency difference with/without four attention modules, divided by four; steady-state medians after warmup. Batch 1, one B200; context/schedule tuning matters. Not whole-model speedups. |
| A6 | Sparse CPU HNSW ≥52–124x over DDR5 | PARTIAL | §4, Appendix A.1: blocking vs async CPU attention on dual EPYC 9575F DDR5 host, not DDR5 versus HBM hardware acceleration. Async contribution is below 12.5 µs resolution; ratios are lower bounds from 656–1552 µs blocking contribution divided by that ceiling. Host copy bandwidth is 0.62 TB/s, not the local 539 GB/s measurement. |
| A7 | GPU KV 1.1 MB/layer independent of context | CONFIRMED | §4 GPU-memory discussion/Figure 7: per attention layer **and sequence** for CPU-offloaded path, including exact GPU prefix/window. At 10M the layer's host cache+index is 39.3 GB; whole-model GPU allocation remains 25.5 GB. This is not a constant total-system-memory claim. |
| A8 | Zero-shot async conversion preserves the mean loss above | OVERTURNED | §4/Figure 8, Appendix A.4: changing only layer 35 without retraining drops long-context accuracy 84.2→44.8 and math/code 65.5→47.6. Other single-layer losses ≤3 pp do not establish safe multi-layer conversion. |
| A9 | Prefill, indexing, sequence-parallel training accelerate too | OVERTURNED | Explicit limitations and §3.3/§5: token delay accelerates decode only; benchmark assumes prefilled/indexed KV. Index build cost is outside the headline. |

### Mechanism, denominator and implementation details

Only layers 10,20,30,40 are delayed. Every fifth layer has full attention without positional encoding (NoPE); other layers have 512-token RoPE sliding windows. Sparse async uses top-64 over host keys plus exact GPU prefix/suffix of 512 tokens each. HNSW uses graph degree 128, construction beam 2000, search beam 256, CPU float16 keys/values with float32 attention. It is not a recipe to move all layers' RoPE attention unmodified onto a host index.

GPU decode either overlaps attention on side streams, or batches adjacent queries to share one KV read. With a one-token shift, the batching-only asymptotic memory-read gain is at most 2x. Parallel overlap consumes spare throughput and can hurt saturated batches; attention kernels must limit KV splits so they do not occupy all GPU compute units. The B200 split counts 32/40/48/64 are measurements for that GPU, not MI210 dispatch constants. CUDA graph cross-token dependencies require an explicit event/state schedule; deferred launch or multi-token graphs are examples, not evidence of local implementation.

At 10M, Table 8 gives whole-model ms/token: dense 22.53→18.82 (~1.20x); exact sparse GPU 8.93→6.16 (~1.45x); sparse CPU 11.15→4.92 (~2.27x). At 128k sparse CPU is 7.26→4.57 (~1.59x). These are source measurements at batch 1, not local predictions; rollout sample count is not specified in the text, and latency CIs are not supplied. Accuracy is mostly evaluated up to 1M (HELMET 128k–512k), so 10M latency is not proof of 10M task quality.

## intake-3881 — Claim Verification Table

Machine anchors below and in JSON use only the abs-page text. Every deeper qualification was checked against the full PDF.

| Claim # | Claim | Verdict | Evidence & Locator |
|---|---|---|---|
| P1 | Single latent per token per 16-layer block | PARTIAL | PDF §4.1 pp.4–5/equation 5: **separate key and value latents**, each shared by 16 consecutive attention layers. `R = n*r`; 32-layer Llama has two blocks, hence four stored K/V vectors per token overall. Abstract's singular latent is shorthand. |
| P2 | 8-bit latents | PARTIAL | PDF p.5/Table 6 p.16: Llama/Mistral PP16 and PP32 use one-byte 8-bit floats. PP64/PP128 use 4-bit; Qwen2.5 PP32 already uses 4-bit. Implementation holds 4-bit values in 16-bit tensors and **counts** at 4 bits. Thus 47x and some 27x byte figures are computed budgets, not proven physical allocations. |
| P3 | LongBench 97.7% at 27x /96.9% at 47x | CONFIRMED | Tables 1,5,6,13: base-recipe averages over Llama-3.1-8B, Mistral-7B, Qwen2.5-7B. Score kept = per-task score/original, averaged over 11 tasks, then models; not absolute accuracy or ratio of pooled average scores. Mistral's second compression is 48x. About 2k prompts/model at 4k–32k, three healing seeds; cell intervals about ±2 points. |
| P4 | Extended healing 1.6–2.2h on 7–8B | CONFIRMED | Appendix A p.15: one GPU, four 7–8B models; GPU identity unspecified. Base recipe ~10 min on 2048-token text with KL only; extended 16384 tokens, hidden-state loss and look-up exercises, 2000 Adam steps. 70B extended costs 12.5h. Cannot transplant wall time to MI210 or a 27B/35B Colab job. |
| P5 | Training-free serving compressor | OVERTURNED | §4.2/equation 6, Appendix A: maps trained once per exact base model; teacher exact logits and optional hidden states; model weights frozen; straight-through quantizer. PCA start is not equivalent to healed quality. |
| P6 | RoPE permits keys to stay latent through attention | OVERTURNED | §4.1/4.3 pp.4–6, equations 7–8: compress keys **before** RoPE; decode per-layer keys and then apply relative position rotation every decode step. Position-dependent rotation prevents moving the decoder outside the token sum. Values permit weighted latent summation followed by a single linear decode (respecting each head's weights). |
| P7 | GQA compatibility | CONFIRMED | §3 and §5/Table 13: KV-head width explicitly `C=n_KV*d`; tests include GQA Llama/Mistral/Qwen2.5 and Qwen3-8B/32B. GQA is not a mathematical exclusion, though head-group weighting must remain correct. |
| P8 | Tested on Qwen3.8-27B and Qwen4-35B-A3B hybrids | NOT-FOUND | All model tables/§5.1: these targets are absent; no GDN/linear-state compression experiment. Nonadjacent attention layers separated by recurrent layers are different from tested consecutive attention-layer blocks. Dense-vs-MoE FFN alone does not forbid the linear latent, but hybrid redundancy and quality need measurement. |
| P9 | Million-token retrieval has no measurable loss | PARTIAL | Table 3 p.10, Appendix A/G: 1M/2M on specially long-trained Llama models, one healing run, 64/16 prompts, four synthetic tasks whose generators match healing exercises. Needs value correction **and** look-up exercises; at 1M PP32 score 51.4 vs original 50.0, without correction 35.4 and without exercises 43.9. Not broad long-document quality equivalence or context extension of an ordinary base model. |
| P10 | Large compression improves serving speed/quality universally | OVERTURNED | Table 4: PP32 decode **1.6–2.3x slower**, largely rebuilding keys. BrowseComp-Plus loses roughly 3–14 pp at 30x and above; generated-answer compression matters, especially Qwen3-32B. PP128 key lookup drops 31.9 pp on KVTC tasks. |
| P11 | Entire full cache is needed before compression | OVERTURNED | §4.3: accumulate block latent from per-layer contributions during exact prefill, discard each layer's KV; generation never stores the full restored cache. But peak working memory is much larger than final latent cache, and incremental streaming against already compressed prefixes is a separate, less tested mode (§7). |

### Accounting and controls that change the conclusion

The nominal factor is `(C/r)*(16/b)`. The measured logical cache factor counts 68 exact tokens (4 sink +64 recent): `T / ((T−68)/c +68)`. PP32's nominal 32x becomes ~27x on LongBench and ~30x at 32k. Decoder/encoder maps are excluded (268 MB for Llama-8B PP32; 537 MB PP16), and scratch, allocator padding, scaling and full model memory must be added for capacity planning. The 8-bit storage claim does not imply hardware-native FP8 execution.

Qwen2.5's base recipe retains only 95.7%/93.6% at 27x/47x; extended recipe gets 97.3%/95.6%. Abstract comparisons to BellowsKV need the longer recipe at 27x. Published BellowsKV high-compression numbers are copied, not reproduced; trained-release high-compression conversions run only its first training stage (Appendix C/Tables 7–9). The strongest comparator is therefore incompletely reproduced, not universally defeated.

Table 3 peaks: PP32 at 1M has 4.3 GB final cache but 43 GB peak; at 2M, 8.2 GB cache but 66 GB peak. PP64 peaks 52/85 GB. “One GPU” in this paper does not guarantee fit in one 64 GB MI210, especially 2M; accelerator type for these timings/healing is not stated in the supplied PDF. Value-error means per 65536-token stretch cost ~1 MB at 1M and ≤4 ms extra per generation step. Bias correction is near-neutral below 524288 tokens; its threshold-like benefit is not explained. At 2M the healing recipe omits the hidden-state term (Table 3 footnote).

All main results use exact attention over the whole prompt before final cache consumption. Chunk-streaming prefill against compressed earlier chunks retains 96.0% versus 98.3% on one Llama seed, difference −2.3 [−4.8,+0.4]; uncertainty is large. Sequential latent construction is not equivalent to evaluated repeated streaming compaction. Retaining generated answers exact improves Qwen3-32B but reduces achieved compression (Table 11). These distinctions matter for multi-turn server use.

## Hardware Principles Extraction

| Principle | MI210 gfx90a / two-card host | EPYC 9655 Zen 5 / NPS4 |
|---|---|---|
| Async data layout and indexing | Keep exact prefix/window and model computation in HBM; host index per KV head/layer/sequence. HIP streams/events can express overlap; dynamic request membership, causal insertion, cancel/slot-reuse and speculative rollback need explicit state. No native CUDA/CuTe binary reuse. | HNSW random pointer traversal is latency/cache-sensitive; 539 GB/s streaming bandwidth is not ANN bandwidth. AVX-512 FP16/BF16 conversion plus FP32 dot/reduction, contiguous vectors and NUMA-local graph/vector pages are plausible ports. |
| Async dispatch and tiling | Port warp32 assumptions to wave64; cap thread blocks/KV splits to leave residency for FFNs. Budget LDS ≤64 KB/workgroup and register pressure per shape. Two cards require per-layer ownership and real transfer/event accounting; 2×64 GB is not one coherent 128 GB allocation. | Start with one NPS4 quarter and local memory, then compare half/all-host placement only if justified; do not assume aggregate 539 GB/s on 24 threads. Current read-only worker is restricted to cores 20–23 and performs no benchmark. |
| Cross-layer latent layout | Store quantized K/V latents by token/block with scales; use FP16/BF16 decoder tiles. Fuse key decode→partial RoPE→QK and online softmax/value-latent reduction to avoid writing a full K cache to HBM. A wave64 port needs explicit head-group indexing and separate treatment of rotary/nonrotary dimensions. | Decode tiled rows with AVX-512, cache map tiles, accumulate float32 reductions. Pre-RoPE captures preserve compressibility; reconstruction arithmetic can dominate saved DDR5 reads. 96 MiB L3 per quarter is not enough to retain arbitrary long-context matrices. |
| Packing/precision | MI210 CDNA2 has no native FP8/FP4. One-byte float latents need explicit conversion to supported arithmetic; a packed INT4 or INT8 substitute needs its own calibration/quality proof. Unpacked 4-bit tensors cannot be credited as 4-bit memory. | Physical packed storage, scale metadata, tail padding and unpack costs must be measured. Wide SIMD handles conversion/packing but does not make latent formats mathematically interchangeable. |
| Cross-layer execution | Encode contributions while traversing layers; keys and values each need their own maps. Cross-layer weights cannot use the existing per-layer PHOTON residual loader. Recurrent GDN states remain exact. | Block normalization, running partial sums, maps, exact-window buffers and causal token lifetime must all be budgeted. Offline PCA/redundancy analysis is an inexpensive first gate. |
| Fusion/port cost | Planning estimate, not measured: HIP stream prototype ~3–5 engineering days after an async model exists; robust slot/graph/spec integration ~2–4 weeks. PiedPiperKV custom tiled decode/RoPE/FA backend + lifecycle ~2–4 weeks, separate CPU path ~1–2 weeks; training/calibration extra. | HNSW library integration and NUMA/vector packing prototype ~3–5 days; server lifecycle/parallel-load validation additional. Costs are build work, not reasons to label a technique inapplicable. |

Illustrative rooflines, **not measurements**: the async paper's 10M dense per-layer KV is 10.738 GB; a single linear scan at the local full-host 539 GB/s is ~19.9 ms. HNSW is sublinear with random reads, so neither that scan bound nor the paper's dual-socket 620 GB/s establishes local search time. Async requires host completion within the residual token/layer slack (plus queueing); local MI210's longer token time may increase slack but cannot guarantee a win under concurrency.

For the pinned 27B shape, 16 softmax layers ×2(K/V) ×4 KV heads ×256 dimensions ×2 bytes = 65536 bytes/token of f16 KV (~65.5 GB per decimal million tokens), before weights, GDN state and scratch. This is a layout estimate, not observed allocation. A source compression ratio based on f16 must be renormalized against local q8_0 (34 bytes/32 values): nominally a 27x f16-relative logical factor is only ~14.3x against q8_0, and 47x is ~25.0x, before overhead and architecture differences. No numerical claim about Qwen4 layer count/head geometry is inferred from its name.

## Local EPYC Grounding

All lane paths below were read in `/mnt/raid0/llm/tmp/wt-intake-20261211`, never `/workspace`.

| Pinned read | Observed consumer behavior and implication |
|---|---|
| `handoffs/active/long-context-program.md:L1-L21 @ c887004` | INF-59 owns long-context memory/quality; native context 262k and former 500k memory failure shape the objective. E22 full-host 539.3 GB/s and interleave 485.9 GB/s replace older CPU-era comparisons. |
| `handoffs/active/long-context-program.md:L38-L56 @ c887004` | Existing LSA quality and CPU rehabilitation gates use task accuracy/KLD and post-reset bandwidth; old token-level greedy divergence did not justify rejecting a sparse path. Async cannot inherit these quality receipts. |
| `handoffs/active/long-context-program.md:L212-L236 @ c887004` | EA-POOL separates scoring/mechanics; Lux pooling screen already passed offline with a budget caveat. Shape is 16 attention layers 3,7,…,63, 24Q/4KV, d256, n_rot64. Equal-byte Lux dominates the recent LoD screen. A new latent must beat this current comparator, not only eviction. |
| `handoffs/active/colab-training-program.md:L17-L21 @ c887004` | Single off-host NVIDIA GPU, Drive resume contract, local MI210/Zen5 acceptance, ~200 G4-h/month planning envelope; full retiring-base training prohibited, 1–2 G4-h pipeline smoke allowed. |
| `handoffs/active/colab-training-program.md:L46-L53 @ c887004` | PHOTON rank-22 per-layer residual trainer and exact safetensors loader/capture plumbing already demonstrated; older “capture/loader missing” notes are superseded by Dec 11 E2E proof. Full training is held for Qwen4-27B. Reported C1 KLD 0.8136 at 64k and 2.330 at 128k do not meet the stated ≤0.02 gate; valid plumbing is not quality promotion. These are handoff claims, not independently rerun evidence. |
| `/mnt/raid0/llm/llama.cpp/src/models/qwen35.cpp:L226-L244, L382-L424 @ fdfabc8` | Hybrid dispatch branches between recurrent GDN and full attention; attention output is immediately added into same-token residual. Async shifting changes this semantics, not an orchestrator feature toggle. |
| `/mnt/raid0/llm/llama.cpp/src/models/qwen35.cpp:L625-L715 @ fdfabc8` | QK normalization, partial/multi-section RoPE, output gate and projection surround attention. Pre-RoPE latent hooks must preserve all these operations; query-dependent output gating stays after reconstructed attention. |
| `/mnt/raid0/llm/llama.cpp/src/models/qwen35moe.cpp:L61-L77 @ fdfabc8` | MoE architecture also loads GDN parameters and recurrent-layer metadata/default interval. This confirms hybrid integration concerns without claiming a particular Qwen4 artifact was inspected. |
| `/mnt/raid0/llm/llama.cpp/src/llama-kv-compress.cpp:L718-L817 @ 39c13b5` | Experimental PHOTON computes within-layer token means plus per-head down/slot/up residuals with rank/shape checks. Loader accepts `blk.<il>.kv_compressor.<k/v>_<part>.weight`. It reconstructs a pooled row; it does not persist cross-layer token latents or implement per-step latent-key RoPE decoding. |
| `/mnt/raid0/llm/tmp/dive-20261211/ref-orch/src/features.py:L192-L196, L250-L251 @ 963f0f3` | Session/text compaction and context compression are high-level prompt mechanisms. These feature flags do not implement either new attention operator. |

### Direct comparison to COLAB-PHOTON-KV-COMPRESSOR-27B-1

| Dimension | Existing PHOTON/Lux task | PiedPiperKV implication |
|---|---|---|
| Compression axis | Pool ~10 tokens into cells plus local window/landmarks, each full-attention layer independently | Preserve all positions, compress channel width and share across attention layers; fundamentally different cache ABI |
| Training artifact | Small rank-22 down/slot/up residual matrices, existing capture→pack→trainer→safetensors→C++ chain | E/D maps, means, scales and latent quantizer metadata per shared block; cannot load directly into PHOTON |
| Training objective | Existing attention-output fitting/captured KV | Frozen-model output KL and optional hidden-state matching; transferable objective, but requires differentiable end-to-end teacher/student passes for faithful reproduction |
| Hybrid support | GDN intentionally untouched; 16 nonadjacent full-attention layers already wired | Group only those softmax layers, retain exact GDN. Test 1/4/8/16 attention-layer blocks; do not count 16 total hybrid blocks as 16 full-attention layers |
| Position handling | Default no RoPE center alignment for pooling; local partial n_rot64 | Pre-RoPE keys improve low rank, but key reconstruction must precede correct partial RoPE; do not infer that negligible chunk-center adjustment makes RoPE removable |
| Serving trade | Aim ≥1.05x decode and small quality loss at matched budget | Reported implementation is 1.6–2.3x slower; suitable as a capacity arm, not automatic speed replacement |
| Base model rule | Full 27B training held until Qwen4-27B, bounded smoke approved | Fresh maps per base model; do not redirect to retiring Qwen3.8 or assume transfer to Qwen4-35B-A3B. That model's sparse/linear-attention geometry needs a pinned artifact scan first |

The two MI210s make capacity alternatives more attractive but do not validate score retention past a model's trained context. Both papers require their own quality controls; neither warrants deleting PHOTON, abandoning existing sparse gates, or promoting a frozen production kernel.

## Derived-Actionables Ledger

These are preparation-only proposals for the owning session; no handoff rows, indices, notebooks, code or execution queues were edited. Each opportunity maps to an owner and a bounded decision.

### D02-A1 — actionable

Owner: `handoffs/active/long-context-program.md`; bearing sources: intake-3877.

Draft action: Draft an offline latency-budget packet from existing decode traces/captures: blocking CPU HNSW versus delay budget, index construction, PCIe traffic, per-sequence memory and batch occupancy on Zen 5 and both MI210s; distinguish architectural retraining from scheduling.

Basis: Cheap feasibility work can determine if host search fits one-token slack without modifying serving semantics or launching a benchmark.

### D02-A2 — monitor

Owner: `handoffs/active/colab-training-program.md`; bearing sources: intake-3877.

Draft action: Reopen trained async conversion only on availability of a compatible async checkpoint or separately approved affordable conversion recipe; first freeze quality and synchronous/asynchronous controls.

Basis: Paper conversion consumes 266.5B adapted tokens and uses 128 B200s for CPT/midtraining; this exceeds the existing Colab smoke authorization. Missing software is an estimated build cost, not a technical rejection.

### D02-A3 — actionable

Owner: `handoffs/active/long-context-program.md`; bearing sources: intake-3881.

Draft action: Draft a bounded saved-capture probe comparing pre-RoPE shared maps over consecutive full-attention layers with per-layer maps, PHOTON pool/window/landmarks and full KV at equal actual bytes; leave GDN exact and retain all positions. Split calibration and held-out prompts, report per-layer causal suffix output error plus all failure counts; advance only after >=30% held-out output-KL reduction vs equal-byte PHOTON on >=12/16 attention layers, otherwise stop.

Basis: Tests the cross-layer redundancy opportunity independently of decoder availability; offline attention KL is a screen, never a substitute for end-to-end full-vocabulary KLD or retrieval gates. The 16-layer hybrid grouping spans intervening GDN and must be explicitly tested.

### D02-A4 — actionable

Owner: `handoffs/active/colab-training-program.md`; bearing sources: intake-3881.

Draft action: Prepare a PHOTON smoke amendment comparing existing attention-output training with frozen-model logit distillation and optional hidden-state loss, preserving the approved 1–2 G4-h ceiling and interrupt/resume contract. Use frozen disjoint calibration/held-out manifests, current PHOTON C0/C3 and full-KV controls, actual bytes including maps/scales/scratch, raw per-item outputs, invalid/error/abstention/nontermination denominators; keep only at full-vocab KLD <=0.02 nats, retrieval drop <=2 pp and decode >=1.05x at 32k/64k on both local backends. Stop at 20 steps if memory/time prevents completion; full training remains held for Qwen4-27B.

Basis: Transfers the healing objective without substituting an incompatible cross-layer runtime or treating a plumbing success as a quality pass. 60 items cannot certify a two-point equivalence margin; retain uncertainty and require a powered independent follow-up before promotion.

D02-A1's packet must use frozen trace/config identities, synchronous CPU-HNSW and current GPU attention controls at identical search settings, and separately report index build, queueing, KV transfer bytes, batch occupancy and whole-model TPOT. Estimated effect is hidden attention latency; stop the paper-only feasibility step if no compatible checkpoint or affordable adaptation recipe exists, retaining the packet under A2's observable trigger rather than launching a zero-shot model mutation. A future empirical screen needs its own frozen prompts, raw outputs, held-out cohort, complete invalid counts, KLD/task-quality controls and predeclared futility threshold.

D02-A3 is an offline mechanism screen, not proof of whole-model quality: calibrate on one prompt set, hold out different prompts, fit E/D on pre-RoPE normalized softmax K/V only, count separate K/V maps and packed scales, and compare retained positions. Freeze source hashes and report failed layers explicitly; do not adapt rank after inspecting the holdout. Stop after the predeclared layer gate. Only a passing screen plus affordable base-specific healing and a versioned cache contract can trigger a real latent backend; any future runtime must pass unit/oracle parity first, then targeted backends, then a bounded live paired screen. No long A/B is proposed before those gates.

D02-A4 is an objective-transfer amendment proposal, not a claim that the existing saved QKV dataset alone reproduces full-model healing. If frozen-model forward/backward capture is unavailable within the approved smoke cap, record a resource-limited outcome and keep existing PHOTON training intact. Add independent multi-document/multi-fact and generated-answer/nontermination arms with complete denominators; synthetic needle success alone cannot advance it. The published value-bias correction is a separate per-context value-error mean; it is not the local PHOTON log-cluster-size attention bias `beta`. No unmeasured correction is silently treated as integrated.

## Dive-Surfaced Sources List

Only exact identifiers directly read in the supplied references are included; no URLs guessed from titles. Expansion is a recommendation to the owning intake session, not a fetched-source claim.

| Observed identifier | Bearing intake | What it settles | Recommendation |
|---|---|---|---|
| `arXiv:2610.35023` | intake-3881 | BellowsKV published versus trained-release compression, position treatment and paired runtime comparison. | ingest-and-dive — Directly observed in PDF reference p.13; nearest baseline and trained-release comparison is incomplete at higher compression. |
| `arXiv:2611.09598` | intake-3881 | Per-layer discrete-latent healing as an equal-byte alternative to cross-layer sharing. | ingest-and-dive — Directly observed in PDF reference p.13 and related work; isolates sharing benefit from quantized distillation. |
| `arXiv:2507.03153` | intake-3877 | Hybrid CPU/GPU attention implementation and synchronous-offload baseline for the local latency budget. | ingest-and-dive — Directly observed in full HTML references as HGCA; relevant to the DDR5/MI210 scheduling control, without assuming delayed attention can be installed zero-shot. |

## Artifact validation

JSON contains two FULL entries and 14 claim anchors. Every quote is checked as an exact contiguous substring of its declared disk artifact; all intake-3881 anchors point exclusively to the abs text. Numeric key claims share at least one numeric magnitude with their corresponding quote. Full-PDF-only findings (healing time, precision allocation, RoPE, architecture limits and table denominators) remain explicitly identified as deeper report/results evidence rather than invented abs-page quotes. No surfaced source was fetched or assigned a new intake ID. No production, handoff, intake-index, session-state or git mutation was performed; only the assigned Markdown and JSON were written.

Next: owning intake session reviews D02-A1/A3/A4 for filing under INF-59/INF-89 and retains A2 behind its checkpoint/budget trigger.

Artifact audit: clean
