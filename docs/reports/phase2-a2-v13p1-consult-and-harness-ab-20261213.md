# Phase 2 Sprint A.2 — Live `v13.1@b50185a54` Consultation & Harness A/B Readout (2026-12-13)

- **Kernel / Stack:** `production-consolidated-v13.1@b50185a545b9a21511a828424ae4be5f69121d56` (`b11518`, `-DGGML_IQK_FLASH_ATTENTION=ON -DLLAMA_LLGUIDANCE=ON`); live 4-tier stack (`:8070` Qwen4-35B-A3B Q4_K_M on ROCm0, `:8083` Q38FN-125B-EXL3 + DFlash2 on ROCm1, `:8074` DS41F 468B MXFP4 + Heretic Rank-1 LoRA on cool Nodes 2+3 48T, `:8000` Orchestrator API).
- **Orchestrator SHA:** `epyc-orchestrator@2842f91f` (includes `budget==0 -> chat_template_kwargs["enable_thinking"] = False` polish; `150 passed`, `ruff` clean; live `:8000` reloaded with `ORCHESTRATOR_THINKING_BUDGET_HEADROOM=1` + `ORCHESTRATOR_TRAJECTORY_ARTIFACT=1`; `:8070`/`:8083`/`:8074` untouched).
- **Receipts (`epyc-inference-research@cdcfb0016`):**
  - `data/2026-12-13/PHASE2-A2-BENCH124-20261213.json`
  - `data/2026-12-13/PHASE2-A2-CM-COMPACT-20261213.json`

## 1. `budget == 0` Polish (`epyc-orchestrator@2842f91f`)

- When clamped `reasoning_budget_tokens == 0` and caller did not explicitly set `enable_thinking` (and `"enable_thinking" not in ctk` or headroom mode is active), `LlamaServerBackend` now sets `chat_template_kwargs["enable_thinking"] = False`.
- Live verification on `t2_arch_8074_math` (`:8000 -> :8074` DS41F with tight `max_tokens=256`): **HTTP 200**, exact answer `'23'` at **`44.65 t/s`**, `0` circuit-breaker trips.

## 2. Bench 1 — 3-Tier Compressed Consultation (`:8070` -> `:8074`, N=6)

| Metric | Full-Context `:8074` | Compressed (`:8070` brief -> `:8074`) | Delta |
|---|---:|---:|---:|
| DS41F prompt tokens (median) | `10,554` | `214` | **`-98.0%`** |
| End-to-end wall time (median) | `26.47 s` | `9.14 s` | **`2.90x` speedup** |
| Exact accuracy | `6 / 6` (`100%`) | `4 / 6` (`66.7%`) | `-2` misses |

- **Diagnostic lesson:** Both misses dropped exact identifiers (`cs43-2-champ-qwentts`, `numactl` flag) under aggressive `<=80`-word free-form distillation. Next iteration (Sprint B) must enforce a **verbatim-identifiers / fault-lines preservation schema** in the `:8070` distillation prompt before routing compressed consultation to `:8074`.

## 3. Bench 2 — `HIL-LB1a` Live Unconstrained JSON Readout (Verdict: **GO**)

- **Arms / Workload:** Live `:8000 -> :8070` (`Qwen4-35B-A3B-Q4_K_M`, hardened `_detect_streaming_repetition` from `epyc-orchestrator@b5a14ecd` + `2842f91f`), `n = 12` unconstrained 12–24-item structured JSON arrays (no GBNF/grammar constraint).
- **Measured Result:** **`12 / 12` valid JSON (`100.0%`, Wilson 95% CI `[0.7575, 1.0000]`)**, **`0` false guard cuts**, decode throughput **`140.3–145.6 t/s`**.
- **Verdict:** **GO** — closes `HIL-LB1a`. The hardened JSON-aware streaming repetition guard eliminates false mid-JSON cuts on live production traffic without needing a separate Locals-profile flag.

## 4. Bench 4 — `PREFIX-GROUP-POLICY` Live Concurrent Sibling A/B (Verdict: **DROP** on Single-Server `-np 4`)

- **Arms / Workload:** Live `:8070` (`-np 4`), `n = 4` waves × `8` concurrent requests per arm (`ungrouped` interleaved prefixes vs `grouped` prefix batches).
- **Measured Result:**
  - Cold Wave 0 favored grouped (`2.91 s` vs `5.17 s`).
  - **Steady-state Waves 1–3 favored ungrouped:** median wall **`2.146 s`** (`18,464` cache tok/wave steady-state, `16,416.8` overall mean) vs grouped **`3.091 s`** (`16,475` cache tok/wave).
- **Root Cause & Verdict:** On single-server `-np 4`, `llama-server` LCP slot affinity naturally keeps both prefixes warm across slots when interleaved, whereas batch-grouping forces eviction of the alternate prefix every wave. **Verdict: DROP** — closes `PREFIX-GROUP-POLICY` and keeps `dispatch_prefix_grouping` default-OFF on single-server `-np 4` (revisit only if multi-server routing scales beyond 1 server per tier).

## 5. Bench 3 — `CM-COMPACT` Step 2 Live Paired A/B (`C3` vs `C3_compact`, Verdict: **PARTIAL**)

- **Arms / Workload:** True `C3` (`ORCHESTRATOR_CODEMODE_PROMPT=v2`, `ORCHESTRATOR_CODEMODE_STUBS=1`, `ORCHESTRATOR_REPL_TURN_MEMORY=4`, `ORCHESTRATOR_STRUCTURED_READ_ONLY=1`, `task_root` active) vs `C3_compact` (`+ ORCHESTRATOR_CODEMODE_PROMPT_COMPACT=1`), `n = 16` live pairs (`8` `frontdoor` on `:8070` 35B + `8` `coder_escalation` on `:8083` 125B).
- **Measured Result:**

| Slice | Pairs | Pass (Base vs Compact) | Median Prompt Tok/Turn | Per-Turn Cut | Total Prompt Cut | Median Wall (Base vs Compact) |
|---|---:|---:|---:|---:|---:|---:|
| `frontdoor` (`:8070`) | 8 | `6/8` vs `6/8` | `1545.0 -> 594.0` | **`-61.55%`** | `-61.21%` | `1.022s -> 1.210s` |
| `coder_escalation` (`:8083`) | 8 | `7/8` vs `6/8` | `1536.0 -> 585.0` | **`-61.91%`** | `-66.78%` | `2.687s -> 2.503s` |
| **All** | **16** | **`13/16` vs `12/16`** | **`1540.0 -> 589.0`** | **`-61.75%`** | **`-65.19%`** | **`2.429s -> 2.139s` (`-11.9%`)** |

- **Findings & Disposition:**
  1. Per-turn prompt-token reduction (**`-61.75%`**) and total prompt reduction (**`-65.19%`**) massively exceed the `>= 25%` stopping target.
  2. `frontdoor` achieved equal success (`6/8` vs `6/8`), while `coder_escalation` had 1 regression (`cm_05_read_json`: passed turn 5 at `13,402` pt under `C3_baseline` vs failed turn 3 at `4,008` pt under `C3_compact` because the compact prompt omitted concise workspace file-I/O stub guidance).
  3. Additionally, both arms hit HTTP 500 on workspace-file tasks under `C3` + `ORCHESTRATOR_STRUCTURED_READ_ONLY=1` (`cm_05_read_json` on frontdoor; `cm_06_items_sum` on both roles) — a real `C3` structured-read-only defect to fix in Sprint B.
  4. **Verdict: `PARTIAL` — keep `[ ] CM-COMPACT` OPEN** pending (a) restoring concise workspace file-I/O stub guidance in `C3_compact`, (b) fixing the `C3` structured-read-only HTTP 500, and (c) re-running the full `30`-pair `CODEMODE-AB-V2` gate.

## 6. Post-Run Health & Thermals

- `:8000/health` restored to production defaults (`ORCHESTRATOR_THINKING_BUDGET_HEADROOM=1`, `ORCHESTRATOR_TRAJECTORY_ARTIFACT=1`): `status="ok"`, `models_loaded=3`, `degraded_reasons=None`.
- Post-load thermals: GPU 0 HBM `36–39 C` (junction `39 C`), GPU 1 HBM `59–62 C` (junction `61 C`), CPU `k10temp/Tctl = 46.8 C`.
