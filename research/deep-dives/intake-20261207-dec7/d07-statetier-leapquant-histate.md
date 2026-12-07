# D07: hybrid recurrent-state caching and quantization

Entries: intake-3643 (StateTier, 2612.07603v1), intake-3647 (LeapQuant, 2609.38166v3), intake-3650 (HiState, 2610.41508v1).
Lane head: `5f735f71884b8264fe1e19ae07d430ff69336808`. Kernel code was read at `experimental/s2-postv11-cpu-20261203`. No inference was run.

## 1. StateTier vs LeapQuant

The two do not contradict each other. Both say that rounding the state at **every token** damages long generations.

| Evidence (Qwen3.5-9B) | Result |
|---|---|
| StateTier, BF16 running state, MATH-500 | -11.1 points |
| StateTier, FP16 / STEPQuant and DAMP-format low-bit | -2 / -6 to -7 |
| LeapQuant, BF16 per step, AIME 2026 | 87.9 -> 72.1 |
| LeapQuant, INT8 per step | 7.1 |
| LeapQuant, INT8 per 16-token window / + compensators / + smoothing | 82.4 / 86.6 / 87.9 |

- StateTier's "compressed running state loses accuracy" covers the formats it ran. It cites LeapQuant but did **not** evaluate it. Read it as an empirical statement about those baselines, not a bound on all low-bit running states.
- LeapQuant is not per-step INT8. It rounds once per window, keeps the window updates and 4 FP16 rank-one "compensators" in high precision, and smooths the residual. Its claim is empirical (three seeds, no A/A floor, no KLD, no error bound).
- No head-to-head exists. The tasks differ (MATH-500 vs AIME and others).
- Sensitivity depends on the model: StateTier reports FP16 at -0.6 on Qwen3.8-27B; LeapQuant's BF16 loses far less on Qwen3.8-Flash-Next than on 9B.
- StateTier's contraction result is exact only for the first recurrent layer; upper layers see perturbed inputs. It assumes a copy is restored rarely.
- They compose: exact or per-window running state, and a value-axis int8 resting copy. Sizes: StateTier 27-28% of FP32; LeapQuant boundary state 1.19 bytes per element.

**HiState** is a third, orthogonal axis: where FP32 checkpoints live, how far apart they are, and what to evict. It quantizes nothing. Its headline (up to 5.73x p99 TTFT) is against GPU-only vLLM-Marconi; the gain over its own disk-offload baseline is smaller. One H100, Qwen3.5-9B. The SSD restore cost (10.9 ms) is an estimate from assumed bandwidths.

## 2. Audit of the closed local result (most important finding)

`KPF-DASC-INT8-CKPT-SMOKE` closed with mean KLD 0.87 (BF16) and 0.94 (INT8) and triggered the WEAVE escalation. Receipt: `epyc-inference-research/data/c26-campaign-20261130/KPF-DASC-INT8-CKPT-SMOKE-CPU-Q38FN-48T.json`.

- **The format is already StateTier's.** The kernel stores `s_out[j*128+i] = S[i][j]` with `j` the value channel, and the compressor scales each 128-wide row. So this is one scale per value channel. The handoff label "per-(l,h,k)" reads as key-axis.
- **The KLD magnitude is not usable.** The receipt holds only top-3 probabilities per chunk. 13 (INT8) and 15 (BF16) reference tokens are absent from the other arm's top-3, so a floor value drives the number. The harness script was not found.
- A coarse-grained KL over the shared tokens plus a rest bucket (a lower bound on the true KLD, assuming full-softmax probabilities) is **0.021 INT8 and 0.049 BF16**.
- That still exceeds 0.005, so keeping `LLAMA_RS_CKPT_COMP` off is right.
- **BF16 comes out worse than INT8.** One BF16 rounding is finer than one row-scaled INT8 rounding. This points to noise or a harness or restore defect. There is no A/A arm (off vs off).
- The 0.005 absolute gate has no measured floor here. The MI210 A/A floor in `KPF-P1-AA-JITTER-GATE` was 0.008-0.013 (different path).
- **No GPU leg exists.** `llama_rs_ckpt_applies` requires a host buffer, so compression does nothing for a state held in HBM.
- **Hazard.** The environment flag is global. Speculative rollback checkpoints (`spec_ckpt`, `PARTIAL_ONLY`, no `ON_DEVICE`) take the same writer. On CPU they would be quantized and reloaded repeatedly, which is the running-error regime, not the resting one.
- Compression is scalar and single-threaded: save 148 -> 194 ms, returning TTFT 415 -> 573 ms, while restore fell 58.75 -> 26.15 ms.
- Unexplained: the receipt implies about 432 MiB of FP32 S state in the file; one sequence computed from GGUF metadata is 108 MiB (4x).

`KV-OCTAVE-OFFLINE-QUALITY-1` (closed, does not meet served-cache KLD) concerns attention KV, not recurrent state. It does not decide anything here, but its full-distribution `cb_eval` injector is the right instrument to copy.

## 3. State bytes (computed from GGUF metadata; trunk GDN layers; per sequence)

| Model | GDN layers | FP32 S + conv | INT8 S + scales + FP32 conv | np=4 / np=8 FP32 |
|---|---|---|---|---|
| Qwen3.8-27B | 48 | 148.2 MiB | 41.3 MiB | 593 MiB / 1.16 GiB |
| Qwen4-35B-A3B | 30 | 61.8 MiB | 17.2 MiB | 247 / 494 MiB |
| Qwen3.8-Flash-Next | 36 | 111.2 MiB | 31.0 MiB | 445 / 890 MiB |

Rollback planes and drafter state are extra.

## 4. MI210 (gfx90a, 64 GB)

- Running state at np=8 is under 2% of HBM for these models. StateTier's problem (SGLang reserving five slots at 40+ concurrency) does not arise.
- llama-server context checkpoints are already host byte vectors, not HBM slots. An elastic HBM pool would save nothing here. INT8 resting copies would save host RAM and PCIe bytes (27B: 148 -> 41 MiB per checkpoint).
- Keep the running state FP32. `GGML_CUDA_GDN_STATE_BF16` was banked in July at +21.5% aggregate at B=32 on a PPL drift of +0.0035%, then measured neutral single-stream (K28.3). Both papers show BF16 state losing double-digit accuracy on long reasoning. A short-context PPL gate cannot see that. I found no use of the flag in the orchestrator registry, server scripts or source.
- LeapQuant's speedup is a high-batch memory-traffic effect (B200 and RTX, TileLang kernels). A HIP port is a new kernel; not justified at np 4-8. The existing replay path (committed state plus pending records) is a partial skeleton for windowing.

## 5. Zen 5 EPYC (AVX-512)

- The CPU GDN kernel is FP32-only. Keep it.
- Resting INT8 is the useful part: about 3.6x smaller checkpoints, so more of them fit under `--cache-ram`.
- Needed before any re-measure: AVX-512, multi-threaded quantize/dequantize inside the copy (StateTier folds it into the copy).
- Per decoded token and sequence the S read plus write is about 216 MiB on Flash-Next (arithmetic, not measured).

## 6. HiState against our stack

- Present: periodic checkpoints (`--ctx-checkpoints`, min step), host prompt cache, ref-counted dedup and save-before-purge (KPF bundle: returning p50 TTFT -97.7%).
- Absent as far as the handoffs show: automatic SSD checkpoint tier, interval chosen from segment length and pressure, eviction that ranks recomputation saved per byte.
- Illustration for 27B: one FP32 checkpoint weighs about 5.8k tokens of served-format KV (416 B per KV head, 4 heads, 16 layers). With HiState's formula, L=8k and equal residence, the interval exceeds the segment (about 9.8k): keep the terminal checkpoint only. At INT8 it is about 5.2k. Our KV and checkpoints sit in different memories, so this is not a tuning value.

## Verdicts

| Entry | Verdict |
|---|---|
| intake-3643 | Worth investigating: adopt the principle (exact running, value-axis int8 resting); skip the elastic HBM pool |
| intake-3647 | Monitor: strong accuracy evidence, high-batch kernel benefit |
| intake-3650 | Worth investigating as policy: trace replay only; no SSD tier yet |

## Derived-actionables ledger

| ID | Disposition | Owner | Action |
|---|---|---|---|
| D07-A1 | proposed_task | kv-cache-program.md | Re-adjudicate the DASC INT8 result before any WEAVE work: full-vocabulary teacher-forced KLD, FP32-restore A/A arm, state-level check that each row error is at most row_max/254, zero-state positive control. Pass: INT8 <= max(1.5x A/A, 0.005). Stop and debug if BF16 error exceeds INT8. CPU first. |
| D07-A2 | proposed_task | kv-cache-program.md | Exclude speculative rollback checkpoints from `LLAMA_RS_CKPT_COMP` and add a test. |
| D07-A3 | proposed_note | kv-cache-program.md (M5-weave monitor) | The WEAVE trigger rests on a top-3 KLD; hold it until A1. |
| D07-A4 | proposed_note | quantization-and-low-bit.md | Do not enable BF16 GDN running state without a long-generation accuracy gate; the PPL pass is insufficient. |
| D07-A5 | proposed_task | kv-cache-program.md | Offline trace replay of HiState's interval and eviction rules against current checkpoint policy. No kernel work. |
| D07-A6 | monitor | quantization-and-low-bit.md | LeapQuant code release; revisit if GDN serving reaches large batches. |

## Dive-surfaced sources (cited by the papers; not fetched or checked against the KB)

- STEPQuant, arXiv 2609.38169
- DAMP, arXiv 2608.27513
- LinQuant, arXiv 2610.39418
- ReplaySSM, arXiv 2610.13778
- Marconi (MLSys 2025)
- FlashStates, github.com/FutureMLS-Lab/FlashStates
- Sparse Prefix Caching, arXiv 2605.05219

Artifact audit: clean
