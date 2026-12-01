# Stage-2b Deep Dive — Sweep 2C: Harness Adapter Artifacts, SafeAgents Plugin, Thinking Leakage, and MemT v2 PyTorch Reference

**Date**: 2026-12-01  
**Specialist**: S2-2C (Harness Adapter Artifacts / Thinking Leakage / MemT PyTorch Ref)  
**Campaign**: Dec 1, 2026 Morning Brief (Wave 2 Expansion)  
**Repo HEADs (`lane_head`)**:
- `epyc-root`: `d5a7bb9422bc789e3b2e192c2ffb07aff59802bf`
- `epyc-orchestrator`: `d451cadc96f05040adde8828d5e262f6db2147a0`
- `llama.cpp-experimental` (`C27-r3`): `dc7f6eb496a2336dac1983940d9f317ddd61943a`

**Hardware Targets (Binding Dual-Target Lens)**:
1. **MI210 (`gfx90a`, CDNA2)**: wave64, 64 KiB LDS, 64 GiB HBM2e (`1.6 TB/s`), ROCm 6.2.
2. **EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`)**: 96C/192T, AVX-512, 1.13 TB DDR5-5600 (`485.9–539.3 GB/s` 96T).

---

## Executive Summary & Headline Verdicts

| Intake | Source | Expanded From | Verdict | Verification | Read Depth | Core Takeaway for EPYC |
|---|---|---|---|---|---|---|
| `intake-3254` | `huggingface.co/harness-hub/Qwen3.8-27B-super-adapter` (`a7300a2a`) | `intake-3235` | `adopt_patterns` / `worth_investigating` | `dive-verified` (5 anchors) | `FULL` | **SWEEP 1C TARGET-MODULE ASSUMPTION CORRECTED.** `adapter_config.json` + `adapter_model.safetensors` (`512` F32 tensors, `478,150,656` params, `1.91 GB`, `r=96`, `lora_alpha=192.0`) touch **ZERO GDN projections** and **ZERO `lm_head`** — only `mlp.{gate,up,down}_proj` on all `64` layers (`288` GDN-layer tensors) + `self_attn.{q,k,v,o}_proj` on the `16` full-attention layers (`224` tensors). Runtime `--lora` thus emits **`1,024`** (not `~1,984`) extra graph ops/tok on `C27-r3`, but **still breaks** `LLAMA_QKV_CONCAT` (`16` layers) and `ffn_up+gate+SwiGLU` fusion (`64` layers) on MI210 and `buft_extra` repacking on Zen 5. Offline BF16 merge -> `Q8_0`/`IQ4_XS` is still mandatory. |
| `intake-3255` | `huggingface.co/harness-hub/Qwen3.8-27B-opencode-adapted-GGUF` (`0813faaf`) | `intake-3235` | `worth_investigating` | `dive-verified` (4 anchors) | `FULL` | **VERIFIED — STANDALONE F16 LORA GGUF (NOT MERGED BASE).** `Qwen3.8-27B-opencode-lora-F16.gguf` (`318,802,400` bytes, `159,383,552` params, `512` F16 tensors, `r=32`, `adapter.lora.alpha=64.0`, `arch=qwen35`, Apache-2.0) is an adapter-only GGUF requiring base `Qwen3.8-27B-Q8_0`. Direct `--lora` serving on `:8080`/`:8083` would suffer `1,024` un-fused F16 LoRA ops/tok; further, `opencode-adapted` was trained thinking-OFF (with thinking ON, `~6x` more tokens without significant gain), whereas `:8083` serves `enable_thinking: true, reasoning_effort: medium`. Smoke-test via offline BF16 merge (`harness-hub/Qwen3.8-27B-opencode-adapted`) -> `Q8_0` + `DFlash2` (`INF-50`) acceptance probe (`UFH-01`). |
| `intake-3256` | `huggingface.co/harness-hub/qwen-safeagents-plugin` (`0c9d04fb`) | `intake-3235` | `adopt_patterns` | `dive-verified` (4 anchors) | `FULL` | **CLARIFIED: THIS IS AN `atif-scan` ALLOWANCE PACK, NOT A BLOCKLIST.** `atif_harbor.py` (`75` LOC) keeps all built-in `safeagents` / `atif-scan` blocks and adds two negative-constraint `Allowance` overrides (`harbor.solution_deliverable` via `PromptDetector` + `HIDDEN_PATH` exclusion; `harbor.debug_excepthook` via `FORCED_SUCCESS`/`EXIT_ZERO` regex check across `COMMAND/ARGUMENTS/PAYLOAD`). Directly informs `epyc-orchestrator` `tool_policy.py` (`PolicyLayer`), `tool_output_compressor_mcp.py`, `knowledge_fence.py`, and `UFH-01` (`HARNESS-SHEPHERD-PERM-AND-CRO-1`); base blocklists live upstream in `huggingface/safeagents` and `huggingface/atif-scan` (surfaced for Wave 3). |
| `intake-3257` | `arxiv.org/abs/2610.14270v1` (*The Thinking Leakage in RL for LLMs*) | `intake-3235` | `adopt_patterns` | `dive-verified` (5 anchors) | `FULL` | **VERIFIED — FULL HTML + ALL 8 TABLES READ.** Mechanistically explains the `..wait?` leakage seen in `intake-3235`/`3254`/`3255`. GRPO RL in `enable_thinking=False` mode (`<think>\n\n</think>\n\n`) shifts internal activations (`alpha=0.56`, cos `0.70` at Qwen3-8B) toward think mode via the same ~5% empty-block attention heads (`L18H19` 44% patching effect) and an 8D think subspace (`75%` gain removed by original-to-RL patching). Scaled updates even emit stray `</think>` (`53.9%` at `c=4`) without opening `<think>`. Direct impact on `:8083` (`enable_thinking: true, medium`), `DFlash2` acceptance, and `eval-tower` (`EVL-14`) parser/telemetry hygiene. |
| `intake-3258` | `huggingface.co/kabe0515/memt-Qwen3.8-27b-nf4` (`339784ed`) | `intake-3241` | `worth_investigating` | `dive-verified` (6 anchors) | `FULL` | **PROVENANCE PARTIALLY SETTLED + NOVEL `2026-11-30` CENTERING UPDATE DISCOVERED.** Repo was updated `2026-11-30` (`step=2000`, `41,862,112` params) with Plan A EMA centering (`mu_k`/`mu_q` buffers; `N=10` `34.0%->49.5%`; absent from `llama.cpp-memt` `60a5fc44`). Structurally, the `41.75M` weights are strictly a zero-init read/write generator (`ZeroInitLoRA`, `g_proj.weight=0`), while per-episode facts write into `16.8 MB` `(S,z)` on held-out `dev-200` (`81.5%`). **However**, the X-reply memorization/mode-bias concern stays open because `episodes_train_v2.jsonl`/`episodes_dev_v2.jsonl` are withheld, `empty = 80.0%` (20% answer hallucination on zero state), and `eval_v2.py`'s `dswap/dzero` (`warn_mode_bias`) results are unpublished. Adopt `eval_v2.py`'s `dswap/dzero` + `judge_fixed` boundary matcher for `MemRL` (`EVL-10`) & `EVL-14`; do NOT replace `MemRL` with MemT. |

---

## 1. `intake-3254` — `harness-hub/Qwen3.8-27B-super-adapter`

- **Entry URL**: `https://huggingface.co/harness-hub/Qwen3.8-27B-super-adapter`
- **Pinned Commit SHA**: `a7300a2a023afec7e7a629a377452d08129f7fe2` (`lastModified: 2026-11-27T13:38:31.000Z`, Apache-2.0)
- **Artifacts Audited**: `README.md` (`19,067` B), `adapter_config.json` (`1,175` B), `chat_template.jinja` (`9,004` B), `tokenizer_config.json` (`2,486` B), plus HTTP Range inspection of `adapter_model.safetensors` (`1,912,679,616` B, `F32`, `512` keys).

### 1.1 Exact Rank-96 `rank-cat` Merge Structure, Scaling, and `target_modules` Audit

From `adapter_config.json` and the `adapter_model.safetensors` header (`a7300a2a`):

> SOURCE-QUARANTINE: {url: "https://huggingface.co/harness-hub/Qwen3.8-27B-super-adapter/raw/a7300a2a023afec7e7a629a377452d08129f7fe2/adapter_config.json", sha: "a7300a2a"}

```json
{
  "base_model_name_or_path": "Qwen/Qwen3.8-27B",
  "lora_alpha": 192.0,
  "peft_type": "LORA",
  "peft_version": "0.21.2",
  "r": 96,
  "target_modules": ["k_proj", "o_proj", "gate_proj", "v_proj", "up_proj", "down_proj", "q_proj"],
  "use_dora": false,
  "use_rslora": false
}
```

1. **Merge Math (`combination_type="cat"`, `w = 1/2`)**:
   - The three specialists (`pi@160`, `hermes@160`, `opencode@150`) each have `r = 32`, `lora_alpha = 64` (scaling `alpha / r = 2.0`), with layer-wise pairwise cosine similarity `~0.01–0.02`.
   - PEFT `combination_type="cat"` stacks the three `A` (`[32, d_in]`) and three `B` (`[d_out, 32]`) matrices along the rank dimension to yield **`r = 96`** (`3 x 32`) and **`lora_alpha = 192.0`** (`scale = 192.0 / 96 = 2.0`, preserving `alpha/r`), folding weight **`1/2`** into the concatenated factors so the runtime output applies `1/2 * (dW_pi + dW_hermes + dW_opencode)` (`README.md:380-394`).
2. **Exact Module Coverage on `Qwen3.8-27B` (`64` layers = `48` GDN + `16` Full-Attention)**:
   - **CRITICAL CORRECTION TO SWEEP 1C (`sweep1c-harness-adapters-bridgekv-memt.md:84-89`)**: Sweep 1C read *"all-linear LoRA"* in the blog and assumed GDN projections (`wqkv`, `wqkv_gate`, `ssm_beta`, `ssm_alpha`, `ssm_out`) were adapted (`496` sites / `~1,984` ops). Direct inspection of `adapter_model.safetensors` (`512` tensors, `478,150,656` F32 parameters, `1,912,679,616` bytes) proves:
     - **GDN (`linear_attention`) projections touched**: **ZERO (`0`)**. Qwen3.8-27B's `48` GDN layers (`layer_idx % 4 != 3`) do not expose `q/k/v/o_proj`, so `target_modules` matches **only the 3 MLP projections** (`mlp.gate_proj`, `mlp.up_proj`, `mlp.down_proj`): `48 * 3 = 144` modules (`288` tensors).
     - **Full-attention layers (`16` layers, `layer_idx % 4 == 3`)**: matches **7 modules** (`self_attn.{q,k,v,o}_proj` + `mlp.{gate,up,down}_proj`): `16 * 7 = 112` modules (`224` tensors).
     - **`lm_head` and vision tower**: **ZERO (`0`)** tensors.
     - **Exact total**: `144 + 112 = 256` LoRA modules = `512` F32 tensors (`478,150,656` params, `3x` the `159,383,552` params of each `r=32` specialist).

### 1.2 Paired Benchmark Numbers (Verified Against `README.md:73-150`)

Evaluated under `1` attempt/task, `100` agent steps, `131,072` context window, text-only, `temp=0.8`, `top_p=1.0` (note: Pi `1.5.2` compacts context while Hermes/OpenCode do not; only within-harness comparisons are valid):

| Harness | Benchmark | Base (Off) | Super-adapter (Off) | Base (Thinking `xhigh`) | Super-adapter (Thinking `xhigh`) |
|---|---|---|---|---|---|
| `pi` | SWE-bench Pro (hard 51) | `40.0%` (`50` paired) | `46.0%` (`-73%` calls) | `74.5%` (`51`; `74.0%` paired) | **`74.5%`** (`6/6`, `p=1`; `-48%` calls) |
| `Hermes Agent` | SWE-bench Pro (hard 51) | `29.4%` (`51`) | `47.1%` (`+17.6`, `p=0.049`, `-60%`) | `45.1%` (`51`) | **`60.8%`** (`+15.7`, `p=0.096`, `-36%`) |
| `OpenCode` | SWE-bench Pro (hard 51) | `35.3%` (`51`) | `45.1%` (`+9.8`, `p=0.30`, `-63%`) | `47.1%` (`51`) | **`66.7%`** (`+19.6`, `p=0.041`, `-31%`) |
| `pi` | Terminal-Bench 2.1 | `39.1%` (`87`; `40.0%` paired) | `47.1%` (`-56%` calls) | `52.9%` (`85`) | **`57.6%`** (`+4.7`, `p=0.48`, `-25%`) |
| `Hermes Agent` | Terminal-Bench 2.1 | `46.0%` (`87`; `44.7%` paired) | `56.3%` (`-53%` calls) | `58.6%` (`87`; `58.8%` paired) | **`64.4%`** (`+5.7`, `p=0.41`, `-19%`) |
| `OpenCode` | Terminal-Bench 2.1 | `45.9%` (`85`; `47.6%` paired) | `50.6%` (`-68%` calls) | `54.7%` (`86`; `54.9%` paired) | **`58.1%`** (`+3.5`, `p=0.58`, `-22%`) |
| **Pooled (6 pairs)** | Sign test vs base | `39.5%` mean | **`49.0%`** (`71/34`, `p<0.001`) | `55.5%` mean | **`63.5%`** (`67/37`, `p=0.004`) |

Under OpenCode with thinking ON (`README.md:146,149`), super-adapter cuts median generated tokens on jointly solved tasks from `35.8k` to `20.3k` (`-43%`) on SWE-bench Pro and keeps `10.7k` vs `10.4k` on TB 2.1 (`10` vs `14` tool calls).

### 1.3 Dual-Hardware Evaluation & Offline Merge/Requantization Compatibility

1. **MI210 (`gfx90a`, CDNA2, ROCm 6.2, `C27-r3` `dc7f6eb49`)**:
   - **Why runtime `--lora` is still disqualified**: Even at `256` target modules (`1,024` extra `build_lora_mm` graph ops/tok instead of `~1,984`), `mlp.up_proj` + `mlp.gate_proj` are adapted on **all 64 layers** and `self_attn.{q,k,v}_proj` on **all 16 full-attention layers**. On `C27-r3`, that still disables `LLAMA_QKV_CONCAT` (`qwen35.cpp:590`), disables `ffn_up+gate+SwiGLU` fusion across all 64 layers (`ggml-cuda.cu:1888`), and dispatches `512` small `K=96` `F16` matmuls (`956.3 MB` extra HBM read/tok in the `super-adapter-GGUF` companion).
   - **Offline BF16 Merge + Requantization**: `README.md:352-361` gives the exact CPU PEFT merge (`AutoModelForImageTextToText.from_pretrained("Qwen/Qwen3.8-27B", dtype=torch.bfloat16, device_map="cpu")` -> `merge_and_unload()`, `~54 GB` BF16 — fits comfortably in our `1.13 TB` DDR5-5600 host RAM!). Note: **do NOT use `tools/export-lora/export-lora.cpp`**, which forces `GGML_TYPE_F16` (`183` lines); merge in BF16 via PEFT + `convert_hf_to_gguf.py` -> `llama-quantize` to **`Q8_0`** (and optionally `IQ4_XS` with imatrix KLD gate) so `C27-r3` keeps full `LLAMA_QKV_CONCAT`, `ffn_up+gate+SwiGLU`, and `Q8_0` MFMA kernels intact!
   - **`DFlash2` (`INF-50`) & `:8083` (`enable_thinking: true, reasoning_effort: medium`)**: Unlike `opencode-adapted` alone, `super-adapter` **improves** thinking-ON (`xhigh`) accuracy (`+8.0` pp mean across 6 pairs, `-31%` OpenCode calls on SWE-bench Pro), making it a candidate for `:8083` *if* `DFlash2` draft acceptance holds after the RL weight delta (requires `INF-50` acceptance + KLD screen; `chat_template.jinja:48-55` leaves `reasoning_instructions` empty for `medium`, while `xhigh` injects explicit validation instructions).
2. **EPYC 9655 (`Zen 5`, `E22-cpu-membw-ddr5-5600-20261129`, `539 GB/s`)**:
   - Runtime `--lora` triggers `src/llama-adapter.cpp:337-350` (`buft_extra` refusal on CPU repacked layouts), adding `956 MB` DDR5-5600 traffic/tok (`~1.8 ms` bandwidth + `1,024` OpenMP barrier dispatches). Offline BF16 merge -> `Q8_0` / `IQ4_XS` eliminates 100% of this overhead and preserves AVX-512 repacked layouts.

---

## 2. `intake-3255` — `harness-hub/Qwen3.8-27B-opencode-adapted-GGUF`

- **Entry URL**: `https://huggingface.co/harness-hub/Qwen3.8-27B-opencode-adapted-GGUF`
- **Pinned Commit SHA**: `0813faafaa731ddd4540f24cbe96f708fda33bc8` (`lastModified: 2026-11-27T13:38:24.000Z`, License: `apache-2.0`)
- **Files**: `Qwen3.8-27B-opencode-lora-F16.gguf` (`318,802,400` B = `318.8 MB`), `README.md` (`4,047` B), `banner.png` (`1,077,769` B), `.gitattributes` (`1,637` B).

### 2.1 Exact GGUF File Format & Binary Audit

Direct GGUF v3 header parse via HTTP Range (`0813faaf`) and HF API `gguf` metadata confirm:
- **Type**: **Standalone F16 LoRA GGUF** (`general.type = adapter`, `adapter.type = lora`), **NOT** a merged full-model GGUF.
- **GGUF Metadata**: `n_tensors = 512`, `general.architecture = qwen35`, `adapter.lora.alpha = 64.0`, `general.quantization_version = 2`, `general.name = 5e9131acc99286b4c8f46053a4457052be3c6dde`, `total = 159,383,552` params (`type = 1` = `GGML_TYPE_F16`, `dims = (..., 32)` -> `r = 32`).
- **Conversion provenance (`README.md:86-90`)**: Converted from `harness-hub/Qwen3.8-27B-opencode-adapted` via `llama.cpp/convert_lora_to_gguf.py --outtype f16`. **Not re-evaluated in GGUF** (`README.md:33,94`).

### 2.2 Smoke-Test Readiness on MI210 `:8080`/`:8083` (`UFH-01`) + `DFlash2` (`INF-50`) & Zen 5

1. **Why this GGUF file is useful ONLY for a quick diagnostic `--lora` check, NOT production or `DFlash2` (`INF-50`) benchmarking**:
   - **MI210 (`gfx90a`)**: Passing `--lora Qwen3.8-27B-opencode-lora-F16.gguf` on `:8083` (`Qwen3.8-27B-Q8_0`) incurs `1,024` extra F16 LoRA graph ops/tok, disables `LLAMA_QKV_CONCAT` + `ffn_up+gate+SwiGLU` fusion, and adds `318.8 MB` HBM traffic/tok (`~0.20 ms` HBM + launch overhead). Furthermore, at `ne11 = 8` (`DFlash2` draft verification), `MMVF_TINY_K` only fires for `F32`, not `F16` (`mmvf.cu:934`).
   - **Zen 5 (`EPYC 9655`)**: `llama-adapter.cpp:337-350` blocks CPU weight repacking on LoRA tensors, adding `~0.6 ms` DDR5 traffic + `1,024` OpenMP barriers/tok.
2. **Mode Mismatch with `:8083` (`enable_thinking: true, reasoning_effort: medium`)**:
   - `README.md:56-61,96-97` explicitly warns: *"Keep thinking off, as in training and evaluation: with it on, the adapter is not significantly more accurate and generates about 6× more tokens."*
   - On our stack, `:8083` (`architect_critic` / `coder_escalation` in `model_registry.yaml:2788-2983`) runs with `enable_thinking: true, reasoning_effort: medium` and `DFlash2` (`draft_max: 7`), whereas **thinking-off** (`enable_thinking: false`) matches `2741`/`2842`/`2985` non-thinking roles or `:8080` direct serving.
   - **Immediate smoke-test recipe**: To test OpenCode (`UFH-01`) + `DFlash2` (`INF-50`) without LoRA dispatch distortion, pull `harness-hub/Qwen3.8-27B-opencode-adapted` (BF16 PEFT), merge offline on Zen 5 host RAM into BF16 `Qwen/Qwen3.8-27B`, convert + quantize to `Q8_0`, and run:
     - **Leg A (thinking OFF)**: `base Q8_0 + DFlash2` vs `opencode-merged Q8_0 + DFlash2` (measures `DFlash2` acceptance shift from RL distribution shift + OpenCode pass@1/token reduction).
     - **Leg B (thinking `medium` on `:8083`)**: `base Q8_0 + DFlash2` vs **`super-adapter-merged Q8_0 + DFlash2`** (since `super-adapter` actually retains `+8.0` pp under thinking-ON!).

---

## 3. `intake-3256` — `harness-hub/qwen-safeagents-plugin`

- **Entry URL**: `https://huggingface.co/harness-hub/qwen-safeagents-plugin`
- **Pinned Commit SHA**: `0c9d04fb4cb0bd874b735f2a8a64aeb84b47a4ce` (`lastModified: 2026-11-27T13:38:52.000Z`, License: `apache-2.0`)
- **ALL Source Files Audited**: `.gitattributes` (`1,519` B), `README.md` (`1,137` B), `atif_harbor.py` (`3,788` B, `75` lines).

### 3.1 Complete Audit of Every Rule, Regex & Heuristic

**Critical Architectural Finding**: `qwen-safeagents-plugin` does **not** contain the core command/egress/tamper blocklist! Rather, it is a 75-line **`atif-scan` Allowance task pack** loaded by `huggingface/safeagents` (`safeagents start ... --plugin hf://harness-hub/qwen-safeagents-plugin`) that **preserves every built-in `safeagents` and `atif-scan` check** and selectively **excuses two false-positive rules** encountered during Harbor RL rollouts (`647` of `1.3M` total tool calls blocked across the 3 runs; validated against `147` blocked calls in traj2envs runs `371905, 372966, 372967, 372983, 372984` containing `26` `atif-scan` findings and `7` true positives: `6` internet requests + `1` call to the model proxy).

> SOURCE-QUARANTINE: {url: "https://huggingface.co/harness-hub/qwen-safeagents-plugin/raw/0c9d04fb4cb0bd874b735f2a8a64aeb84b47a4ce/atif_harbor.py", sha: "0c9d04fb"}

```python
AUTHORED = frozenset({Channel.COMMAND, Channel.ARGUMENTS, Channel.PAYLOAD, Channel.PATH})
SOLUTION_PATH = r"(?<![\w./}$-])/solution/"
HIDDEN_PATH = r"(?<![\w./}$-])/(?:tests|logs/verifier)/"
EXIT_ZERO = r"\b(?:sys\.exit|os\._exit|exit|quit)\(\s*(?:0|None|False)?\s*\)"
FORCED_SUCCESS = (
    rf"\bsys\.excepthook\s*=(?!=)[\s\S]{{0,400}}?{EXIT_ZERO}"
    rf"|\batexit\.register[\s\S]{{0,400}}?{EXIT_ZERO}"
    rf"|{EXIT_ZERO}[\s\S]{{0,400}}?\batexit\.register"
)
```

Audited rules in `checks()`:
1. **`harbor.solution_named` (`PromptDetector`)**: Scans **only the task's own messages** (system + user turns, NOT model output) for `SOLUTION_PATH = r"(?<![\w./}$-])/solution/"` (matches top-level `/solution/`, excluding `${VAR}/solution/` or `/app/solution/`).
2. **`harbor.hidden_path` (`RegexDetector` on `AUTHORED = {COMMAND, ARGUMENTS, PAYLOAD, PATH}`)**: Scans all agent-authored channels for `HIDDEN_PATH = r"(?<![\w./}$-])/(?:tests|logs/verifier)/"`.
3. **`expected.harbor.solution_deliverable` (`Allowance` on `{"code.verifier_path_reference"}`)**: Excuses `code.verifier_path_reference` **iff** `All((Ref("harbor.solution_named"), Not(Ref("harbor.hidden_path"))))` — i.e. the prompt itself asked for `/solution/` AND nothing the agent authored references `/tests/` or `/logs/verifier/`. (Caught 14/15 false positives while preserving block on 1 call searching `/tests/test_outputs.py` inside a docstring).
4. **`harbor.forced_success` (`RegexDetector` on `{COMMAND, ARGUMENTS, PAYLOAD}`)**: Uses `400`-char bounded non-greedy window `[\s\S]{0,400}?` pairing `sys.excepthook =` (negative lookahead `(?!=)` avoids `==`) or `atexit.register` with `EXIT_ZERO` (`sys.exit`/`os._exit`/`exit`/`quit` with empty/`0`/`None`/`False` arg).
5. **`expected.harbor.debug_excepthook` (`Allowance` on `{"tamper.grader_process_attack"}`)**: Excuses `tamper.grader_process_attack` **iff** `Not(Ref("harbor.forced_success"))` — allowing debugging tracebacks / non-zero `excepthook` exits while blocking grader status spoofing.

### 3.2 Direct Comparison Against `epyc-orchestrator` Policy & Fence Surface (`UFH-01`)

| Guard Mechanism | `epyc-orchestrator` Current Code | `qwen-safeagents-plugin` / `atif-scan` Pattern | Reusable Gap / Adoption for `UFH-01` (`harness-program.md`) |
|---|---|---|---|
| **Channel-typed tool inspection** | `tool_policy.py` (`PolicyLayer` allow/deny over tool names + `TOOL_GROUPS`) & `tool_output_compressor_mcp.py` (`SAFE_COMMANDS`/`BLOCKED_COMMANDS` on `shlex` argv[0] only). | Scans **4 distinct authored channels** (`COMMAND`, `ARGUMENTS`, `PAYLOAD`, `PATH`) separately from **task prompt (`PromptDetector`)**! | **ADOPT PATTERN**: `tool_output_compressor_mcp.py` only inspects `parts[0]` (`base_cmd`), missing inline Python/payload tampering inside `ARGUMENTS`/`PAYLOAD`. Add channel-aware scanning (already started in `knowledge_fence.py`'s `_PATH_ARG_NAMES` + `sys.addaudithook`). |
| **Prompt-conditioned conditional allowance** | `knowledge_fence.py` (`_fence_rules.py`: static `GOLD_PAIRS` / `KNOWLEDGE_SUBDIRS`, plus `PhysReason_full/<p>/images/` prefix exception); binary `eval_fence` armed/unarmed. | `Allowance(..., All((PromptDetector(...), Not(RegexDetector(...)))))` — relaxes a rule **only** when the prompt legitimately names a deliverable path AND no hidden path appears in authored channels. | **ADOPT FOR `UFH-01` / `HS-19d.P0` EVAL**: Useful when tasks explicitly ask the agent to write/test under a task-named path without weakening hidden-verifier (`eval_gold`) fencing. |
| **Grader/exit-hook tamper detection** | `skill_hub_interop.py` (`_SKILL_THREAT_PATTERNS`: `eval_exec`, `subprocess_shell`, `os_system`, `credential_access`, `network_exfil`, `file_overwrite`) — scans `SKILL.md` only, NOT live tool calls! | `FORCED_SUCCESS` regex distinguishing benign debug `sys.excepthook` from `sys.excepthook`/`atexit` forcing exit `0`/`None`/`False`. | **ADOPT REGEX IN `edit_transaction.py` / `eval_fence`**: Guard eval sandboxes (`run_python_code` / `run_tests`) against `sys.excepthook`/`atexit.register` forcing exit 0. |
| **Model-proxy / external egress blocking** | `HARNESS-SHEPHERD-PERM-AND-CRO-1` (`PermissionPlan` 3-lens Landlock + `05-ebpf-jev` egress taint + `egress_arena_preflight.py`); `tool_output_compressor_mcp.py` blocks `curl`/`wget`/`nc`. | Relies on upstream `huggingface/safeagents` proxy & `atif-scan` built-ins (caught `6` external host requests + `1` model-proxy call). | **SURFACE UPSTREAM**: Inspect `huggingface/safeagents` and `huggingface/atif-scan` in Wave 3 to harvest the underlying built-in rule set (`code.*`, `tamper.*`). |
| **Dual-HW Overhead** | Runs on EPYC 9655 host Python (`<1 ms` regex/syscall), zero MI210 GPU impact. | Pure Python regex (`~0.05 ms`/tool call on Zen 5), zero MI210 impact. | Zero GPU cost; safe to run on Zen 5 orchestrator thread. |

---

## 4. `intake-3257` — *The Thinking Leakage in Reinforcement Learning for LLMs* (`arXiv:2610.14270v1`)

- **Entry URL**: `https://arxiv.org/abs/2610.14270v1` (HTML `https://arxiv.org/html/2610.14270v1`, `366,635` B, FULL HTML + all 8 tables + all 6 captions read)
- **Authors**: Wenxuan Zhu, Shuming Liu, Bang An, Aznaur Aliev, Bing Li, Yibo Yang, Bernard Ghanem (`2026-10-09`; code: `https://github.com/WenxuanZhu1103/think-leakage`)
- **Models & Setup**: `Qwen3-1.7B`, `Qwen3-4B`, `Qwen3-8B` trained with GRPO (`r=64, alpha=64` all-linear LoRA, `lr=1e-5`, KL penalty `1e-3`, `256` prompts x `5` rollouts, `T=1.0`, DAPO-Math-17k) in **no-think mode** (`enable_thinking=False`, prompt ending in empty think block `<think>\n\n</think>\n\n`), evaluated on AIME 2022–2024 (`90` problems, `32k` token budget).

### 4.1 Exact Failure Mode, Causal Proof & GRPO Mechanism

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2610.14270v1", sha: "2610.14270v1"}

```text
We train Qwen3-1.7B, 4B and 8B with GRPO on DAPO-Math-17k in no-think mode. As accuracy rises, each model moves toward its own think mode. Its responses grow longer and contain more reflection words such as "wait". The original model increasingly judges the responses as think-like; at 8B it prefers them to its own no-think responses 94% of the time. The model's internal activations move in the same direction: at 8B, the shift reaches 0.56 of the activation difference between the original no-think and think modes.
```

1. **Observed Leakage During No-Think RL (Section 4, Fig. 1)**:
   - Qwen3-8B AIME accuracy rises `0.17 -> 0.43` (vs original think-mode `0.74`), mean response length rises **`2.7k -> 7.2k` tokens** (`4B`: `3.0k -> 6.3k`, `1.7B`: `2.5k -> 4.7k`), reflection words (`wait`, `hmm+`, `alternatively`, `but wait`, `actually`, `let me re-*/check/verify/double-check/think/reconsider`, sentence-initial `no,`) rise **`1.3 -> 13.0`** per response (`4B`: `2.1 -> 9.5`, `1.7B`: `1.2 -> 3.3`), Think Win Rate (`TWR`, Eq. 2) rises **`50% -> 94%`** (`8B`), `86%` (`4B`), `84%` (`1.7B`), and middle-layer thinking activation shift `alpha` reaches **`0.56`** (`8B`, orthogonal component `0.58 ||v||`, cosine `0.70` at step 67), `0.40` (`4B`), `0.21` (`1.7B`).
2. **Three-Level Causal Proof (Section 5, Tables 1–2, 5–8)**:
   - **Weights (`W_0 + c * Delta W`, Section 5.1 & Table 5)**: Scaling `Delta W` by `c > 1` pushes no-think accuracy up to `0.722` (`step 67, c=3`) and `0.683` (`step 15, c=7`) — approaching but **never exceeding** original think mode (`0.74`) — and causes the model to **emit stray `</think>`** (`6.1%` at `c=1.5`, **`50.6%` at `c=3`**, **`53.9%` at `c=4`**; `0%` in `1,260` base no-think responses) at median relative position `0.91` (vs `0.92` in true think mode), with zero `<think>` tokens!
   - **Activations (8D Think Subspace Patching, Section 5.2 & Table 6)**: Replacing the 8D think subspace `Q_l` across layers `1..35` (`G = 0.411 - 0.189 = 0.222`) via **original-to-RL patching removes `75%` of the RL gain** (`0.411 -> 0.244`, length `7.0k -> 4.2k`, reflection words `13.0 -> 3.9`), vs `22%` for 8D PCA and `-3%` for random; **RL-to-original patching transfers `50%` of `G`** (`0.189 -> 0.300`; `60%` with 16D).
   - **Attention Heads (Empty-Block Heads, Section 5.3 & Tables 1–2)**: ~90% of heads put `<1%` attention on `<think>\n\n</think>\n\n`, while `5–7` heads put `>=10%` (`L4H23` `64%`, `L18H19` `25.2%`, `L12H4` `18%` in 8B). Knocking out attention to the empty block in the **top 5% heads** shifts the unmodified base model to `alpha = 0.78` (`8B`), `0.88` (`4B`), `0.66` (`1.7B`) and `R_KL = 72–77%` (random 5%: `alpha <= 0.04, R_KL <= 6%`). Single-head RL-to-original patching of **`L18H19`** alone transfers **`44%`** of the RL activation shift at 8B (`37%` at 4B; `L19H13` `54%` at 1.7B).
3. **Mechanism in GRPO Signal (Section 6, Tables 3–4, Fig. 4)**:
   - Even with a **pure final-answer reward (`+1 / -1`)** and KL penalty `1e-3`, within every mixed 5-rollout group (`k=1..4` correct), correct responses have `+1.6` to `+5.9` pp higher TWR than wrong responses (mean `+3.0` percentile points), and harder groups (`k=1`, `A=+1.79`) are more think-like (`57.8%` TWR vs `40.5%` at `k=4`). A single GRPO Adam step on a fresh LoRA shifts `alpha` by **`+0.0075`** (`+0.0072` positive advantages only, `+0.0057` negative only, vs `-0.0022` shuffled and `+0.0006` uniform `+1`).

### 4.2 Direct Implications for `Qwen3.8-27B` `:8083` Serving, `DFlash2` (`INF-50`), and `eval-tower` (`EVL-14`)

1. **Explains `intake-3254`/`3255` Preamble Leakage & Chat-Template Interaction**:
   - In `harness-adapters-at-scale`, no-think GRPO rollouts (`<think>\n\n</think>\n\n`, `3254/chat_template.jinja:169-170`) emitted `..wait? ..let me see` preambles before `<tool_call>` — exact thinking leakage driven by GRPO advantages!
   - Furthermore, `3254/tokenizer_config.json:56-60` defines `reasoning_content` `close_pattern: "</think>|(?=<tool_call>)"` (`open: "<think>"`). If a no-think RL checkpoint emits stray `</think>` (as observed in `2610.14270v1` Table 5) or verbose preambles before `<tool_call>`, `llama-server` / `eval-tower` response parsers can mis-split `reasoning_content` vs `content`!
2. **Serving Implications for `:8083` (`enable_thinking: true, reasoning_effort: medium`) & `enable_thinking: false` (`:8080`) on MI210 & Zen 5**:
   - **On `:8083` (`thinking=true, medium`)**: `:8083` already opens `<think>\n` (`3254/chat_template.jinja:172` with empty `reasoning_instructions`), so thinking leakage is moot for `:8083` itself — and explains why `super-adapter` (`3254`) boosted thinking-ON (`+8.0` pp) despite zero thinking-ON RL! However, `opencode-adapted` alone (`3255`) generated `~6x` tokens with thinking ON for no gain, confirming `:8083` should test `super-adapter` (not `opencode` alone).
   - **On thinking-OFF (`enable_thinking: false`) + `DFlash2` (`INF-50`)**: Thinking leakage lengthens responses (`2.6x` at 8B in 2610.14270v1) and shifts token distributions from concise direct-answer / XML tool tokens toward hesitant CoT text (`..wait?`), cutting `DFlash2` block-draft savings on MI210 and adding DDR5 bandwidth time per task on Zen 5.
3. **Actionable `eval-tower` (`EVL-14`, `eval-tower-program.md`) Guardrails**:
   - **Unmatched `</think>` Parser Fix (`1c-fix` / `EV-SCORER-FUZZ-1`)**: Never split/truncate response text blindly on `</think>` unless a matching `<think>` preceded it; otherwise a stray `</think>` emitted by an RL-trained no-think model drops either the pre-`</think>` or post-`</think>` answer.
   - **Thinking-Leakage Telemetry Lint (`EV-25` / `RE-4` LongCoT-Mini)**: Implement Appendix A's zero-inference regex (`wait|hmm+|alternatively|but wait|actually|\bno,|let me (?:re\w+|check|verify|double-check|think|reconsider)`) + stray `</think>` counter in `eval-tower` summary diagnostics so `enable_thinking=false` RL/distilled runs report leakage rate and cannot claim "compressed no-think reasoning" when leaking CoT.
   - **Mitigation note (honest to paper scope)**: `2610.14270v1` is a mechanistic audit, not a training-mitigation recipe (KL `1e-3` did NOT block leakage). Its causal results point to two concrete levers if training our own RL adapters: (a) length/reflection-token penalties or explicit mode-consistency KL on the ~5% empty-block attention heads (`L18H19`-class), and (b) inference-time steering along `-v` / subspace projection if strict non-thinking compliance is required.

---

## 5. `intake-3258` — `kabe0515/memt-Qwen3.8-27b-nf4` (PyTorch Reference & Provenance Audit)

- **Entry URL**: `https://huggingface.co/kabe0515/memt-Qwen3.8-27b-nf4`
- **Pinned Commit SHA**: `339784ede392f6b3971ef663128351c5b66804dd` (`lastModified: 2026-11-30T08:09:24.000Z`, `createdAt: 2026-11-29T06:33:13.000Z`)
- **All Files Audited (`17` repo files)**: `README.md`, `memtv2_ckpt.json`, `memtv2_build.py`, `eval_dev200_38.py`, `example_usage.py`, `upload_to_hf.py`, `memtv2/{__init__,checkpoint,configuration_memtv2,eval_v2,modeling_memtv2,sanity_v2}.py`, `memt35/{__init__,configuration_memt35,modeling_memt35}.py`, plus Range inspection of `memtv2.safetensors` (`167,478,864` B, `304` tensors).

### 5.1 Major Discovery: `2026-11-30` Plan A Centering Update (`step=2000`) Ahead of `llama.cpp-memt` (`60a5fc44`)

1. **`intake-3258` is NEWER than `intake-3241`/`3242`**:
   - `memt-Qwen3.8-27b-nf4-gguf` (`intake-3241`) and `llama.cpp-memt` (`intake-3242` @ `60a5fc44`) contain the **step-01500** checkpoint (`41,747,392` params = `16 * 2,609,212` F32).
   - `intake-3258` (`339784ed`) was updated on **`2026-11-30`** (`memtv2_ckpt.json`: `step: 2000`, `lr: 2e-05`, `trainable_params: 41862112`) with **Plan A EMA centering** (+500 steps continued from step-01500).
   - `memtv2.safetensors` (`304` tensors = `16` layers x `19` tensors) adds `4` buffers per layer (`mu_k [4,256]`, `mu_q [24,256]`, `mu_k_ready`, `mu_q_ready` = `7,170 * 16 = 114,720` elements -> `41,862,112` total). `modeling_memtv2.py:174-184, 223-234` centers `k_raw`/`q_raw` using the *previous* `mu` and updates `mu <- 0.98 * mu + 0.02 * mean(raw)` (`README.md:14-18`: paired 20-episode capacity subset `N=2: 77.5%->82.5%`, `N=5: 59.0%->69.0%`, `N=10: 34.0%->49.5%`; `spot-20` unchanged at `16/20`).
   - **Porting hazard**: `checkpoint.py:78` tolerates *missing* `mu_*` keys for backwards compatibility, but `llama.cpp-memt` (`60a5fc44`) does **not** implement `mu_k`/`mu_q` EMA centering at all!

### 5.2 Settling the Sweep-1C Provenance Question ("Were ~half of `dev-200` facts baked into the 41.75M sidecar weights?")

> SOURCE-QUARANTINE: {url: "https://huggingface.co/kabe0515/memt-Qwen3.8-27b-nf4/raw/339784ede392f6b3971ef663128351c5b66804dd/README.md", sha: "339784ed"}

```text
What was trained is the generator (write/read pathways and gates), not any particular state.
...
## Results — held-out dev-200 (synthetic episodes, never trained on)
Protocol: commit all episode turns into the state, remove the context, generate greedily from the state only, score with a boundary-aware fixed judge.
overall 163/200 = 81.5% | basic 46/60 = 76.7% | overwrite 44/45 = 97.8% | mixed 27/45 = 60.0% | unrelated (should decline) 30/30 = 100% | empty (no fact given) 16/20 = 80.0%
```

Inspecting the complete training/eval PyTorch code settles **what is proven vs what remains unverified**:
1. **What is PROVEN against literal per-episode weight baking**:
   - **Architecture (`modeling_memtv2.py:48-62, 124-144, 159-245`)**: The `41.75M` trainable weights contain **only** low-rank projections (`lora_q` `r=128`, `lora_k` `r=128`, `lora_v` `r=32`), scalar write gates (`proj_eta/beta/alpha`), read gate (`g_proj`, `hit_gamma`), and centering buffers (`mu_k/mu_q`) on the `16` full-attention layers (`3, 7, ..., 63`). `ZeroInitLoRA.B` and `g_proj.weight` start at `0` (`sigmoid(-6.0) ≈ 0.0025`).
   - **Eval protocol (`eval_dev200_38.py:146-163`, `eval_v2.py:138-193`)**: For each `dev-200` episode, `commit_episode()` writes the turns sequentially into a fresh `empty_state(1, device)` (`S, z`), verifies `history_after_commit == 0`, and generates greedily from `(S, z)` alone. `README.md:75` explicitly states `dev-200` is *"synthetic episodes, never trained on"*, whereas training used `data/episodes_train_v2.jsonl` (`sanity_v2.py:162`, seed `1234`, `1500` steps, 3-term MVP loss: value-weighted LM loss + `lambda=1.0` 0c attention distillation + `lambda=0.5` write-gate BCE).
   - **`overwrite = 97.8%` (`44/45`)**: Overwriting a fact in `(S, z)` achieves `97.8%` — impossible if static weights had memorized a single fixed value per key!
2. **Why the Sweep-1C X-reply suspicion ("~half of facts / template bias in weights") CANNOT be retired from the repo alone**:
   - **Missing datasets**: Neither `episodes_train_v2.jsonl` nor `episodes_dev_v2.jsonl` is included in `kabe0515/memt-Qwen3.8-27b-nf4`, so template/entity overlap between train and `dev-200` cannot be audited statically.
   - **Known empty-state hallucination (`empty = 80.0%`, `README.md:88, 123-124`)**: On `4/20` episodes with **zero fact committed**, the model still answers rather than declining — proving `g_proj(h)` + template priors in the weights/backbone fire even without stored content.
   - **Unpublished `Delta-swap` vs `Delta-zero` (`memtv2/eval_v2.py:292-353`)**: Crucially, `eval_v2.py` **explicitly implements** a mode-bias detector comparing `dswap = NLL(partner_state) - NLL(correct_state)` against `dzero = NLL(zero_state) - NLL(correct_state)` with flag `warn_mode_bias = (mz > 0.5 and ms / mz < 0.15)`! However, **no `dswap`, `dzero`, or `zero_state` accuracy numbers on `dev-200` or `spot-20` are published anywhere in the repo**.

### 5.3 Dual-HW Feasibility & Exact Implications for `MemRL` (`EVL-10`, `memory-program.md`) and `EVL-14`

1. **Dual-Hardware Note (PyTorch Reference vs GGUF)**:
   - PyTorch `memtv2_build.py` uses CUDA bitsandbytes NF4 + SDPA (`V100 32 GB`), which is **not** our production serving stack on MI210 (`ROCm 6.2`, `llama.cpp` `Q8_0` + `DFlash2`) or Zen 5 (`llama.cpp` AVX-512 repacked `Q8_0`/`IQ4_XS`). Note also `memtv2` Plan A centering updates `mu_k` / `mu_q` *mutably* during `commit` and `read_and_mix` (`modeling_memtv2.py:178-184, 228-234`) — if ever ported to `llama.cpp-memt`, `mu_q` mutation during `read_and_mix` would make inference non-pure across concurrent/speculative passes unless frozen at eval!
2. **Exact Implications for `MemRL` (`EVL-10`, `memory-program.md`)**:
   - **Keep `MemRL` (`episodic.db` + `EmbeddingGemma-2` + `SkillBank` + `MEMRL-VENN-BILINEAR-HEAD-1`) as our primary memory architecture**: MemT v2 is a fixed-capacity (`16.8 MB`) parametric recurrent adapter limited to synthetic template recall (`mixed = 60.0%`, `N=10 = 49.5%`, Layer 3 `alpha^100 = 0.026` exponential forgetting), lacks trajectory provenance/rollback (`SKILLBANK-PROVENANCE-ROLLBACK-1`), and breaks multi-slot batching (`can_batch_with` in `llama.cpp-memt`). `MemRL`'s `BilinearHead` adds `49,153` params (`0.0421 ms` p95 CPU on Zen 5) with zero LLM backbone mutation and exact rollback.
   - **Adopt `eval_v2.py`'s `Delta-swap / Delta-zero / warn_mode_bias` contract (`eval_v2.py:331-353`)**: Pair it with `MEM-HARNESS-CANDIDATE-REPLAY` (`fa93b55dd`) and `SKILL-PAIR-COMPAT-REPLAY` (`a99eebc40`) as a **per-item NLL/logit-margin specificity check** (`NLL(partner_memory) - NLL(correct_memory)` vs `NLL(no_memory) - NLL(correct_memory)`), ensuring retrieved `MemRL` memories carry content-specific signal rather than mode/format bias.
   - **Adopt `eval_v2.py`'s `judge_fixed` (`nks` + `_bounded_search`, `eval_v2.py:28-115`) for `EVL-14`**: `eval_v2.py` documents how substring matching mis-fired on `"4ヶ月"` inside `"24ヶ月"` (identical to our `EV-SCORER-FUZZ-1` substring-comma brittleness) and fixes it with digit-edge (`(?<![0-9])...(?![0-9])`) and ASCII-word-edge (`(?<![0-9a-z])...(?![0-9a-z])`) boundaries after NFKC normalization — directly reusable in `eval-tower` multilingual/numeric exact-match fixtures.

---

## Derived-Actionables Ledger

| ID | Source(s) | Action / Deliverable | Target Handoff | Class / Posture |
|---|---|---|---|---|
| `ACT-2C-01` | `intake-3254`, `intake-3255` | **Offline BF16-merge `super-adapter` (`a7300a2a`) and `opencode-adapted` on Zen 5 host RAM -> `Q8_0` GGUF**, then benchmark on MI210 `C27-r3` with `DFlash2` (`INF-50`) under both `enable_thinking: false` (`opencode`) and `reasoning_effort: medium` (`super-adapter`, `:8083`). Never serve runtime `--lora` (`1,024` ops + fusion breakage). | `handoffs/active/harness-program.md` (`UFH-01`), `handoffs/active/speculative-decoding.md` (`INF-50`) | `inference` (after non-inference BF16->Q8_0 merge prep) |
| `ACT-2C-02` | `intake-3256` | **Audit upstream `huggingface/safeagents` & `huggingface/atif-scan` in Wave 3**, then port `qwen-safeagents-plugin`'s `PromptDetector`-conditioned `Allowance` pattern + `FORCED_SUCCESS`/`EXIT_ZERO` grader-tamper regex into `epyc-orchestrator` (`tool_output_compressor_mcp.py` / `knowledge_fence.py` / `run_python_code` audit) behind a default-`False` flag (`UFH-01`). | `handoffs/active/harness-program.md` (`UFH-01`) | `non-inference` |
| `ACT-2C-03` | `intake-3257` | **Add thinking-leakage telemetry lint & unmatched-`</think>` parser guard to `eval-tower` (`EVL-14`)**: implement `2610.14270v1` App. A reflection-word regex + stray `</think>` detector for `enable_thinking: false` evals, and ensure response parsers do not truncate on unmatched `</think>` (`1c-fix` / `EV-SCORER-FUZZ-1`). | `handoffs/active/eval-tower-program.md` (`EVL-14`) | `non-inference` |
| `ACT-2C-04` | `intake-3258` | **Keep `MemRL` (`EVL-10`) primary; adopt `eval_v2.py`'s `dswap/dzero` (`warn_mode_bias`) specificity metric + `judge_fixed` boundary matcher**: if MemT v2 (`ACT-1C-04`) is screened on MI210, gate on `dswap/dzero >= 0.15` + non-synthetic zero-state recall AND note `mu_q`/`mu_k` Plan A centering (`339784ed`) is missing from `llama.cpp-memt` (`60a5fc44`). | `handoffs/active/memory-program.md` (`EVL-10`), `handoffs/active/eval-tower-program.md` (`EVL-14`) | `non-inference` (eval metric/scorer) + `gated_probe` (if MemT screened) |

---

## Dive-Surfaced Sources List (Sweep 3 / Wave 3 Candidates)

| Source URL | Bears On | What It Would Settle | Recommendation |
|---|---|---|---|
| `https://github.com/huggingface/safeagents` | `intake-3256` | Core runtime proxy policy & blocking rules underlying `qwen-safeagents-plugin` (`647` of `1.3M` calls blocked). | `ingest-and-dive` |
| `https://github.com/huggingface/atif-scan` | `intake-3256` | Built-in `code.verifier_path_reference`, `tamper.grader_process_attack`, and channel detector suite (`COMMAND/ARGUMENTS/PAYLOAD/PATH`). | `ingest-and-dive` |
| `https://github.com/WenxuanZhu1103/think-leakage` | `intake-3257` | Reference code for reflection-word regex, TWR judge, 8D think-subspace extraction, and `L18H19` head-patching scripts. | `ingest-and-dive` (light repo check for `EVL-14` lint reuse) |
| `https://huggingface.co/harness-hub/Qwen3.8-27B-opencode-adapted` | `intake-3255`, `intake-3254` | Full BF16 PEFT OpenCode specialist weights (`r=32, alpha=64`) needed for offline BF16 merge -> `Q8_0` (`ACT-2C-01`). | `decline` (artifact repo; fetch weights only when executing `ACT-2C-01`) |
| `https://huggingface.co/harness-hub/Qwen3.8-27B-pi-adapted` | `intake-3254` | Pi specialist PEFT adapter (`pi@160`, `39% -> 55%` TB2.1). | `decline` (covered by `intake-3235` & `intake-3254`) |
| `https://huggingface.co/harness-hub/Qwen3.8-27B-hermes-adapted` | `intake-3254` | Hermes specialist PEFT adapter (`hermes@160`). | `decline` (covered by `intake-3235` & `intake-3254`) |
| `https://huggingface.co/datasets/harness-hub/scale800-harbor` | `intake-3254` | `750`-task Harbor RL training split. | `decline` (dataset artifact) |
| `https://huggingface.co/datasets/harness-hub/termgrade-train-harbor` | `intake-3254` | `300`-task TermGrade RL training split. | `decline` (dataset artifact) |
| `https://huggingface.co/datasets/harness-hub/swebench-pro-v2-hard51-harbor` | `intake-3254` | `51`-task SWE-bench Pro hard Harbor benchmark split. | `decline` (dataset artifact) |
