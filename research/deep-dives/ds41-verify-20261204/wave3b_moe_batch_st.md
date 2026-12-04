# Wave 3B — MoE batching, load prediction and prefetching

Lane head: `199269dcb51bd329dadf61e0f599a97fc718e49b`. Evidence: supplied local snapshots only; claims are author-reported, not reproduced. Exact quote anchors and provenance are in the JSON. User-assigned IDs differ from manifest bearing IDs; arXiv IDs resolve the sources.

- **intake-3428 — MoE-Gen (2503.09716v1):** Module-specific host buffering improves offline throughput in its evaluated NVIDIA offload setting; the 8–31× headline is not an interactive latency or DS41 result. For §5.1, first audit existing expert-major execution and measured reuse, then test bounded buffering against the existing implementation with throughput and queue delay.
- **intake-3429 — Prediction Is All MoE Needs (2404.16914v2):** Predicts aggregate expert loads during training, not individual inference routes. The abstract gives 350M errors 1.3%/1.8% for 1000/2000 steps; evaluation text gives stable-state approximately 1.3%/1.7%. Test sliding-window and EWMA as cheap §6.2/§7.2 R0 inference baselines with held-out domains and churn costs.
- **intake-3430 — ST-MoE (2606.15453v1):** Combines prior-token history and current-layer routes to predict next-layer experts, with actual gating and miss recovery. Its 85% accuracy and 2.5×/2.2×/1.5× speedups are author-reported for a simulated custom accelerator. Replay as a causal R4 baseline, compared to R0 and equal-HBM static placement; do not present it as a future-position R2/R3 result.

Hardware lens: 96T EPYC 9655 DDR5-5600 and MI210 64GB HBM2e, ~24 GB/s PCIe Gen4. Measure residual HBM, actual CPU/GPU and PCIe contention, byte-weighted hit/miss and useful/late/wasted transfers, queue delay, controller overhead, overlap and numerical parity. No numerical paper speedup is a forecast for this setup.

Actionables are proposed bounded tests in the JSON; no handoff, production code, or repository file was changed. Surfaced sources were screened against all four supplied dedup/manifests.
