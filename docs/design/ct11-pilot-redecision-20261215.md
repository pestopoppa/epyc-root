# CT-11 Re-Decision — Chat-Template Pilot Adoption Disposition (2026-12-15)

- **Date:** 2026-12-15
- **Decider:** S3 (`antigravity-s3-orch`, owner of `CT-11`, `non_goals: no template change in this box`)
- **Handoff:** `handoffs/active/harness-program.md` (`CT-11`, follow-up to `CT-9` 2026-08-23 HOLD)
- **Trigger Evidence (Real Non-Calibration Autopilot Traffic):**
  - Live `v13.1` / `v13.1.1` E23 AutoPilot Waves 1–17 (`T1530–T1618`, `2026-12-13` to `2026-12-15`) plus `844` persisted live REPL trajectories (`/mnt/raid0/llm/tmp/sprint_c_trajectories`, `1,158` turn events, `0` bad lines):
    - `frontdoor`: `859` turns (`827` ok/final, `96.3%`)
    - `coder_escalation`: `261` turns (`244` ok/final, `93.5%`)
    - `architect_general`: `31` turns (`26` ok/final, `83.9%`)
    - `ingest_long_context`: `5` turns; `worker_general`: `2` turns
  - Receipt anchor: `epyc-inference-research@3a2c321f0` (`data/2026-12-15/TOC-SUPERSEDE-REPL-LOG-AND-CF-AKV-0-LIVE-E23-20261215.json`).

## Live Serving Audit (`2026-12-15` Process Command Lines)

| Role | Live Port & PID | Active Model (`v13.1`/`v13.1.1`) | Live `--chat-template-file` | Disposition |
|---|---|---|---|---|
| `frontdoor` (+ `worker_*`) | `:8070` (`PID 1577138`) | `Qwen4-35B-A3B-Q4_K_M` | **None** (native embedded `--jinja`) | **SUPERSEDED / DROP CT-9 pilot** — keep native `--jinja` |
| `coder_escalation` / `architect_critic` | `:8083` (`PID 1577347`) | `Qwen3.8-Flash-Next-EXL3-3.05bpw + DFlash2` | **None** (native embedded `--jinja`; `1443ea9ab4...jinja` at `model_registry.yaml:7742` is legacy `qwen38_27b_q8_local` metadata, not passed to `:8083`) | **SUPERSEDED / DROP CT-9 pilot** — keep native `--jinja` |
| `architect_general` | `:8074` (`PID 1774741`) | `DeepSeek-V4.1-Flash-1214 AD-MXFP4 + Uncensored LoRA` | `/mnt/raid0/llm/models/chat-templates/deepseek-v41-flash-epyc-v1.jinja` | **SUPERSEDED BY FAMILY TEMPLATE** — keep `deepseek-v41-flash-epyc-v1.jinja` (`T1614 q=1.800`, `T1618 q=1.776`, 0 template errors) |

## CT-11 Re-Decision Verdict

- **Fleet-wide `epyc-qwen3x-v1` (`1443ea9ab4bb...jinja`) extension:** **DROP / RETIRED.** The August 2026 `CT-9` custom Qwen3.x template pilot targeted retired `Qwen3.6-35B-A3B` / `Qwen3.8-27B` slots. Every production slot in `v13.1`/`v13.1.1` has moved to newer model families running either native embedded `--jinja` (`:8070`, `:8083`) or the DeepSeek-specific `deepseek-v41-flash-epyc-v1.jinja` (`:8074`).
- **No template change performed** (consistent with `CT-11` brief `non_goals`). Follow-up registry cleanup of the stale `qwen38_27b_q8_local` `chat_template_file` entry at `orchestration/model_registry.yaml:7742` is non-blocking hygiene and does not affect live serving.
