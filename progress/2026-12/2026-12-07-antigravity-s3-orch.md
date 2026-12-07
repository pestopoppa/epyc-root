# Progress Log — 2026-12-07 S3 Orchestration & Harnessing

## `HARNESS-ADAPTER-PILOT-PREFLIGHT-1` — **DONE (`GO`)**
- **Receipt:** `epyc-inference-research@5f54b1fc8` (`data/c26-campaign-20261206/HARNESS-ADAPTER-PILOT-PREFLIGHT-1.json`); runner `epyc-inference-research@bb21fc82c` (`13/13` pytest, `0` ruff; fixed `post_sampling_probs=False` raw-logprob capture, `/health` URL normalization, and fail-closed all-zero logprob guard).
- **Direct Peer Coordination:**
  - S2 (`3b463a5a`) granted `CPU_48T` on Nodes 2+3 (`48-95`, port `18495`, immutable Wave 39 `6b4842a71` snapshot) for `time-swap` (`3` trials `restart_lora`: `convert=2.51s`, `restart=3.13s`, **`total=5.64s`**, `all_healthy=true`); returned `CPU_48T RELEASED` (`0` PIDs).
  - S1 (`1ac1c2e2`) granted `MI210` (`HIP_VISIBLE_DEVICES=0`) in isolated `/dev/shm/s3-rocm62-preflight-venv` (`torch 2.5.1+rocm6.2`, `peft 0.22.0`, `bfloat16`, no FP8) for 14-second `gpu-rescore`; returned `MI210 RELEASED` (`0` KFD PIDs) in `<35s`.
- **Measured CPU-vs-MI210 `|dlogp|` Drift (`23/23` exact-token-match prompts, `736` tokens, complete denominator):** `mean=0.0276`, `p50=0.0158`, `p95=0.0885`, `p99=0.1429`, `max=0.2606` nats (`load_success_cpu=true`, `load_success_mi210=true`, **`verdict=GO`**).
- **Next:** `HARNESS-ADAPTER-LOCAL-PILOT-1` is now technically unblocked (awaits operator task-suite selection); standing by for S1's post-certification `MI210 GRANTED` for Window 2 (`HARNESS-QWEN4-SAMPLER-AB-1`, 48-long-task JSONL pre-staged).
