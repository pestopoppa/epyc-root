# Wave 2F — Looped trainer and prompt-induced harness waste

## intake-3490 — worth investigating; bears on intake-3445

At clone `9b179c680d025213d95112f7fbec64edfe4a92bf`, R5-A documentation reports 418 unique training sequences: 197 competitive coding, 43 repair, 26 optimization, 48 tracing, 25 long reasoning, 50 agents, and 29 KL-only retention; 40 held-out. Raw row manifests and receipts were not available for independent reconstruction. Fresh coding is sample-test verified, long traces only syntax checked, and agent rows schema checked; earlier R4 had `verified_ids: null` and off-policy 0731 traces. Base-model pretraining exposure remains unknown. B-200 scored 3/13 versus stock 4/13 on a small LCB subset; do not infer a general regression or gain.

`tools/loop_decontam.py` compares decoded training text to supplied LCB title, statement and starter code using 13-word shingles and default 0.2 benchmark-side containment, plus repository matches. This is not a guarantee of no contamination or an any-shared-13-gram rule; actual benchmark version, rows, teacher and receipt must be inspected. `loop_data_build.py` makes verification IDs optional. The documented R5 prefilter and postfilter differ; matching depends on supplied benchmark files.

`vllm_loop` registers a general plugin, monkey-patches vLLM model forward/load, installs LoRA hooks and loops the core with separate per-pass SWA caches; eager execution is required and pipeline splits across the core are rejected. LoopCD-Hidden applies `RMS_match(final + omega*(final - ref), final)` in FP32 before coda, with previous/first reference; at T=2 the difference can include a static adapter jump. This is an experimental engine-specific integration, not a portable drop-in.

## intake-3491 — adopt patterns; bears on intake-3458

Weinberger and Hozez report 4,644 valid core-program runs; hard SWE-bench effort work is a separate 25-task campaign. A trivial prompt produced 1,147–1,642 fixed prefix tokens for PI.DEV versus 15,983–20,330 for Claude Code. The 5–30× cost-per-success gap compares whole harnesses including tools, turns, caching and gateway; it is not a causal prefix-only estimate. This is independent evidence relevant to HarnessTax, not a direct reproduction of its setup. Cache billing savings need not imply behavioral improvement.

The dsh extension uses Sonnet 5, not a DeepSeek model: 75 valid runs, 15 task/repetition cells per arm, all solved; 82.2% full-stack cost reduction is specific to its aggressive default and ceiling-success fixtures. Ambiguous tasks produced hidden-test failures with bounded-efficiency instructions. On the separate hard slice Sonnet resolved 12/25 at low and 19/25 at high effort; small paired samples and selection limit generalization. Measure success, hidden failures, invalids, billed and no-cache costs together.

## Hardware and transfer

| Target | Recurrence | Harness waste |
|---|---|---|
| EPYC 9655, Zen 5 AVX-512, NPS4 | Experimental llama.cpp graph, pass-specific KV and adapter support required; repeated weight traffic and NUMA placement may dominate. | Measure prefix prefill, KV reuse, decode bandwidth, CPU time and successful tasks. |
| MI210 gfx90a, wave64, 64 KB LDS, no FP8/FP4 MFMA | Metal/CUDA code needs quant and kernel conversion, wave64 tuning and parity; assess HBM, PCIe and per-pass cache. | Measure prefill, decode, VRAM and concurrency during matched runs; no source hardware speedup established. |

## Claim ledger

| Entry | Claim | Verdict | Scope |
|---|---|---|---|
| 3490 | 0 trainer/plugin; 1 streaming/recompute; 2 parity limitation; 3 NLL caution | CONFIRMED | README claims; code audit and missing run artifacts constrain conclusions. |
| 3491 | 0 run accounting; 1 fixed prefix; 2 dsh cells; 3 ambiguous failure | CONFIRMED | Author-reported results for specified experiments, not universal effects. |

## Derived actionables

| ID | Disposition | Action |
|---|---|---|
| D4-WAVE2F-01 | immediate | Audit actual R5 manifests and decontamination receipts against frozen LCB, including base/teacher provenance. |
| D4-WAVE2F-02 | monitor | Design matched experimental recurrence parity, quality, latency and cache screen when supported implementation and model exist. |
| D4-WAVE2F-03 | immediate | Prepare paired prefix/prompt study with frozen inputs, hidden tests, complete failure denominators, cache accounting and stop rules. |

## Dive-surfaced sources

| Source | Bears on | Purpose |
|---|---|---|
| https://arxiv.org/abs/2610.02185 | intake-3445 | Original LoopCD method versus hidden-state implementation. |
| https://huggingface.co/sliderforthewin/Looped-DeepSeek-V4.1-Flash | intake-3445 | Adapter and checkpoint provenance. |
| https://github.com/PointFiveLabs/prompt-efficiency-benchmark | intake-3458 | Inspect frozen protocol, traces and raw ledgers. |

Artifact audit: clean
