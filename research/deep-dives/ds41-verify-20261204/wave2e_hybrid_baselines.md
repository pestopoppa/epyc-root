# Wave 2E — hybrid CPU–GPU baselines

Lane head: `199269dcb51bd329dadf61e0f599a97fc718e49b`. Source anchors were verified as exact substrings of the supplied text extracts.

Hardware lens: 96T EPYC 9655 DDR5-5600 and MI210 64GB HBM2e, with ~24 GB/s PCIe Gen4. Published gains are not measured results on this system.

## intake-3413 — MoE-Infinity: Efficient MoE Inference on Personal Machines with Sparsity-Aware Expert Cache (v3)

Sparsity-aware request traces guide expert cache replacement and prefetching. Paper reports batch-one personal-machine results; Table 1 uses A5000 24GB and PCIe 4.0 at 24GB/s. Results are not DS41 predictions.

Implication: Compare trace-guided prefetch against static residency and CPU cold execution at equal HBM; record transferred bytes, hit rate and TPOT.

Source: https://arxiv.org/abs/2401.14361 · manifest cross-reference: intake-3396.

## intake-3422 — Taming Latency-Memory Trade-Off in MoE-Based LLM Serving via Fine-Grained Expert Offloading (v2)

FineMoE uses expert selection patterns and prompt semantics to guide prefetching, caching and offloading. Paper reports 47% latency reduction and 39% higher expert hit rate on its six-GPU testbed; neither transfers directly to one MI210.

Implication: Evaluate prompt and trajectory prediction offline against held-out DS41 traces before considering a bounded dynamic-cache smoke.

Source: https://arxiv.org/abs/2502.05370 · manifest cross-reference: intake-3397.

## intake-3423 — NEO: Saving GPU Memory Crisis with CPU Offloading for Online LLM Inference (v1)

Neo places part of attention and KV cache on CPU, using asymmetric pipelining and load-aware scheduling. Neo evaluates dense Llama models on T4, A10G and H100; throughput gains at matched latency are not MI210 or DS41 evidence.

Implication: Measure concurrent CPU and GPU stage times, transfer and fan-in; compare pipelined versus serialized equal-memory configurations.

Source: https://arxiv.org/abs/2411.01142 · manifest cross-reference: intake-3398.

## intake-3424 — ExpertFlow: Efficient Mixture-of-Experts Inference via Predictive Expert Caching and Token Scheduling (v2)

ExpertFlow combines all-layer routing prediction, token grouping and a predictive cache with runtime correction. The 2024 arXiv identifier denotes revision v2 dated 2026 in the supplied text; it is distinct from 2510.26730 ExpertFlow. Claimed up-to-10× throughput is setup-specific.

Implication: Benchmark exact-routing grouping and prediction overhead under real concurrency and latency constraints before considering prefetch.

Source: https://arxiv.org/abs/2410.17954 · manifest cross-reference: intake-3399.

## Integration

Keep DS41-VERIFY-3’s static hot experts and CPU cold execution as the primary experiment. Compare alternatives at equal HBM, include actual PCIe traffic, synchronization, predictor cost, latency and numerical correctness, and fulfill the CAFE-7 resident MXFP4 gate first. Dynamic prefetch is a baseline, not an assumed keeper.

No additional surfaced sources are proposed; the four papers already appear in the supplied fetch manifest. Authors for MoE-Infinity and ExpertFlow were corrected from their supplied revision texts because the manifest lists incomplete author sets.

Next: DS41-VERIFY-3 owner — prioritize a bounded, equal-memory baseline after the correctness gate.
