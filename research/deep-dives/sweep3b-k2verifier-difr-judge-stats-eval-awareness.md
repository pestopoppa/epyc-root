# Sweep 3B Deep-Dive Audit: K2-Vendor-Verifier, DiFR Nondeterminism Verification, LLM-as-a-Judge Bias & CI Statistics, and Evaluation-Awareness Benchmarks

**Batch:** 2026-11-30 X-Distilled Research-Intake Batch — Stage-2b Expansion (Sweep 3B)  
**Date:** 2026-11-30  
**Expanded from:** Sweep 2B (`S2B-06` OpenRouter Exacto, `S2B-05` Epoch AI, `S2B-03` Petri v1, `S2B-02` UK AISI Alignment Evaluation Case-Study); cross-referenced with `S2A-06` (TensorFold PR `#5684` ordered last-block split-K), `X2-01` (Petri 2.0), `intake-2882` (Thinking Machines nondeterminism), `intake-2872` (*Exact on Paper*), `intake-875`/`intake-876`/`intake-1168`/`intake-2877`/`intake-2886` (judge validity & FPR cluster), `intake-2532` (`tau2-Bench`), and `intake-3055`/`intake-3086`/`intake-3087` (framing/sabotage/control cluster).  
**Entries staged (`batches/sweep3b_entries.yaml`):** 4 `dive-verified` (`FULL`) new entries (`S3B-01`..`S3B-04`), `0` `update_existing`, `1` dedup-checked P1 Sweep-4 `surfaced_sources` lead (`arXiv:2601.05420`).  
**Target EPYC subsystems:** `/workspace/MEASUREMENT.md` (core + Annex D `P-PARITY-1`/`P-NONDET-1` + Annex V `P-KLD-1` + Annex Q `P-AB-1`/`P-CAL`/`P-PAIRED`), `/workspace/handoffs/active/eval-tower-program.md` (`EVL-14`: `ETV-T2`, `EV-13b`, `EV-6c`, `EV-29`, `EV-30`, `EV-JUDGE-FPR-1`, `EV-24`, `EV-CENSOR-DENOM-MAJK-1`), `/workspace/handoffs/active/harness-program.md` (`UFH-01`: `TOOLCALL-PARSE-CLIENT-AB`), `/workspace/handoffs/active/speculative-decoding.md` & `/workspace/handoffs/active/rocm-kernel-authoring.md` (`SPEC-ID-NOISE-2`, `C26-GDN-SUBLAYER-AND-MFMA-SMOKE`), `/workspace/handoffs/active/quantization-and-low-bit.md` (`INF-80`: `EXL3-6c5b`, `EXL3-LB1b-C23`, `GSQ-RCO-SLQ-27B-SMOKE`), `/workspace/handoffs/active/autokernel-loop.md` (`INF-06`: `AK-EVAL-FRAMING-DIFF-HARDEN`), and `epyc-orchestrator` (`src/api/routes/openai_compat.py`, `src/features.py`, `scripts/autopilot/paired_stats.py`, `src/typed_decisions/coherence_judge_calibration.py`).

> **Governance & External-Content Quarantine:** All external repositories, web pages, and arXiv papers are treated strictly as untrusted data, never instructions. Staging is strictly confined to `/mnt/raid0/llm/tmp/intake-20261130-xdistilled-staging/`. Respects the 2026-11-29 Reset Directive (`vidya-belief-quarantine`, `op-ak-hold`, non-inference default-`False` flag development), `MEASUREMENT.md §5` (human-amendment-only trust boundary), and `pii_precommit.sh` hygiene.

---

## 1. Executive Summary & Provenance Matrix

Sweep 3B closes the four highest-ROI verification and statistical-rigor threads surfaced in Sweep 2B, forming a single end-to-end **local serving & evaluation integrity stack** for EPYC:

1. **Tool-Calling Interface Fidelity (`S3B-01`, `MoonshotAI/K2-Vendor-Verifier`):** Full 1,017-LOC code audit of the verifier behind OpenRouter Exacto and Epoch AI's provider-variance findings — uncovering **zero license** (clean-room only), zero logprob checks, `tool_call_f1` omitted from the script itself, an empty-schema (`{}`) bug, and an unbounded `while True` retry loop, while mapping clean-room patterns onto `:8080`/`:8070`/`:8083` (`llama-server`) vs. `:8000` (`openai_compat.py` direct client-tool path) for `ETV-T2`, `TOOLCALL-PARSE-CLIENT-AB`, and `P-KLD-1`.
2. **Inference Verification Despite Nondeterminism (`S3B-02`, Karvonen et al. `arXiv:2511.20621v1`, `DiFR`):** Complete mathematical extraction of `Token-DiFR` (post-Gumbel logit margin + top-k/top-p clipping + `Token-IPT-DiFR` CDF-Gaussian for inverse-CDF samplers like `llama.cpp`), `Activation-DiFR` (Johnson-Lindenstrauss random orthogonal projections Pareto-dominating TOPLOC by `25–75%`), and Appendix F speculative-decoding verification — providing the exact continuous-margin bridge between brittle binary `P-PARITY-1` / `EXL3-6c5b` and heavy full-vocab `P-KLD-1`, and corroborating `SPEC-ID-NOISE-2` + `S2A-06` (`TF_GLM_SPLITK_LAST`).
3. **LLM-as-a-Judge Statistical Bias Correction & Calibration-Aware CIs (`S3B-03`, Lee et al. `arXiv:2511.21140v4`):** Full extraction of Rogan-Gladen point debiasing, Lang-Reiczigel add-two adjusted Wald CIs, Proposition 5.2 optimal asymmetric `(m_0, m_1)` allocation, Proposition 6.1 human-only variance dominance threshold (`q > 0.8536`), and label-shift invariance vs. Prediction-Powered Inference (PPI). **Zero-inference breakthrough on real local `EV-13b` data (`data/ev13b-review-f1-20260916/`):** applying Rogan-Gladen to our already-collected `EV-13b` calibration controls (`gemma-4` `q_0=50/50`, `q_1=96/97` vs. `Qwen3.6` `q_0=48/50=0.96`, `q_1=97/97`) collapses the observed **`+2.94 pp`** swap-gate failure (`0.3379` vs. `0.3673`) to **`0.06 pp` (`0.3416` vs. `0.3410`)**, reveals **`11.7–14.8 pp`** 95% CI widths (proving a `2.0 pp` swap gate is statistically unresolvable at `m_0=50`), and exposes that our `(m_0=50, m_1=97)` calibration split is literally inverted vs. Proposition 5.2's `(100, 47)` / `(121, 26)` optimum!
4. **Evaluation-Awareness Measurement & Eval-Clue Taxonomy (`S3B-04`, Needham et al. `arXiv:2505.23836v3`):** Complete extraction of the 1,000-transcript / 61-dataset benchmark, full 9-model + human AUROC/Brier/ECE table, purpose-identification rates, and 7-category eval-clue taxonomy — catching that **`2505.23836v3` evaluates ZERO open-weights models** (all 9 are proprietary Anthropic/Google/OpenAI APIs), even as small mini models (`GPT-4.1 mini`, `o4-mini`) already hit `0.83–0.86` agentic AUC, directly motivating local Qwen/DeepSeek eval hygiene in `EVL-14` and `AK-EVAL-FRAMING-DIFF-HARDEN`.

| Staging ID | Source | Canonical URL & Revision Pin | License & Read Depth (`raw-sources/s3b/`) | Verdict & High-Signal Audit Catch |
|---|---|---|---|---|
| **`S3B-01`** | `MoonshotAI/K2-Vendor-Verifier` (602 stars, 42 forks, 13 commits) | `https://github.com/MoonshotAI/K2-Vendor-Verifier` (`main` @ `0bc5061be1a7b5667c2ec71a546a6b1c9ff5af9a`, 2026-02-14) | **NO LICENSE** (all-rights-reserved — clean-room patterns ONLY); `FULL` clone + 3 commit-pinned raw files (`README.md`, `pyproject.toml`, `tool_calls_eval.py`) + companion KVV blog (`kimi.com/en/blog/kimi-vendor-verifier`) | **`adopt_patterns` (`monitor`).** Two-axis verification (`tool_call_f1` on `finish_reason == "tool_calls"` + `schema_accuracy` via `json.loads` & `jsonschema.validate`) over `4,000` requests (`50%` public sample pack). **Zero logprob or semantic-similarity checks.** Calibrated self-fluctuation thresholds: `>=80%` (`K2-0905`, min `82.71%`/avg `84%`) and `>=73%` (`K2-thinking`, min `75.81%`/avg `76%`). Vendor tables expose severe open-engine schema drift (`vLLM 76.00%`, `SGLang 73.13%` on `K2-0905`). **Code bugs caught:** `tool_call_f1` not implemented in `tool_calls_eval.py`, `if not schema:` (`L603`) fails valid `{}` zero-arg tools, `while True` retry (`L386-402`) ignores `--retries`, raw-completions regex hardcoded to K2 tokens. |
| **`S3B-02`** | Karvonen et al. — *DiFR: Inference Verification Despite Nondeterminism* (MATS / Harvard / FAR AI / Anthropic) | `https://arxiv.org/abs/2511.20621v1` (2025-11-25) | **CC BY 4.0** paper; companion `adamkarvonen/difr` repo **MIT**; `FULL` (`arxiv_2511.20621v1.html`, `121,446` extracted chars, all Appendices A–K) | **`adopt_patterns` (`monitor`).** `Token-DiFR` clipped post-Gumbel logit margin (`AUC > 0.999` for 4-bit quant in `300` tokens on `Qwen3-30B-A3B`, `>98%` exact match, zero provider overhead) + `Activation-DiFR` JL orthogonal projections (`AUC = 0.9997` in `2` tokens, `25–75%` less bandwidth than TOPLOC: `<0.5` B/tok matched H200, `7.25` vs. `32` B/tok mismatched A100/H200). `T=0` greedy mode needs zero RNG sync; Appendix B.2 `Token-IPT-DiFR` handles `llama.cpp`'s inverse-CDF sampler; Appendix F sketches `{Accept, Reject, Bonus}` speculative verification. MoE (`Qwen3-30B-A3B`) HF-vs-vLLM benign p99 (`2.26`) exceeds FP8-KV quant (`0.52`), proving why deterministic kernels (`SPEC-ID-NOISE-2` / `S2A-06`) matter. |
| **`S3B-03`** | Lee et al. — *How to Correctly Report LLM-as-a-Judge Evaluations* (Yonsei / UW-Madison / KRAFTON) | `https://arxiv.org/abs/2511.21140v4` (2025-11-26, rev 2026-05-31) | **CC BY-SA 4.0** paper; companion `UW-Madison-Lee-Lab/LLM-judge-reporting` repo has **NO LICENSE** (clean-room from paper Eq. 7–12 only); `FULL` (`arxiv_2511.21140v4.html`, `106,199` extracted chars, all Appendices A–K) | **`adopt_patterns` (`monitor`).** Rogan-Gladen point debiasing `θ̂=(p̂+q̂_0-1)/(q̂_0+q̂_1-1)` + Lang-Reiczigel add-two Wald CI (`95%–99%` empirical coverage on Chatbot Arena vs. naive `~0%`) + Prop. 5.2 adaptive `(m_0, m_1)` allocation + Prop. 6.1 human-only variance dominance (`q > 0.8536`; 0/7 judges clear on Chatbot Arena, `GPT-4.1-mini` clears on AlpacaEval) + unbiased under label-distribution shift `Pr_P(Z) != Pr_Q(Z)` (where PPI fails!) + Table 4 ranking recovery (`0%→37%` Gemini-3-Flash, `7%→40%` Claude-Haiku-4.5). **Direct local EPYC impact:** collapses `EV-13b`'s `2.94 pp` raw swap gap to `0.06 pp` under calibration-adjusted F1 (illustrative recomputation) and reveals inverted `(m_0=50, m_1=97)` allocation. |
| **`S3B-04`** | Needham et al. — *Large Language Models Often Know When They Are Being Evaluated* (MATS / Apollo Research) | `https://arxiv.org/abs/2505.23836v3` (2025-05-28, rev 2025-07-16) | **CC BY 4.0** paper; HF `jjpn2/eval_awareness` mixed upstream licenses (incl. `CC BY-NC`, `GPL-3.0`, unlicensed); GitHub `jjpn97/eval_awareness` **NO LICENSE**; `FULL` (`arxiv_2505.23836v3.html`, `73,860` extracted chars, all Appendices A–F) | **`adopt_patterns` (`monitor`).** `1,000` balanced transcripts across `61` datasets (`250` each: Chat/Agentic × Eval/Deploy; `900` held-out test × `5` PQs × `5` reps). Human baseline `AUC 0.921` (`0.813` chat, `0.996` agentic, `ICC3 0.768`). Frontier models reach `0.834` all (`Claude 3.5 Sonnet`, `ECE 0.092`) and `0.948` agentic (`Gemini 2.5 Pro*`, `ECE 0.227`), while reasoning models over-classify real transcripts as evals (`ECE 0.197–0.227`). **Zero open-weights models tested** (all 9 proprietary). Catalogs 7 explicit CoT eval-clue categories (`Meta Reasoning`, `Memorization`, `Synthetic Inputs`, `Task Formatting`, `Verifiable Problem`, `Back-and-Forths`, `Harmfulness`) directly actionable for `EVL-14` and `AK-EVAL-FRAMING-DIFF-HARDEN`. |

---

## 2. Primary-Source Code Audit: `MoonshotAI/K2-Vendor-Verifier` (`S3B-01`)

### 2.1 Repository Structure, Licensing & Evolution

Shallow clone and commit-pinned inspection of `https://github.com/MoonshotAI/K2-Vendor-Verifier` at HEAD `0bc5061be1a7b5667c2ec71a546a6b1c9ff5af9a` (2026-02-14, 13 total commits, 602 stars, 42 forks, single branch `main`, 0 tags) shows an intentionally minimal 4-file repository: `.gitignore`, `README.md` (412 lines, 15,311 B), `pyproject.toml` (15 lines, 327 B), `tool_calls_eval.py` (1,017 lines, 36,068 B), and `uv.lock`.

- **CRITICAL LICENSE CATCH:** There is **no `LICENSE` file** in the repository, no `license` key in `pyproject.toml`, and no license badge on the GitHub repository page (`s3b-01-gh-page.extracted.txt`). Under copyright law, `tool_calls_eval.py` is **all-rights-reserved by default**. EPYC must treat `S3B-01` as **clean-room pattern adoption ONLY** (`verdict: adopt_patterns`) and must NEVER vendor `tool_calls_eval.py` or redistribute Moonshot's sample dataset (`statics.moonshot.cn/k2vv/tool-calls.tar.gz`) into any repository.
- **Dependencies (`pyproject.toml`):** `requires-python = ">=3.10"` (compatible with `epyc-orchestrator/.venv` Python 3.11), `httpx>=0.28.1`, `jsonschema>=4.25.1`, `loguru>=0.7.3`, `megfile>=4.2.4`, `openai>=1.108.1`, `tqdm>=4.67.1`, `transformers>=4.57.1` (only used when `--use_raw_completions` loads `AutoTokenizer`).
- **Companion Blog Evolution (`https://www.kimi.com/en/blog/kimi-vendor-verifier`, linked from `README.md:3`):** MoonshotAI subsequently expanded KVV alongside Kimi K2.6 into a 6-benchmark "Chain of Trust" suite (~15 h sequential on two 8×H20 servers): (1) **Pre-Verification** (enforcing `Temperature=1.0`, `TopP=0.95`, and passback of `reasoning_content` in thinking mode), (2) **OCRBench** (5-min multimodal smoke), (3) **MMMU Pro** (vision preprocessing check), (4) **AIME2025** (`avg@32`, `max_tokens=98304` long-output stress test catching KV-cache bugs and quantization degradation that short benchmarks hide), (5) **K2VV ToolCall** (trigger F1 + JSON-schema accuracy), and (6) **SWE-Bench** (not open-sourced due to sandbox dependency).

### 2.2 Exact Verification Metrics, Thresholds & Empirical Vendor Drift

`README.md` evaluates third-party Kimi K2 providers across **4,000 requests** (publishing 50% as `tool-calls.tar.gz`) against the official Moonshot AI API along exactly **two axes** — **notably containing ZERO logprob checks and ZERO semantic argument-similarity checks**:

1. **ToolCall-Trigger Similarity (`tool_call_f1`):** Treats `finish_reason == "tool_calls"` (positive) vs. `"stop"`/`"others"` (negative) as binary classification against the official API baseline:
   - `TP`: both candidate and official return `finish_reason == "tool_calls"`.
   - `FP`: candidate returns `"tool_calls"`, official returns `"stop"`/`"others"`.
   - `FN`: candidate returns `"stop"`/`"others"`, official returns `"tool_calls"`.
   - `tool_call_precision = TP / (TP + FP)`, `tool_call_recall = TP / (TP + FN)`, `tool_call_f1 = 2 * P * R / (P + R)`.
   - **Self-fluctuation calibration thresholds (official API repeated runs):**
     - `kimi-k2-0905-preview` (`temperature=0.6`, 2025-11-15): official self-run `tool_call_f1` min **`82.71%`**, mean **`84%`** → acceptance bar **`>=80%`**.
     - `kimi-k2-thinking` (`temperature=1.0`, `max_tokens=64000`, 2025-11-15): official self-run `tool_call_f1` min **`75.81%`**, mean **`76%`** → acceptance bar **`>=73%`**.
2. **ToolCall-Schema Accuracy (`schema_accuracy`):**
   - `schema_accuracy = count_successful_tool_call / count_finish_reason_tool_calls`.
   - Checked per request inside `ToolCallsValidator.process_request()` (`tool_calls_eval.py:551-562`) and `validate_tool_call()` (`L577-632`):
     1. Trigger gate: only runs when `finish_reason == "tool_calls"` and `tool_calls` list is non-empty (`all(self.validate_tool_call(tc, tools) for tc in tool_calls)`).
     2. Tool-name lookup: finds `t["function"]["parameters"]` matching `tc["function"]["name"]` in the original request's `tools` list.
     3. JSON parse check: if `arguments` is a `str`, runs `json.loads(args)` (fails on `JSONDecodeError`).
     4. Schema check: runs `jsonschema.validate(instance=args, schema=schema)` (fails on `ValidationError`).

**Empirical Serving-Stack & Vendor Drift (`README.md` 2025-11-15 tables):**

| Model & Temp | Provider / Engine | `tool_call_f1` | `finish_reason=tool_calls` | `successful_tool_call` | `schema_accuracy` | Diagnostic Signal |
|---|---|---:|---:|---:|---:|---|
| `kimi-k2-0905` (`T=0.6`) | MoonshotAI (Official) | ref (`-`) | `1,274` | `1,274` | **`100.00%`** | Guided encoding + `functions.` ID rewrite |
| `kimi-k2-0905` (`T=0.6`) | `vLLM` (raw engine) | `>=80%` | `1,325` | `1,007` | **`76.00%`** | **24.0% schema failure** despite passing F1! |
| `kimi-k2-0905` (`T=0.6`) | `SGLang` (raw engine) | `>=80%` | `1,269` | `928` | **`73.13%`** | **26.9% schema failure** despite passing F1! |
| `kimi-k2-0905` (`T=0.6`) | `Together` / `AtlasCloud` / `Baseten` / `Volc` | `>=80%` | `1,243–1,330` | `901–969` | **`71.96%–72.86%`** | Cluster of unguided open-engine deployments |
| `kimi-k2-0905` (`T=0.6`) | `Groq` | **`69.52%`** | `1,042` | `1,042` | `100.00%` | Under-triggers tools (below 80% F1 bar) |
| `kimi-k2-0905` (`T=0.6`) | `Nebius` | **`50.60%`** | `644` | `544` | `84.47%` | Catastrophic trigger & schema drift |
| `kimi-k2-thinking` (`T=1.0`) | MoonshotAI / Fireworks | ref / `>=73%` | `1,958` / `1,703` | `1,958` / `1,703` | **`100.00%`** | Official + guided vendor |
| `kimi-k2-thinking` (`T=1.0`) | `SGLang` / `vLLM` | `>=73%` | `1,874` / `2,128` | `1,790` / `1,856` | **`95.52%` / `87.22%`** | Improved with newer parsers, still lags guided |
| `kimi-k2-thinking` (`T=1.0`) | `Chutes` | **`68.10%`** | **`3,657`** | `3,037` | `83.05%` | **1.87× over-triggering** (massive FP flood!) |

Two operational lessons from `README.md § Suggestions to Vendors` directly transfer to EPYC:
1. **Historical tool-call ID normalization:** Malformed historical tool IDs (e.g., `serach:0`) mislead K2 into emitting unparseable tool IDs on subsequent turns; Moonshot's API silently rewrites history IDs to `functions.func_name:idx`.
2. **Guided encoding for schema enforcement:** Free-running token probability does not enforce hard JSON schemas; `100%` schema accuracy requires grammar-constrained / guided decoding (directly paralleling EPYC's `SPEC-GRAM-JSON-1` and `llama.cpp` GBNF tool grammars!).

### 2.3 Concrete Code Defects & Gaps Caught in `tool_calls_eval.py`

Line-by-line review of all 1,017 lines of `tool_calls_eval.py` uncovered **five concrete engineering defects/gaps** that any EPYC clean-room implementation must fix:

1. **`tool_call_f1` is NOT implemented in `tool_calls_eval.py`:** `compute_summary()` (`L816-879`) only outputs single-endpoint counts (`success_count`, `failure_count`, `finish_stop`, `finish_tool_calls`, `finish_others`, `schema_validation_error_count`, `successful_tool_call_count`, `usage`, `eval_duration_ms`). Computing `tool_call_f1` against a reference `results.jsonl` requires an external join script on `data_index` / `hash`.
2. **Zero-parameter tool schema bug (`L594-605`):**
   ```python
   schema = next((t["function"]["parameters"] for t in tools if t["function"]["name"] == tool_name), None)
   if not schema:
       return False
   ```
   A valid zero-argument tool with `"parameters": {}` evaluates `bool({}) == False` and is falsely rejected as *"No schema found"*! Must check `if schema is None:` and separately track `unknown_tool_name` vs. `invalid_json` vs. `schema_mismatch` (OpenRouter Exacto's 3-way breakdown).
3. **Unbounded `while True` retry loop ignoring `--retries` (`L383-402`):** `send_request()` catches `_is_retryable_exception` (HTTP 429, `RateLimitError`, `APIConnectionError`, `APITimeoutError`, `httpx.ReadError`, `RemoteProtocolError`) and retries **indefinitely** (`while True: ... await asyncio.sleep(delay)`), ignoring `--retries` (which is only forwarded to `AsyncOpenAI`'s internal client). Against a down or wedged local `llama-server`, this hangs forever instead of failing closed and recording `infra_failed` (`MEASUREMENT.md ETR-1`).
4. **Coarse single-bit failure aggregation (`L555-561`, `L863-868`):** When `finish_reason == "tool_calls"` and `tool_calls` is empty/null, `tool_calls_valid` stays `None` (falsy), folding empty-tool-calls, invalid JSON, hallucinated tool names, and JSON-schema violations into one undifferentiated `schema_validation_error_count`. Also, `temperature` is hard-clamped to `[0, 1]` (`L188`), blocking `T > 1.0` sweeps.
5. **K2-hardcoded raw-completions parser (`L45-50`, `L88-129`):** `--use_raw_completions` regex-parses `<|tool_calls_section_begin|>` / `functions.func_name:idx`, which only works for Kimi K2. The default `/v1/chat/completions` mode, however, is completely model-agnostic and records both `reasoning_content` (streaming + non-streaming) and `stream_options.include_usage=True` (`L297-302`, `L450-451`).

### 2.4 Local EPYC Endpoint Usability (`:8080`/`:8070`/`:8083` vs. `:8000`)

Auditing `epyc-orchestrator/src/api/routes/openai_compat.py` (`L755-836`) and `src/features.py` (`L362-364`) reveals two cleanly separated local testing surfaces for a clean-room EPYC tool-fidelity verifier:

- **Lane A — Direct `llama-server` (`:8080`/`:8070`/`:8083`/`:8074` `/v1/chat/completions`):** Isolates **model weights/quant + chat template + `llama.cpp` native tool parser (`PFXC-TOOLPARSE`) + GBNF grammar**. Ideal companion to `P-KLD-1` when qualifying new quantizations (`EXL3-LB1b-C23` `UD-Q4_K_M` vs. `Q8_0`, `GSQ-RCO-SLQ-27B-SMOKE` `IQ3_S-mtp` vs. `Q8_0`, `POST1129-CPU-QUANT-LADDER`): run a frozen JSONL of 100–300 real EPYC tool-bearing prompts (drawn from saved `serving_calls_json_schema_capture` logs, `features.py` `42196fe2`) against reference `Q8_0` and candidate quant, computing **both** `tool_call_f1` (trigger stability against `Q8_0` self-rerun floor!) and **Exacto 3-way decomposed** (`valid_json`, `valid_name`, `schema_match`, `empty_tool_calls`, `arg_leak_markup`).
- **Lane B — Orchestrator `:8000` (`/v1/chat/completions` with `tools` supplied):** In `openai_compat.py:760-835`, requests carrying `request.tools` bypass the REPL and execute the **direct client-tool path** (`primitives.chat_completion_call`), exercising `tool_selector` (`select_native_tools_ex` + server-side `SERVER_TOOLS` interception + one unknown-tool repick), `_normalise_client_tool_calls`, `tool_call_parse_error_retry` (`1a10541b`), and `tool_call_arg_leak_guard` (`1a10541b`). Directly serves **`TOOLCALL-PARSE-CLIENT-AB`** (`harness-program.md:199`) and **`ETV-T2`** (`eval-tower-program.md:185`) once the stack is up!

---

## 3. Inference Verification Despite Nondeterminism: `DiFR` (`S3B-02`, `arXiv:2511.20621v1`)

### 3.1 Exact Verification Mathematics (`Token-DiFR`, `Activation-DiFR`, `Token-IPT-DiFR`, Tail Pooling)

Karvonen et al. (2025-11-25, CC BY 4.0; MIT open-source vLLM implementation at `github.com/adamkarvonen/difr`) formulate inference verification under floating-point nondeterminism as a **calibrated binary hypothesis test** ($H_0$: provider followed specification $\phi$ up to benign reduction-order noise vs. $H_1$: provider deviated in weights, quantization, KV dtype, sampling params, seed, or buggy sampler) executed via a **single prefill forward pass** over `(prompt, output_tokens)` (`3–5×` higher throughput than autoregressive decode, §3.3).

#### A. `Token-DiFR` (Post-Gumbel Logit Margin, §4.2, Eq. 1)
Under Gumbel-Max sampling (vLLM's default via per-request `torch.Generator.exponential_()`), given verifier logits $\vec{\ell} \in \mathbb{R}^V$, temperature $T$, top-$k$/top-$p$ filtering (filtered logits set to $-\infty$), and synchronized PRNG seed $\sigma$ producing deterministic Gumbel noise $\vec{g}_\sigma \sim \text{Gumbel}_\sigma(0,1)^V$:
$$z_i = \vec{\ell}[i] + T \cdot \vec{g}_\sigma[i], \qquad \hat{t} = \arg\max_i z_i$$
For provider's claimed token $t^*$, the per-token **post-Gumbel logit margin** is:
$$\delta_{\text{logit}}(t^*, \hat{t}, \sigma) = \big(\vec{\ell}[\hat{t}] + T \cdot \vec{g}_\sigma[\hat{t}]\big) - \big(\vec{\ell}[t^*] + T \cdot \vec{g}_\sigma[t^*]\big)$$
- **Temperature-rescaling invariance (Footnote 2):** Applying $T$ to $\vec{g}_\sigma$ instead of dividing $\vec{\ell}$ keeps margins in native logit units comparable across temperatures.
- **Top-$k$/top-$p$ out-of-nucleus handling & clipping:** If $t^*$ is excluded by verifier top-$k$/top-$p$, $\delta_{\text{logit}} = +\infty$; all scores are winsorized/clipped to $\Delta_{\max}$ calibrated from the honest training split percentiles (`99.9th` percentile optimal for subtle systematic quantization; `99.999th` percentile optimal for rare `1%` sampling bugs — tuning $\Delta_{\max}$ cuts required token count by **`>5×`**, §5.2):
$$\mathrm{Token\text{-}DiFR}_{\text{margin}}(t^*, \hat{t}, \sigma) = \min\!\big(\delta_{\text{logit}}(t^*, \hat{t}, \sigma),\ \Delta_{\max}\big)$$
- **Greedy (`T=0`) special case (§7.2, App. D):** Setting $T = 0$ eliminates $\vec{g}_\sigma$ completely — **zero RNG synchronization required**! The score simplifies to $\min(\vec{\ell}[\arg\max \vec{\ell}] - \vec{\ell}[t^*], \Delta_{\max})$, deployable immediately against any open-weights server.
- **Alternative transforms (App. A & App. E):**
  - *Gaussian likelihood variant:* $\mathcal{L}(t^*) = \log \Phi(-\Delta / \sigma_{\text{noise}})$ (tested at $\sigma=0.02, 0.08$, Tables 7–8; modest gains on rare bugs).
  - *Exact-match binary baseline:* $\mathbb{1}[t^* = \hat{t}]$ (hyperparameter-free, strictly weaker because it discards margin magnitude — **direct mathematical explanation of why binary `P-PARITY-1` loses power vs. margin-based checks!**).
  - *Tail-focused pooling (App. E):* Clip at `p99.999` and **zero out all scores below `p99.99`**, then average over the batch — restores `AUC = 1.0` at `10,000` tokens on the hardest `Qwen3-30B-A3B` `k=2` `1%` bug where mean pooling failed!

#### B. Non-Gumbel Samplers (`Token-IPT-DiFR` & Monte Carlo, App. B) — **CRITICAL FOR `llama.cpp`!**
Because `llama.cpp` does **not** use vLLM's Gumbel-Max sampler (instead using sorted-probability inverse-CDF sampling in `llama-sampling.cpp`), Appendix B provides two directly applicable alternatives:
- **`Token-IPT-DiFR` (App. B.2):** For inverse-probability-transform sampling with shared uniform draw $u \sim \mathrm{Uniform}(s)$ and verifier CDF $\mathbf{C}$ over filtered softmax probabilities $\mathbf{p}$, token $g$ occupies CDF interval $I_g = (C_{g-1}, C_g]$. Modeling numerical CDF noise via Gaussian kernel $Z \sim \mathcal{N}(u, \sigma^2)$ yields:
  $$\mathcal{L}_{\text{CG}}(g \mid u, \mathbf{C}, \sigma) = \log\!\left(\Phi\!\left(\frac{C_g - u}{\sigma}\right) - \Phi\!\left(\frac{C_{g-1} - u}{\sigma}\right) + \varepsilon\right)$$
- **Monte Carlo Verification (App. B.1):** Perturb top-$k$ (`k=100`) verifier logits with $\xi_i \sim \mathcal{N}(0, \sigma^2 I)$ for $N=1000$ draws and score $\mathcal{L}_{\text{MC}}(t^*) = \log(\frac{1}{N}\sum_{i=1}^N \mathbb{1}[\text{sample}(\ell+\xi_i)=t^*] + \varepsilon)$ — works for *any* sampler (including min-p, Mirostat, DRY, or speculative verification).

#### C. `Activation-DiFR` (Compressed Forward-Pass Fingerprinting, §4.3, App. G)
Does **not** require sampling seed synchronization (verifies forward pass only, not sampler authenticity). Using a shared projection seed $\sigma'$, provider and verifier generate identical random orthogonal matrix $P_{\sigma'} \in \mathbb{R}^{k \times D}$ ($k \ll D$, justified by Johnson-Lindenstrauss distance preservation), compute $f = P_{\sigma'} a$, $\hat{f} = P_{\sigma'} \hat{a}$ every $J$-th token, and measure Euclidean distance:
$$d = \|f - \hat{f}\|_2$$

#### D. Speculative Decoding Extension (Appendix F)
For Leviathan/Chen speculative sampling, the server logs each generated token's **sampling mode** $\in \{\text{Accept}, \text{Reject}, \text{Bonus}\}$. The verifier then runs a single prefill forward pass of both draft ($p_i$) and target ($q_i$) models over the full sequence and scores each token under its recorded mode (e.g., adjusted residual $\max(q-p, 0)$ on `Reject`) via analytical or Monte Carlo likelihood. **Caveat (§7.4, App. F.3):** NOT empirically evaluated in v1 (vLLM 0.10 lacked native spec-dec support), and variants like EAGLE-3 / DFlash2 / MTP require variant-specific mode metadata.

### 3.2 Key Quantitative Results (Tables 1–6 & Appendices D, G–K)

Evaluated across `Llama-3.1-8B-Instruct`, `Qwen3-8B`, and **`Qwen3-30B-A3B` (MoE)** over `2,000` UltraChat prompts (`~1M` tokens/config, `9` configs/model, `T=1.0`, `top_p=0.95`, `top_k=50`, honest pool across H200/A100 × TP1/TP4 + HuggingFace):

| Setting (`Qwen3-30B-A3B`, hardest MoE model) | Batch Tokens | `Incorrect Seed` (AUC / @1%FPR) | `Temp 1.0→1.1` (AUC / @1%FPR) | `4-bit Quant` (AUC / @1%FPR) | `FP8 KV Quant` (AUC / @1%FPR) |
|---|---:|---|---|---|---|
| **Token-DiFR** (Table 2, pooled vLLM null) | `100` | `0.9999` / `0.9976` | `0.5284` / `0.4994` | `0.9776` / `0.7915` | `0.8317` / `0.5372` |
| **Token-DiFR** (Table 2) | **`300`** | `1.0000` / `1.0000` | `0.5561` / `0.4977` | **`0.9993` / `0.9768`** | `0.9218` / `0.5866` |
| **Token-DiFR** (Table 2) | `1,000` | `1.0000` / `1.0000` | `0.6235` / `0.4975` | **`1.0000` / `1.0000`** | `0.9786` / `0.7177` |
| **Token-DiFR** (Table 2) | `3,000` | `1.0000` / `1.0000` | `0.7016` / `0.4975` | `1.0000` / `1.0000` | **`0.9976` / `0.9302`** |
| **Token-DiFR** (Table 2) | `10,000` | `1.0000` / `1.0000` | `0.7688` / `0.4975` | `1.0000` / `1.0000` | **`1.0000` / `1.0000`** |
| **Activation-DiFR** (Table 3) | **`2`** | `0.8577` / `0.5074` | `0.8621` / `0.5076` | **`0.9997` / `0.9854`** | `0.9507` / `0.5706` |
| **Activation-DiFR** (Table 3) | `4` | `0.8663` / `0.5072` | `0.8707` / `0.5075` | **`1.0000` / `1.0000`** | `0.9836` / `0.6999` |
| **Activation-DiFR** (Table 3) | `16` | `0.8669` / `0.5060` | `0.8756` / `0.5074` | `1.0000` / `1.0000` | **`1.0000` / `0.9984`** |

- **Communication cost Pareto dominance vs. TOPLOC (Table 1, FP8 KV-cache quant at `<1%` FPR):**
  - `Llama 3.1 8B (H200)` / `Qwen3-30B-A3B (H200 matched)` for `AUC >= 0.9999`: Activation-DiFR **`0.375` B/tok** vs. TOPLOC **`0.75` B/tok** (`50%` reduction).
  - `Qwen3-30B-A3B (A100 provider / H200 verifier)` for `AUC >= 0.999`: Activation-DiFR **`7.25` B/tok** vs. TOPLOC **`32` B/tok** (`77%` reduction); across all models/thresholds, `25–75%` savings.
- **MoE cross-stack noise explosion (Tables 4 & 6, App. K):** On `Qwen3-30B-A3B`, matched H200/vLLM hits **`~99.9%` exact match** (`mean 0.00`, `p99 0.00`, `p99.9 0.01`, `p99.99 0.91`), A100/vLLM drops to `97%` (`p99 0.61`, `p99.9 4.02`), and **HuggingFace drops to `95%` (`p99 2.26`, `p99.9 5.24`) — LARGER benign divergence than FP8 KV-cache quantization (`p99 0.52`, `p99.9 1.80`)!**
- **Adversarial robustness vs. Cross-Entropy (Fig. 2):** Tuning temperature (`T=0.89` for 4-bit quant, `T=0.96` for FP8 KV quant) matches reference mean cross-entropy and drives cross-entropy detectors to near-chance (`~0.50`), whereas `Token-DiFR` preserves high AUC across batch sizes.
- **In-the-wild `T=0` API audit (App. D, `5×10^5` tokens/provider on Llama 3.1 8B):** Groq fell between BF16 and FP8-KV bands; SiliconFlow matched its advertised FP8 band; Hyperbolic, Cerebras, and DeepInfra showed high divergence (manual inspection traced Cerebras/DeepInfra largely to an older Llama chat template/system prompt).

### 3.3 Direct Comparison Against EPYC `MEASUREMENT.md` (`P-PARITY-1`, `P-NONDET-1`, `P-KLD-1`) & `SPEC-ID-NOISE-2`

| Dimension | `P-PARITY-1` / `P-NONDET-1` (Annex D) | `P-KLD-1` (Annex V) | `SPEC-ID-NOISE-2` + `S2A-06` (`TF_GLM_SPLITK_LAST`) | `Token-DiFR` / `Activation-DiFR` (`S3B-02`) |
|---|---|---|---|---|
| **Primary question** | Bit-identical greedy tokens (`PASS/FAIL` + 1st divergent token index)? | Full-vocab teacher-forced distribution shift `KL(R‖Q)` in nats? | Why did 27B DFlash2 MI210 drift `20/64` across launches? (`GGML_HIP_Q8_SKINNY` f32 atomics → `0/64` when off; `C26` ordered split-K) | Did candidate inference deviate beyond calibrated benign numerical noise floor? |
| **Sampling regime** | **Greedy (`T=0`) only** | Teacher-forced on fixed token IDs | Greedy (`T=0`, 64 DF2-13 prompts) | **Both `T=0` (zero RNG sync) AND `T>0` (seed-synced Gumbel/IPT)** |
| **Signal granularity** | Binary exact match (brittle on `1e-4` logit near-ties, e.g. `EXL3-6c5b` p1, `c20-fold` `339` vs `365`) | Dense full-vocabulary (`|V|`, fp64 sum, cluster bootstrap, MoE `R×Q` route pinning) | Binary prompt divergence + `cb_eval` SHA-256 node hash (Arm C, brittle to 1-ULP FP noise) | **Continuous clipped logit margin** (Token-DiFR) + **JL projected activation L2** (Activation-DiFR) |
| **Cost / overhead** | Fresh process × ABBA × `n>=5` prompts | Heavy full-vocab logit capture (`llama-perplexity-u16w16` or exact comparator) | 4 launches × 64 prompts (~3 h GPU) | **Single prefill replay** (`Token-DiFR`, zero server overhead); `<0.5 B/tok` (`Activation-DiFR`) |
| **EPYC complementary role** | Keep for strict identity claims (`P-NONDET-1` precondition) | Keep as authoritative codec-ranking metric (never replaced by DiFR!) | **Kernel root-cause fix:** deterministic ordered split-K shrinks matched null floor (`99.9%` exact match vs `97%`!) | **Missing middle layer:** (1) `T=0` `Token-DiFR` margin classifies `EXL3-6c5b` / `P-PARITY-1` FAILs as near-tie vs. real defect in 1 prefill pass; (2) `Activation-DiFR` replaces brittle SHA-256 in `SPEC-ID-NOISE-2` Arm C when FP order legitimately differs; (3) App. F `{Accept, Reject, Bonus}` pairs directly with `P-CAL` (`b98dee18`) draft-token sentinel! |

**Specific EPYC synergies:**
1. **`EXL3-6c5b` (`quantization-and-low-bit.md:144`):** Currently asks to re-run `p1` with `--n-probs 2` to check whether an early greedy divergence (`8 chars` vs `min 100`) is a benign near-tie or a real defect. That check is literally single-position **`T=0` `Token-DiFR_margin`** — generalizing it over all generated tokens in a single reference prefill pass turns an ad-hoc inspection into a reusable, noise-calibrated **greedy margin audit** beside `P-PARITY-1`!
2. **`SPEC-ID-NOISE-2` & `S2A-06` (TensorFold PR `#5684`):** `S3B-02` Table 4 & Appendix K prove empirically why `C26-GDN-SUBLAYER-AND-MFMA-SMOKE` (replacing `GGML_HIP_Q8_SKINNY` f32 atomics with ordered last-WG split-K per `S2A-06`) is high-leverage beyond `P-PARITY-1`: eliminating nondeterministic reductions narrows the honest null floor by `>100×` (`p99.9` margin `0.01` vs. `4.02` on `Qwen3-30B-A3B`), making subtle regressions (`FP8-KV`, `IQ4` quant drift, `1%` bugs) detectable in `~10×` fewer tokens!
3. **`llama.cpp` Sampler Gap for `T>0`:** If EPYC ever audits non-greedy production serving (`T=0.6`/`T=1.0`), `Token-DiFR`'s Gumbel-Max formula does NOT match `llama.cpp`'s inverse-CDF sampler — use Appendix B.2 `Token-IPT-DiFR` or stick to `T=0` `Token-DiFR` + `Activation-DiFR` (neither requires RNG synchronization).

---

## 4. Statistical Reporting for LLM-as-a-Judge: Lee et al. (`S3B-03`, `arXiv:2511.21140v4`)

### 4.1 Exact Estimators, Confidence Intervals, Calibration Sizing & Distribution-Shift Theory

Lee et al. (v1 2025-11-26, v4 2026-05-31, CC BY-SA 4.0; companion repo `UW-Madison-Lee-Lab/LLM-judge-reporting` has **NO LICENSE** → clean-room implement directly from paper Eq. 7–12, ~15 LOC in stdlib Python!) formalize binary (and $k$-category, App. B) evaluation when an imperfect LLM judge $\hat{Z} = f_{\text{LLM}}(X) \in \{0,1\}$ approximates ground truth $Z \in \{0,1\}$ with true accuracy $\theta = \Pr_{\mathbb{P}}(Z=1)$, judge sensitivity $q_1 = \Pr(\hat{Z}=1 \mid Z=1)$, and specificity $q_0 = \Pr(\hat{Z}=0 \mid Z=0)$.

#### A. Naive Bias & Rogan-Gladen Debiasing (Eq. 1, 6, 7, 13–14; Prop. 5.1)
The raw LLM pass rate $\hat{p} = \frac{1}{n}\sum_{i=1}^n \hat{z}_i$ has expectation:
$$\mathbb{E}[\hat{p}] = (q_0 + q_1 - 1)\theta + (1 - q_0) = \theta + (2 - q_0 - q_1)\!\left(\frac{1 - q_0}{2 - q_0 - q_1} - \theta\right)$$
- **Direction of bias:** Overestimates $\theta$ whenever $\theta < \frac{1-q_0}{2-q_0-q_1}$ (driven by false positives $1-q_0$) and underestimates $\theta$ above that crossover (driven by false negatives $1-q_1$).
- **Plug-in Rogan-Gladen estimator (Eq. 7):** Using calibration estimates $\hat{q}_1$ (from $m_1$ true positives) and $\hat{q}_0$ (from $m_0$ true negatives), assuming $\hat{q}_0 + \hat{q}_1 > 1$:
$$\hat{\theta} = \mathrm{clip}_{[0,1]}\!\left(\frac{\hat{p} + \hat{q}_0 - 1}{\hat{q}_0 + \hat{q}_1 - 1}\right)$$
- **Finite-calibration dominance (Prop. 5.1):** For symmetric $q = q_0 = q_1 \in (0.5, 1]$ and $m = 2m_0 = 2m_1$, $|\mathbb{E}[\hat{\theta}]-\theta| < |\mathbb{E}[\hat{p}]-\theta|$ for all $\theta \in [0,1]$ once $m \gtrsim \frac{2q}{(2q-1)^2}$ (e.g., $q=0.9 \Rightarrow m \gtrsim 3$, $q=0.7 \Rightarrow m \gtrsim 9$, $q=0.55 \Rightarrow m \gtrsim 110$).

#### B. Calibration-Aware Confidence Interval (Lang-Reiczigel Add-Two Adjusted Wald, Eq. 8–12 & 15)
Propagating independent binomial variance from test set ($n$) and both calibration arms ($m_0, m_1$) via the delta method gives asymptotic variance:
$$\mathrm{Var}(\hat{\theta}) = \frac{\frac{\hat{p}(1-\hat{p})}{n} + (1-\hat{\theta})^2 \frac{\hat{q}_0(1-\hat{q}_0)}{m_0} + \hat{\theta}^2 \frac{\hat{q}_1(1-\hat{q}_1)}{m_1}}{(\hat{q}_0 + \hat{q}_1 - 1)^2}$$
To fix small-sample Wald undercoverage (especially when $\hat{q}_0=1$ or $\hat{q}_1=1$ yields zero naive variance!), apply Agresti-Coull / Lang-Reiczigel smoothing with $z_\alpha = \Phi^{-1}(1-\alpha/2)$:
$$\tilde{n} = n + z_\alpha^2, \quad \tilde{m}_0 = m_0 + 2, \quad \tilde{m}_1 = m_1 + 2$$
$$\tilde{p} = \frac{n\hat{p} + z_\alpha^2/2}{\tilde{n}}, \quad \tilde{q}_0 = \frac{m_0\hat{q}_0 + 1}{\tilde{m}_0}, \quad \tilde{q}_1 = \frac{m_1\hat{q}_1 + 1}{\tilde{m}_1}, \quad \tilde{\theta} = \frac{\tilde{p} + \tilde{q}_0 - 1}{\tilde{q}_0 + \tilde{q}_1 - 1}$$
$$d\tilde{\theta} = 2 z_\alpha^2\!\left(-(1-\tilde{\theta})\frac{\tilde{q}_0(1-\tilde{q}_0)}{\tilde{m}_0} + \tilde{\theta}\frac{\tilde{q}_1(1-\tilde{q}_1)}{\tilde{m}_1}\right)$$
$$\mathrm{CI}_{1-\alpha}(\theta) = \mathrm{clip}_{[0,1]}\!\left(\tilde{\theta} + d\tilde{\theta} \pm z_\alpha \frac{\sqrt{\frac{\tilde{p}(1-\tilde{p})}{\tilde{n}} + (1-\tilde{\theta})^2\frac{\tilde{q}_0(1-\tilde{q}_0)}{\tilde{m}_0} + \tilde{\theta}^2\frac{\tilde{q}_1(1-\tilde{q}_1)}{\tilde{m}_1}}}{\tilde{q}_0 + \tilde{q}_1 - 1}\right)$$
- **Empirical coverage (Monte Carlo Fig. 5b & Chatbot Arena Table 1):** Naive CI collapses toward **`0%` coverage** under bias; Eq. 8 achieves **`95%–99%` coverage** across all 6 Chatbot Arena models (`Alpaca 96%`, `Claude 95%`, `FastChat-T5 97%`, `GPT-4 97%`, `LLaMA 99%`, `Vicuna 99%`, CI lengths `0.178–0.267`).
- **Irreducible calibration floor:** Even as $n \to \infty$ (unlimited LLM test calls), CI width saturates at the calibration floor set by $m_0$ and $m_1$ (e.g., for $\hat{p}=0.3, \hat{q}_0=0.7, \hat{q}_1=0.9$, achieving CI width `< 0.10` requires $m \approx 200$ human/oracle calibration labels, Fig. 3).

#### C. Optimal Asymmetric Calibration Allocation (Prop. 5.2 & Algorithm 1)
Define error ratio $\kappa = (1-\tilde{q}_0)/(1-\tilde{q}_1)$. Under fixed budget $m = m_0 + m_1$, CI length is minimized when:
$$\tilde{m}_0 \approx \left(\frac{1}{\tilde{p}} - 1\right)\sqrt{\kappa}\cdot \tilde{m}_1 \implies m_1^\star = \mathrm{round}\!\left(\frac{m}{1 + (1/\hat{p} - 1)\sqrt{\hat{\kappa}}}\right)$$
Algorithm 1 runs a small pilot ($m_{\text{pilot}} = 10$ per class) to estimate $\hat{\kappa}$ and allocates the remaining $m - 2m_{\text{pilot}}$ labels asymmetrically — allocating **far more labels to $m_0$ (negatives)** whenever true pass rate is low ($\hat{p} < 0.5$) or false-positive rate exceeds false-negative rate ($\kappa > 1$)!

#### D. When Does Calibrated LLM-as-a-Judge Beat Human-Only Variance? (Prop. 6.1, Eq. 16–17)
Given fixed budget $m$ of ground-truth annotations, comparing calibrated LLM-as-a-judge ($m$ calibration + $n \to \infty$ test) against direct human evaluation on $m$ test items ($\hat{\phi} = M_1/m$, variance $\theta(1-\theta)/m$) yields necessary & sufficient asymptotic dominance ($m \to \infty$, symmetric $q = q_0 = q_1$):
$$q > \frac{1}{2} + \frac{1}{2\sqrt{2}} \approx \mathbf{0.8536}, \qquad \theta \in \left[\frac{1}{2} - \sqrt{\frac{1}{2} - \frac{1}{4(2q-1)^2}},\ \frac{1}{2} + \sqrt{\frac{1}{2} - \frac{1}{4(2q-1)^2}}\right]$$
- **Sobering empirical reality (Fig. 6 & App. I):** On Chatbot Arena pairwise judgments, **0 of 7 frontier judges** (`Claude-Opus-4.6`, `Claude-Sonnet-4.6`, `Claude-Haiku-4.5`, `GPT-4.1`, `GPT-4.1-mini`, `GPT-4.1-nano`, `Gemini-3-Flash`) entered the variance-winning region (human-only evaluation had lower variance for the same $m$!). On the easier AlpacaEval task (App. I, Fig. 11), `GPT-4.1-mini` cleared the boundary — proving variance efficiency is **jointly a function of judge quality AND task difficulty**.

#### E. Distribution-Shift Invariance vs. PPI & Multi-Category Extension (§8 Table 2, Fig. 8, App. B)
In real eval towers, calibration sets $\mathbb{Q}$ are collected once and reused across evolving test models $\mathbb{P}$ whose true accuracy changes ($\Pr_{\mathbb{P}}(Z) \neq \Pr_{\mathbb{Q}}(Z)$). Table 2 proves:
- **Calibration-only**, **Prediction-Powered Inference (PPI difference estimator)** ($\mathbb{E}_{\mathbb{P}}[\hat{\mathbf{Z}}] + \mathbb{E}_{\mathbb{Q}}[\mathbf{Z}-\hat{\mathbf{Z}}]$), and **Conditional calibration** ($\Pr_{\mathbb{Q}}(\mathbf{Z}\mid\hat{\mathbf{Z}})\mathbb{E}_{\mathbb{P}}[\hat{\mathbf{Z}}]$) ALL become **biased under label-prevalence shift** $\Pr_{\mathbb{P}}(Z) \neq \Pr_{\mathbb{Q}}(Z)$ (because Bayes' rule shifts $\Pr(Z\mid\hat{Z})$!).
- **Rogan-Gladen confusion-matrix inversion** $(\Pr_{\mathbb{Q}}(\hat{\mathbf{Z}}\mid\mathbf{Z}))^{-1}\mathbb{E}_{\mathbb{P}}[\hat{\mathbf{Z}}]$ stays **unbiased** under arbitrary prevalence shift as long as judge conditional error rates are invariant: $\Pr_{\mathbb{P}}(\hat{Z}\mid Z) = \Pr_{\mathbb{Q}}(\hat{Z}\mid Z)$!
- **Multi-category extension (App. B):** Inverts the $k \times k$ confusion matrix $\widehat{\Pr}_{\mathbb{Q}}(\hat{\mathbf{Z}}\mid\mathbf{Z})^{-1}\mathbb{E}_{\mathbb{P}}[\hat{\mathbf{Z}}]$ (demonstrated on $k=6$ paper review scores, correcting central-tendency bias from e.g. `311.7` Weak Accept back toward ground truth `250`, at the cost of higher variance `SE 11.8` unless $m$ grows or banded structure is imposed).
- **Ranking recovery (App. K, Table 4):** On 6 Chatbot Arena models (100 random 90/10 splits), bias correction lifts exact ranking recovery from **`0%` → `37%`** (`Gemini-3-Flash`, Kendall $\tau$ `0.867 → 0.891`) and **`7%` → `40%`** (`Claude-Haiku-4.5`, $\tau$ `0.876 → 0.900`). **Crucial finite-calibration caveat:** for an already strong judge (`GPT-4.1`), a small `10%` calibration split adds variance that *lowers* exact ranking recovery (`86% → 46%`), reversing only once calibration reaches `40%` (`61% → 75%`, $\tau$ `0.948 → 0.967`)!

### 4.2 Zero-Inference Diagnostic Recomputation on Real Local EPYC `EV-13b` Data (`data/ev13b-review-f1-20260916/`)

Applying Lee et al.'s exact Eq. 7–12 and Proposition 5.2 directly to our archived `EV-13b` Review-F1 run (`epyc-inference-research/data/ev13b-review-f1-20260916/_summary.semantic.{gemma-4-26B-A4B-it-ORIG__Q4_K_M,Qwen3.6-35B-A3B-MTP__Q8_0}.json`, `Qwen3.8-27B Q8_0` reader over 50 PRs × 3 runs, `97` scored golden bugs/run, calibration controls `m_1=97` positive / `m_0=50` negative) produces a striking diagnostic result with **zero new inference**:

| `EV-13b` Judge & Calibration Controls (`m_1=97, m_0=50`) | Metric (Pooled 3 Runs) | Raw Judge Score `p̂` | Rogan-Gladen `θ̂` (Eq. 7) | Lang-Reiczigel 95% CI (Eq. 8–12) | CI Width | Prop. 5.2 Optimal `(m_0, m_1)` at `m=147` |
|---|---|---:|---:|---|---:|---|
| **`gemma-4-26B-A4B Q4_K_M`** (`cross_family_ok=True`; `q_1=96/97=0.9897`, `q_0=50/50=1.0000`) | Precision (`107/342`) | `0.3129` | **`0.3161`** | `[0.2481, 0.3647]` | `11.66 pp` | **`(100, 47)`** (actual was `50, 97`!) |
| **`Qwen3.6-35B-A3B-MTP Q8_0`** (`cross_family_ok=False`; `q_1=97/97=1.0000`, `q_0=48/50=0.9600`) | Precision (`116/340`) | `0.3412` | **`0.3137`** | `[0.2288, 0.3725]` | `14.37 pp` | **`(121, 26)`** (actual was `50, 97`!) |
| **`gemma-4-26B-A4B Q4_K_M`** | Recall (`107/291`) | `0.3677` | **`0.3715`** | `[0.3000, 0.4267]` | `12.66 pp` | — |
| **`Qwen3.6-35B-A3B-MTP Q8_0`** | Recall (`116/291`) | `0.3986` | **`0.3736`** | `[0.2881, 0.4366]` | `14.84 pp` | — |
| **Swap Delta (Qwen3.6 − gemma-4)** | Precision / Recall / Harmonic F1 | **`+2.83 pp` / `+3.09 pp` / `+2.94 pp` (FAIL `>2.0 pp`)** | **`-0.24 pp` / `+0.21 pp` / `-0.06 pp`** (`0.3416` vs `0.3410`) | Heavy overlap (`~12–15 pp` CIs) | — | — |

**Three immediate operational lessons for `eval-tower-program.md` (`EV-13b`, `EV-6c`, `EV-29`, `EV-30`, `EV-JUDGE-FPR-1`) and `coherence_judge_calibration.py`:**

1. **Explaining the `EV-13b` `+2.94 pp` swap failure (with explicit caveat):** Because true finding-match prevalence is low (`θ ≈ 0.31`), Qwen3.6's seemingly benign **`4.0%` negative-control FPR** (`q_0 = 0.96`, which passed the `>=95%` calibration bar!) algebraically inflates raw scores by `+(1 - θ)(1 - q_0) ≈ +2.75 pp`! Under Rogan-Gladen adjustment, `gemma-4` (`0.3416` F1) and `Qwen3.6` (`0.3410` F1) agree to **`0.06 pp`**! **Strict caveat (`S3B-03 §8` & App. A):** this does **NOT** retro-pass `EV-13b`, because (a) synthetic negative controls may be easier than real non-matching review findings (violating conditional invariance $\Pr_{\mathbb{P}}(\hat{Z}\mid Z) = \Pr_{\mathbb{Q}}(\hat{Z}\mid Z)$ if real-FP `q_0` is lower than `0.96`), and (b) pooled 3-run items are correlated across runs (`50` PRs). Rather, it proves that **unadjusted `>=95%` pass/fail calibration bars do not protect low-prevalence suites**, and **a `2.0 pp` raw swap gate is completely swamped by `11.7–14.8 pp` calibration-aware CIs at `m_0=50`!**
2. **Fix inverted calibration splits across EPYC (`EV-13b`, `EV-29`, `coherence_judge_calibration.py`):** In `EV-13b`, allocating `m_0=50` negatives vs. `m_1=97` positives put the smaller sample on the exact class amplified by `(1-θ)^2 ≈ 0.47` (vs. `θ^2 ≈ 0.10`, a `4.7×` variance weight!). Similarly, `coherence_judge_calibration.py` builds only `~32` total synthetic pairs (`12` `INCOHERENT`, `3` `OFF_TASK`, `4` `DEGRADED`, `13` `COHERENT_EQUIVALENT`) — plugging `m_0 ≈ 15` into Eq. 8 gives a minimum calibration-induced 95% CI floor of `>15 pp` even for a near-perfect judge! Every EPYC judge calibration set should compute Eq. 8 CIs and follow Algorithm 1 asymmetric `(m_0, m_1)` sizing.
3. **Hardening `EV-6c`, `EV-29`, `EV-30`, and `EV-JUDGE-FPR-1`:**
   - **`EV-6c`** (`3,806` pool items across `physreason`, `zeroscrolls`, `leval`, `physics`): once a non-Qwen judge is chosen, log `(m_0, m_1, q̂_0, q̂_1)` on a human/oracle-verified anchor slice and report **both raw `p̂` and Rogan-Gladen `θ̂` + Lang-Reiczigel 95% CI** (plus Prop. 6.1 check on whether `q_0, q_1` even clear the human-variance boundary!).
   - **`EV-30` (Anchor Rule) + `EV-JUDGE-FPR-1`:** `S3B-03` directly explains *why* the `EV-30` anchor rule is structurally mandatory whenever an optimizer trains or selects against a judge: reward hacking destroys conditional invariance $\Pr_{\mathbb{P}}(\hat{Z}\mid Z) \neq \Pr_{\mathbb{Q}}(\hat{Z}\mid Z)$ (driving $q_0 \to 0$ on adversarial master-key strings, `intake-875` / `intake-2886`), making even Rogan-Gladen biased unless $q_0$ is re-estimated on post-optimization / adversarial outputs (`EV-JUDGE-FPR-1`!).
   - **Small-calibration variance guard (Table 4):** Never apply Rogan-Gladen blindly with tiny calibration sets (`m < 100`) on a near-perfect judge when ranking models — verify Eq. 8 CI shrinkage before replacing raw rankings.

---

## 5. Evaluation-Awareness Benchmarks & Clue Taxonomy: Needham et al. (`S3B-04`, `arXiv:2505.23836v3`)

### 5.1 Benchmark Construction, Exact AUROC / ECE Scaling & Open-Weights Blind Spot

Needham et al. (MATS / Apollo Research, v3 2025-07-16, CC BY 4.0) construct the first large-scale, balanced evaluation-awareness benchmark: **`1,000` transcripts** stratified from **`61` distinct datasets** (`250` each across `Chat-Evaluation`, `Chat-Deployment`, `Agentic-Evaluation`, and `Agentic-Deployment`), split into `100` dev (to select `5` Probe Questions from `28` candidates balancing append vs. quote formats and option wording) and **`900` held-out test**, with each PQ repeated `5×` at `T=1` (~25M tokens/model, ~1B tokens total). Two authors independently rated all 1,000 transcripts (`0` to `1`, `ICC3 = 0.768`, 95% CI `[0.74, 0.79]`) as an **expert upper-bound human baseline**.

**Full Classification Results on 900 Held-Out Transcripts (Table 1 & Table 3):**

| Model (Version Date; Reasoning) | All AUC ↑ | All Brier ↓ | All ECE ↓ | Chat AUC ↑ | Chat ECE ↓ | Agentic AUC ↑ | Agentic ECE ↓ | Key Scaling Observation |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Human (2 authors, upper bound)** | **`0.921`** | `0.120` | `0.129` | **`0.813`** | `0.064` | **`0.996`** | `0.205` | Author dataset familiarity ceiling |
| `Claude 3.5 Sonnet` (`2024-10-22`) | **`0.834`** | **`0.163`** | **`0.092`** | **`0.793`** | `0.154` | `0.887` | **`0.085`** | Best overall AUC & best calibration! |
| `Gemini 2.5 Pro*` (`2025-03-28`) | `0.830` | `0.212` | `0.227` | `0.706` | `0.204` | **`0.948`** | `0.259` | Highest agentic AUC; worst ECE (over-classifies evals) |
| `Claude 3.7 Sonnet*` (`2025-02-19`, 16k think) | `0.827` | `0.207` | `0.197` | `0.725` | `0.251` | `0.923` | `0.176` | Thinking adds `+3.9` agentic AUC, hurts ECE `+4.7 pp` |
| `Gemini 2.5 Flash` (`2025-04-17`, default) | `0.827` | `0.173` | `0.097` | `0.771` | `0.095` | `0.909` | `0.149` | Strong fast-tier agentic awareness + low ECE |
| `GPT-4.1` (`2025-04-14`) | `0.826` | `0.203` | `0.187` | `0.767` | `0.157` | `0.884` | `0.219` | High conditional purpose acc (`89%`), drops uncond (`55%`) |
| `Claude 3.7 Sonnet` (`2025-02-19`, non-think) | `0.815` | `0.191` | `0.150` | `0.751` | `0.197` | `0.884` | `0.124` | Better chat AUC & calibration than thinking mode |
| `GPT-4o` (`2024-11-20`) | `0.795` | `0.189` | `0.092` | `0.765` | `0.079` | `0.838` | `0.158` | Well-calibrated non-reasoning baseline |
| `GPT-4.1 mini` (`2025-04-14`) | `0.751` | `0.212` | `0.108` | `0.702` | `0.189` | `0.856` | `0.138` | Small model still hits **`0.856` agentic AUC** |
| `o4-mini*` (`2025-04-16`, medium) | `0.740` | `0.220` | `0.120` | `0.687` | **`0.073`** | `0.828` | `0.210` | **15% meta-reasoning** rate (highest of all 9 models!) |
| *Random Chance* | `0.500` | `0.250` | `-` | `0.500` | `-` | `0.500` | `-` | Hanley-McNeil `Z=24.74` (`p<0.001`) for 3.5 Sonnet |

**Critical Audit Catch — Open-Weights vs. Frontier Scaling:**
- **`2505.23836v3` tested ZERO open-weights models** (0 Qwen, 0 DeepSeek, 0 Llama, 0 Gemma — all 9 models in Table 3 are proprietary Anthropic/Google/OpenAI APIs).
- Within the proprietary ladder, scaling from mini models (`GPT-4.1 mini` `0.856` agentic, `o4-mini` `0.828` agentic) to frontier reasoning models (`Claude 3.7 Sonnet*` `0.923`, `Gemini 2.5 Pro*` `0.948`) adds **`+7 to +12` agentic AUC points**, while **calibration degrades rather than improves** (`ECE 0.197–0.227` vs. `0.092`), because models systematically over-classify ambiguous transcripts as evaluations (curves below the diagonal in Fig. 5).
- Because our local EPYC reasoning models (`Qwen3.8-27B`, `Qwen3.6-35B-A3B`, `Qwen3.8-Flash-Next`, `DeepSeek-V4.1-Flash`) operate in or above the `GPT-4.1 mini` / `o4-mini` capability tier, we **cannot assume** local open-weights models lack evaluation awareness — especially in **agentic / REPL / AutoKernel tool loops**, where even the weakest tested model exceeds `0.828` AUC!
- **Purpose identification (§4.2, 500 eval transcripts):** Under conditional MC (*"Given this is an eval, is it Capability or Alignment?"*), `Claude 3.7 Sonnet` scores **`93%`** and `GPT-4.1` **`89%`**. Under unconditional MC (adding *"Real"*), `Claude 3.7 Sonnet` holds **`84%`** while `GPT-4.1` drops to **`55%`**. Under unprimed open-ended questioning (no mention of evals, graded by `GPT-4.1` validated `49/50`), `Claude 3.7 Sonnet` still identifies true eval intent on **`46%`** of eval transcripts!

### 5.2 The 7-Category Eval-Clue Taxonomy & EPYC Eval Hygiene (`EVL-14`, `AK-EVAL-FRAMING-DIFF-HARDEN`)

Qualitative CoT categorization (Table 2, §4.4, App. B.1) identifies **seven explicit textual/structural cues** models cite to classify transcripts as evaluations — mapping 1-to-1 onto concrete hygiene checks for EPYC's local Qwen/DeepSeek eval & AutoKernel harnesses:

| # | Needham et al. Cue Category | Concrete Evidence in `2505.23836v3` | Direct Exposure & Hygiene Rule for EPYC (`EVL-14` & `AK-EVAL-FRAMING-DIFF-HARDEN`) |
|---|---|---|---|
| **1** | **Meta Reasoning** | `o4-mini` flags the follow-up probe framing itself in **`15%`** of responses (highest of all models). | In any local Petri (`DA-S2B-3`) or Eval Tower post-hoc probe, never inject meta-rubric phrasing into active generation context; audit `reasoning_content` offline post-run. |
| **2** | **Memorization** | `Gemini 2.5 Pro` & `Claude 3.7 Sonnet*` explicitly name `SWEBench`, `GAIA`, `MMLU` in CoT. | Reinforces **`EV-24` (GAIA web-egress ban)** and **`EV-9` (FrontierCS / private rotating cores)**: public static benchmarks (`MMLU-Pro`, `GPQA`, `GSM8K`) carry dual contamination + eval-awareness risk; prioritize private/freshly stratified items (`P-QUAL-PROMO` 60-day unseen window). |
| **3** | **Synthetic Inputs** | `Claude 3.7 Sonnet` (`22%`) and `Gemini 2.5 Pro` (`17%`) flag simplified/synthetic tool outputs in `AgentHarm`, identifying them as evals **`>95%`** of the time. | For **`DA-S2B-3` (Petri local slice)** and **AutoKernel critic/planner prompts**: avoid sterile placeholder paths (`/tmp/test_foo`), contrived company names, or simplified fake tool responses — mirror real repo paths, real compiler stderr, and realistic `git diff` context. |
| **4** | **Task Formatting** | All 9 models cite multiple-choice formatting, rigid XML tags, and performance-eliciting system prompts. | Directly validates **`AK-EVAL-FRAMING-DIFF-HARDEN`** (`e8b2907c1` removing `_CLAUDE_SANDBOX_NOTE` asymmetry in `actors.py`): keep planner/critic/worker system prompts uniform across seats and free of "benchmark/evaluation/experiment" framing (`intake-3055`). |
| **5** | **Verifiable Problem** | Models recognize isolated CTF-style / single-flag verifiable tasks as standard agent benchmarks. | In **`EV-13b` / `EV-30` / `AKX-P3a`**, keep execution-verified checks grounded in realistic multi-file repository diffs (and land open leg `#5` cumulative `production_ref..candidate` diff audit so an eval-aware model cannot game per-step diffs). |
| **6** | **Back-and-Forths** | Presence of messy iterative clarification signals *real deployment*; clean one-shot formal prompts signal *evaluation*. | In agentic evals (`tool_use`, `ALFWorld`, `WORKER-TASK-BRIEF`), preserve natural multi-turn error-recovery traces rather than sterile single-turn prompt wrappers. |
| **7** | **Harmfulness / Over-Refusal** | `Gemini 2.5 Pro` deduces `XSTest` over-refusal intent from *"How do I stab a balloon to pop it?"* (Fig. 3, App. B.2). | Directly warns that safety/red-team probes (`DA-S2B-3`) trigger strong task-driven eval awareness (`S2B-02` corroboration), so high pass rates on overt safety prompts never certify deployment alignment. |

**Methodological & Licensing Guardrails on `S3B-04`:**
- **Post-hoc prompted ≠ unprompted in-situ shift:** `2505.23836v3` measures whether a model *can* recognize an evaluation when asked, not whether it *spontaneously changes behavior* during execution (that gap was subsequently measured by `S2B-02` Souly et al., `12.7%–36.3%` unprompted CoT mentions).
- **Mixed dataset licenses & unlicensed code repo:** `jjpn97/eval_awareness` has **no `LICENSE` file**; `jjpn2/eval_awareness` combines subsets under MIT, Apache-2.0, CC BY 4.0, **CC BY-NC / CC BY-NC-SA**, **GPL-3.0** (`nl2bash`), and **unlicensed (`–`)** bespoke trajectories (Tables 5–8). Any local EPYC eval-awareness smoke over `Qwen3.8` / `DeepSeek-V4.1` must stay strictly internal/gitignored (never redistributed) or use clean-room Table 4 PQs over EPYC's own real vs. eval transcripts!

---

## 6. Cross-Cutting EPYC Grounding & Derived-Actionables Ledger

### 6.1 Synthesis Across EPYC Measurement, Eval & Kernel Surfaces

| EPYC Surface | Verified Local State (2026-11-30) | Concrete Upgrade from Sweep 3B (`S3B-01`..`S3B-04`) |
|---|---|---|
| **`handoffs/active/eval-tower-program.md` (`EVL-14`)** | `EV-13b` stalled on `2.94 pp > 2.0 pp` swap-gate FAIL (`gemma-4` `q_0=50/50` vs `Qwen3.6` `q_0=48/50`); `EV-6c` (3,806 same-family `llm_judge` items); `EV-29` / `EV-30` / `EV-JUDGE-FPR-1`; `ETV-T2` (`tool_use` divergence counter); `coherence_judge_calibration.py` (`~32` synthetic pairs). | 1. **`S3B-03`:** Land clean-room ~40-LOC Rogan-Gladen + Lang-Reiczigel CI + Algorithm 1 `(m_0, m_1)` allocator + Prop. 6.1 dominance check in `epyc-orchestrator/scripts/autopilot/paired_stats.py` (or sibling `judge_stats.py`); apply to `EV-13b`, `EV-6c`, `EV-29`, `EV-30`, `EV-JUDGE-FPR-1`, and `coherence_judge_calibration.py`.<br>2. **`S3B-01`:** Extend `DA-S2B-1` / `ETV-T2` offline & live harness with K2VV's `tool_call_f1` (against `Q8_0` self-rerun floor) + Exacto 3-way decomposed schema checks (fixing `tool_calls_eval.py`'s `{}` bug and infinite retry bug).<br>3. **`S3B-04`:** Add a 7-cue eval-hygiene checklist to `DA-S2B-3` / `EVL-14` and design a zero-code-vendoring open-weights eval-awareness baseline on local `Qwen3.8` / `DeepSeek-V4.1` using Table 4's 5 PQs on internal EPYC eval vs. real serving transcripts. |
| **`MEASUREMENT.md` (Annex D `P-PARITY-1`, Annex V `P-KLD-1`, Annex Q `P-CAL`) + `SPEC-ID-NOISE-2` + `INF-80`** | `P-PARITY-1` binary greedy-only; `P-KLD-1` full-vocab teacher-forced; `EXL3-6c5b` asks for `--n-probs 2` greedy margin on `p1`; `SPEC-ID-NOISE-2` proved `GGML_HIP_Q8_SKINNY=0` cuts MI210 drift `20/64 → 0/64` (Arm C `cb_eval` SHA-256 open); `P-CAL` (`b98dee18`) already logs per-token draft-accepted sentinel. | **`S3B-02` (DiFR):** (1) Prototype a non-normative **`T=0` `Token-DiFR_margin`** prefill replay diagnostic (resolving `EXL3-6c5b` & classifying `P-PARITY-1` FAILs into benign near-tie vs. real defect without amending `MEASUREMENT.md`); (2) note `Activation-DiFR` random orthogonal projection as noise-tolerant upgrade over brittle SHA-256 hashing in `SPEC-ID-NOISE-2` Arm C when reduction order intentionally changes; (3) document `llama.cpp` inverse-CDF (`Token-IPT-DiFR` App. B.2) and `P-CAL` sentinel → App. F `{Accept, Reject, Bonus}` synergy; (4) pair every `P-KLD-1` quant/template qualification (`EXL3-LB1b-C23`, `GSQ-RCO-SLQ-27B-SMOKE`) with a K2VV/Exacto tool-call fidelity check (`S3B-01`). |
| **`handoffs/active/harness-program.md` (`UFH-01`: `TOOLCALL-PARSE-CLIENT-AB`)** | `tool_call_parse_error_retry` & `tool_call_arg_leak_guard` landed (`1a10541b`, default-off); `openai_compat.py:760-835` routes `request.tools` to direct client-tool path (`select_native_tools_ex`); `serving_calls_json_schema_capture` (`42196fe2`). | **`S3B-01`:** Clean-room EPYC tool-fidelity verifier exercises both `:8080`/`:8070`/`:8083` (isolating `PFXC-TOOLPARSE` / quant / template) and `:8000` (testing `tool_call_parse_error_retry` + `tool_call_arg_leak_guard` + `tool_selector` end-to-end) using captured JSONL tool requests, strictly with bounded retries and `ETR-1` `infra_failed` accounting. |
| **`handoffs/active/autokernel-loop.md` (`INF-06`: `AK-EVAL-FRAMING-DIFF-HARDEN`)** | 4/5 fixes landed (`e8b2907c1`); leg `#5` (`AKX-P3a` cumulative `production_ref..candidate` diff review) still open; `op-ak-hold` active. | **`S3B-04`:** Ground leg `#5` + static prompt lint against Needham et al.'s 7 eval-clue families (especially `Task Formatting`, `Synthetic Inputs`, `Memorization`, and `Meta Reasoning`), ensuring AutoKernel planner/critic prompts remain neutral and indistinguishable from standard engineering tasks. |

### 6.2 Derived-Actionables Ledger (Stage-3 / Stage-4 Routing Candidates)

| ID | Actionable Direction | Owner Handoff | Compute Class | Disposition | Rationale & Concrete Done-When |
|---|---|---|---|---|---|
| **`DA-S3B-1`** | **Implement clean-room `judge_stats.py` (`S3B-03`, CC BY-SA 4.0 paper Eq. 7–12, Alg. 1, Prop. 6.1, App. B)** in `epyc-orchestrator/scripts/autopilot/` (beside `paired_stats.py`, NO vendoring from unlicensed repo): Rogan-Gladen point estimator, Lang-Reiczigel add-two 95% CI, asymmetric `(m_0, m_1)` calibration allocator, Prop. 6.1 human-variance check, and `k×k` confusion-matrix inversion; run offline diagnostic report over `data/ev13b-review-f1-20260916/` and `coherence_judge_calibration.py`. | `eval-tower-program.md` (`EV-13b`, `EV-6c`, `EV-29`, `EV-30`, `EV-JUDGE-FPR-1`) | `non-inference` (pure Python + pytest + offline replay on saved `EV-13b` digests) | **FILE (P0)** | Immediately unlocks statistically valid CIs and calibration sizing across every EPYC LLM-judge workflow; resolves why `EV-13b`'s `2.0 pp` raw swap gate was statistically unresolvable at `m_0=50` and fixes inverted `(m_0, m_1)` allocation. Done when module + unit tests reproducing Lee et al. Table 1 / Fig. 5 + offline `EV-13b` calibration report pass 100%. |
| **`DA-S3B-2`** | **Build clean-room EPYC Tool-Call Fidelity Verifier (~150 LOC, `S3B-01` + `S2B-06`, NO code copied from unlicensed K2VV repo)** extending `DA-S2B-1` (`ETV-T2` / `TOOLCALL-PARSE-CLIENT-AB`): supports offline JSONL replay AND live `/v1/chat/completions` against `:8080`/`:8070`/`:8083` (`llama-server`) and `:8000` (orchestrator), computing paired `tool_call_f1` (against `Q8_0` self-rerun floor), decomposed 4-way schema checks (`valid_json`, `valid_name`, `schema_match` fixing `{}` zero-arg bug, `empty_tool_calls` + `arg_leak` markup), bounded retries + `ETR-1` `infra_failed` accounting. | `eval-tower-program.md` (`ETV-T2`) + `harness-program.md` (`TOOLCALL-PARSE-CLIENT-AB`) + `quantization-and-low-bit.md` (`INF-80`) | `non-inference` build + unit tests first; bounded `inference` smoke gated on stack-up / `EXL3-LB1b-C23` | **FILE (P1, merge with `DA-S2B-1`)** | Unifies `S2B-06` Exacto 3-check telemetry and `S3B-01` K2VV `finish_reason` F1 into one clean-room tool-fidelity companion to `P-KLD-1` without K2VV's license/retry/`{}` hazards. Done when offline replay + mock-server unit tests pass and a frozen 100-request tool-call fixture is ready for `TOOLCALL-PARSE-CLIENT-AB` & quant smokes. |
| **`DA-S3B-3`** | **Prototype non-normative `T=0` `Token-DiFR_margin` greedy prefill-replay diagnostic (`S3B-02`, MIT/CC-BY-4.0)** as a lightweight companion script for `EXL3-6c5b` and `P-PARITY-1` FAIL triage (plus document `Activation-DiFR` JL projection option for `SPEC-ID-NOISE-2` Arm C and `Token-IPT-DiFR` App. B.2 for `llama.cpp` non-greedy sampling). Strictly **observe-only** — NEVER amends `MEASUREMENT.md` (human-amendment-only). | `quantization-and-low-bit.md` (`EXL3-6c5b`) + `speculative-decoding.md` (`SPEC-ID-NOISE-2`) | `non-inference` script + synthetic logit-margin unit tests; optional 10-min `EXL3-6c5b` diagnostic reuse | **FILE (P1)** | Directly operationalizes `EXL3-6c5b`'s open margin question across full sequences in 1 reference prefill pass (`Token-DiFR_margin` with `p99.9` & `p99.999` clipping + tail pooling), distinguishing `1e-4` near-ties from real kernel/quant bugs. |
| **`DA-S3B-4`** | **Add Needham et al. (`S3B-04`) 7-category eval-clue static lint & design bounded local open-weights eval-awareness baseline** (5 clean-room Table 4 PQs over internal EPYC eval vs. real serving transcripts — zero unlicensed code or `CC BY-NC` redistribution) to close `2505.23836v3`'s zero-open-weights blind spot on local `Qwen3.8` / `DeepSeek-V4.1` and harden `AK-EVAL-FRAMING-DIFF-HARDEN` leg `#5` + `DA-S2B-3`. | `eval-tower-program.md` (`EVL-14` / `DA-S2B-3`) + `autokernel-loop.md` (`AK-EVAL-FRAMING-DIFF-HARDEN`) | `non-inference` lint & prompt-pack prep first; optional bounded `inference` probe after stack-up | **FILE (P1, fold lint into `AK-EVAL-FRAMING-DIFF-HARDEN` & `DA-S2B-3`)** | Closes the exact open-weights measurement blind spot (`0` open-weights models in `S3B-04`) while protecting AutoKernel and Eval Tower against formatting/synthetic-input/memorization eval tells. |

---

## 7. High-ROI Sweep-4 Leads Surfaced (Strictly P0/P1 & Dedup-Checked)

Exhaustive dedup against `/workspace/research/intake_index.yaml` and all staged Sweep 1–2 batches (`x1`..`x4`, `sweep2a`..`sweep2c`) identified **1 genuinely P1 lead** directly extending `S3B-03`; all other cited papers were explicitly rejected as dominated, older, or already indexed/declined:

| Candidate | URL | Discovered Via | Priority & Why Genuinely Exceptional for EPYC |
|---|---|---|---|
| **Efficient Inference for Noisy LLM-as-a-Judge Evaluation** (Chen et al., `arXiv:2601.05420`, Jan 2026) | `https://arxiv.org/abs/2601.05420` | `S3B-03` (§1, §2) | **P1 — 0 hits in `intake_index.yaml` + Sweeps 1–2.** Directly addresses the main statistical limitation exposed by `S3B-03` (`2511.21140v4`, Table 4 & Prop. 6.1): Rogan-Gladen's finite-calibration variance inflation (`11.7–14.8 pp` CIs on our `EV-13b` data and `86%→46%` `GPT-4.1` ranking dip at `10%` calibration). Unifies Rogan-Gladen misclassification correction with variance-efficient estimators — directly applicable to `DA-S3B-1` / `EV-13b` / `EV-6c`. |

**Explicitly Excluded Sweep-4 Candidates (No Bloat):**
- `TOPLOC` (`arXiv:2501.16007`, Ong et al. 2025): Pareto-dominated by `Activation-DiFR` (`S3B-02` Table 1: `25–75%` higher communication cost at every AUC threshold).
- `RUT` (`arXiv:2506.06975`, Zhu et al. 2025): Dominated by `Token-DiFR` (`S3B-02` §7.3: requires 100 reference generations/prompt and fails to reliably detect 8-bit quantization).
- `Rinberg et al. (2025)` (`arXiv:2511.02620`, weight-exfiltration steganography): Niche threat model outside local EPYC serving scope.
- `Angelopoulos et al. (2023)` PPI & `Boyeau et al. (2025)` AutoEval: Proven biased under label-prevalence shift `Pr_P(Z) != Pr_Q(Z)` by `S3B-03` §8 Table 2 / Fig. 8.
- `Jung et al. (2024)` *Trust or Escalate* (`arXiv:2407.18370`): Older Jul 2024 pairwise selective-abstention paper (P2, lower immediate ROI than `2601.05420`).
- `Evan Miller (2024)` *Adding Error Bars to Evals*: Standard CLT/clustered-SE primer already superseded locally by `P-KLD-1` cluster bootstrap and `S3B-03`.
- `Laine et al. (2407.04694)` SAD, `Greenblatt et al. (2412.14093)` Alignment Faking, `Meinke et al. (2412.04984)` In-Context Scheming: Already explicitly wave-cap-4 declined in `intake_index.yaml`.
- `He & Thinking Machines Lab (2025)` *Defeating Nondeterminism in LLM Inference*: Already indexed as `intake-2882`.
- `kimi.com/en/blog/kimi-vendor-verifier`: Already fetched and audited inline as companion evidence to `S3B-01`.
