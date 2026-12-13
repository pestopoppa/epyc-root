# Phase 2 Sprint B — `CM-COMPACT` 30-Pair Gate, Structured Verbatim-Anchor Consultation, Live Trace Capture & Flag Pruning Ledger (2026-12-13)

- **Kernel / Stack:** `production-consolidated-v13.1@b50185a545b9a21511a828424ae4be5f69121d56` (`b11518`, `-DGGML_IQK_FLASH_ATTENTION=ON -DLLAMA_LLGUIDANCE=ON`); live 4-tier stack (`:8070` Qwen4-35B-A3B Q4_K_M on ROCm0, `:8083` Q38FN-125B-EXL3 + DFlash2 on ROCm1, `:8074` DS41F 468B MXFP4 + Heretic Rank-1 LoRA on cool Nodes 2+3 48T, `:8000` Orchestrator API).
- **Orchestrator Commits (`epyc-orchestrator`):**
  - `96eeacf7`: `_read_session_file` `ToolOutput` unwrap + `COMPACT_TOOLS_SELECTED` file helpers + `src/proactive_delegation/compressed_consultation.py` (`162 passed`, `ruff` clean)
  - `420afe81`: `_list_dir` `list[str]` return under `stubs_enabled()` + `ToolRegistry.load_permissions_from_registry` default read-only code/file/data/math + `read_file` permission for `coder_escalation` / architect roles (`278 passed`, `ruff` clean)
  - `17ab5f94`: `RuntimeHooks.wrap_dispatch(..., wrap=False)` for `read_file` under `stubs_enabled()` (keeps pre-exec gate + canary/taint scanning active while returning raw text) + `orchestration.tools.system.read_file` dict unwrap (`94 passed`, `ruff` clean)
  - `507c7e49` & `225bc2f0`: Hardened `compressed_consultation.py` noise-line filtering, per-section render budgets, and `snake_case`/`UPPER_SNAKE`/`CamelCase` code-symbol anchor fallback (`7 passed`, `ruff` clean; `11/12` anchor retention even on empty `{}` LLM output)
- **Receipts (`epyc-inference-research`):**
  - `945797c04`: `data/2026-12-13/PHASE2-B-CM-COMPACT-30PAIR-20261213.json`
  - `177b2bbc1`: `data/2026-12-13/PHASE2-B-TRACE-CAPTURE-20261213.json`
  - `dc8a371b0`: `data/2026-12-13/PHASE2-B-STRUCTURED-CONSULT-12-20261213.json`

## 1. `CM-COMPACT` Step 2 — Full 30-Pair `CODEMODE-AB-V2` Live Paired A/B (**CLOSED `[x]` GO**)

Fixed 4 live production `C3` bugs discovered during real multi-file REPL runs (`read_file` `ToolOutput`/`system.py` unwrap, `_list_dir` `list[str]` under stubs, `coder_escalation` `read_file` permission lockout from `grant_compute_permissions`, and `RuntimeHooks` wrapping raw `read_file` JSON text in `<<<TOOL_OUTPUT>>>`).

| Slice | Pairs | HTTP 200 | Pass (`C3` vs `C3_compact`) | Wilson 95% CI (`C3_compact`) | Median `pt/turn` (`C3` → `C3_compact`) | Per-Turn Cut |
|---|---:|---:|---:|---|---:|---:|
| `frontdoor` (`:8070`, 35B) | 15 | `30/30` | `9/15` (`60.0%`) vs **`14/15` (`93.3%`)** | `[0.7018, 0.9881]` | `1666.0 → 1441.0` *(Turn 1: `676–740`)* | `-13.51%` *(Turn 1: `-56%`)* |
| `coder_escalation` (`:8083`, 125B) | 15 | `30/30` | `9/15` (`60.0%`) vs `4/15` (`26.7%`) | `[0.1090, 0.5195]` | `1666.0 → 726.0` | **`-56.42%`** |
| **Combined** | **30** | **`60/60`** | **`18/30` (`60.0%`) vs `18/30` (`60.0%`)** | **`[0.4232, 0.7541]`** | **`1666.0 → 733.5`** | **`-55.97%`** |

- **Verdict: `GO`** (closed `[x] CM-COMPACT` in `epyc-root@4b05e7b7c`): exact pass-rate parity (`18/30` vs `18/30`) with `-55.97%` per-turn prompt cut (>2.2× the 25% threshold) and `0` HTTP 500s.
- **Promotion recommendation:** **Role-scoped promotion — enable `codemode_prompt_compact` on `frontdoor` (`+33.3 pp`, `5` compact-only wins vs `0` base-only wins)**; keep `C3_baseline` on `coder_escalation` until `S-AGG` write-instruction compliance (emitting `file_write_safe` vs `FINAL(json)`) is tightened.

## 2. Structured Verbatim-Anchor Compressed Consultation (`N=12`, 4-Arm Paired Live A/B)

Evaluated `src/proactive_delegation/compressed_consultation.py` (`orch@225bc2f0`) on `12` unique ~10,004-token multi-file EPYC incident bundles (including both `cs43-2-champ-qwentts` + `GLIBC_2.42` and `numactl --membind=2,3` + `N0=18.95 GiB` that failed Sprint A.2 free-form compression).

| Arm (`N=12`, unique ~10k-tok context) | Accuracy | Wilson 95% CI | Median Downstream Prompt Tok | Median End-to-End Wall | Speedup vs Full `:8074` |
|---|---:|---|---:|---:|---:|
| **Full-context `:8074`** (`DS41F` 468B, native thinking) | **`12/12` (`100.0%`)** | `[0.7575, 1.0000]` | `10,003.5` | `60.16 s` | `1.00×` |
| **Structured `:8070 → :8074`** (unbounded thinking) | **`12/12` (`100.0%`)** | `[0.7575, 1.0000]` | **`336.0` (`-96.64%`)** | `61.13 s` | `0.98×` |
| **Structured `:8070 → :8074`** (`reasoning_budget_tokens=160`) | **`12/12` (`100.0%`)** | `[0.7575, 1.0000]` | **`336.0` (`-96.64%`)** | **`40.90 s`** | **`1.47×`** |
| **Structured `:8070 → :8083`** (`Q38FN-125B-EXL3` direct solve) | **`11/12` (`91.7%`)** | `[0.6461, 0.9851]` | **`336.0` (`-96.64%`)** | **`8.39 s`** | **`7.17×`** |

- **Key Findings:**
  1. **100% verbatim-anchor fidelity recovered (`12/12` vs `4/6` Sprint A.2 free-form)** while cutting downstream prompt tokens **`-96.64%`** (`10,003.5 → 336.0`) in `2.3–3.5s` on `:8070`.
  2. **Recommended Tier-2-First Cascade (`:8070` structured brief → `:8083` `Q38FN-125B` → escalate to `:8074` bounded-160 only if unresolved):** solves `11/12` (`91.7%`) on GPU `:8083` in **`8.39 s` (`7.17×` speedup)** and escalates only `1/12` to `:8074` (`40.9s`), yielding **`~11.1 s` expected cascade wall (`5.4×` speedup) at `12/12` (`100%`) accuracy**.
  3. **`DS41F` (`:8074`) serving quirk documented:** passing `enable_thinking=False` + `reasoning_budget_tokens=0` to `deepseek-v41-flash-epyc-v1.jinja` emits empty EOS (`content=""` in `0.15s`) on long contexts, whereas bounded `reasoning_budget_tokens=160` (native thinking ON) reliably hits `12/12` without unbounded 50s thinking decode.

## 3. Live Multi-Turn Trace Capture (`CF-AKV-0` & `RI-25`) & 205-Flag Pruning Ledger

- **Live Trace Capture (`EIR@177b2bbc1`):** Confirmed `trajectory_artifact.py:enabled()` requires `ORCHESTRATOR_TRAJECTORY_ARTIFACT_DIR` in addition to `ORCHESTRATOR_TRAJECTORY_ARTIFACT=1`. Captured **`133` live `trajectory_artifact` JSONLs (`74` multi-turn, `418` chronological events: `285` `turn` + `133` `final`, schema `epyc.orchestrator.trajectory_event.v1`)** spanning `frontdoor` (`:8070`), `coder_escalation` (`:8083`), and `architect_general` (`:8074`, including live `frontdoor → architect_general` escalation). Compacted archive: `/mnt/raid0/llm/tmp/sprint_b_trajectories_20261213.tar.gz` (`20,281 B`, SHA-256 `d85fba9038fcf1127ada5089b31b729fea4e205b8dd9345ff8d65aa13ac6a45b`).
- **Default-OFF Flag Pruning Ledger (`docs/reports/default-off-flag-pruning-ledger-20261213.md`):** Audited all **205** default-OFF flags (of 252 registered): **`PROMOTE: 41`** (39 already forced ON by `PRODUCTION_FEATURE_WAVE_OVERRIDES` + `thinking_budget_headroom`, `trajectory_artifact`, role-scoped `codemode_prompt_compact`), **`KEEP_OPT_IN: 147`**, **`DELETE: 17`** (zero-ref dead flags + host-dropped `cow_fork`).
