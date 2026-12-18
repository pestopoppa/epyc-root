# Audit 3: Dec 15 (morning + NeurIPS-26) and Dec 16 thin, starved and stripped-link forensics

- **Date:** 2026-12-18. Read-only; nothing under `views/` or `epyc-root` was edited.
- **Scope:** `intake-4040..4170`, except the JEPA set `4154..4160` (covered by audit_1, jepa_a and jepa_b) and the classic citations `4073..4076`.

## Method

- Parsed `research/intake_index.yaml`, then resolved every `claim_anchors[].source_artifact.relative_path` to its file in `/mnt/raid0/llm/state/vidya/raw-anchors/sha256/`.
- For each raw file I extracted the hrefs and plain text and counted its tables. Scan output is in `/mnt/raid0/llm/tmp/audit-20261218/a3/` (`scan.py`, `scan.json`, `txt/`).
- I checked every GitHub/HF `owner/repo` link against all deep-dive markdown and `intake_index.yaml`.
- I parsed the GGUF headers of the live `:8070` model directly (`/mnt/raid0/llm/models/ggml-org/Qwen4-35B-A3B-GGUF/*Q4_K_M*`).
- I web-fetched the 7 Stage-2b URLs that were never followed: KV-Cheese abs, `mit-han-lab/Quest`, the KernelFuser project page, the AlphaQ project page and repo, `llama.cpp#31185`, and the NOPO abs.

## Summary

| Sev | Count | Items |
|---|---|---|
| CRITICAL | 0 | none |
| HIGH | 1 | G1: intake-4153 run guide under-extracted (3 claims from a 22 KB text body) |
| MEDIUM | 6 | G2: stale PLE "shard-3 4.9 GB" text; G3: AlphaQ per-expert map not expressible in GGUF; G4: UniPrefill hybrid number and QSA-indexer synergy; G5: Rev-gen1 GGUF/isolation spec; G6: Dec 16 Stage-2b lists never executed; G7: Quest has no GQA support |
| LOW | 5 | G8: Dec 15 one-claim KB entries (including SelfForge peripheral repos); G9: KV-Cheese/NOPO still PDF-only; G10: KernelFuser has no code; G11: stripped dataset and corpus links; G12: Qwen4 not in registry |
| OK | 10+ | interwhen, Conformal Agent Error Attribution, CORVUS, NOPO/RELEX, TwinPrune/QViD, MEAKO, SWE-KERNEL-BENCH, KCert, NVSHMEM, the SelfForge core sources |

**No verdict needs to flip.** The fixes are claim/KB backfills, task-spec corrections and four new bounded tasks.

---

## HIGH

### G1: intake-4153, Unsloth Qwen4-35B-A3B run guide (`dec16/d07.md`, Sonnet low)

- **Source:** `sha256/ac/ac421606…raw`, 2.04 MB HTML with a 22 KB text body.
- **What was captured:** only 3 key_claims (the engram KLD, the MTP acceptance, and "SSD saves 30%"). d07 is 3.1 KB.
- **What the source also contains (all missed):**
  1. **Official Qwen4 sampling table.**
     - Thinking: T=1.0, top_p 0.95, top_k 20, min_p 0, presence 0.
     - Non-thinking: T=0.7, top_p 0.80, top_k 20, presence **1.5**.
     - Quants ≤ UD-IQ2_XXS: min_p 0.01 plus presence 1.5, because they "sometimes loop".
     - Reasoning efforts are `xhigh/high(default)/low/off`. There is a "Preserve Thinking" mode.
     - Output caps: 262,144 tokens for reasoning and 131,072 for the final response.
  2. **Architecture facts.**
     - 40 layers = 10 × (3 GDN + **1 QSA**), each followed by MoE.
     - Hidden 2048, vocab 248,320.
     - 256 experts, 8 routed + 1 shared, expert FFN 512.
     - The 20B engram is 10M bigram/trigram entries at **layer 2**.
     - A **2B MTP module**.
  3. **MTP detail.**
     - Head precision per quant: Q4_K 0.49 GB, Q5_K 0.59 GB, Q6_K 0.71 GB, Q8_0 0.92 GB, BF16 1.72 GB.
     - Depth 3 and 4 are slower than depth 2.
     - A100: 216–219 t/s at depth 2 vs 195–196 at depth 1.
     - The gain on prose collapses at n-max 3 (1.04–1.05×), against about 1.3× on code.
     - Every Unsloth GGUF embeds the MTP head. Our ggml-org model instead ships a separate `mtp-Qwen4-35B-A3B-Q8_0.gguf` (2.0 GB, on disk).
  4. **`--moe-cache-mib`.** When the model does not fit in VRAM, decode is 131–138 vs 69–72 t/s on 24 GB, 127 vs 70 on 16 GB and 95 vs 53 on 8 GB. This is a direct prior for the ported `llama-moe-cache` stack (`deepseek-v41-flash-evaluation.md` C24-MOE-CACHE) and for intake-4169.
  5. **Full 21-quant table** (B200, engram on CPU).
     - UD-Q4_K_M: mean KLD 0.0387, top-1 93.20%, accuracy 94.4%.
     - UD-Q4_K_XL: 0.0375, 93.20%, 95.0%.
     - UD-IQ4_XS: 0.0532, 95.2%.
     - UD-Q8_K_XL: 0.0171, decode only 152.5 t/s.
     - Engram KLD on UD-Q4_K_XL: IQ4_NL 0.0375 → Q5_1 0.0358 → Q8_0 0.0352 = BF16 0.0352.
  6. **Tool calling and long context.**
     - BFCL v3 AST, paired 95% CI against UD-Q8_K_XL: every quant ≥ UD-IQ1_M is within CI. Only IQ1_S is significantly worse (−5.2 pp).
     - RULER-style at 32K/64K/128K: UD-Q3_K_XL, IQ4_XS and Q4_K_XL all score 1.000. Every quant scores ≥ 0.98 at 128K.
  7. **Vision** (ChartQA/DocVQA/TextVQA): UD-Q4_K_M is within CI of UD-Q8_K_XL (+0.8 pp).
- **Verdict:** holds (adopt_patterns / monitor).
- **Proposed tasks:**
  - **G1-T1:** backfill 5–7 anchored claims into intake-4153 (items 1–6), each quote-anchored against `ac421606…`.
  - **G1-T2:** QWEN4-GEN-DEFAULTS-1 [non-inference]. Register the Qwen4 sampling table as `generation_defaults` once Qwen4 is registered (see G12). Add the IQ2-and-below loop guard (min_p 0.01, presence 1.5).
  - **G1-T3:** QWEN4-HBM-QUANT-FRONTIER-PRIOR-1 [non-inference]. Use the Unsloth RULER/BFCL/KLD table as a prior to pick ≤ 2 candidate quants (UD-IQ4_XS, UD-Q3_K_XL) that would free HBM for 1M-context KV. Gate them on our own KLD and A/A floor inside QUANT-ATOMICCHAT-AD-V2-KLD-1. Do not adopt on Unsloth numbers alone.
  - **G1-T4:** append the `--moe-cache-mib` 2× prior to C24-MOE-CACHE and intake-4169, labelled as a vendor number on non-gfx90a hardware.

## MEDIUM

### G2: intake-4152/4153 stale "shard-3 4.9 GB PLE" text (`dec16/d07.md`, `stage3-plan.md` rows 27/177, handoff checkbox title)

- **Verified today by GGUF header parse:**
  - `per_layer_token_embd.weight [128,160003584]` is **IQ4_NL in shard 2** (shard 2 holds 118 tensors and is 27.99 GB).
  - Shard 3 (4.9 GB, 764 tensors) contains `token_embd Q8_0` and the remaining weights. It is not the table.
- The handoff's 2026-12-16 S1 note already corrected this (10.73 GiB, shard 2). Still stale:
  - d07 ("The 4.9 GB third shard is the bundled table");
  - stage3-plan P3 rows;
  - the `QWEN4-PLE-OFFLOAD-AND-Q8-AB-1` checkbox headline (`quantization-and-low-bit.md:529`);
  - the 4153 claim_correction ("20 GB-class table").
- **Effect size the A/B must resolve.** The Q8_0 swap's expected gain is small: mean KLD 0.0375 → 0.0352 (−6%). It costs +10.5 GiB RAM.
  - The A/B therefore needs a futility look at N/2.
  - It must show the delta clears the A/A floor before any claim.
- **Verdict:** holds.
- **Task:** G2-T1. Correct the d07, stage3 and checkbox text, either by an operator-authorized edit or by an erratum line in the handoff (owner's call). Add the 6% expected effect and the futility look to the A/B spec.

### G3: intake-4090 AlphaQ (`neurips26/d02.md`, D02-A1/A2)

- **Claim at fault.** D02-A1 says the alpha map "applies directly through `llama-quantize --tensor-type blk.N.ffn_{up,gate,down}_exps=<type>`".
  - GGUF stores all experts of a layer as one merged 3-D `ffn_*_exps` tensor with a single ggml type.
  - So AlphaQ's **per-expert** allocation, its core granularity, is not expressible. Only a per-layer aggregate is.
- **Repo** (`github.com/Superone77/AlphaQ`, README in `ext_readmes/alphaq.md`):
  - No LICENSE file.
  - Supported models are Mixtral-8×7B, DeepSeekV2-Lite and Qwen1.5-MoE only (`qwen_main.py`). The paper's Qwen3-30B-A3B result has no listed entry point.
  - The quantizer is GPTQ with a PuLP MILP.
  - FARMS defaults to **128×128** sub-matrices with max 256 blocks. d02 says "256×256"; this needs reconciling against the paper.
  - The own project page `superone77.github.io/AlphaQ/` was stripped. It adds no text-readable Qwen3 results.
- **Verdict:** holds (worth_investigating).
- **Task:** G3-T1. Amend D02-A1:
  - compute alpha per expert;
  - aggregate per layer (min/mean) into a per-layer `--tensor-type` map;
  - log the within-layer alpha spread;
  - treat per-expert mixed types as needing a custom split-expert GGUF (out of scope).
  - Port only `utils_alpha.py` and the FARMS logic, clean-room, since the repo has no license.

### G4: intake-4094/4095 UniPrefill (`neurips26/d03.md`, D03-A3)

- **Headline conflated.** "Up to 2.1× TTFT" is the LLaMA-3.1-8B figure. The relevant **hybrid** figures are:
  - Qwen3-Next-80B-A3B (3:1 linear/full, the same layout as Qwen4): **1.68×** TTFT at 128K, +68% throughput;
  - Gemma-3: 1.49×.
- **Gap.** In Qwen4, the 1-in-4 attention layer is **QSA, a learned sparse indexer**, not dense attention.
  - UniPrefill's block top-p token scoring (last 128 queries, G=64, sink 128) could be driven by the QSA indexer scores that `QSA-GVR-TOPK-1` already dumps.
  - That makes for a cheap zero-GPU feasibility signal the dive did not mention.
- **Verdict:** holds (monitor).
- **Task:** G4-T1 UNIPREFILL-QSA-INDEXER-RETENTION-SCREEN-1 [non-inference].
  - From existing QSA index-score dumps, compute the per-block retained-token fraction at top-p 0.98/0.99 for each QSA layer.
  - Use it to bound how much of the later GDN/MoE FLOPs could be skipped.
  - Stop if the median retention is ≥ 70%.

### G5: intake-4064 Rev (`dec15/d06.md` task TD-ORDER-AUDIT-AND-REV-BENCH-1)

- **Model inventory** (`ext_readmes/rev_models.json`): HF has 10 Apache-2.0 repos.
  - nano (Qwen3.5-0.8B), micro-lite and micro (2B), mini-lite and mini (4B), midi-lite and midi (27B).
  - Plus `Rev-gen1-nano-GGUF` and two nano MLX repos.
- **Problems with the task as written:**
  - It says "benchmark `delip/Rev-gen1-mini` (Qwen3.5-4B Q8_0 GGUF)". **No official GGUF exists for mini**; only nano ships a GGUF.
  - Rev's order invariance relies on **isolated per-option path-GDN/trie execution**. A flat single-prompt llama.cpp run is the "joint/mask-only" mode the paper shows leaks (+9–11 pp flips). So a naive conversion would not reproduce the property being benchmarked.
- **Verdict:** holds.
- **Task:** G5-T1. Amend the task:
  - convert mini to GGUF ourselves (record the hash);
  - score each option in a **separate request/slot** (or with tree-GDN isolation);
  - add `Rev-gen1-nano-GGUF` (0.8B) as a low-cost CPU sidecar arm.

### G6: Dec 16 Stage-2b expansion lists never executed (`dec16/d03, d04, d07, w1b`)

Dec 16 ran only Wave-1 (4161–4167). The per-dive "Stage-2b expansion" sections below were never minted:

| Dive | URL | Status today |
|---|---|---|
| d07 | `https://github.com/ggml-org/llama.cpp/pull/31185` | Fetched: **merged**, "external PLE file loading". `--shard`/`--ple` are aliases; converter `--no-ple` strips the table but keeps its metadata. "In place of the model's own" behaviour is asserted only by a downstream Unsloth PR. The S1 note found `--ple` wired at `llama-model-loader.cpp:712-800`, so it is resolved enough for the A/B. Still needed: a one-line test that the loaded table overrides the shard-2 copy (VRAM/RSS delta). |
| d07 | `https://github.com/ggml-org/llama.cpp/pull/33626` | Upstream Qwen4 support; no diff against local `qwen4exp` was done. |
| d04 | `https://arxiv.org/abs/2612.23755` appendices A/B | TraceGym failure codes, needed for D04-A2. |
| d04 | `https://github.com/SakanaAI/SakanaCode` `docs/` | The OpenAI-endpoint question is still unresolved (adoption is declined, so LOW impact). |
| w1b | `https://github.com/mit-han-lab/Quest` | See G7. |
| d03 | KernelFuser own page `https://wenbinwang12.github.io/KernelFuser/` | Stripped; see G10. |

- **Task:** G6-T1. A mini Wave-2 of 3 entries: #33626 diff vs `qwen4exp`, TraceGym appendices, Quest repo.

### G7: intake-4167 Quest (`dec16/w1b.md`, P7 offline screen)

- **Repo facts** (fetched): MIT license. Evaluated only on LongChat-7B and Yarn-Llama2. The README TODO **"Support GQA models" is unchecked**. Build is CUDA-only (flash-attn, libraft); there is no ROCm, CPU or llama.cpp path.
- **Consequence.** The P7 Quest baseline cannot reuse the reference selector for Qwen4 or Qwen3.8 (GQA). The screen must define a GQA-aware page bound itself, e.g. the max over the query heads in a group of Σ max(q·min, q·max).
- **Verdict:** holds.
- **Task:** G7-T1. Add the GQA bound definition and "reference code not reusable (no GQA)" to the P7 spec.

## LOW

### G8: Dec 15 morning one-anchor entries

The entries are 4047 KCert, 4051 NVSHMEM, 4058–4062 llama.cpp PRs, 4066 Evolving Infra and 4068–4071 SelfForge/Inkling.

- **Why one anchor.** The Codex-Terra d02/d04/d05/d07 runs emitted one key_claim each. The dives themselves are substantive and read in full: KCert Table 2 (96 = 14+12+7+7+22+16+18), AGPL-3.0, A100/H100 profiles; NVSHMEM 672/73 GB/s; ReplaySSM 1,317.5 → 188.6 MiB; the SelfForge LoRA target list and SFT/DPO recipe.
- **No decision-relevant fact was lost.**
  - No own repo was missed: KCert's repo was expanded as 4078. `openai/math` is a citation. SelfForge's HF model and gen-3.2 tree are captured.
  - `remnic`, `omarchy-mlx` and `omarchy-ane` are the author's MLX/ANE tooling and not applicable.
- **Verdict:** holds for all of them.
- **Task:** G8-T1 (KB fidelity). Backfill 2–3 anchored claims per entry from the dive text, so that retrieval does not see a one-fact entry.

### G9: Still PDF-only (stage1-unverified)

- KV-Cheese 4151: v1 only, no HTML, no code.
- NOPO 4118: v1 only, NeurIPS Spotlight, no HTML, no code.
- Semantic Gravity Fields 4063: not re-checked.
- **Verdict:** holds (monitor). Recheck the HTML at the next arXiv revision.

### G10: KernelFuser 4137

- The own project page is stripped. Its "Code repository" button points to `#`, so no code is released.
- The page covers 18 open-weight models plus a production ranking model and is "under review".
- **Verdict:** holds. Add it to monitors for a code release.

### G11: Stripped dataset and corpus links (not own code)

- 4065 CoRE: `datasets/Inferact/codex_swebenchpro_traces`, `nebius/SWE-rebench-openhands-trajectories`. These are possible prefix-reuse replay corpora for the kv-cache-program.
- 4066: `xLLM-AI/xllm-service`, LMCache PR #1128.
- 4064/4080: `LocalLLaMA/typed-decisions`, `avbiswas/bev-decision(-150K)`. These are candidate frozen sets for TD-ORDER-AUDIT.
- 4079: `avbiswas/bev-decider-0.4B`, `jaredpalmer/kev-4b`, `wfzyx/von`, Tacit 1.7B/4B, `vllm-sr/d3-nano`. They are named in w1b without URLs, as comparator models.
- 4113: `nlile/24-game`.
- 4107: `SWE-PolyBench_Verified`.
- **Verdict:** holds. Optional pointers only.

### G12: Qwen4 is missing from the registry

- `epyc-orchestrator/orchestration/model_registry.yaml` still describes `:8070` as Qwen3.6-35B-A3B MTP Q8 on CPU.
- The live `ps` shows `:8070` = ggml-org Qwen4-35B-A3B Q4_K_M on GPU, 1M context, np 4, no MTP.
- d07 noticed that no Qwen4 config exists but did not flag the registry drift. This is where the G1-T2 sampling defaults would land.
- **Task:** flag it to the stack owner (registry hygiene, outside the intake lane).

## OK (verdict holds cleanly; no Stage-2b miss)

- **4113/4114 interwhen.**
  - The 2.86 MB body is mostly appendix tables.
  - K-Stable early stop (−32/−32/−55% tokens on Qwen3-30B), VerifyMonitor and autoformalization are all mapped (D08-A3..A5).
  - The only stripped link is a dataset (24-game).
- **4105/4106 Conformal Agent Error Attribution.** The repo was expanded. D06-A1/A2 are concrete.
- **4107 CORVUS.** No own code exists. D06-A3 is concrete.
- **4118–4120 NOPO and RELEX.** The RELEX repo was expanded (4120). NOPO has no code.
- **4121–4124 TwinPrune and QViD.**
  - Both repos were expanded. A harness has been filed (`VLM-TWINPRUNE-EVAL-AND-QVID-1`, 23/23 tests).
  - Applicability: the registry VLM is Qwen3-VL-8B (mRoPE), which is the same family as QViD's Qwen2-VL. TwinPrune's regular-grid assumption holds for Qwen-VL patches.
- **4136 MEAKO.** `deepseek-harness` is a citation, not own code.
- **4138/4139 SWE-KERNEL-BENCH.** The harness was expanded (4164). It has no HIP tasks or path.
- **4045–4049 MegaVerify, TIRx, KCert, x-ray.** Covered in dec15 d02. `tirx-kernels` and `kcoral` are present in the index.
- **4051, 4058–4062.** Covered in dec15 d04 with fork line refs.
- **4068–4071.** Covered in dec15 d07.
