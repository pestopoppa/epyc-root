# Sweep 3A — Wave 3 expansions (intake-3386..3389)

Stage 2, 2026-12-03. All four were checked against the source text (`dive-verified`). Machine record: `/mnt/raid0/llm/tmp/dive-20261203/stage2/sweep3a.json`.

| id | source | verdict | rel | cred | depth |
|---|---|---|---|---|---|
| intake-3386 | Arbor (arXiv 2606.12563v2, AMD) | adopt_patterns | high | 3 | PARTIAL |
| intake-3387 | AMD-AGI/TraceLens README | worth_investigating | medium | 3 | PARTIAL |
| intake-3388 | vLLM PR #57108 (fail-closed missing scale) | adopt_patterns | medium | 4 | FULL |
| intake-3389 | rStation signed-pair RLVR on RTX 5090 | not_applicable | low | 2 | FULL |

## Findings

- **Arbor (3386).** This is a controlled ablation on DSv4.1-Flash: 4 runs per policy, 12 h each, same agent, tree and tools. When the harness picks the target, gains are bandit +30.1% (CV 0.01), swarm +33.4% and sweep +26.4%. When the agent picks its own target the gain is +14.0% (CV 0.34). Agent-driven runs do reach about +30%, but only after 16–30 h. UCB1 re-ranking after failures is what drives the result; the exploration constant does not change it.
  - **Deltas AK could adopt:**
    1. A `NOT_MEASURED` outcome, so an infrastructure failure does not count against a category.
    2. Ledger entries that record the cheapest experiment that would disprove them, with open unknowns ranked by "probe value".
    3. Treating microbenchmark wins as provisional until an end-to-end run confirms them. Arbor's examples: a 2×-faster kernel cost −38% end to end, and a 1.26× speedup on a component taking 13.5% of runtime gave only +1.5% because the scheduler shrank the batch.
  - **Caveats:**
    - The +40–193% headline numbers are best-of-several campaigns on MI355X/MI300X.
    - There is no random-search baseline, which matters given InferenceBench (intake-1392).
    - The paper never names Hyperloom.
- **TraceLens (3387).** Ingests rocprofv3 JSON and pftrace traces. Provides per-op roofline classification, trace diffs, event replay and a SQLite trace index. The README never mentions gfx90a, MI210 or CDNA2. The roofline model covers PyTorch/JAX ops, so llama.cpp (ggml) HIP kernels would probably get a timeline but no op model. Worth one rocprofv3 trial on the MI210 before relying on it.
- **vLLM #57108 (3388).** Merged 2026-10-10. Before this fix, the opt-in weight tracking skipped quantized layers. A block-FP8 checkpoint missing `weight_scale_inv` loaded and served garbage (gsm8k 0.00). The loader now refuses to load and names the missing tensor. A missing shard of a fused parameter is still not detected. Takeaway: any repack or convert tooling we own should fail closed on a missing scale, and we should still run a quality smoke test after every repack.
- **rStation (3389).** Sampling one success and one failure per mixed-reward group saved 17.95% of training-cycle time. The accuracy differences are within the paired noise interval. The author is an AI-agent account and the work is not peer-reviewed. It builds on Noether's ActQR rather than reimplementing it, and the public portable code has no 7B measurements. Nothing here carries over to the MI210.

## Wave 4 nominations

None, so the dive ends naturally at Wave 3. The candidates cited in these sources were either already indexed (InferenceBench, Harness-Bench, Hyperloom docs) or low-ROI: Noether's ActQR report, the Origami perf model, Magpie, DuoDiscover and PROMPTS. None meets the bar for the final wave.
