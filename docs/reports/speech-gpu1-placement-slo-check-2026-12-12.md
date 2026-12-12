# SPEECH-GPU1-PLACEMENT-SLO-CHECK-1 — offline placement & SLO receipt (2026-12-12)

Offline audit only. No GPU run, no live server, no HIP edit. Sources are read-only:
`epyc-orchestrator@15f627f1` (origin/main) (`orchestration/launch_manifest.yaml`, `stack_topology.yaml`, `scripts/server/stack_numa.py`),
`epyc-inference-research@16e5ba57b` (`artifacts/speech_cpu_realtime_20260924/README.md`,
`data/gpu_coresidency_20260731/`, `orchestration/model_registry.yaml`), intake d06 (`intake-3931`).

## 0. Source of truth (corrected)
Read via `git show origin/main:` (the on-disk working trees are stale pre-v12): **orch@15f627f1, EIR@16e5ba57b**.
Declared topology (`stack_topology.yaml` `realized_shape`, `gpu_slots`; `stack_numa.py`):
- `:8070` frontdoor (Qwen3.6/4-35B-A3B Q8_0+MTP) = `GPU_Q1_LANE` (40-47,136-143), `gpu_device: 0`, **ROCm0 exclusively** (`mi210_0.resident: [frontdoor]`).
- `:8083` dynamic GPU1 slot = `GPU_Q2_LANE` (64-71,160-167), `gpu_device: 1`, **ROCm1**, `policy: exclusive_on_demand`; tenants `architect_critic`, `worker_vision`, plus external `voice_server`/`tts_server` launched with `HIP_VISIBLE_DEVICES=1` ("CPU speech defaults remain available").
- `:8074` architect_general (DS41F 468B) = `CPU_32T_COOL_DISJOINT` (48-63,80-95), `--cpunodebind=2,3 --interleave=2,3`.
- `:8000` uvicorn + `:8090` bge-large (2T) on node 3 (72-79, `shared_lane`, HIP hidden).

## 1. Device isolation (the SLO-relevant fact)
| service | port | device | cpuset | env |
|---|---|---|---|---|
| frontdoor | 8070 | **ROCm0** | 40-47,136-143 | gpu_device 0 |
| whisper (default) | 9000 | CPU (`-ng`) | 0-23 | `HIP_VISIBLE_DEVICES=-1` |
| tts (default) | 9002 | CPU (`GGML_BACKEND=CPU`) | 24-39 | `HIP_VISIBLE_DEVICES=-1` |
| whisper/tts GPU mode (external) | - | **ROCm1** | - | `HIP_VISIBLE_DEVICES=1`, exclusive-on-demand |

Speech is either CPU-hidden or on ROCm1; the frontdoor owns ROCm0 alone. **ROCm0 never shares a GPU with whisper/tts**, so single-GPU co-location (the -35.8% July case) cannot occur.

thermal_node01 discrepancy (open, not hidden): the declared CPU speech cpusets (0-23 node 0, 24-39 node 1) sit on Node 0/1 (DIMMA-F wants these avoided). The layout is pinned by a measured hang-avoidance rule (other layouts hang or are slower); moving CPU speech to nodes 2/3 is unmeasured. Recorded as `not_satisfied_open_discrepancy` for the legacy CPU fallback; GPU-mode speech on ROCm1 avoids it.

## 2. Measured latency / SLO evidence
Speech on CPU, `speech_cpu_realtime_20260924` (medians; n=2-3 per row, so these are not p95):
| condition | STT RTF | TTS first packet / RTF | LLM decode |
|---|---|---|---|
| STT/TTS alone, CPU idle | 0.12-0.20 (24 t) | 75-110 ms / 0.55-0.61 | frontdoor 43 tok/s (speech resident-idle: 41-46, no cost) |
| STT + TTS together (main40) | 0.20-0.24 | 91-311 ms / 0.59-0.61 | — |
| + CPU frontdoor generating (`-t 96`) | 1.54-2.91 | 1.5-1.8 s / 7.8-9.1 | **43 -> 0.3 tok/s** (7.4 with lean16) |
| + SMT siblings, frontdoor generating | 1.2-3.9 | 0.69 s / 18.8-21.6 | 16.9 tok/s (-37% vs 26.7) |
| live :8070 / :8074 generating, production layout | >=58 (one request ~10.7 min) | 13.4-13.6 s first packet | 1.05 / 0.59 tok/s |
| LLM partitioned `-t 56 @40-95` (Flash-Next test) | 0.22-0.44 | 0.24-1.0 s / **0.93-1.40** | 20.0-22.8 vs 31.1 solo (**-22..-26%**) |
| GPU reference (freeze records) | ~0.12 s per 11 s clip | RTF 0.169 | — |

Single-GPU co-location (the only GPU contention receipt), `gpu_coresidency_20260731`, one MI210, 3 reps: 27B alone 30.87 tok/s; with vision + whisper + TTS idle-resident delta +0.006%; **with all three active 19.81 tok/s (-35.8%)**. Steady-state VRAM 62.59 of 63.98 GiB. Whisper+TTS cost 4.68 GiB VRAM.

What is **missing**: no p95 for LLM decode or for speech turnaround exists anywhere I looked. The data are medians/ranges with n<=3 (one n=51 frontdoor series). No receipt measures the *actual voice path* (CPU speech on 0-39 while the GPU :8083 27B generates and the CPU frontdoor is idle). The quiet-CPU rows imply it is fine, since :8083 host threads run on 184-191, disjoint from 0-39, but that is inference, not measurement. No declared numeric LLM p95 SLO was found either.

## 3. Isolation comparison
- **Physical isolation, GPU decode vs CPU speech (declared voice path):** speech RTF 0.2/0.6 quiet-CPU; GPU LLM unaffected by construction (no shared device, disjoint host cores). Meets real-time on the measured quiet-CPU rows.
- **CPU-vs-CPU "isolation" is the failing case:** any generating CPU LLM role with a mask covering 0-39 collapses both sides (up to 100x). Voice turns must reason on the GPU `:8083`; the manifest already says so (`launch_manifest.yaml:901-906`). `architect_general` now runs on the full 0-95 CPU instance, so routing a voice turn there collapses speech.
- **Single-GPU co-location:** -35.8% decode on the 27B. This is the sole case where Edro-style control could apply, and the stack left it by moving speech to CPU (2026-09-24, operator-directed).
- **Dual-GPU model (both cards in use):** no spare card. CPU speech is the placement; Edro on speech kernels would still do nothing, since speech runs HIP-hidden.

## 4. Verdict
1. **Edro cooperative HIP memory-throttle / ROCm CU-masking (intake-3931): CLOSE AS UNNECESSARY.** Speech is HIP-hidden, so no GPU co-location exists to throttle, and the contention that is actually measured is CPU spin-barrier time-slicing, which Edro does not touch. The July -35.8% number is a historic throughput delta on a single-card layout that no longer exists; it is not a reproduced SLO breach. Reopen only if a live single-GPU co-location breach against a declared SLO is reproduced. Any future gate goes in an experimental speech version, never frozen `production-speech-v1`.
2. **No live dual-MI210 replay is required to close the Edro question**: physical ROCm0 vs ROCm1/CPU separation suffices.
3. **Do not claim a positive "isolated p95 SLO pass".** Existing receipts do not contain p95 and do not cover the actual voice path. No live concurrent dual-MI210 p95 replay has been run (all receipts are medians / single-card July). If strict p95 attestation is wanted when the stack is up, one bounded S1 replay on ROCm0 (:8070) + ROCm1 (whisper/tts) will stamp p95; optional leg detail: CPU speech on 0-39 with a generating :8083 27B and an idle CPU frontdoor, n>=20 per leg, reporting p50/p95 for LLM decode, STT RTF and TTS first packet. That is a separate, optional S1 task.
4. Open items for the main thread: (a) the Node 0/1 thermal discrepancy in section 1; (b) the CPU-LLM collapse hazard; recommended policy is "voice turns target `:8083` only; CPU LLM roles must not generate during a voice turn, or must be partitioned off 0-39 (-22..-26% decode)".

## 5. Codified invariants (checked by `tests/test_speech_gpu1_placement_slo_20261212.py`)
- I1 frontdoor :8070 is gpu_device 0 (ROCm0, sole resident); speech is CPU-hidden or ROCm1 only, never ROCm0.
- I2 speech cpusets are disjoint from GPU_Q1_LANE/GPU_Q2_LANE host lanes and each other.
- I3 current speech cpusets lie in NPS4 nodes 0/1 (recorded discrepancy against the thermal-safe policy, section 1).
- I4 Edro / CU-masking stays gated behind a reproduced co-location breach (receipt status `CLOSED_UNNECESSARY`, trigger `reproduced_single_gpu_colocation_slo_breach`).

Machine-readable block:
```yaml
receipt: SPEECH-GPU1-PLACEMENT-SLO-CHECK-1
date: 2026-12-12
edro_hip_throttle: CLOSED_UNNECESSARY
edro_reopen_trigger: reproduced_single_gpu_colocation_slo_breach
live_replay_required_to_close: false
positive_p95_slo_pass_claimed: false
source: {orch: 15f627f1, eir: 16e5ba57b}
frontdoor_device: rocm0
speech_device: {default: cpu, gpu_mode: rocm1}
speech_placement: {whisper: {port: 9000, device: cpu, cpuset: "0-23"}, tts: {port: 9002, device: cpu, cpuset: "24-39"}}
thermal_node01_avoidance: not_satisfied_open_discrepancy
```
