<!-- ENTRY: intake-4515 -->
# AtomicChat GLM-5.4-Uncensored-GSQ-RCO-GGUF — quantization, footprint and kernel review

Run `intake-20261224-dec24`; worker `w0m`; policy `stage2-quality/v1`. Source: the AtomicChat model card at https://huggingface.co/AtomicChat/GLM-5.4-Uncensored-GSQ-RCO-GGUF/raw/main/README.md (11,463 bytes, raw sha256 `ce36535c…`), read in full through the receipt, together with the extras `cards/rungs.json`, `cards/merge.json`, the Hugging Face tree listing and the GLM-5.4 LICENSE. Verdict: **worth investigating**, relevance **medium**. Following operator steering, this review covers quantization quality, speed, footprint and kernel requirements. The refusal edit is discussed only where it changes tensor types. Grounding revisions are `epyc-root` `c84f3f5`, champion `llama.cpp` `b50185a54`, and `llama.cpp-experimental` `0db32c06e`.

## What the release is

This is a text-only GGUF requantization of `zai-org/GLM-5.4-BF16` at revision `cc29741e`. It ships two rungs. The IQ1_M build has five shards totalling 185.00 GB, and the IQ2_XXS build has six shards totalling 211.42 GB. I summed the shard sizes in the HF tree, and they match `rungs.json` `size_bytes` exactly: 184,996,666,976 B (172.29 GiB) and 211,420,782,304 B (196.90 GiB). Both rungs have 1,501 tensors. `rungs.json` labels the architecture `glm-loop`, and the card says 28 of the 78 weight blocks execute twice with separate KV-cache entries. That looped schedule matters most for us. It does not exist in our fork: `src/llama-arch.cpp` at `b50185a54` registers only `glm4`, `glm4moe` and `glm-dsa`. A literal search for `glm-loop`/`GLM_LOOP` finds nothing in the champion tree or in `llama.cpp-experimental`. Loading the GGUF therefore depends on llama.cpp PR #35707, or on the AtomicBot-ai fork revisions `2f8813f` (GPU tests) and `24cc58d` (CPU logit equality on eight short inputs).

## GSQ-RCO recipe and tensor allocation

The recipe matches the ISTA family reviewed by w0a in intake-4500 and intake-3046. Both rungs share their non-expert types. GSQ refinement is applied only to the output head, which is stored as Q5_K. RCO allocates only the routed experts, and it ties the gate and up projections to the same type within each block, as in the DS41-1214 allocation dumps. The IQ1_M rung spends a 167.98 GB expert budget and splits each routed projection between IQ1_M and IQ2_XXS: gate and up are 53/22, and down is 44/31. The IQ2_XXS rung spends 194.41 GB and splits between IQ2_XXS and IQ2_XS: gate and up are 54/21, and down is 42/33. Each split covers 75 routed blocks, which implies three dense leading blocks out of 78. That is an inference to confirm from the BF16 `config.json`. As in intake-4500, the down projection receives more high-precision blocks than gate or up. This repeated pattern is a reusable prior for INF-80 GGUF-recipe work, recorded as an `adopt` mechanism outcome.

Subtracting the expert budget from the total size leaves about 17.02 GB of non-expert weight in the IQ1_M rung and 17.01 GB in IQ2_XXS. This agrees with the shared-type statement. `merge.json` shows that the uncensored variant changes only 153 tensors: 78 `attn_output` and 75 `ffn_down_shexp`, each edited in BF16 and requantized to Q6_K with the calibration importance matrix. The other 1,348 tensors are byte-identical to `AtomicChat/GLM-5.4-GSQ-RCO-GGUF`, whose shard hashes `merge.json` lists. For our purposes the unedited sibling is the correct artifact, and it is proposed for Stage-2b expansion.

## Footprint against our hardware

Neither rung fits in 2× MI210 (128 GiB HBM2e) even before KV and compute buffers. IQ1_M exceeds HBM by about 44 GiB on weights alone, and IQ2_XXS by about 69 GiB. A full `-ngl 999` example like the card's eight-A100 command cannot be reproduced here. Two local shapes are realistic:

- **Hybrid placement.** The ~17 GB of non-expert weights, the KV cache and the highest-precision routed blocks go in HBM. The remaining IQ1_M/IQ2_XXS experts stay in EPYC 9655 NPS4 DDR5 via `-ncmoe`/`-ot`.
- **Pure CPU.** The whole model runs on the 1.1 TB host.

The looped blocks complicate both. Each of the 28 repeated blocks adds a second KV entry per token, so per-token KV bytes scale with 106 effective layers rather than 78. If the loop re-reads the block's weights on the second pass, the decode bandwidth per token rises as well. W0M-A2 asks for a paper placement model in the style of INK2-MI210-PLACE-1. The decode ceiling cannot be estimated until expert count and active parameters come from the BF16 config. Local host evaluation is deferred to Stage 4.

## Kernel compatibility

IQ2_XXS has full MMQ and MMVQ coverage in `ggml-cuda` on gfx90a. IQ1_M is dispatched only through MMVQ (`vec_dot_iq1_m_q8_1`). Batched expert prefill on IQ1_M tensors therefore falls back to dequantize plus BLAS on the MI210, which is the same gap w0a logged for the DS41 IQ1_M rung. Rather than minting a duplicate AutoKernel row, the GLM rung is attached as a second consumer of that row (W0M-A3). On the CPU, `ggml_vec_dot_iq1_m_q8_K` and `ggml_vec_dot_iq2_xxs_q8_K` in `ggml-cpu/arch/x86/quants.c` take AVX2 SIMD paths (row-wise dot products rather than an AVX-512 tiled GEMM). The CPU risk is concentrated in the unported loop graph, not in quant kernels.

## Quality evidence and limits

The reported metrics are screening-grade:

- **KL.** First-token top-50 KL is measured on 15–16 prompts against an absolute target of 0.10.
- **MMLU.** A 64-question MMLU subset gives 53/64 for both unedited rungs. After the edit, IQ2_XXS loses 3.1 points (p = 0.5).
- **L2 probe.** One eight-token prefix gives relative L2 to BF16 of 0.519 for unedited IQ2_XXS.

All runs used 8× A100-40GB. On that hardware, reloading the same unedited IQ2_XXS build moved the first-token distribution by mean 0.056 (max 0.417), so the noise floor sits close to the effects being reported. Full-vocab KLD and PPL against BF16 are the gates we need, and W0M-A4 makes them the admission criterion if the loader lands.

## Disposition

The next steps are the two Stage-2b expansions: PR #35707 with its fork commit, and the unedited sibling. The pinned BF16 config is also expanded to get the architecture arithmetic. The uncensored rung itself is not a serving candidate. The adapter repo, the app front end, the badge assets and GLM-5.3 are skipped under the operator's scope.
