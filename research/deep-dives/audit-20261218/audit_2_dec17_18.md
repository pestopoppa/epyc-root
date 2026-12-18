# Adversarial forensic audit — Dec 17–18, 2026 (audit_2)

**Result:** 20 confirmed findings: 0 CRITICAL, 6 HIGH, 8 MEDIUM, 6 LOW. No CRITICAL deployed failure established. Highest-priority corrections are the TopK packing proposal, FIT17 full-footprint rejection, AtomicChat reference mismatch, INT static export, Recirculation version delta and Ocyroe missing public artifacts.

This is an evidence audit and a task-proposal report. No benchmark, training, inference, production edit or handoff mutation was performed. All shell commands were pinned with `nice -n 19 taskset -c 36-39`. No prohibited governance files were read. Repository files under `/mnt/raid0/llm/views` and `/mnt/raid0/llm/epyc-root` were read-only; outputs and fetched evidence were written only under this scratch audit directory.

## Method and coverage

Loaded the intake index once with the C YAML reader, retained a JSON snapshot, selected all 111 records ingested Dec17/18 (72+39) plus Recirculation1260, and walked every retained raw-artifact reference. Scanned all 82 distinct HTML snapshots from start to finish, including full GitHub README articles and arXiv references/appendices, without a 30% cutoff; all 82 filenames matched SHA-256 contents. The same bytes back the linked evidence. Non-HTML/PDF-only/inline records are not misreported as HTML. JEPA was scanned mechanically for coverage but excluded from adjudication; no JEPA findings are filed here.

The full link inventory is `full_html_link_scan.json`; parsed source text and table captures are adjacent files. HTML table counts include mathematical layout tables and are not counts of independent result tables. Full-page scans discover links; they do not prove every dependency was executed or every cited paper independently audited. The scope is all retained snapshots referenced by these dates, not unrelated orphan files from every date in the global content-addressed store.

Read all named dives, Dec17 expansion w1b, Dec18 FTQ expansion w1a, relevant stage3 proposals, supplied external READMEs and source diff. Compared complete retained raw text/tables for named sources. Independently fetched both Recirculation versions, the full Ocyroe and SentryWard PDFs, the INT HF collection, SpillKV HF manifest, and public GitHub artifact trees; read Ocyroe prefix verification, ReTree recovery memory and FTQ decoder source. Audit-time code presence is not deployment or performance evidence.

## Confirmed findings

### A2-01 — HIGH — intake-4240: The proposed three-to-one shuffle reduction is unsupported and loses a distinct value

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/d01.md`; `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/stage3-plan.md`

**Exact omission/error:** d01 says packing ordered-float and expert cuts three shuffles to one. The supplied CUDA AND ROCm diff explicitly lowers a 64-bit shuffle into two 32-bit GpuShuffleWord calls. In the inspected topk-moe.cu bias branch, selection_wt=wt+bias chooses the expert, while the separate wt is returned. A packed selection score/index does not contain that output weight; packing wt instead changes routing. The no-bias branch already transfers only a float and index. d01 also omits total-order versus partial-order semantics, signed-zero/NaN handling and the runtime-num_outputs output loop changed to compile-time K with a guard. gfx942 compilation/codegen is distinct from the later gfx950 runtime evidence; neither proves gfx90a.

**Verdict/disposition:** Keep adopt_patterns, but rewrite HIP-TOPK-MOE-BITPACK-SHUFFLE-1 before implementation. Remove the asserted instruction saving; retain the distinct selection and output values. No deployed defect is established.

**Exact URLs to add:**
- [https://github.com/openxla/xla/pull/55644](https://github.com/openxla/xla/pull/55644)

**Concrete task:** Experimental source/ISA microgate: compare current code with packed compare plus explicit original-weight recovery, separately with/without bias. Require identical expert IDs AND output weights on ties, signed zeros, infinities, NaNs, exhausted candidates and k<K; inspect scratch and actual shuffle instructions, then stop if no instruction/register benefit. Argsort is a separate LDS/bitonic implementation and host sampling is a separate consumer; no beam-search/sampling speedup is evidenced by this two-file PR.

**Evidence:** `/mnt/raid0/llm/tmp/dive-20261218/diffs/intake-4240_pr.txt:55`; `/mnt/raid0/llm/llama.cpp/ggml/src/ggml-cuda/topk-moe.cu:146`; `/mnt/raid0/llm/llama.cpp/ggml/src/ggml-cuda/topk-moe.cu:202`; `/mnt/raid0/llm/llama.cpp/ggml/src/ggml-cuda/argsort.cu:167`

### A2-02 — MEDIUM — intake-4241, intake-4276: FTQ public kernel sources and benchmark links were left unread

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/d01.md`; `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/w1a.md`; `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/stage3-plan.md`

**Exact omission/error:** d01 compresses FTQ to synthetic NMSE plus no HIP. w1a explicitly did not read libftq and the plan says to request its source, although the public FTQ repository contains core encoder/decoder, AVX-512, CUDA and raw benchmark results. The raw README also links the FIT17 collection; it was stripped from text. Synthetic layer latency is not end-to-end speed and minimum-of-20 cold-cache timing is not a robust service estimate. The license is AGPL-3.0-only OR commercial, not only AGPL.

**Verdict/disposition:** MONITOR production integration still holds. Replace the missing-source/upstream-HIP-only wait with a bounded source/CPU feasibility screen; lack of HIP is an implementation cost. The audit-time tree also has Vulkan sources, but the README does not certify that backend: do not claim an AMD-ready release.

**Exact URLs to add:**
- [https://github.com/lifeiteng/FTQ](https://github.com/lifeiteng/FTQ)
- [https://github.com/lifeiteng/FTQ/tree/main/src](https://github.com/lifeiteng/FTQ/tree/main/src)
- [https://github.com/lifeiteng/FTQ/tree/main/benchmarks/results](https://github.com/lifeiteng/FTQ/tree/main/benchmarks/results)
- [https://huggingface.co/collections/FIT17/ftq](https://huggingface.co/collections/FIT17/ftq)
- [https://github.com/lifeiteng/llama.cpp/tree/ftq](https://github.com/lifeiteng/llama.cpp/tree/ftq)

**Concrete task:** Read the decoder and AVX-512 path; estimate a logical-warp32 HIP port versus wave64 rewrite before selecting either. A small encode/decode parity fixture and an E22-preflight CPU GEMV screen can answer feasibility without changing production or waiting for upstream. Stop on parity failure or no prospective quality/byte advantage.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/intake-4241_f6c89796.txt`; `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/w1a.md`; `GitHub FTQ tree 44e168bab78cd0cc4c2517bf8f3ed2642e63bf82; src/cuda/ftq_cuda_decode.cu uses lane=threadIdx.x&31, shared LUTs and scalar warp shuffles`; `/mnt/raid0/llm/tmp/audit-20261218/ftq_tree.json`; `/mnt/raid0/llm/tmp/audit-20261218/ftq_cuda_decode.cu`

### A2-03 — HIGH — intake-4242: FIT17 footprint rejection mixes backbone and full-model budgets

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/d01.md`; `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/stage3-plan.md`

**Exact omission/error:** The separate PLE footprint is correctly noticed, but no-footprint-gain is not established by comparing FTQ total weights with Q4 backbone size. The card explicitly excludes PLE from every main-model size. With the SAME 10.73 GiB table, FTQ is 20.74 GiB and Swift Q4_K_M is 32.77 GiB (22.04+10.73): 12.03 GiB less, before KV/buffers. Do not equate this file comparison with actual VRAM. d01 omits the PLE table ablation, its Stage-2-adapted-backbone confound, MTP draft hit rates, vision encoder table, 95/100 completed sample selection, and the difference between PyTorch and CUDA evaluation.

**Verdict/disposition:** No direct :8070 replacement remains justified: different Swift base and lower agreement remain real concerns. Change declined/no benefit to worth_investigating + bounded low-bit/MTP/host-PLE feasibility; do not promote it to production. The compact-table quality is measured, not inferred from the 8-bit table alone.

**Exact URLs to add:**
- [https://huggingface.co/FIT17/Qwen4-35B-A3B-FTQ-GGUF](https://huggingface.co/FIT17/Qwen4-35B-A3B-FTQ-GGUF)
- [https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B)
- [https://github.com/lifeiteng/llama.cpp/tree/ftq](https://github.com/lifeiteng/llama.cpp/tree/ftq)

**Concrete task:** Prepare a matched Swift-base footprint/quality sheet including all required files, PLE residency, output head, MTP and vision options. Use existing target-quality requirements; stop before compute if the Swift base is outside the operator-approved lane. If eligible, separate 8-bit-vs-IQ4_NL PLE from the jointly adapted 4.5-bit backbone and measure real memory plus task quality, not agreement alone.

**Evidence:** `/mnt/raid0/llm/tmp/dive-20261218/text/intake-4242.txt:1`

### A2-04 — HIGH — intake-4243: AtomicChat historical Q4_K_M-v2 evidence uses a different reference

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/d01.md`; `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/stage3-plan.md`

**Exact omission/error:** d01 proposes AD-Q4_K_M-v2 using historical KLD 0.03609 versus 0.04247 and omits the card warning that those values predate the December 14 BF16-reference correction. The repository BF16 GGUF has a Q4_K output projection. Corrected December 14-16 comparisons restore Qwen’s original BF16 output. The 87-window neutral corpus was used for tuning/selection, so calling it held-out validation would be false. The Q5 paired interval includes zero; an independent 18-window Wikipedia check favors Atomic in only six of eight pairs, with IQ3/Q5 slightly favoring Xylolabs and intervals crossing zero.

**Verdict/disposition:** The proposed independent local comparison is still appropriate, but historical v2 KLD cannot rank it against corrected NoMTP values or establish gain. Require the corrected parent/output-head identity and independently held-out prompts. No swap is supported yet.

**Exact URLs to add:**
- [https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/blob/main/benchmarks/neutral-gsq-rco-20261216/results.json](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/blob/main/benchmarks/neutral-gsq-rco-20261216/results.json)
- [https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/blob/main/benchmarks/neutral-bf16-20261214/results.json](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/blob/main/benchmarks/neutral-bf16-20261214/results.json)
- [https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/c93e56b88723044caa5fb44d752795e41f7a0cc8/model-00032-of-00033.safetensors](https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/c93e56b88723044caa5fb44d752795e41f7a0cc8/model-00032-of-00033.safetensors)

**Concrete task:** Correct QUANT-ATOMICCHAT-AD-V2-KLD-1 to pin file hashes, full-reference head, calibration exclusion, required shards/PLE and MTP tensors. Re-score candidates against one corrected BF16 reference with paired uncertainty and task/format quality. Reject an arm if the apparent gain is inside the A/A floor.

**Evidence:** `/mnt/raid0/llm/tmp/dive-20261218/text/intake-4243.txt:1`

### A2-05 — MEDIUM — intake-4243: Seven NoMTP tiers and the MTP release structure are absent

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/d01.md`

**Exact omission/error:** Only AD-Q4-NoMTP and historical Q4 v2 appear in d01. All eight NoMTP files embed PLE and have size/KLD tradeoffs; core-weight rankings differ from full-download rankings. Four Atomic tiers have tested Unsloth alternatives with fewer core bytes AND lower KLD. Earlier MTP-capable IQ1/IQ3 corrected comparisons and the 26-quant/28-layout MTP-v2 catalog are omitted. MTP-v2 includes a Q4_K output head even in derivatives labeled BF16/Q8_0. The card’s MTP speed tests have explicit A10, greedy/depth/context/output-cap scope; they are not MI210 measurements.

**Verdict/disposition:** Keep MTP-capable candidates for the current MTP lane, but retain NoMTP tiers as memory/quality frontier evidence rather than discarding the release wholesale. No additional quant lane or deployment is authorized by this audit.

**Exact URLs to add:**
- [https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-IQ1-NoMTP.gguf?download=true](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-IQ1-NoMTP.gguf?download=true)
- [https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-IQ2-NoMTP.gguf?download=true](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-IQ2-NoMTP.gguf?download=true)
- [https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-25.49GB-NoMTP.gguf?download=true](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-25.49GB-NoMTP.gguf?download=true)
- [https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-27.64GB-NoMTP.gguf?download=true](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-27.64GB-NoMTP.gguf?download=true)
- [https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-IQ3-NoMTP.gguf?download=true](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-IQ3-NoMTP.gguf?download=true)
- [https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-Q4-NoMTP.gguf?download=true](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-Q4-NoMTP.gguf?download=true)
- [https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-Q5-NoMTP.gguf?download=true](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-Q5-NoMTP.gguf?download=true)
- [https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-Q6-NoMTP.gguf?download=true](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/resolve/main/Qwen4-35B-A3B-AD-Q6-NoMTP.gguf?download=true)
- [https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/blob/main/benchmarks/MTP-v2/index.json](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/blob/main/benchmarks/MTP-v2/index.json)
- [https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/blob/main/benchmarks/MTP-v2/benchmarks.md](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-GGUF/blob/main/benchmarks/MTP-v2/benchmarks.md)

**Concrete task:** Extend the candidate sheet to eight NoMTP tiers plus eligible MTP builds; compare total file bytes and separately HBM-resident core bytes. First decide whether a tier offers relevant headroom after PLE offload and MTP loss; only survivors need independent quality tests.

**Evidence:** `/mnt/raid0/llm/tmp/dive-20261218/text/intake-4243.txt:1`

### A2-06 — HIGH — intake-4270: INT serving incompatibility is incorrectly inferred and task results are omitted

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/d07.md`; `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/stage3-plan.md`

**Exact omission/error:** The 99.6% boundary F1/+0.6% bits-per-byte numbers describe reconstructing ORIGINAL tokenizers, not the end-to-end task benefit. The paper’s Table 1 includes both gains and failures: Llama FIM 20.3 to 32.5 pass@1, Qwen FIM 26.1 to 41.2, Qwen long-context 75.9 to 78.0, but Qwen maths 44.6 to 42.4 and Llama long-context essentially flat. The README says BFS materializes a finite vocabulary and cached Uni-context-gram/Viterbi tokenizer, with no neural network called per token at inference. Static export is compatible in principle with a conversion workflow; GGUF needs a new tokenizer representation/implementation, not a perpetually neural serving path. EPHN predicts changed-vocabulary embeddings, and ALM cross-lingual LoRA transfer/swap-back is separate from blocked Qwen4 own-harness RL.

**Verdict/disposition:** Change not_applicable/declined to worth_investigating/MONITOR with a bounded offline artifact/parity gate. Keep the Qwen4 own-harness RL NO_GO. Static export is not proof of existing GGUF support, exact token-ID equivalence or cheap full training.

**Exact URLs to add:**
- [https://github.com/bminixhofer/implicit-neural-tokenizers](https://github.com/bminixhofer/implicit-neural-tokenizers)
- [https://huggingface.co/collections/benjamin/implicit-neural-tokenizers](https://huggingface.co/collections/benjamin/implicit-neural-tokenizers)
- [https://huggingface.co/benjamin/int-1000](https://huggingface.co/benjamin/int-1000)
- [https://huggingface.co/benjamin/int-100](https://huggingface.co/benjamin/int-100)
- [https://huggingface.co/benjamin/int-10](https://huggingface.co/benjamin/int-10)
- [https://github.com/bminixhofer/tokenizers](https://github.com/bminixhofer/tokenizers)
- [https://github.com/bminixhofer/torchax](https://github.com/bminixhofer/torchax)

**Concrete task:** Use the smallest released INT for a CPU-only reconstruct/save/reload fixture on multilingual/code boundaries; compare segmentation, reversibility, token count and required normalization metadata. Estimate GGUF Uni-context-gram/Viterbi support and EPHN export costs. Stop at feasibility; no task training or blocked harness RL is needed.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/intake-4270_833c0a65.txt`; `/mnt/raid0/llm/tmp/audit-20261218/ext_readmes/int.md:10`; `/mnt/raid0/llm/tmp/audit-20261218/int_collection_live.json`

### A2-07 — MEDIUM — intake-4271: Survey systems evidence is reduced to one supervision caveat

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/d07.md`

**Exact omission/error:** The dive omits sections 8.2-8.7 and tables 12-13: compute used to choose depth, readout-depth versus cache-construction work, per-pass cache policy, batching/cache traffic, and shape-dependent parity. Table 12 shows Ouro-1.4B all-passes-one-slot accuracy 78.09 to 0.23, whereas last-pass reuse in a different Ouro experiment is 78.92 to 78.85; these are not interchangeable cache schemes. PackLoop’s 64-request/1024-context H100 example favors packed cache reads despite MORE rounds/token. The survey’s released confidence records use 644/461 questions, distinct from the existing local n>=400 receipt.

**Verdict/disposition:** adopt_patterns holds, but add cache/work accounting to the existing looped-model screen; a task-type split alone does not capture the main systems risks. Link existing FlashLoop intake-3755 instead of duplicating its intake.

**Exact URLs to add:**
- [https://github.com/Mrkkew/Awesome-Loop-Transformers](https://github.com/Mrkkew/Awesome-Loop-Transformers)
- [https://github.com/Muuzzziiy/cql-handoff/tree/75b52dbfdb160eb5da59b7e7897bbeb0bb16ec91](https://github.com/Muuzzziiy/cql-handoff/tree/75b52dbfdb160eb5da59b7e7897bbeb0bb16ec91)
- [https://github.com/seal-rg/recurrent-pretraining](https://github.com/seal-rg/recurrent-pretraining)
- [https://github.com/raymin0223/mixture_of_recursions](https://github.com/raymin0223/mixture_of_recursions)
- [https://github.com/Superone77/FlashLoop](https://github.com/Superone77/FlashLoop)

**Concrete task:** In the existing released-looped-model fixture, log executed block evaluations, per-pass KV allocation, hidden-state parity, cache bytes and actual wall time. Compare resume versus recompute for the same exit decisions; stop if cache sharing changes outputs outside the defined tolerance. The companion catalog has 393 entries, so use its machine-readable export to deduplicate targeted follow-ups rather than ingesting all.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/intake-4271_db5ce9d5.txt`; `/mnt/raid0/llm/tmp/audit-20261218/upstream_2.txt`

### A2-08 — HIGH — intake-1260: Recirculation v3 is a substantive correction, not an unread re-encounter

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/d07.md`; `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/stage3-plan.md`

**Exact omission/error:** d07 admits it did not reread the paper but calls v3 verified. Direct v1/v3 comparison changes default mixing from beta=1-alpha to beta=1, retunes source/destination layers, and separates normal BOS-present PT perplexity gains (roughly 0.09-0.62% in the 4B table) from much larger IT/BOS-absent gains. v3 adds LongPPL, stronger temperature controls, and HumanEval trained on separate BigCodeBench data; MMLU test-set-overlap warnings remain. Its adaptive language-model experiment deliberately omits BOS on later windows. The old blanket 23% perplexity headline is not an ordinary serving expectation.

**Verdict/disposition:** MONITOR/no deployment holds. Correct version/effect-size/mixing metadata; separate frozen-base training-free recirculation from trained adaptive recirculation. A blocked Qwen4 RL pilot is not a technical reason to reject the former.

**Exact URLs to add:**
- [https://arxiv.org/html/2608.17981v1](https://arxiv.org/html/2608.17981v1)
- [https://arxiv.org/html/2608.17981v3](https://arxiv.org/html/2608.17981v3)

**Concrete task:** Update the proposed one-afternoon family-transfer screen with beta=1, valid BOS, temperature-only control, separately held-out data and serial-prefill cost; preserve the paper’s not-shovel-ready caution. No training or serving experiment was run here.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/recirc_v1_v3.diff`; `/mnt/raid0/llm/tmp/audit-20261218/recirc_v1.txt`; `/mnt/raid0/llm/tmp/audit-20261218/recirc_v3.txt`

### A2-09 — MEDIUM — intake-4208: ArtRL has a cheap independent offline path the dive did not discover

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261217-dec17/d08.md`

**Exact omission/error:** The mechanism, independent verifier and full-RL cost are correctly summarized, but the paper’s own repository link is stripped. The supplied 17.6 KB README provides a lightweight SDK, CPU tests and recorded offline task-transition replay without API keys or GPU training. Its four-line sample/report/sync integration is independent of doing the full TorchTitan run. A 4480-H100-hour paper cost and the blocked local Qwen4 RL pilot do not block inspection of this offline curriculum/verifier path.

**Verdict/disposition:** worth_investigating/MONITOR holds; narrow the local-training deferral to training. Add the executable offline reproduction path, not another full RL proposal.

**Exact URLs to add:**
- [https://github.com/facebookresearch/ArtRL](https://github.com/facebookresearch/ArtRL)
- [https://github.com/facebookresearch/ArtRL/tree/main/examples/quickstart_rewrite](https://github.com/facebookresearch/ArtRL/tree/main/examples/quickstart_rewrite)
- [https://github.com/facebookresearch/ArtRL/blob/main/art_rl/sdk.py](https://github.com/facebookresearch/ArtRL/blob/main/art_rl/sdk.py)

**Concrete task:** Prepare an isolated recorded r2-to-r3 transition replay and verify task history, blinded verification, reject/repair behavior and unchanged held-out evaluation tasks. Stop after the offline contract is understood; no keys, hosted run or Qwen4 training required.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/intake-4208_b52256e5.txt`; `/mnt/raid0/llm/tmp/audit-20261218/ext_readmes/artrl.md`

### A2-10 — MEDIUM — intake-4220: Frame Attention release and reconstruction controls are absent

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261217-dec17/d09.md`

**Exact omission/error:** d09’s video-diffusion MONITOR is reasonable, but no expansion required misses the own project/repo and a model-free minimal example, forward/backward tests, per-stage profiling, sink reservation, tail projection and LoRA merging. The paper’s ablations distinguish sparse-only from reconstructed tail and show full approximation can collapse semantics. No VLM/video-understanding transfer is established, but frame-structured visual prefill and calibrated sparse-plus-tail summaries are concrete hypotheses; absence of frame structure in text decode does not resolve them.

**Verdict/disposition:** Keep MONITOR; replace any blanket not_applicable conclusion with a low-priority visual-prefill/design lead. No claim that these CUDA kernels already run on MI210, or that bidirectional diffusion masks are valid for causal VLM attention.

**Exact URLs to add:**
- [https://jusend.github.io/frame-attention/](https://jusend.github.io/frame-attention/)
- [https://github.com/JusenD/FrameAttention](https://github.com/JusenD/FrameAttention)
- [https://github.com/JusenD/FrameAttention/blob/main/tests/reference.py](https://github.com/JusenD/FrameAttention/blob/main/tests/reference.py)
- [https://github.com/JusenD/FrameAttention/blob/main/benchmarks/bench.py](https://github.com/JusenD/FrameAttention/blob/main/benchmarks/bench.py)

**Concrete task:** A future model-free sparse-attention microfixture should compare exact selected blocks plus reconstructed tail against sparse-only and dense attention, including causal masks and headwise sinks before any VLM experiment. Check CPU-reference extractability and HIP/Triton build cost first; stop if no actual frame-structured consumer is eligible.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/intake-4220_bea7abbd.txt`; `/mnt/raid0/llm/tmp/audit-20261218/ext_readmes/frame_attn.md`

### A2-11 — LOW — intake-4188: LoopMax released checkpoints and plugin entry point lost as links

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261217-dec17/d04.md`

**Exact omission/error:** d04 already proposes a released-small-model screen and correctly prices attention-only training. Missing own-paper repo/HF links make it harder to execute that existing task. The README supplies three draft checkpoints, a Transformers benchmark, SGLang plugin serving, sampling controls and single-request versus batched verification modes. This is a reproducibility gap, not evidence that the underlying dive ignored LoopMax.

**Verdict/disposition:** worth_investigating/MONITOR and the existing D04-A7 screen hold. Add artifacts to that row; no second training pilot.

**Exact URLs to add:**
- [https://github.com/haiquanlu/LoopMax](https://github.com/haiquanlu/LoopMax)
- [https://huggingface.co/collections/haiquanlu/loopmax](https://huggingface.co/collections/haiquanlu/loopmax)
- [https://huggingface.co/haiquanlu/Ouro-1.4B-LoopMax](https://huggingface.co/haiquanlu/Ouro-1.4B-LoopMax)
- [https://huggingface.co/haiquanlu/Ouro-2.6B-LoopMax](https://huggingface.co/haiquanlu/Ouro-2.6B-LoopMax)
- [https://huggingface.co/haiquanlu/Huginn-0125-LoopMax](https://huggingface.co/haiquanlu/Huginn-0125-LoopMax)

**Concrete task:** Attach the released checkpoints and backend/temperature/concurrency controls to the existing AR-versus-shallow-gate test; keep exact proposal distributions and rollback. Gate MI210 and CPU portability separately and stop before retraining.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/intake-4188_7d3da652.txt`; `/mnt/raid0/llm/tmp/audit-20261218/ext_readmes/loopmax.md`

### A2-12 — LOW — intake-4190: Loop-pruning reproducibility code omitted despite good substantive coverage

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261217-dec17/d04.md`

**Exact omission/error:** d04 correctly distinguishes whole-loop reduction, layer pruning, task-specific quality and actual latency. The own-paper wandb/looped_language_models link is missing. README includes pinned model revisions, paired looped/dense Qwen controls, explicit calibration settings, resumable JSON outputs, Huginn BOS control and small-subset smoke commands; full runs use eight 96 GB RTX PRO 6000 GPUs.

**Verdict/disposition:** adopt_patterns/MONITOR holds cleanly; do not confuse a missing URL with a missing whole-loop-control recommendation.

**Exact URLs to add:**
- [https://github.com/wandb/looped_language_models](https://github.com/wandb/looped_language_models)

**Concrete task:** Reuse its pinned calibration and per-task report shape in D04-A9; inspect a tiny configuration before deciding single-device feasibility. Do not schedule the full eight-GPU reproduction or infer speed from removed layers.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/intake-4190_dc4c576c.txt`; `/mnt/raid0/llm/tmp/audit-20261218/ext_readmes/loop_prune.md`

### A2-13 — MEDIUM — intake-4193, intake-4238: SpillKV released-code assertion contradicts the actual gate

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261217-dec17/d05.md`; `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261217-dec17/w1b.md`

**Exact omission/error:** d05’s closing comparison calls SpillKV a stronger alternative with released code and models. w1b had already corrected this on Dec17. Audit-time GitHub tree d9da7bec7d185839ae4b75e7a972e9cac8acb164 still has only LICENSE, README and two images. HF revision 6dc2327cd2b909ca9ed8ad1244828e1200ada725 has only .gitattributes, README and one image; no adapters/router/policy weights. The 48-hour promise is not a release. d05 also applies the 9B -2.2 pp capability drop as if universal: the card’s 35B mean is 80.94 to 80.63 (-0.31 pp).

**Verdict/disposition:** The CURRENT release hold in w1b holds; no new disposition reversal or extra blocker is needed. Correct the stale d05 sentence and model-specific gate. Code availability remains unestablished, not a decline reason.

**Exact URLs to add:**
- [https://huggingface.co/SII-YmMao/SpillKV](https://huggingface.co/SII-YmMao/SpillKV)
- [https://github.com/Yingming-Mao/SpillKV](https://github.com/Yingming-Mao/SpillKV)

**Concrete task:** Use the confirmed repository/HF artifact identities as the release-gate receipt. Prepare interface and page-position parity fixtures independently of training. Re-probe when real files arrive, then bound only the approved awakening stage; no <=4 G4-hour run passes the present code/weights gate.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/upstream_0.txt`; `/mnt/raid0/llm/tmp/audit-20261218/upstream_1.txt`; `/mnt/raid0/llm/tmp/audit-20261218/spillkv_hf_live.json`; `/mnt/raid0/llm/tmp/audit-20261218/spillkv_hf_readme.md`; `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261217-dec17/w1b.md`

### A2-14 — HIGH — intake-4186: Ocyroe provenance blocker is now concretely resolvable

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261217-dec17/d04.md`

**Exact omission/error:** The original 20753-byte raw anchor is a 1659-character rendering-error page, and its sole quote proves only provenance. d04 recognizes this yet reports no expansion URL. The complete 15-page PDF explicitly supplies hzeng2000/Ocyroe. The public repo at db4af82d52a2765285147ed991b697c0a8de36e5 contains training code, prefix/suffix verification, artifact scripts and checkpoint links. Its README predates the original intake capture. This is a missed primary source, not a reason to reinterpret the boilerplate anchor as substantive evidence.

**Verdict/disposition:** worth_investigating and the existing integrated PROBE task hold; CLOSE the provenance-only prerequisite by adding new retained source anchors. The old dive-verified/FULL label must remain qualified as artifact inspection, not paper verification. No speedup is locally reproduced.

**Exact URLs to add:**
- [https://github.com/hzeng2000/Ocyroe](https://github.com/hzeng2000/Ocyroe)
- [https://huggingface.co/collections/naughtyrabbit/ocyroe-6b222710b5da0b60e4f001a9](https://huggingface.co/collections/naughtyrabbit/ocyroe-6b222710b5da0b60e4f001a9)
- [https://huggingface.co/naughtyrabbit/Qwen3-4B-Ocyroe-b16](https://huggingface.co/naughtyrabbit/Qwen3-4B-Ocyroe-b16)
- [https://huggingface.co/naughtyrabbit/Qwen3-4B-Ocyroe-NonThinking-b16](https://huggingface.co/naughtyrabbit/Qwen3-4B-Ocyroe-NonThinking-b16)
- [https://huggingface.co/naughtyrabbit/Qwen3-8B-Ocyroe-b16](https://huggingface.co/naughtyrabbit/Qwen3-8B-Ocyroe-b16)
- [https://huggingface.co/naughtyrabbit/Qwen3-14B-Ocyroe-b16](https://huggingface.co/naughtyrabbit/Qwen3-14B-Ocyroe-b16)

**Concrete task:** Ready SPEC-RETREE-AND-OCYROE-PROBE-1 from the released prefix_verify.py: compare mask-free committed prefix plus masked tree suffix with unified exact attention, including empty prefix/suffix, heterogeneous prefix lengths, page indices, graph replay and LSE merge. Fixed suffix plans must update indices/mask bits without stale graph state. Existing Qwen4 distillation remains a separate proposed adaptation.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/ocyroe_full.txt:1`; `/mnt/raid0/llm/tmp/audit-20261218/ocy0.txt`; `/mnt/raid0/llm/tmp/audit-20261218/ocy1.txt`; `/mnt/raid0/llm/tmp/audit-20261218/code0.py`

### A2-15 — LOW — intake-4246: Invariant-kernel companion source and cheap contract path omitted

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/d02.md`

**Exact omission/error:** The core fixed-order reductions, forward-only exactness and plain-sampling/speculation restrictions are accurately covered. The raw README links VeXact and runnable CPU contract/sanity tests and tiny-random examples; d02 has no expansion entry for this companion. Other linked kernels are acknowledged foundations/baselines, not twelve hidden own-paper implementations. SM100 requirements still prevent a drop-in MI210/Colab claim.

**Verdict/disposition:** adopt_patterns/MONITOR blueprint holds. Add source lineage and a contract-first option; no inference/training deployment is warranted.

**Exact URLs to add:**
- [https://github.com/verl-project/vexact](https://github.com/verl-project/vexact)
- [https://github.com/bytedance/Invariant-kernel/blob/main/docs/testing.md](https://github.com/bytedance/Invariant-kernel/blob/main/docs/testing.md)

**Concrete task:** Use fixed-prefix logprob comparisons across batch shapes, prompt chunking and graph modes in the existing invariance probe. Inspect CPU contracts before deciding whether their dependency surface is cheap enough; no full SM100 stack install needed for this audit.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/intake-4246_68780ab1.txt`

### A2-16 — LOW — intake-4263: TraCT cacheline isolation is absent from the transferred mechanism

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/d05.md`

**Exact omission/error:** d05 captures two-tier locking, flush/fence RAII and offset addressing but omits section 4.3 Context-Isolated Cacheline (CICL) and Table 1 protection/writer ownership. On the paper’s noncoherent multi-host device, disjoint-word writers can overwrite each other via full-cacheline writeback; locks alone are not the complete visibility/layout protocol. Its bibliography links Dynamo/NIXL/vLLM, not a concealed TraCT implementation.

**Verdict/disposition:** adopt_patterns/MONITOR holds. Current coherent in-process EPYC DRAM does not require the paper’s CXL flush protocol; do not invent a current serving bug.

**Exact URLs to add:**
None found; no own implementation URL is hidden in this source.

**Concrete task:** Before any cross-process slab design, specify generation/refcount publication and per-cacheline writer ownership together, with forced interleaving tests. Only import CICL-style isolation if the actual memory domain needs it; avoid a new CXL port task for the present topology.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/intake-4263_9be462e1.txt (section 4.3 and Table 1)`

### A2-17 — MEDIUM — intake-4261, intake-4262: ARC topology decision is sensible but its cost claim is not measured

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/d05.md`

**Exact omission/error:** No activation hop exists between the current independent-model GPUs, so no codec deployment is needed. However, the assertion that the numbers rule out ARC on any future PCIe split assumes its encode/decode cost exceeds the saved transfer time without a gfx90a timing. For the stated ~8 MB chunk at 25 GB/s, the maximum transfer saving is only about 0.3 ms/hop; that is a break-even bound, not a codec measurement. The source also exposes workload-specific acceptance, tail rates, byte breakdowns and reproducibility datasets absent from d05.

**Verdict/disposition:** Decline current deployment/keep accounting patterns holds. Reword impossible as unmeasured and currently unnecessary; missing CUDA-to-HIP plumbing is a build cost. Do not claim PCIe saturation or codec overhead was measured here.

**Exact URLs to add:**
- [https://huggingface.co/datasets/fxiao0369/deepseek-v4-pro-swebench-replay](https://huggingface.co/datasets/fxiao0369/deepseek-v4-pro-swebench-replay)
- [https://huggingface.co/datasets/gshasiri/ttft-deepseek-v4-pro-agent](https://huggingface.co/datasets/gshasiri/ttft-deepseek-v4-pro-agent)

**Concrete task:** Only if a real split-model consumer appears, compare codec cost plus compressed transfer against uncompressed transfer at the same tensor shape and quality; stop if the ~0.3 ms saving ceiling cannot cover overhead. Reuse per-workload E[C] and slow-round inflation now without deploying WAN serving.

**Evidence:** `/mnt/raid0/llm/tmp/audit-20261218/intake-4261_9546ca41.txt`; `/mnt/raid0/llm/tmp/audit-20261218/intake-4262_fe56a5c7.txt`

### A2-18 — MEDIUM — intake-4184: New full-scan own-paper repository beyond the old cutoff: LuckySpec

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261217-dec17/d04.md`

**Exact omission/error:** The paper explicitly releases code, CUDA patches, evaluation scripts and archived benchmark records at larryllr/LuckySpec. The link first occurs about 34.38% into the raw HTML and is absent from own_missed.json and the intake index. d04 already discusses DriftGuard versus expert pruning but loses the concrete implementation/provenance route.

**Verdict/disposition:** adopt_patterns/integrated holds; attach the release to the existing pruning and approximate-acceptance tasks rather than creating duplicate tasks.

**Exact URLs to add:**
- [https://github.com/larryllr/LuckySpec](https://github.com/larryllr/LuckySpec)
- [https://doi.org/10.5281/zenodo.25074813](https://doi.org/10.5281/zenodo.25074813)

**Concrete task:** Inspect the existing release’s union-cost and quality-control fixtures; reuse those in the already proposed DS41 expert-cost and DriftGuard arms, with exact verification kept as a separate baseline.

**Evidence:** `full_html_link_scan.json: intake-4184; raw character fraction 0.3438`

### A2-19 — LOW — intake-4195, intake-4196: New full-scan own-model links: ilogs

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261217-dec17/d05.md`

**Exact omission/error:** The blog and GitHub README link imodels/ilogs-lm and ilogs-lm-long plus versioned research directories. These are absent from own_missed.json and intake records; the blog model links occur around 91.3% into the raw HTML, the GitHub links around 51.5%. They are released implementation artifacts, not comparison-model citations.

**Verdict/disposition:** No new compression training allocation is justified by these links. Keep the existing declined Colab allocation; record the exact deterministic-model references and separate that budget decision from algorithmic applicability.

**Exact URLs to add:**
- [https://huggingface.co/imodels/ilogs-lm](https://huggingface.co/imodels/ilogs-lm)
- [https://huggingface.co/imodels/ilogs-lm-long](https://huggingface.co/imodels/ilogs-lm-long)
- [https://github.com/voyage-ai/ilogs/tree/main/research/compress_v1/](https://github.com/voyage-ai/ilogs/tree/main/research/compress_v1/)
- [https://github.com/voyage-ai/ilogs/tree/main/research/congruent_decoding](https://github.com/voyage-ai/ilogs/tree/main/research/congruent_decoding)

**Concrete task:** Source-only follow-up: compare its deterministic quantization/archive identity and verification contract with existing receipts. No new model run or inference test is proposed.

**Evidence:** `full_html_link_scan.json: intake-4195 and intake-4196`

### A2-20 — LOW — intake-4251: New full-scan own-dataset link: autoresearch scaling

**Dive:** `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-20261218-dec18/d03.md`

**Exact omission/error:** The GitHub README links the authors’ MasterZhou/autoresearch-scaling dataset at about 43.9% of the raw HTML; own_missed.json and intake records omit it. The deep dive already analyzes search/selection statistics, so this is a raw-record reproducibility lead, not authorization for autonomous search.

**Verdict/disposition:** adopt_patterns/integrated holds. Attach the dataset to the existing analysis; retain all autonomous-loop holds.

**Exact URLs to add:**
- [https://huggingface.co/datasets/MasterZhou/autoresearch-scaling](https://huggingface.co/datasets/MasterZhou/autoresearch-scaling)

**Concrete task:** Inspect dataset schema and retained search traces before proposing an offline winning-versus-held-out reanalysis. No dispatcher or keeper launch.

**Evidence:** `full_html_link_scan.json: intake-4251`

## AtomicChat and FIT17 table audit detail

All eight NoMTP rows were inspected. Their sizes include embedded n-gram PLE and omit MTP. GB here means decimal 10^9 bytes; these are author-scored files, not measured HBM.

| NoMTP build | Full GB | Corrected mean KLD | Original paired reference |
|---|---:|---:|---|
| AD-IQ1 | 20.355 | 0.216158 | KarLexAI KLX-IQ1_M |
| AD-IQ2 | 23.307 | 0.149704 | unbloat-ai UB-IQ2_XXS |
| AD-25.49GB | 25.493 | 0.120067 | Unsloth UD-IQ2_S |
| AD-27.64GB | 27.639 | 0.103276 | Unsloth UD-Q2_K_XL |
| AD-IQ3 | 30.832 | 0.064084 | Xylolabs Q3_K_M |
| AD-Q4 | 35.148 | 0.041574 | Xylolabs Q4_K_M |
| AD-Q5 | 42.365 | 0.030941 | Xylolabs Q5_K_M |
| AD-Q6 | 48.949 | 0.026685 | ggml-org Q8_0 |

MTP coverage includes corrected Dec14 IQ1-Quality-v5 (20.364 GB, KLD 0.222290) and IQ3-Quality (30.847 GB, 0.075058), historical Q4_K_M-v2 (38.58 GB, 0.03609 with OLD reference), the 26-quant/28-layout MTP-v2 catalog, and its mixed Q4_K head. The card reports 22/28 layouts faster and median +2.2% on its own scope; that does not rank MI210 candidates. Keeping all matching shards is required. Embedded PLE does not mean HBM-resident PLE; compare full-download and core-residency budgets separately.

FIT17 CUDA PLE comparison: FTQ8_0_ROW 19.37 GiB gives 87.78% agreement/KL0.18761; IQ4_NL 10.73 GiB gives 87.71%/0.18800 on the same published backbone. FTQ4_5_ROW 11.03 GiB gives 87.80%/0.18786 but uses a separately jointly adapted Stage-2 backbone, so it is not the same single-factor comparison. MTP hit rate 82.41% for FTQ versus 80.05% for Swift BF16 is draft-versus-own-backbone agreement, not measured acceptance speed. The 87.81% backbone agreement excludes five incomplete samples. Vision FTQ8_0 is 443 MiB with lower encoder-output MSE than its Swift Q8_0 comparator, but encoder MSE on 32 images is not task accuracy.

## Clean holds and rejected audit suspicions

| Intake / dive | Severity | Evidence and adjudication |
|---|---|---|
| 4212/4213 BCA / Dec17 d08 | OK | Complete paper and blog links/tables inspected. The paper has 34 HTML tables including equations; blog has two. d08 already covers segmental scan/folding, append-only logical key updates, trained-model requirement, 15–26% matched-loss compute claim, 72 added values/token/KV-head and the correct cache comparator. No own BCA GitHub/HF implementation link exists in these retained snapshots. 128K cache is 0.35 of all-full but 0.35/0.27≈1.30 of Full+SWA (rounded table); the prose reports 1.28. MONITOR holds; no inference-ready Qwen weight conversion is established. |
| 4258–4260 Hydra / Dec18 d05 | OK | Repo README, model card and report text support learned peer coordination and critical-path/tool-cost shaping. The 65.5→80.6 reward and 97→69.3 modeled-minute comparison is correctly scoped. The released FP8-GPTQ model is not a 4.5-bpw file: d05’s ~180 GB is a hypothetical requantization, requiring architecture and quality checks. No FP8 MFMA does not mean every software route is impossible. Keep model MONITOR and reusable harness/eval ideas; no new RL or large CPU model test is proposed. |
| 4182/4237 SentryWard / Dec17 d03,w1b | OK | Full 24-page PDF now read, resolving the old truncated extract for this audit. Table5 confirms 189 configurations:105 verified,64 findings,17 unsupported,2 unproved equivalence,1 budget exit; all-config median5.5s and successful-only14.9s have different denominators. README and real source tree support the event/witness adapter proposal; w1b already warns that CLI exit0 is not a pass. Strong-memory/real-arithmetic/fixed-shape limits still hold. Paper timing is offline analysis on AMD EPYC9R05; target kernels are Blackwell. No new AMD proof claim or duplicate adapter task. |
| 4187/4239 ReTree / Dec17 d04,w1b | OK | Repo README, real tree and recovery.py inspected. Fixed prior plus causal online deltas are real, and the logit consistency gate checks a probability ratio against0.01; it does not prove exact target-token identity or sampled-distribution preservation. d04 already treats sibling recovery as approximate/default-off, adds stronger proposed guards, and separates guidance/recovery arms. The absolute probability floor in d04 is a proposed safety criterion, not a claimed upstream feature. Verdict holds. |
| 4185 DSpruce / Dec17 d04 | OK | Full existing dive already distinguishes recurrent full-prefix correction, shortlist tail mass, fixed-backbone versus joint-fit cost and actual DFlash2 comparison. Full raw scan adds only cited Stanford Alpaca link, not an omitted own implementation. Integrated proposal holds. |
| 4209 stochastic rounding / Dec17 d08 | OK | Despite only two indexed claims, the dive explicitly distinguishes master/served codes, frozen base versus trainable adapters, export boundary, seeded rounding, quality and resume controls. No hidden own implementation link found. Counts alone do not show starvation. |
| 4210/4211 transfer law / Dec17 d08 | OK | Companion branch is already explicitly linked and the dive covers shape/stride/dtype dispatch, target-hardware calibration and real-GPU checks. Full raw scan adds bibliography links, not a missing own-paper code expansion. |
| 4226 TFU / Dec17 d10 | OK | Dive states both tensor-pipe/frequency normalization and missing-sample denominator. Blog has no lost own model/repo. Keep knowledge-only instrumentation pattern; do not turn an NVIDIA counter formula into measured gfx90a utilization. |
| 4248 ml-systems-notes / Dec18 d02 | OK | README is an educational index; existing radix-cache/CUDA-graph coverage and knowledge-only disposition are supported. No own-paper implementation/model link was lost. |
| 4214–4216 Nemotron / Dec17 d09 | OK, record-only | Note23 is controlling. Full-scan links include model formats, cookbook and llama.cpp PR33620, but none creates a test proposal here. A backend’s present causal default is a software limitation rather than universal hardware impossibility; this does not reopen the operator decision. No Nemotron test proposed. |
| 4217–4219 Code Any Shape / Dec17 d09 | OK for disposition | The project/model/repo already have own records4217/4219. Raw paper project link in own_missed is therefore a cross-reference restoration, not evidence of missing code availability. Preserve links to https://dyfcalid.github.io/code-any-shape/ , https://github.com/dyfcalid/code-any-shape , https://huggingface.co/Dyfcalid/code-any-shape-4b , https://huggingface.co/datasets/Dyfcalid/CAS-600K where the source exposes them. Existing domain decision is not overturned by source discovery; no training/test proposal. |
| 4205 ICSL / Dec17 d07 | OK: scanner false positive | The own socialtrait/icsl-skill-distill code is already intake4206, linked by cross_references. Do not file it as a new missing own-paper repo. Tencent youtu-agent is a cited framework, not the authors’ missing implementation. |

## Full-page stripped-link adjudication

New confirmed own-artifact misses absent from own_missed.json: LuckySpec repo at34.38%; ilogs model links at≈91.3% in blog/≈51.5% in GitHub; autoresearch dataset at43.89%; and Ocyroe repo/checkpoints recovered from its PDF because native HTML is broken. These appear in A2 findings above. FTQ collection is also newly recovered (39.83%) alongside its already-stage2b-known llama fork.

The survey’s additional post-cutoff sources occur at70.47% (cql-handoff) and≈85.65–85.75% (recurrent-pretraining, Ouro project, mixture_of_recursions, FlashLoop). These are code for surveyed papers, not five own implementations of the survey. FlashLoop already has intake3755. Add cross-source links/deduplicate rather than calling all of them new integrations. The own survey catalog remains a genuine missing expansion.

The new scan also found late bibliographic links in InferGen (DeepInfer, vllm-rlt, tokenspeed, KDA, old support-removal PRs), TraCT (Dynamo/NIXL/vLLM), and ArtRL (renderers/verifiers, datasets). These are dependencies, baselines, or external related work, not automatically stripped own-paper implementations. GitHub navigation, author profiles, arXiv feedback/LaTeXML links and theme credits are excluded. Neighboring model/project links such as OpenSkydive/SayKuku and Freefall/Dexter are contextual resources, not confirmed missed research artifacts. The full inventory is retained for review; missing a generic outbound URL alone is not a verdict reversal.

## Evidence identities and limits

- SpillKV GitHub tree: `d9da7bec7d185839ae4b75e7a972e9cac8acb164`; README last-modified2026-12-15T15:58:15Z. HF manifest: `6dc2327cd2b909ca9ed8ad1244828e1200ada725`, lastModified2026-12-15T15:57:54Z. No release change observed relative to supplied READMEs.
- Ocyroe tree: `db4af82d52a2765285147ed991b697c0a8de36e5`; README last-modified2026-12-17T07:56:17Z. Source inspected at that commit, including prefix verification and real training paths.
- ReTree tree: `4f062b5473bd2655064c944ebbaf9e08361728ef`; SentryWard tree: `212c7ed6268738f6693a45c0035fb9bab576f5ba`; FTQ tree: `44e168bab78cd0cc4c2517bf8f3ed2642e63bf82`.
- INT collection API confirms int-1000/int-100/int-10, training-tokenizer collections and int-tokenizers; repository export is actual documented functionality, not a benchmark run in this audit.
- Both Recirculation HTML versions, both complete PDFs and all supplied READMEs remain in this scratch directory. SHA-256 identities for fetched evidence follow. Models themselves were not downloaded, imports/tests were not executed, and no claim of build success or GPU residency is made.

- `recirc_v1.html` — `ddd8e8115ab413b1b725d2f55aa55f8a3b1b5c39aa799101c5352346ee123a79`
- `recirc_v3.html` — `26b6a4335fb5add38c0c6c167f64d57dafc96be9448eb71165db4741edb9f34f`
- `ocyroe.pdf` — `1d6c2eab775f6a463fb238cd02e3360402fc4a867e3db58ef84eb57b570d3064`
- `sentryward.pdf` — `af6784b5d983b480f189372dcc46330a6ccc183d6f21e64fb9df7c31a1ef21ed`
- `spillkv_hf_live.json` — `f790bcc581ec60646af18a668cdea1784730bf1bd020ac13cc22184960ef58eb`
- `int_collection_live.json` — `53a58f3bbd3c028a66f7995a81bd3aefb8ba06b18270dd4b5fc3d13de156b5c5`
- `code0.py` — `e60c23f85769388728dfd95b93902794e2c9d58fabda1230622e4f97573a7281`
- `code1.py` — `270358d5b9f854f053fe4e4dfbdee5fb1baef87ecb7fb65990a0c413bd31073a`

## Recommended filing order

1. Correct TopK proposal semantics and AtomicChat reference identity before those existing rows execute.
2. Repair INT and FIT17 dispositions; retain blocked-training and production-promotion boundaries.
3. Close Ocyroe provenance prerequisite using the now-retained implementation, and replace the unread Recirculation re-encounter with the actual version delta.
4. Attach the missing release/model/dataset links and systems controls to existing tasks; retain SpillKV’s already-correct release hold and all clean holds above.

These are proposed corrections. No intake row, handoff checkbox, shared index, serving configuration or production source was changed.

Next: owning intake session applies the confirmed corrections and readies existing bounded smoke rows from these exact artifacts.
