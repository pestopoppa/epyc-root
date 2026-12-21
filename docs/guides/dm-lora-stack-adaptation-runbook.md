# DM LoRA / Gates / AutoPilot Baseline — Stack Adaptation Runbook

> **On-demand reference — NOT a mandatory pre-read or hook.**

Scope: adapting the Decision-Model (DM) multitask LoRA (`:8198` `KnowLine-4B-Gen5.5`), the calibrated pre-sampler transition gates, and AutoPilot `staged-multitier-v1` baselines when **(A)** weights swap in an existing role, **(B)** hardware shifts, or **(C)** a new model role is added.

- Live adapter: `/mnt/raid0/llm/models/lora/KnowLine-4B-Gen5.5-dm-multitask-r8-f16.gguf` (`llama-server :8198 --lora <path>`)
- Training/extract repo (`epyc-inference-research`): `scripts/colab_prep/{extract_dm_transition_trajectories.py,colab_dm_transition_lora.py,eval_dm_transition_lora_ab.py,colab_public_api.py}`
- Orchestrator repo (`epyc-orchestrator`): `src/typed_decisions/{predispatch_classifier.py,transition_gates.py}`, `src/api/routes/chat_pipeline/direct_stage.py`, `scripts/autopilot/{ratify_multitier_from_journal.py,species/numeric_swarm.py}`

## 1. Quick Decision Matrix

| Scenario | Code changes | Data / retrain | Effort |
|---|---|---|---|
| **A. Existing-role weight swap** *(e.g. Qwen4 -> Qwen4.5, DS41F -> DS4.5)* | `0` | Day 1: none (transfer). Peak: ~1–2k new traces, 1 Colab L4 retrain | Day 1 free; full refresh ~16 CU (~40m Colab) |
| **B. Hardware shift** *(e.g. 2nd MI210 moving architect CPU -> GPU)* | `0` | None | Minutes (env/Optuna retune) |
| **C. New model role** *(e.g. math/long-context/fast-worker specialist)* | `3` seams | ~300–500 shadow/rule bootstrap traces, then Playbook A | ~1 day + Playbook A |

## 2. Playbook A — Existing-Role Model Swap (~16 CU Colab L4, 0 Code Changes)

### Day 1: Zero-retrain transfer
Keep the `:8198` adapter. `post_frontdoor` / `post_specialist` verification ("does this candidate answer look wrong?") transfers across weight swaps with the same role topology; AutoPilot automatically re-tunes `dm.lora_temperature` and gate thresholds from live trials.

### Full peak lift (once ~1–2k traces accumulate on the new weights)
1. **Extract** deduplicated, leakage-free trajectories (strictly hold out Tier 3; join on `normalized_answer_hash`):
   ```bash
   cd /mnt/raid0/llm/epyc-inference-research && nice -n 19 taskset -c 20-23 python3 \
     scripts/colab_prep/extract_dm_transition_trajectories.py \
     --holdout-tier 3 --out-dir /mnt/raid0/llm/tmp/dm_lora_dataset_v2
   ```
   *(Verify `--help` for exact journal/progress path flags; grep output to confirm zero benchmark/suite names.)*
2. **Train** rank-8 multitask LoRA on autonomous Colab L4 (`scripts/colab_prep/colab_dm_transition_lora.py` via `scripts/colab_prep/colab_public_api.py`, ~16 CU):
   - Keep `native_knowline` 1-token completion format (`header=False` byte-aligned with `predispatch_classifier.py`).
   - Fit scalar temperature `T*` on `val` split only (never touch Tier 3).
3. **Export + parity gate**: convert BF16 LoRA to F16 GGUF (`convert_lora_to_gguf.py`), then verify **`16/16` (`100%`)** exact decision parity between Colab BF16 and local `llama-server --lora` (`eval_dm_transition_lora_ab.py`).
4. **Hot-swap `:8198`**: restart only `:8198` with `--lora /mnt/raid0/llm/models/lora/<new>.gguf` (keep prior `.gguf` on disk for instant rollback), confirm `curl -sf http://127.0.0.1:8198/health` and ~31 ms p50 probe latency.
5. **Ratify fresh incumbent baseline** (after 1 clean T1/T2/T3 baseline pass on the new stack, while AutoPilot is paused):
   ```bash
   cd /mnt/raid0/llm/tmp/autopilot-e23-runtime && HIP_VISIBLE_DEVICES=-1 PYTHONPATH=".:scripts/autopilot" \
     nice -n 19 taskset -c 20-23 /mnt/raid0/llm/epyc-orchestrator/.venv/bin/python3 \
     scripts/autopilot/ratify_multitier_from_journal.py \
     --operator-ratified-by "<operator>" --reason "<model swap ratification>" \
     --t1-trial <T1> --t2-trial <T2> --t3-trial <T3> --tag <YYYYMMDD_tag> --refresh-production-best
   ```

## 3. Playbook B — Hardware Shift (0 Code Changes, 0 Retrain)

The LoRA is hardware-agnostic; only the latency/cost surface shifts. All key knobs are already AutoPilot-distilled on `numeric_swarm.py` + `config_applicator.py`:

| Env Knob (`numeric_swarm` surface) | Current Default | How to Move on Faster Architect / 2nd GPU |
|---|---|---|
| `ORCHESTRATOR_DM_POST_FRONTDOOR_ARCH_THRESHOLD` (`dm.post_frontdoor_arch_threshold`) | `0.99` | Lower (`0.75–0.88`) so high-uncertainty frontdoor misses can hit fast GPU architect directly |
| `ORCHESTRATOR_DM_POST_SPECIALIST_MAX_BUSY` (`dm.post_specialist_max_busy`) | `3` (+1 at `p>=0.88`) | Raise (`4–5`) as architect slot throughput increases |
| `ORCHESTRATOR_DM_LORA_TEMPERATURE` (`dm.lora_temperature`) | `2.12` | Let Optuna retune `[1.0, 4.0]` |
| `ORCHESTRATOR_CODER_REPL_TURN_TOKEN_CAP` (`repl.coder_turn_token_cap`) | `2560` | Tune `[1024, 4096]` vs GPU decode speed |
| `ORCHESTRATOR_DS41F_{CONCISE,DEEP}_BUDGET_TOKENS` (`delegation.ds41f_*`) | `1024` / `1792` | Raise if architect moves to fast GPU; keep tight on CPU |

## 4. Playbook C — Adding a Brand-New Model Role (~1 Day, 3 Seams)

1. **Escalation ladder** (`src/api/routes/chat_pipeline/direct_stage.py`): add the role rung (or migrate to a registry-driven ladder per `KVU-24` in `model_registry.yaml` so future additions are YAML-only).
2. **1-token DM label space** (`src/typed_decisions/predispatch_classifier.py`, `src/typed_decisions/transition_gates.py`): add choice token `D`/`E` to `route_tier` (still **1 forward pass / ~31 ms** via pre-sampler `n_probs=16`!) and keep post-answer gates binary (`accept` vs `escalate to next rung`) or add a 1-token target picker.
3. **Cold-start bootstrap**: collect ~300–500 trajectories with the new role active via rule/shadow routing (`1–2` T2 runs), then run **Playbook A** to absorb the role natively into the multitask LoRA.

## 5. Verification Gates & Rollback

- [ ] Zero benchmark/suite names in prompts, training data, or `src/`/`scripts/`.
- [ ] `16/16` (`100%`) BF16-vs-GGUF parity on `:8198 --lora`; Tier 3 strictly held out from train/val/`T*`.
- [ ] `:8074` strict `cache_n == 0` verified; zero `instrument drift` alarms on AutoPilot startup (`ready=True`).
- [ ] **Rollback:** restart `:8198` with the prior `.gguf` and restore the prior `artifacts/operator/multitier_incumbent_*.json` bundle. Both gates fail open cleanly (`ORCHESTRATOR_DM_LORA_ENABLED=0` reverts to rule/embedding routing without breaking serving).
