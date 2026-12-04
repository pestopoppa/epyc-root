# Wave 4B (final) — SpecForge Triton loss · LK Losses · GTO-qwen3-8B

lane_head `5c00afcea55ad5593770f39084647bcb210fd2de` · wave4 / shard wave4b · all 12 anchors check_quote PASS.

## intake-3507 — SpecForge `_fused_logits_loss_triton.py` (adopt_patterns, relevance medium)
- The docstring calls these "Internal CUDA kernels", but the code is plain Triton plus the `torch.cuda` API, which ROCm aliases to HIP. A `_num_warps_for_backend` branch rescales warps by `32 // warp_size` for wave64 and is marked "isn't tested". **The "CUDA-only" premise is narrowed: the code is portable but untuned on gfx90a.**
- Kernel pattern: online-softmax split reduction, then a merge kernel; a fused TV/L1 gradient `p*(sign - Σp·sign)`. The stats kernel was tuned on H200: 4096 tiles, ~3 TB/s, 0.31 ms; top-k takes 0.71 ms vs 3.3 ms for `torch.topk`.
- MI210 risks: a 4096-wide fp32 tile may spill VGPRs; the top-k path is a serial `tl.max` loop. EPYC: N/A (training-time GPU kernel).

## intake-3508 — LK Losses, arXiv 2602.23881 (worth_investigating, relevance high)
- Acceptance length τ improves by **up to** 8–10%, more on low-capacity drafters, with no training overhead. **Pure TV is not the win:** it converges but is uncompetitive. The hybrid (KL warmup → TV/likelihood, adaptive schedule) is best.
- No serving cost, so it applies to both EPYC and MI210 spec-dec. Its TV term is exactly the L1 kernel in intake-3507.

## intake-3509 — husj576/GTO-qwen3-8B card (worth_investigating, relevance low)
- Confirmed: tree reward = expected acceptance length; built on the EAGLE codebase.
- 5.6x, +7.7% over EAGLE-3 and +7.4% τ are card claims with no table or hardware.
- **The card doesn't say whether the draft uses the EAGLE-3 layout, or whether it converts to GGUF.** The intake-3497 premise is unresolved.

## Dual-HW applicability
| Entry | EPYC 9655 | MI210 gfx90a |
|---|---|---|
| 3507 | N/A | Runs in principle; wave64 warp scaling untested; needs a parity + tile sweep |
| 3508 | τ gain → tok/s for llama.cpp spec-dec | Training host candidate; no FP8 needed |
| 3509 | Blocked on llama.cpp EAGLE-3/GGUF format | EAGLE PyTorch reference on ROCm |

## Claim ledger
3507: c0 PARTIAL, c1–c3 CONFIRMED · 3508: c0–c3 CONFIRMED (c0 narrowed to "up to") · 3509: c0 CONFIRMED, c1–c3 PARTIAL (format NOT-FOUND-IN-SOURCE).

## Derived actionables
| ID | Action | Disp |
|---|---|---|
| D4-WAVE4B-01 | fused_ce_l1 parity + num_warps/vocab_block sweep on gfx90a | monitor |
| D4-WAVE4B-02 | Hybrid LK loss option in drafter fine-tune (intake-3496), τ at K=6–8 | monitor |
| D4-WAVE4B-03 | Inspect GTO config.json/safetensors keys: EAGLE-1 vs EAGLE-3 | monitor |

## Dive-surfaced sources (all decline — operator 4-wave cap)
SpecForge fused_loss.py eager ref · arXiv 2509.22134 GTO · GTO config.json · github hsj576/GTO.

Artifact audit: clean
