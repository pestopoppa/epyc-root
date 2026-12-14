# w1b — Stage-2b Wave-1 Expansion Dive: TableTune, ROCm InferaSim (2026-12-14)
Entries: intake-4037, intake-4038 (both discovered_via=expansion, from intake-4029 via d05). JSON: /mnt/raid0/llm/tmp/dive-20261214/stage2/w1b.json

## Summary
- 4037 TableTune: **monitor**. Measured per-batch-size draft-length tables for vLLM Dynamic SD (H100/T4/A10G only). Our speculative-decoding.md already holds the coarse empirical table on MI210 and the finer-grained router replay was DROPped (+1.44% geomean vs >=+5% gate).
- 4038 ROCm InferaSim: **not_applicable**. MI355X-only, artifacts promised for camera-ready, CC BY-NC-ND. No MI210/gfx90a data.

## intake-4037 TableTune (arXiv 2610.38968v2, IBM Research)
- Tuner profiles step time T(B,k) on the serving path with forced rejection, measures acceptance, picks argmax B*tau(k)/T(B,k) per batch size; controller plugin re-estimates acceptance live and rebuilds the table. Output is vLLM's own `num_speculative_tokens_per_batch_size`.
- Headline: >=94% of best fixed length at every load in 4 of 5 drafter settings (88% DFlash); after a workload switch with DFlash the controller recovers 96% of a stale table's 10.8% loss (72-85% on A10G). Code public: github.com/asm582/tabletune.
- Caveats: DFlash still trails fixed length 3 by 10% at 128 requests (profile cannot see interleaved prefill); scope is dense 4B/8B/32B + one 3B-active MoE on H100, TP<=2, short prompts; TurboSpec/Nightjar baselines are the authors' reimplementations.
- vs BudgetSpec (4028): both address load-dependent draft length; TableTune is offline-measured per-B table, BudgetSpec batch-global graph-bucket K. Neither tested on AMD, CPU or llama.cpp.
- vs our stack: SPEC-NP-ONOFF-CURVE-1 (MI210) is already an empirical table: 27B+DFlash2 k=7 ON np<=4/OFF np>=6 (2.49x/1.31x/0.833x/0.684x at np=1/4/6/8); Qwen4-35B-A3B+MTP k=2 ON np<=2/OFF np>=4. SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1: +1.44% geomean (MI210 +0.96%, Zen 5 +2.58%) -> DROP. The 10.8% stale-table figure is a vLLM table-edge number and does not map onto our single np 4->6 threshold.
- Plug-in path: not a drop-in; llama-server has static `--spec-draft-n-max`, so a table would be a per-np launch map in epyc-orchestrator (already what the np rules are).

## intake-4038 ROCm InferaSim (arXiv 2611.04032v1, AMD)
- Anchor-and-transfer-law simulator: 11 anchors / 9.1 GPU-h vs 204 GPU-h for 226 configs; 8.1% median TPOT error on 172 configs; agentic throughput within 8%; 159 disagg deployments within 5.5%.
- Hardware: **all measurements on MI355X** (288 GB HBM3E, 8-GPU nodes); text has zero MI210 mentions; Limitations: other GPUs need new anchors. Engines: vLLM, SGLang, ATOM.
- Speculative: 43 measured runs, all MTP; 12.2% median error interactivity, 8.9% throughput/GPU; EAGLE-3/DSpark/n-gram predicted only; best depth 2-8 (median 5), 2.05x median gain at 50 tok/s/user.
- Artifacts: not public. "We will release the anchors, the measured corpora and these scripts with the camera-ready version."
- Portable principle only: step = fixed per-step cost + divisible work (naive halving gave 44% error vs 0.9% with fixed-cost-preserving transfer).

## Hardware principles
- MI210 gfx90a: TableTune idea partial (per-np n_max map, already approximated); InferaSim blocked (no anchors, no code, wrong GPU).
- EPYC 9655: TableTune partial (Zen 5 replay +2.58%, below gate); InferaSim blocked (GPU-only).

## Recommendations
- 4037: decline now; revisit only if BudgetSpec screen shows signal.
- 4038: decline; re-check when camera-ready code lands.
