# d09: Looped Transformers cluster (HC-Cascade v4.0, MixLoop, LoopBit, LoopExit)

Sources: intake-3938 (HF card, FULL), intake-3939 (arXiv 2612.15467, PARTIAL), intake-3940 (2612.15928, PARTIAL), intake-3941 (2612.17080, FULL pdf). Related: intake-3597 (Loop4-HC v3.0), intake-3879 (Adaptive-Looped-Qwen4, Dec 11 d04).

## 1. HC-Cascade v4.0 audit (intake-3938)
| Author claim | Audit |
|---|---|
| 36.69 MB BF16 / 72.83 MB FP32, 18.20M params, 200 tensors | Consistent (18,202,640 x 2 B = 36.4 MB + header). Base untouched. |
| 1.00x KV/GDN to 262k | Architectural: no layer is re-run; the extra is a stateless 2nd routed top-8 pass. Not measured by us. v3.0 was 1.80x. |
| DFlash2 81-97 t/s vs v3.0 27.8 | True vs v3.0 (where DFlash2 was broken). Versus Stock it is 0.79-0.82x tok/s uncapped and 1.09x slower wall-clock over 5 apps (9,678 s vs 8,872 s). |
| +5.00 pp AIME24/25 @4k-6k | = +3 problems of 60, only under tight caps; uncapped 32k AIME tie 56/60 vs 56/60 (+2/-2 flips). Noise-level. |
| LCB v6 uncapped 71.7% vs 76.7% | -5.00 pp = -3 problems of 60, 0.79x tok/s; tool-eval 91 vs 93. Author's own SVD diagnosis: Coda routers saturated at +/-2.0. Halving them recovered 2 of 5 gap flips on 13 paired problems (tiny n). |
All numbers: single author, DGX Spark GB10, NVFP4, TandemEngine (CUDA). No replication.

Versus Dec 11 intake-3879: 11.75M sidecar with per-token exit and up to 3 true passes (pass-1 KV commit), no tok/s. v4.0 trades true looping for a MoE second-hop (bigger adapter, 18.2M, spec-decode compatible, phase-gated to `<think>`). Neither shows a gain at uncapped budgets (3879: BCB-Hard 36 -> 33/148; v4.0: LCB -3/60).

Porting cost to our fork (estimate): fdfabc802 already has `LLM_KV_LOOP_*` and `src/models/inkling2-loop.cpp` (INK2-PORT-1c: 48-slot attn/recr filter, per-pass scales), so loop metadata exists. Missing: Qwen4-35B-A3B arch confirmation, 4-stream hyper-connection residual, router-refine, second routed pass, two static graphs switched at `</think>`, DFlash2 drafter compat. TandemEngine is absent. ~8-15 agent-days plus eval. NVFP4/FP8 recipe is unreproducible on MI210 (no FP8/FP4).

## 2. Hardware principles (MI210 gfx90a wave64, 64 KB LDS, no FP8/FP4, 2x PCIe4 | Zen5 9655 AVX-512, 539 GB/s, NPS4, 384 MiB L3)
| Principle | MI210 | Zen 5 |
|---|---|---|
| Extra routed-expert pass only in `<think>` (phase-gated dual graph) | Works: decode MoE is HBM-bound; extra pass ~ extra expert bytes; keep two hipGraphs (see HIP graph memory) | Works: extra DDR5 expert traffic is the cost; NPS4 expert placement unchanged |
| Rank-16/32/64 adapter GEMMs (18M params) | Trivial MFMA; fuse into router kernel | Trivial AVX-512 BF16 |
| Per-depth LoRA (MixLoop) batched per iteration | Small-GEMM launches dominate; needs grouped GEMM | LoRA bytes << expert bytes; OK |
| Ternary core + 16-bit pass LoRA (LoopBit) | No ternary MFMA; dequant to int8/fp16 | VPOPCNT/VNNI fits, but 1.4 GB core > L3 so each pass re-streams |
| Prefill midpoint exit + tail-window (LoopExit) | Shrinks prefill M; CDNA2 MFMA prefill prefers large M, gain at long ctx | Prefill compute-bound; ~2x real |
| FP8/NVFP4 sidecar recipe | NOT available | Not applicable (emulated) |

## 3. MixLoop / LoopBit / LoopExit and required hooks if looped Qwen4 ever passes
- MixLoop (up to 2.36x offline throughput on L4/H100): per-request depth, per-depth LoRA selected per sequence within a batch, loop-iteration scheduler, KV pages by (layer, iteration). llama.cpp has hot-swap LoRA only, no per-sequence adapter in a batch.
- LoopBit (1.42 GB ternary Qwen3.5-4B, beats 1.30 GB unlooped by 1.9 core / 3.8 AIME; recovery partial 91% core, 43% AIME; decode 2.3x slower at R=3). 4B only, not MoE.
- LoopExit (~half prefill compute and persistent KV; 1.92-1.98x 128K TTFT; needs retrofit with 2-10% extra tokens): needs midpoint KV tensor, tail-window mask, reverse Coda-Prelude pairing, separate prefill graph. Requires training, so Colab-only (INF-89); frozen-adapter Qwen4 cannot use it.
- Gate before any of this: LCB -5.00 pp at 0.79x tok/s on HC-Cascade v4.0 means no engine work now. Proposed `LOOPED-QWEN4-UNCAPPED-GATE-1`.

Verdicts: 3938 monitor, 3939 reference_only, 3940 monitor, 3941 investigate.

Artifact audit: clean (HF card text and arXiv text only; `cascade_v4.py` 75 KB and `trust_remote_code=True` snippets were not fetched or executed; treat as quarantined if ever run; Apache-2.0 adapter, CC BY-NC-SA 4.0 on LoopBit).
