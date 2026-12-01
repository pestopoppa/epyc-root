# Stage-2 Deep Dive — Sweep 1C: Harness Adapters, BridgeKV, and MemT

**Date**: 2026-12-01  
**Specialist**: S2-1C (Harness Adapters / BridgeKV / MemT)  
**Campaign**: Dec 1, 2026 Morning Brief  
**Repo HEADs (`lane_head`)**:
- `epyc-root`: `d5a7bb9422bc789e3b2e192c2ffb07aff59802bf`
- `epyc-orchestrator`: `d451cadc96f05040adde8828d5e262f6db2147a0`
- `epyc-inference-research`: `75edfa2f36b02656a13f0021d2fdc6cddb8e4ef7`
- `llama.cpp-experimental` (`C27-r3` `/mnt/raid0/llm/tmp/c27r3-src-20261201`): `dc7f6eb496a2336dac1983940d9f317ddd61943a`

**Hardware Targets (Binding Dual-Target Lens)**:
1. **MI210 (`gfx90a`, CDNA2)**: wave64, 64 KiB LDS, 104 CUs, 256 VGPR + 256 AGPR, MFMA fp16/bf16/i8 (no FP8), 64 GiB HBM2e (`1.6 TB/s`), ROCm 6.2.
2. **EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`)**: 96C/192T, AVX-512, NPS4, 1.13 TB DDR5-5600 (`485.9–539.3 GB/s` 96T).

---

## Executive Summary & Headline Verdicts

| Intake | Source | Verdict | Verification | Read Depth | Core Takeaway for EPYC |
|---|---|---|---|---|---|
| `intake-3235` | `huggingface.co/blog/harness-adapters-at-scale` | `adopt_patterns` / `worth_investigating` | `dive-verified` (8 anchors) | `FULL` | **CONFIRMED (with Stage-1 error overturned).** Stage-1 Fetcher C misattributed a commenter's `66.7%` MLX LFM3-1.7B result to Qwen3.8-27B pi TB2.1 (`39% -> 55%` intro / `40.0% -> 56.5%` paired). Blog **merged** LoRA into base weights for eval; unmerged runtime `--lora` on `C27-r3` adds `~1,984` extra graph ops/tok and breaks `wqkv_cat` + `ffn_up+gate` fusions on MI210 and AVX-512 repacked layouts on Zen 5. Offline merge -> `Q8_0`/`IQ4_XS` + `DFlash2` (`INF-50`) acceptance probe is the required path; RL also induces "reasoning leakage" in non-thinking mode. |
| `intake-3240` | `arxiv.org/abs/2611.11761v1` (BridgeKV) | `monitor` | `stage1-unverified` (PDF-only rule; `claim_anchors: []`) | `PARTIAL` | **HARD ARCHITECTURE BLOCKER + INTERNAL TABLE CONTRADICTION.** All 22 PDF pages read by hand (`sha256:4bfed832909a`). No HTML rendering (`404`) and no code URL yet ("upon acceptance"). BridgeKV extends `intake-1081` (learned `W=3` mixing + GELU residual + teacher KL + heterogeneous KV shapes), outperforming parameter-matched LoRA small models in 30/30 dense full-attention settings (`<=8B` tested), but **cannot translate the 48 GDN recurrent layers of `Qwen3.8-27B`** or MoE+SSM CPU models, and drops the large-model distribution guarantee that `DFlash2` (`INF-50`) preserves. |
| `intake-3241` | `huggingface.co/kabe0515/memt-Qwen3.8-27b-nf4-gguf` | `worth_investigating` | `dive-verified` (4 anchors) | `FULL` | **VERIFIED.** Ships full unmodified `Qwen3.8-27B` (`Q8_0`, `Q4_K_M`) + `41.7M`-param F32 sidecar `memt.gguf` (`167 MB`). `-nf4-` in repo slug reflects PyTorch bitsandbytes NF4 training lineage (`package-memt-v2-qwen38-27b-nf4`), not NF4 GGUF tensors. |
| `intake-3242` | `github.com/kabedayo/llama.cpp-memt` | `adopt_patterns` / `worth_investigating` | `dive-verified` (7 anchors) | `FULL` | **VERIFIED — NO CUDA-ONLY KERNELS; SPEC-DEC GUARD IS OVER-CONSERVATIVE.** Code audit (`60a5fc4429b6`) confirms MemT uses 100% standard `ggml` ops (`mul_mat`, `l2_norm`, `clamp`, `scale_bias`, `sigmoid`) already supported on HIP `gfx90a` and Zen 5 CPU. Commit state updates run out-of-graph on host CPU. Critically, `(S, z)` is **strictly read-only during generation** (`memt_commit: false`) — MTP/speculative decoding was disabled defensively (`server-context.cpp:1093-1099`), NOT due to state-rollback impossibility. However, the X-reply claim that "half the facts are baked into sidecar weights" is absent from repo/HF docs and unmeasured against a zero-state ablation on `dev-200`. |

---

## 1. `intake-3235` — Harness Adapters at Scale (`harness-adapters-at-scale`)

- **URL**: `https://huggingface.co/blog/harness-adapters-at-scale`
- **Raw HTML Artifact**: `sha256:778e6b6841c60386627fa384848042c73542b0263037cf8257dbd3f732f1610b` (`424,019` bytes, stored in `EPYC_VIDYA_RAW_ANCHOR_ROOT`)
- **Authors (10)**: Younes B (`ybelkada`), ben burtenshaw (`burtenshaw`), Nathan Habib (`SaylorTwift`), Lysandre (`lysandre`), Amine Dirhoussi (`aminediroHF`), Adithya S K (`AdithyaSK`), shaun smith (`evalstate`), Sergio Paniego (`sergiopaniego`), Joel Niklaus (`joelniklaus`), Lewis Tunstall (`lewtun`)
- **Published**: `2026-11-20` (`2026-11-20T00:00:00.774Z`)

### 1.1 Claim-by-Claim Verification & Corrections

1. **Stage-1 Error Overturned — Pi Terminal-Bench 2.1 (`66.7%` vs `39% -> 55%`)**:
   - **Stage-1 Fetcher C claim**: Reported `66.7%` for pi Terminal-Bench 2.1.
   - **Primary-source reality**: **OVERTURNED (cross-contaminated from community comment).** The blog itself reports pi Terminal-Bench 2.1 as **`39% -> 55%` pass@1** (`2.9K -> 1.5K` average tokens/task) in the introduction, **`40.0% -> 56.5%`** (`-56%` tool calls) on the `82–85` task paired subset in the merging table, and **`+16.3` pp** (`16` newly solved vs `2` lost, `p = 0.001`) on all 89 tasks. Where did `66.7%` appear in the HTML? In two unrelated places: (a) the blog's `opencode` + `super-adapter` + `thinking` cell on **SWE-bench Pro (hard 51)** (`47.1% -> 66.7%`), and (b) a community comment by `brendanboyle` describing a local Mac Studio MLX `LFM3-1.7B` Pi adapter (`48% -> 66.7%` on 150 SmolDataEnvs tasks).

> SOURCE-QUARANTINE: {url: "https://huggingface.co/blog/harness-adapters-at-scale", retrieved: "2026-12-01T08:40:00Z", sha256: "778e6b6841c6"}

```text
Take Qwen3.8-27B, its Terminal-Bench 2.1 score with the pi harness is 39% which uses on average 2.9K tokens per task. If we freeze those weights and add a custom RL-trained LoRA adapter we can get 55% pass@1, with average token usage of 1.5K.
```

2. **SWE-bench Pro (hard 51) & Terminal-Bench 2.1 Specialist Results**: **CONFIRMED** (with minor prose/table sample-count delta).
   - **Paired merging table (`50–51` tasks SWE-bench Pro, `82–85` tasks TB 2.1, thinking off)**:
     - SWE-bench Pro (hard 51): `pi` `40.0% -> 64.0% (-60% tool calls)`, `hermes` `29.4% -> 43.1% (-56%)`, `opencode` `35.3% -> 51.0% (-72%)`. (Note: Final results prose states `pi` `39.2% -> 64.7%` (`+25.5` pp, `15` newly solved vs `2` lost, `p = 0.002`) — i.e., `20/51 -> 33/51` on the full 51 vs `50` in the paired intersection).
     - Terminal-Bench 2.1: `pi` `40.0% -> 56.5% (-56%)`, `hermes` `44.7% -> 58.8% (-70%)`, `opencode` `47.6% -> 52.4% (-53%)`. Final results prose adds `hermes` `+14.1` pp (`19` vs `7`, `p = 0.03`), `opencode` `+6.0` overall and `+13.6` on the `66` tasks not used for checkpoint selection (`12` vs `3`, `p = 0.035`).
     - Overall tool-call cuts on jointly solved tasks: **`56–72%`** on SWE-bench Pro and **`53–70%`** on Terminal-Bench 2.1.
   - **Important methodological caveat**: Pi (`1.5.2`) applies automatic context compaction, whereas OpenCode (`2.2.7`) and Hermes (`v0.22.6`) do not; the authors explicitly state cross-harness comparisons are invalid (only within-harness deltas hold).

3. **Super-adapter (`rank-cat`, weight `1/2`)**: **CONFIRMED**.
   - Layer-wise cosine similarity across pairs of the three specialist adapters is `~0.01–0.02` (nearly orthogonal).
   - Merging via PEFT `combination_type="cat"` yields rank `96` (`3 x 32`, `478.15M` params in F16 GGUF) applying `w * (dW_pi + dW_hermes + dW_opencode)`.
   - Weight sweep across all `89` TB 2.1 tasks (step-120 checkpoints): base `43.3%` mean (`49.2` tool calls), `1/3` = `49.2%` (`35.6` calls), `1/2` = `52.5%` (`25.9` calls), `1` = `50.0%` (`13.4` calls — pi drops to `40.2%`, hermes hits `62.8%`). Final super-adapter merges `pi@160`, `hermes@160`, `opencode@150` at `w = 1/2`.
   - Paired evaluation:
     - **Thinking off**: improves all `6/6` pairs, mean `39.5% -> 49.0%` (`71` newly solved vs `34` lost, `p < 0.001`), `53–73%` fewer tool calls, `44–60%` fewer tokens (`111/130` jointly solved tasks used fewer calls).
     - **Thinking on (`xhigh`)**: despite zero thinking-mode RL training, beats base-thinking on `5/6` pairs and ties `pi` SWE-bench Pro (`74.0% -> 74.0%`, `-48%` calls), mean `55.5% -> 63.5%` (`67` newly solved vs `37` lost, `p = 0.004`), cutting tool calls `31–48%` and tokens `24–43%` on SWE-bench Pro (`19–25%` fewer calls on TB 2.1 with similar token count).

4. **Task Validation, Difficulty Filter, LR Sweep, Training Infra & SafeAgents**: **CONFIRMED** (with two internal blog errata caught).
   - `59,000` Hub tasks -> `1,127` candidates -> `858` passed `openenv validate --sandbox hf-sandbox` (`oracle_max`, `floor_gap`, `canary_floor`, `episode_determinism`; caught `regex-log` TB 2.1 verifier bug).
   - Difficulty check on `442` scored tasks (4 or 8 base attempts): `151` always solved, `120` never solved, **`171` qualified** (some attempts solved).
   - **Errata caught in blog**: (a) The Dataset table lists `SWE-smith (717 / 144 qualified) + SWE-Gym TaskTrove (130 / 27 qualified) + Tasksmith (24 / 22 qualified)` — summing the Qualified column gives **`193`**, whereas the Total row prints **`171`** (carrying over the `442`-task pre-repair count); (b) prose names dataset `harness-hub/agentic-coding-envs` (non-existent), whereas the link and HF Hub dataset are `harness-hub/harness-adapters` (`final_v1` config = `871` rows, caught by commenter `Filippo`).
   - Short filter ablation: 50 steps, 32 tasks, OpenCode (48 calls max), **`8xH200`** HF Job.
   - LR sweep (50 steps, Termgrade): `1e-5` (`0.52 -> 0.50`), `5e-5` (**`0.49 -> 0.60` by step 40**, unstable longer), `1e-4` (collapsed turns `18 -> 6`, rising entropy). Final runs: `lr = 2e-5`, `all-linear` LoRA, thinking off during rollouts, reward = verifier + `0.1` tool-efficiency bonus, **`2xB200`** GPUs (1 vLLM + 1 trainer), `750` harness-adapters + `300` termgrade interleaved by repo family, `598` cumulative steps, `78,114` samples, `167M` trained tokens.
   - `safeagents` (`harness-hub/qwen-safeagents-plugin`): checked `1.3M` tool calls across the 3 runs and blocked `647`.

5. **Out-of-Distribution (`AutomationBench`, 300 tasks) & Cross-Harness Transfer**: **CONFIRMED**.
   - Cross-harness: `pi` adapter under OpenCode scores `44.8% -> 54.0%` (matching OpenCode's `46.4% -> 52.4%`); under Hermes `46.3% -> 56.1%` (vs Hermes's `44.7% -> 58.8%`), ~45% fewer tool calls.
   - AutomationBench (non-SWE, native loop): base `23.0%` (`62.2%` partial), `pi 160` `27.0%`, `opencode 150` `25.3%`, **`merged` `23.7%`** (`60.6%` partial), `hermes 160` `17.7%`.

6. **Post-Release "Reasoning Leakage" & Eval Serving Mode**: **CRITICAL OBSERVATION**.
   - Post-release trajectory inspection revealed adapted models escape non-thinking mode by emitting short reasoning traces (`..wait? ..let me see`) before tool calls (cites `arXiv:2610.14270`).
   - **Crucial serving note**: For evaluation, *"Each LoRA checkpoint is merged into the base weights and served alone with vLLM on a single GPU."* The blog **never measured runtime unmerged LoRA serving overhead**.

### 1.2 Local Hardware & Code Audit (`C27-r3` `dc7f6eb49` & `epyc-orchestrator` `UFH-01`)

#### A. Runtime LoRA vs Offline Merge + Requant (`MI210 gfx90a` & `EPYC 9655 Zen 5`)
Inspected `/mnt/raid0/llm/tmp/c27r3-src-20261201/src/llama-graph.cpp:2018-2069`, `src/llama-adapter.cpp:265-360`, `src/models/qwen35.cpp:535-1082`, `ggml/src/ggml-cuda/ggml-cuda.cu:1867-2260`, `ggml/src/ggml-cuda/mmvf.cu:802-960`, and `tools/export-lora/export-lora.cpp:179-350`:

1. **Exact Dispatch Tax on `Qwen3.8-27B` (`all-linear` LoRA)**:
   - `Qwen3.8-27B` has `64` layers (`48` GDN + `16` Full-Attention) + `lm_head`:
     - Per GDN layer (`qwen35.cpp:549,553,745,752,1060,1073`): `wqkv`, `wqkv_gate`, `ssm_beta`, `ssm_alpha`, `ssm_out`, `ffn_up`, `ffn_gate`, `ffn_down` = `8` `build_lora_mm` calls (`48 * 8 = 384`).
     - Per Full-Attn layer (`qwen35.cpp:611-613,714,1073`): `wq`, `wk`, `wv`, `wo`, `ffn_up`, `ffn_gate`, `ffn_down` = `7` `build_lora_mm` calls (`16 * 7 = 112`).
     - Plus `model.output` (`qwen35.cpp:535`) = `497` `build_lora_mm` sites (`496` excluding `lm_head`).
   - In `build_lora_mm` (`llama-graph.cpp:2050-2066`), every active LoRA tensor emits **4 additional graph ops** per linear layer: `ggml_mul_mat(lw->a, cur)` -> `ggml_mul_mat(lw->b, a_out)` -> `ggml_scale` -> `ggml_add`. For `all-linear` LoRA, that is **`~1,984` extra kernel launches per token**.
2. **MI210 (`gfx90a`) Graph Fusion Breakage**:
   - **Kills `LLAMA_QKV_CONCAT` (`qwen35.cpp:590`)**: `use_cat = ... && (loras == nullptr || loras->empty());` — runtime LoRA forces separate `Q/K/V` GEMVs + `12` LoRA ops on all `16` full-attention layers.
   - **Kills FFN `up+gate+SwiGLU` fusion (`ggml-cuda.cu:1888`)**: `ggml_cuda_should_fuse_mul_mat` requires `ffn_up->op == GGML_OP_MUL_MAT && ffn_gate->op == GGML_OP_MUL_MAT`. With LoRA, both inputs to `GLU` become `GGML_OP_ADD`, disabling `up+gate+SwiGLU` fusion across all `64` layers.
   - **Tiny-K / `F16` LoRA Routing (`ggml-cuda.cu:2178-2229`, `mmvf.cu:930-960`)**: Released GGUF adapters (`Qwen3.8-27B-opencode-lora-F16.gguf`: `159.38M` params, `318.8 MB` F16, `r=32`; `Qwen3.8-27B-super-adapter-lora-F16.gguf`: `478.15M` params, `956.3 MB` F16, `r=96`) store `lw->a` and `lw->b` in `F16`. At `ne11 <= 8` (`CDNA` MMVF cap), both `A` and `B` hit `MMVF`, paying `~1,984` small kernel launch latencies + `319–956 MB` extra HBM traffic/token (`0.2–0.6 ms` HBM + **`~10–30 ms/tok` launch/fusion-loss overhead** against `:8083`'s `~20.9 ms/tok` baseline at `47.79 tok/s`). At `ne11 > 8` (e.g. `DFlash2` verification or batched prefill), `MMVF_TINY_K` only triggers for `GGML_TYPE_F32` (`mmvf.cu:934`), so `F16` `lw->b` (`K=32/96`) falls through to `MMF` or `rocBLAS`.
3. **EPYC 9655 (`Zen 5`) CPU Impact**:
   - `src/llama-adapter.cpp:337-350` explicitly refuses CPU repacked extra buffer types (`buft_extra`), falling back to default CPU buffers for LoRA tensors and forcing `~1,984` un-fused `F16` matmul/scale/add OpenMP dispatches plus `319–956 MB` extra DDR5-5600 traffic/token (`0.6–2.0 ms` bandwidth + severe barrier/L3 thrashing).
4. **Offline Merge + Requant (`Q8_0` / `IQ4_XS`) & `DFlash2` (`INF-50`) Interaction**:
   - **Recommendation**: **NEVER serve runtime `--lora` in production on MI210 or Zen 5.** Merge offline (`harness-hub/Qwen3.8-27B-pi-adapted-GGUF` already ships `Qwen3.8-27B-pi-Q8_0.gguf`; for `opencode` or `super-adapter`, merge in BF16 via PEFT rather than `tools/export-lora/export-lora.cpp:183` which forces `GGML_TYPE_F16`, then quantize to `Q8_0` / `IQ4_XS`).
   - **`Q8_0` / `IQ4_XS` KLD**: Merging a rank-32/96 RL delta (`~0.6–1.8%` param count equivalent) changes weight magnitudes modestly; `Q8_0` will remain nearly lossless, whereas `IQ4_XS` requires standard imatrix KLD + `QUANT-LOOPCHK-AND-GATE-1` verification.
   - **`DFlash2` (`INF-50`) & `:8083` Mode Mismatch**:
     - Production `:8083` (`architect_critic` / `coder_escalation`, `model_registry.yaml:2818-2983`) serves `Qwen3.8-27B-Q8_0` + `Qwen3.8-27B-DFlash2-Q8_0` (`draft_max: 7`) with **`enable_thinking: true, reasoning_effort: medium`**.
     - `DFlash2` (`INF-50`) was trained on the **base** `Qwen3.8-27B` hidden states. Because the RL adapters shift token distributions (cutting tokens `44–60%` and inducing "reasoning leakage" in non-thinking mode), `DFlash2` acceptance (`~0.80` at `X=7` today) is **unmeasured and likely lower** on the merged checkpoint. Even a 10–15 pt drop in acceptance can still be net-positive on wall time if per-task tokens drop `44–60%`, or `DF2-FT-1` can fine-tune `DFlash2` on-policy if needed. Note also that under thinking-ON (`xhigh`), only `super-adapter` was evaluated (`55.5% -> 63.5%`, `-31%` tool calls under `opencode`).
5. **`epyc-orchestrator` `UFH-01` (`harness-program.md`) Relevance**:
   - Our active harness (`HS-4`, OpenCode shell over `/v1` `epyc-orchestrator/orchestrator`, `HS-4-P4`, `HS-4-P6`, `UFH-14-B1c`) matches the blog's `opencode` harness.
   - Two reusable non-inference patterns apply directly to `UFH-01`: (a) `openenv validate` semantic task checks (`oracle_max`, `floor_gap`, `canary_floor`, `episode_determinism`) for our `HS-19d.P0` / `eval-tower` task suites, and (b) `harness-hub/qwen-safeagents-plugin` regex/pattern call-blocking rules alongside `HARNESS-SHEPHERD-PERM-AND-CRO-1` and `TOOLCALL-K2VV-EXACTO-GATE-1`.

---

## 2. `intake-3240` — BridgeKV (`arXiv:2611.11761v1`) [PDF-ONLY]

- **URL**: `https://arxiv.org/abs/2611.11761v1` (`arXiv:2611.11761v1`, 9 Nov 2026)
- **PDF Artifact**: `/mnt/raid0/llm/tmp/intake-dec01-2026/stage2/2611.11761v1.pdf` (`sha256:4bfed832909a99f387027fd14aeafba75e257e849e741910dec6a896c7db5b6a`, 22 pages, all 22 pages read by hand)
- **PDF-ONLY SKILL RULE COMPLIANCE**: `arxiv.org/html/2611.11761v1` returned HTTP 404 / "No HTML" (`stage1/2611.11761.html`), `ar5iv` redirects to `/abs`, and a full URL extraction on `2611.11761v1.pdf` confirmed **no GitHub repo or project URL exists** (p. 7 fn. 1: *"We release the code upon acceptance of the paper"*). Per `SKILL.md`, this entry **MUST remain `verification: "stage1-unverified"`, `read_depth: "PARTIAL"`, `claim_anchors: []`**, and **none of its numbers may be quoted in Stage-3 plan items** until an HTML/repo companion lands.

### 2.1 Verified Architecture, Math & Results (Checked by Hand from PDF)

1. **Authors**: Payman Behnam*, Debopam Sanyal*, Pranav Ponnusamy, Kusum Meda Ravi, Pranav Sastry, Mani Chandana Bandaru, Alind Khare, Myungjin Lee, Alexey Tumanov (Georgia Tech, Microsoft).
2. **KV-Stitching Module `G_psi` (§3.2–3.3, pp. 5–6)**:
   - **Windowed Layer Mapping**: For each decode layer `j in {1..L_d}`, takes `W = 3` consecutive prefill layers centered on relative-depth center `c_j`. Either learns `softmax(beta_j)` weights (`K` and `V` separate; selected for all Llama pairs) or concatenates the `W` layers (`W * H_kv^p * d_h^p`; selected for all Qwen pairs).
   - **Residual Nonlinear Stitch (Eq. 6)**: `G_{psi,j}(z) = P_j z_bar + b_j + alpha_j D_j sigma(U_j z_bar)`, where `z_bar = LN(z)`, `sigma = GELU`, expansion `gamma = 4` of `min(d_in, d_out)`, and `alpha_j` initialized at `10^-3`.
   - **RoPE Un-rotate / Re-rotate (Eq. 7)**: Applies `(R_t^p)^T` to keys before `G^K` and `R_t^d` after `G^K` (same tokenizer required so prompt positions match); values pass directly.
   - **Closed-form Initialization & Two-Stage Training (§3.3–3.4)**: Ridge least-squares fit for `(P_j, b_j)` on 512 examples x <=256 positions (`lambda = 10^-3 * mean_diag`). Stage 1 (`1–5` epochs, `lr = 5e-4`) optimizes `L_align (MSE + 0.5*(1-cos)) + lambda_KL * KL(p_Mp || p_Md) + lambda_rec * L_rec` with both anchors frozen. Stage 2 (`1–2` epochs, optional — selected on validation in `18/30` settings; `12/30` use Stage 1 only) jointly trains `psi` + decode-anchor LoRA `eta` (`r in {8, 16}`).
   - **Module Size**: `118M` params for `Llama-3.1-8B -> Llama-3.2-1B` (`12%` of 1B non-embedding params). For `Qwen2.5-7B -> 0.5B` (`L_d=24`, concat `3*512=1536 -> 128`, `d_hidden=512`, K+V), `G_psi` is `~50.3M` params.
3. **Evaluated Scope (`6` pairs x `5` datasets = `30` settings, §4.1–4.2, Table 2 & Fig. 3)**:
   - Pairs: `Llama` (`3B->1B`, `8B->1B`, `8B->3B`) and `Qwen2.5` (`3B->0.5B`, `7B->0.5B`, `7B->3B`).
   - Tasks: LongBench `NarrativeQA` (F1), `GovReport` (ROUGE-L), `Multi-News` (ROUGE-L), `SAMSum` (ROUGE-L), plus `CoQA` (F1). All anchors LoRA fine-tuned on each task with matched trainable parameter budget.
   - Result: BridgeKV beats parameter-matched fine-tuned decode anchor in `30/30` settings (`+0.2%` rel. worst-case SAMSum `8B->3B` to `+8.4%` rel. NarrativeQA `7B->0.5B`), closing up to `80%` of the gap to the prefill anchor, at lower training GPU-hours than PEFT (Table 3).
4. **Hardware & Serving Simulator Results (§4.3–4.5)**:
   - **Real hardware (1x NVIDIA A40, bf16, BS=1, HF Transformers, `torch.compile` batched stitch)**: `G_psi` adds `1.6–6.7%` to prefill time (`3–42 ms` vs `96–1504 ms` for `8B->1B`, vs `5–51%` unbatched per-layer). On `1K` prompt + `256` output: `Llama 8B->1B` takes `2.96 s` (`0.19 s` prefill + `6 ms` stitch + `10.9 ms/tok` decode) vs `8.83 s` (`8B`, `33.9 ms/tok`) = **`3.0x`** faster (vs `2.80 s` `1B`).
   - **Splitwise simulator (8x A40, FP16, `1024/1024`, `2.0 req/s`, NVLink `100 GB/s` / IB `50 GB/s`)**: `Llama 8B->1B` achieves `4.36x` response speedup (`39.80 s -> 9.13 s`) and `4.31x` energy reduction (`11.98 -> 2.78 Wh`). `Llama-70B->1B` simulation predicts `33.86x` speedup and `27.5x` energy (NOT trained or accuracy-evaluated!).
   - **Internal Paper Contradiction Caught**: Table 7 (p. 10) reports `Qwen-14B->0.5B` response speedup as **`10.41x`** (`8.21x` energy), whereas Appendix E.3 / Table 23 (p. 20) reports **`8.39x`** (`70.31 s -> 8.38 s`; `8.21x` energy `21.17 -> 2.58 Wh`).

### 2.2 Dual-HW Evaluation, `DFlash2` (`INF-50`) & `intake-1081` Comparison

1. **Relationship to `intake-1081` (`arXiv:2608.03893`, closed-form Ridge mapper)**:
   - `intake-1081` used a linear closed-form Ridge map fitting the *receiver's own KV* (`MSE`), required matched KV head dimensions (`H_kv * d_h`), and collapsed on GSM8K. BridgeKV directly fixes two of `intake-1081`'s gaps: (a) supports heterogeneous KV layouts (`8x128 -> 8x64`, `4x128 -> 2x64`) via learned `W=3` layer mixing/concat + GELU residual, and (b) adds **large-anchor KL supervision** so the small decoder mimics the large anchor rather than its own weaker predictions.
2. **Hard Architectural Blocker on EPYC Lineup**:
   - Identical to `intake-1081`'s blocker (`intake_index.yaml:74155`): BridgeKV only translates standard Transformer KV caches between **same-tokenizer dense full-attention** pairs, and requires **per-(pair, dataset) supervised training** (p. 22 §G).
   - Our production `Qwen3.8-27B` is a **hybrid 48 GDN + 16 Full-Attention** model, and our CPU fleet (`Qwen3.6-35B-A3B`, `Qwen3.8-Flash-Next`) is **hybrid SSM/GDN + MoE**. BridgeKV provides **no mechanism** to stitch `48` layers of GDN recurrent states (`S_gdn` `[128, 128]`), nor does `llama.cpp` expose an external KV/state injection API.
3. **MI210 Prefill -> PCIe Gen4 (`~24 GB/s`) -> EPYC Small-Qwen Decode vs `DFlash2` (`INF-50`)**:
   - **Transfer & stitch arithmetic (if a pure-attention pair existed)**: Translating on MI210 before PCIe transfer shrinks KV size to the decode anchor's native shape (e.g., Qwen2.5 `3B` = `36 KiB/tok` -> `36 MiB / 1K` = `1.5 ms` over `24 GB/s` PCIe Gen4; `0.5B` = `12 KiB/tok` = `0.5 ms / 1K`; stitch `~3–42 ms` on MI210 at `1.6 TB/s`, batched GEMMs). CPU-side translation would instead ship larger `56–64 KiB/tok` KV over PCIe and burn Zen 5 compute on `50–118M` F16/FP32 stitch matmuls.
   - **Why `DFlash2` (`INF-50`) strictly dominates BridgeKV for our `:8083` `Qwen3.8-27B` workload**: BridgeKV explicitly drops any guarantee of preserving the large model's output distribution (p. 4, p. 22) and was only evaluated up to `7B/8B` on LoRA-tuned QA/summarization — unverified on coding/reasoning. `DFlash2` on MI210 delivers **lossless exact `Qwen3.8-27B` quality** at `47.79–105 tok/s` (`np4`/`np1`) with zero per-dataset stitch training.

---

## 3. `intake-3241` & `intake-3242` — MemT v2 (`kabe0515/memt-Qwen3.8-27b-nf4-gguf` & `kabedayo/llama.cpp-memt`)

- **`intake-3241` HF Repo**: `https://huggingface.co/kabe0515/memt-Qwen3.8-27b-nf4-gguf` @ `9819ed9c19dfd0d1ca832fb4823f0cfdcf73d918` (`README.md` `sha256:a330f47cd31f`, `4,768` bytes)
- **`intake-3242` GitHub Repo**: `https://github.com/kabedayo/llama.cpp-memt` @ `60a5fc4429b6b61f9dc1ad9186e2232f8d21ce0c` (tag `memt-v0.1.0`, forked from `llama.cpp` `e56d55d67`)

### 3.1 Naming Resolution (`nf4-gguf` vs `Q8_0` / `Q4_K_M`)
Confirmed from `memt_hf_readme.md:85-88`, `memt_hf_api.json`, and `tests/memt/{memt_spot20_eval.py:31,124, memt_convert_sidecar.py:50}`:
- The repo ships unmodified `Qwen/Qwen3.8-27B` in **`Q8_0`** and **`Q4_K_M`** (`16.8 GB`) plus the **`memt.gguf` F32 sidecar** (`41,747,392` params = `167,006,048` bytes, architecture `memt_v2_sidecar`).
- **`nf4` in the repo name reflects the PyTorch training lineage**: the sidecar was trained in PyTorch on top of a bitsandbytes NF4-quantized base (`package-memt-v2-qwen38-27b-nf4`, sibling repos `kabe0515/memt-Qwen3.8-27b-nf4` and `memt-Qwen3.8-27b-nf4-allinone`), NOT an NF4 GGUF quant.

### 3.2 Answers to Operator's Three Code & Dual-Hardware Questions

#### Q1. Exact `ggml` Ops, Shapes & Layer Counts (`src/llama-memt.cpp`, `tests/memt/memt_block.{h,cpp}`, `src/models/qwen35.cpp`)
- **Layer count & parameter breakdown**: `41,747,392 / 2,609,212 = 16` **full-attention layers** (out of 64 layers in Qwen3.8-27B; `memt_block.h:66-106`, `H=5120, Q=24, G=4, D=256, M=6, q_rank=128, k_rank=128, v_rank=32`). All `15` weights per layer are **`GGML_TYPE_F32`**:
  - `lora_q` (`[5120,128]` + `[128,6144]`): `1,441,792`
  - `lora_k` (`[5120,128]` + `[128,1024]`): `786,432`
  - `lora_v` (`[5120,32]` + `[32,1024]`): `196,608`
  - `proj_{eta,beta,alpha}` (`3 x ([5120,4] + [4])`): `61,452`
  - `g_proj` (`[5120,24] + [24]`) + `hit_gamma` (`[24]`): `122,928`
- **Per-layer persistent state (`S`, `z`)**: `S` is `[256, 256, 4]` F32 (`1.0 MiB/layer`, `16.0 MiB` total) and `z` is `[256, 4]` F32 (`4 KiB/layer`, `64 KiB` total) = **`16,842,752` bytes** (`16.06 MiB`, `~17 MB` on disk with GGUF v3 header).
- **Read hook** (`src/models/qwen35.cpp:341-344`, between `attn * sigmoid(gate)` and `wo`; `40` nodes/layer budget in `llama-memt.h:60`):
  - `memt_build_read_nodes` (`tests/memt/memt_block.cpp:293-369`):
    1. `dq = lora_q(h)` via 2x `ggml_mul_mat(..., GGML_PREC_F32)` + `ggml_reshape_3d`.
    2. `q = ggml_l2_norm(ggml_add(ggml_cont(ggml_permute(q_nope)), dq), 1e-12f)` -> `ggml_reshape_4d([256, 6, 4, T])`.
    3. `S_T = ggml_cont(ggml_transpose(S))` -> `r = ggml_mul_mat(S_T, qg)` (`[256,256,4] x [256,6,4,T]`, `GGML_PREC_F32`).
    4. `c = ggml_clamp(ggml_reshape_3d(ggml_mul_mat(z_4d, qg)), 0.0f, 1.0f)`.
    5. `lam = ggml_sigmoid(ggml_add(ggml_mul(c, gamma_mg), linear_f32(g_proj, h)))`.
    6. `mixed = (1 - lam) * attn_out + lam * r` via `ggml_scale_bias(-1.0f, 1.0f)`, 2x `ggml_mul`, `ggml_add`, `ggml_reshape_2d`.
- **Commit hook** (`src/models/qwen35.cpp:306-308`, active ONLY when `memt_commit: true`; `72` nodes/layer budget):
  - In-graph (`memt_build_proj_nodes`, `memt_block.cpp:140-186`): `lora_k(h)`, `lora_v(h)`, `k = ggml_l2_norm(k_nope + dk, 1e-12f)`, `v = v_nat + dv`, `eta/beta/alpha = ggml_sigmoid(linear_f32(...))`.
  - **Out-of-graph sequential host update** (`src/llama-memt.cpp:612-680` -> `memt_commit_update`, `memt_block.cpp:222-291`): synchronizes `ggml_backend_sched`, copies `k, v, eta, beta, alpha` to host vectors across ubatches, executes exact token-by-token scalar FP32 delta-rule update (`S <- alpha*S + eta*k^T(v - beta*k^T S)`, `z <- alpha*z + eta*k(1 - beta*k^T z)`) on CPU, and uploads `(S, z)` back via `ggml_backend_tensor_set`.

#### Q2. Backend Compatibility (`CUDA-only` vs `HIP gfx90a` & `Zen 5 AVX-512`)
- **ZERO CUDA-only kernels (`memt_block.h:13-15`).** Confirmed directly in `C27-r3` (`ggml/src/ggml-cuda/ggml-cuda.cu:2723-2780,6524-6541` and `ggml/src/ggml-cpu/ggml-cpu.c:2568-2640,3371-3417`): every op (`MUL_MAT`, `L2_NORM`, `CLAMP`, `SCALE`, `MUL`, `ADD`, `SIGMOID`, `TRANSPOSE`, `CONT`, `RESHAPE`, `PERMUTE`) is standard `ggml` already implemented on both **ROCm HIP `gfx90a`** and **CPU `Zen 5 AVX-512`**. (`MEMT.md:66` notes a local MUSA debug change was intentionally excluded).
- **Dual-HW Overhead**:
  - **MI210 (`gfx90a`, `1.6 TB/s`)**: Read path adds `167 MB` F32 weights + `16 MB` state read per decode token (`~0.11 ms` pure HBM bandwidth) plus `~40 * 16 = 640` small F32 op dispatches (`~2–4 ms/tok` unless fused). Note `S_T = ggml_cont(ggml_transpose(S))` re-transposes `16 MB` of state on every decode step — trivial to cache pre-transposed `S_T` on commit!
  - **EPYC 9655 (`Zen 5`, `485.9–539.3 GB/s`)**: `183 MB / 500 GB/s = 0.37 ms/tok` bandwidth (+ `640` graph node dispatches), negligible compared to `29 GB` (`Q8_0`) / `15 GB` (`IQ4_XS`) base weight streaming; `memt_commit_update` already runs natively on CPU.

#### Q3. Why MTP / Speculative Decoding & RAM Prompt Cache Are Disabled, and Coexistence with `INF-50` `DFlash2`
- **Exact guards in `tools/server/server-context.cpp`**:
  - `L1093-1099`: `if (had_spec) { SRV_WRN("MemT mode enabled: disabling MTP / speculative decoding\n"); params_base.speculative = common_params_speculative{}; }`
  - `L1100-1103`: `if (params_base.cache_ram_mib != 0) { SRV_INF("MemT mode enabled: disabling RAM prompt cache so KV stays consistent with MemT state\n"); params_base.cache_ram_mib = 0; }`
  - `L458-460`: `can_batch_with` forces single-slot serialization (`id == other_slot.id`) because `llama_memt` holds one active `(S, z)` buffer in `ctx_tgt` and swaps via `ensure_memt_slot_active` (`L975-984`).
- **CRITICAL ARCHITECTURAL FINDING — Read Path is State-Immutable**:
  - During normal generation (`memt_commit == false`, `memt_record == false`), `(S, z)` is **strictly frozen and read-only** (`llama-memt.h:76-78`, `qwen35.cpp:306,341`). State ONLY mutates on explicit `memt_commit: true` requests (which set `n_predict = 0` at `L1853`).
  - Therefore, **speculative decoding (`DFlash2` / `MTP`) requires ZERO MemT state checkpoint/rollback during draft verification!** `build_read` already takes arbitrary `T = n_tokens` (including `X+1` verification tokens). The author disabled speculative decoding defensively in `load_model()`, not because of recurrent-state mutability.
  - **RAM prompt cache coexistence**: `server_prompt_cache` keys KV prefixes by token IDs only; committing new facts invalidates prior KV prefixes generated under an older `(S, z)` (`L1101`). Adding a monotonic `memt_epoch` (or `sha256(S, z)`) to the prompt-cache key — or clearing slot KV/cache on `commit_end` (just as `POST/DELETE /memt/state` already calls `slot->prompt_clear()` at `L2889,L2918`) — restores safe prompt caching.
  - **`DFlash2` (`INF-50`) caveat**: Even with rollback unnecessary, `mixed = (1-lam)*attn_out + lam*r` perturbs full-attention hidden states on recall turns, which could lower `DFlash2` draft acceptance specifically on recalled fact tokens (empirical acceptance probe needed if adopted).

#### Q4. Recall Numbers & Unverified "Baked Facts" Caveat
- **Verified numbers (`MEMT.md:50-55`, `memt_hf_readme.md:81-90`)**:
  - `Qwen3.8-27B Q8_0` on V100 32 GB: held-out `dev-200` recall = **`81.5%`** (`basic 76.7% / overwrite 97.8% / mixed 60.0% / unrelated 100% / empty 80.0%`).
  - `spot-20`: PyTorch NF4 `16/20`, C++ `Q8_0` `16/20` (`20/20` string-identical to PyTorch), C++ `Q4_K_M` `15/20` (1 dropped digit `276 -> 27`).
- **"Half the facts baked into sidecar weights" check**: **NOT DOCUMENTED in either `llama.cpp-memt` or the HF model card** — appears only in the X reply. While `memt_server_eval.py:216,262` verifies zero-state control on the single `Gon` episode and `dev-200` reports `empty 80.0%`, `tests/memt/memt_spot20_eval.py` contains **no zero-state ablation on `spot-20` or `dev-200`**, so sidecar weight memorization vs state recall remains an unresolved methodological risk until a zero-state control runs locally.

---

## Derived-Actionables Ledger

| ID | Source | Action / Deliverable | Target Owner / Handoff | Class / Posture |
|---|---|---|---|---|
| `ACT-1C-01` | `intake-3235` | **Offline-merge & benchmark `Qwen3.8-27B-super-adapter` (`rank-cat w=1/2`) and `opencode-adapted` on `C27-r3` MI210 (`Q8_0`)**: merge BF16 -> `Q8_0` (never runtime `--lora`), run `DFlash2` (`INF-50`) acceptance + throughput check (thinking-medium & thinking-off) and OpenCode harness paired A/B (`UFH-01`). | `handoffs/active/harness-program.md` (`UFH-01`) + `handoffs/active/speculative-decoding.md` (`INF-50`) | `inference` (after non-inference BF16->Q8_0 merge prep) |
| `ACT-1C-02` | `intake-3235` | **Port `openenv validate` 4 semantic task checks** (`oracle_max`, `floor_gap`, `canary_floor`, `episode_determinism`) and evaluate `harness-hub/qwen-safeagents-plugin` patterns for `HS-19d.P0` / `eval-tower` task suites. | `handoffs/active/harness-program.md` (`UFH-01`) | `non-inference` |
| `ACT-1C-03` | `intake-3240` | **Monitor BridgeKV (`arXiv:2611.11761v1`)** — do NOT build; reopen only if (a) code releases with an HTML/repo anchor AND (b) an extension handles hybrid GDN+FullAttn recurrent state (`48+16`) without per-dataset stitch training. Keep `INF-50` `DFlash2` as primary lossless acceleration path. | `handoffs/active/speculative-decoding.md` (`INF-50`) / `intake_index` `monitor` | `monitor` (PDF-only; numbers non-quotable in Stage-3 tasks) |
| `ACT-1C-04` | `intake-3241`, `intake-3242` | **Evaluate MemT v2 (`memt.gguf` + `qwen35.cpp` hooks) in two bounded steps**: (1) **Zero-state ablation probe** on `spot-20` / local fact recall (settling the X-reply "half baked into weights" question); (2) if non-memorized recall >60% delta over zero-state, cherry-pick `src/llama-memt.{cpp,h}` + `qwen35.cpp` hooks onto `llama.cpp-experimental`, cache `S_T`, and **re-enable `DFlash2` (`INF-50`)** (since `(S,z)` is read-only during generation) + epoch-tag prompt cache. | `handoffs/active/context-and-token-economy.md` / `handoffs/active/llama-experimental` (`INF-50` dep) | `inference` (bounded screen) |

---

## Dive-Surfaced Sources List

| Source URL / Identifier | Bears On | What It Would Settle | Recommendation |
|---|---|---|---|
| `https://huggingface.co/harness-hub/Qwen3.8-27B-super-adapter` | `intake-3235` | Exact PEFT `rank=96` config, `w=1/2` merge script, and full per-task paired results card (`super-adapter`'s model card). | `ingest-and-dive` (metadata/card check) |
| `https://huggingface.co/harness-hub/Qwen3.8-27B-super-adapter-GGUF` | `intake-3235` | F16 GGUF adapter artifact (`478.15M` params, `956.3 MB`). | `decline` (companion GGUF of `super-adapter`; covered by `Qwen3.8-27B-super-adapter` if dived) |
| `https://huggingface.co/harness-hub/Qwen3.8-27B-opencode-adapted-GGUF` | `intake-3235` | OpenCode F16 LoRA GGUF (`159.38M` params, `318.8 MB`, `arch: qwen35`, `Qwen3.8-27B-opencode-lora-F16.gguf`). | `ingest-and-dive` (directly targets our OpenCode `UFH-01` + `:8083` `Qwen3.8-27B` stack) |
| `https://huggingface.co/harness-hub/Qwen3.8-27B-pi-adapted-GGUF` | `intake-3235` | Ships pre-merged `Qwen3.8-27B-pi-Q8_0.gguf` + `pi-lora-F16.gguf`; proves HF merge+Q8_0 recipe. | `decline` (secondary to `opencode` and `super-adapter` for EPYC) |
| `https://huggingface.co/harness-hub/qwen-safeagents-plugin` | `intake-3235` | Exact regex/pattern blocking rules for tool-call safety during coding loops. | `ingest-and-dive` (small plugin, directly feeds `UFH-01` safety guards) |
| `https://huggingface.co/datasets/harness-hub/harness-adapters` | `intake-3235` | Canonical 871-row `final_v1` RL task dataset (actual Hub name for blog's `agentic-coding-envs`). | `decline` (dataset artifact; schema noted) |
| `https://huggingface.co/papers/2610.14270` (`arXiv:2610.14270`) | `intake-3235` | *The Thinking Leakage in Reinforcement Learning for LLMs* — explains why non-thinking RL adapters emit `..wait?` reasoning traces. | `ingest-and-dive` (bears directly on our `Qwen3.8-27B` thinking/non-thinking economy in `context-and-token-economy.md`) |
| `https://huggingface.co/papers/2608.17528` (`arXiv:2608.17528`) | `intake-3235` | *Agent Lightning v1.0: Towards Harnessed Agentic RL* — proxy-based harnessed RL. | `decline` (already covered conceptually by `intake-3235`) |
| `https://github.com/brendanboyle87/local-apple-harness-adapter` | `intake-3235` | Independent consumer-hardware replication (`LFM3-1.7B` Pi adapter, `48% -> 66.7%` SmolDataEnvs, where Stage-1 `66.7%` came from). | `decline` (MLX Apple Silicon only; origin of Stage-1 error already resolved) |
| `https://huggingface.co/kabe0515/memt-Qwen3.8-27b-nf4` | `intake-3241` | PyTorch MemT v2 reference weights (`memtv2.safetensors`, training config/code if bundled) to audit whether facts are memorized in sidecar weights. | `ingest-and-dive` (settles the "half baked into sidecar weights" & `dev-200` training split question!) |
| `https://huggingface.co/kabe0515/memt-Qwen3.8-27b-nf4-allinone` | `intake-3241` | Bundled safetensors variant of `kabe0515/memt-Qwen3.8-27b-nf4`. | `decline` (duplicate packaging of `kabe0515/memt-Qwen3.8-27b-nf4`) |
| `arXiv` refs in BridgeKV (`Yun et al., 2026` HeteroFold; `Sarkar et al., 2026` RaReCache; `Fu et al., 2026` Cache-to-Cache) | `intake-3240` | Related KV-translation papers without arXiv IDs in PDF. | `decline` (no arXiv IDs/URLs printed in `2611.11761v1.pdf`; Stage-1/2 cannot fabricate IDs) |
