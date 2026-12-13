# Phase 1 Live 4-Tier `production-consolidated-v13.1@b50185a54` (`b11518`) Baseline Receipt

- **Date:** 2026-12-13
- **Kernel:** `production-consolidated-v13.1` (`b50185a545b9a21511a828424ae4be5f69121d56`, `b11518`, `-DGGML_IQK_FLASH_ATTENTION=ON -DLLAMA_LLGUIDANCE=ON`)
- **Views:** `epyc-orchestrator@96b6b363`, `epyc-inference-research@870f4889c`
- **JSON receipt:** `epyc-inference-research@883325fa2` (`data/2026-12-13/PHASE1-V13P1-4TIER-BASELINE-20261213.json`)

## 1. Direct Tier Quality, Throughput & `llguidance` Strict JSON-Schema Baseline

| Tier | Endpoint | Math (`1610`) | Code `fib(n)` | `llguidance` strict JSON schema |
|---|---|---|---|---|
| GPU 0 PURE `Qwen4-35B-A3B-Q4_K_M` (1M ctx) | `:8070` | Exact (`131.4 t/s`, `0.15s`) | Clean (`146.6 t/s`, `0.39s`) | **PASS** (`135.1 t/s`, `0.49s`) |
| GPU 1 `Q38FN-125B-EXL3-3.05bpw + DFlash2-Q8_0` | `:8083` | Exact (`36.8 t/s`, `0.39s`) | Clean (`123.8 t/s`, `0.64s`) | **PASS** (`42.8 t/s`, `1.15s`) |
| CPU `DS41F 468B MXFP4 + Heretic LoRA (id=0)` | `:8074` | Exact (`14.7 t/s`, `2.18s`) | Clean (`15.0 t/s`, `2.98s`) | **PASS** (`15.0 t/s`, `2.67s`) |

## 2. Live `:8000` Multi-Tier Routing & Thermal Envelope

- **`:8000/health`:** `status="ok"`, `models_loaded=3` (`:8070`, `:8074`, `:8083` all green with WARM `:8086` down).
- **Live `:8000/chat` probes:**
  - `frontdoor` direct math: HTTP 200, `129.18 t/s`, `0.94s`, exact `1610`.
  - `architect_general` (`:8074` DS41F + Heretic LoRA): HTTP 200, `15.01 t/s`, `3.65s`.
  - `frontdoor` REPL Python: HTTP 200, `109.77 t/s`, `0.46s`, exact `1610`.
- **Post-load thermals:** GPU 0 HBM `37–39 C` (edge/junc `40 C`, VRAM `65.1/68.7 GB`); GPU 1 HBM `38–43 C` (edge `38 C`, junc `41 C`, VRAM `40.2/68.7 GB`); CPU `k10temp/Tctl=55.6 C`.

## 3. `SEC-EXEC-POST-d` & `SEC-EXEC-POST-e2` Live Proofs (Files & Counts Only)

- **Audit files:** `logs/tool_call_audit.jsonl` (7 calls, 0 unparseable), `logs/tool_audit_seen_hosts.txt` (created).
- **Counts:** `run_python_code=4` (`write_outside_root` analysed on 4/4, 0 writes outside allowed roots, 0 blind), `web_fetch=3` (`ok=2`, `refused=1`; `first_seen_host=True` count=2, repeat-host `first_seen_host=False` count=1).
- **`WEB_FETCH_GUARD` refusal:** 1 loopback IPv4 refusal (`127.0.0.0/8`); 2 public fetches succeeded.
- **Summary CLI:** `scripts/security/tool_audit_summary.py --log logs/tool_call_audit.jsonl` exited 0 and rendered all sections cleanly.

## 4. Actionable Phase 2 Pre-EvalTower Finding (`--reasoning off`)

- Default `/v1/chat/completions` without `chat_template_kwargs.enable_thinking=False` spent all `max_tokens` inside `reasoning_content` (`content=""`) on both `:8070` (`reasoning_len=229`) and `:8083` (`reasoning_len=241`), causing `:8000` `coder_escalation` streaming to hit 3 empty-content streams and open the `:8083` circuit breaker.
- **Recommendation before Phase 2 EvalTower:** Add `--reasoning off` on `:8070` and `:8083` (matching v12 & S1 `EIR@d9a124d21`) OR ensure `:8000` sends `chat_template_kwargs.enable_thinking=False` on `coder_escalation`/`worker_summarize`.
