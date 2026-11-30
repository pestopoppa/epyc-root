# AMD AI Lab

Outward-facing project status and verified serving-speed showcase for **AMD EPYC 9655**
(96C/192T, NPS4, 12×96 GB DDR5-5600 `E22`) + **AMD Instinct MI210** (64 GiB HBM2e,
ROCm 6.2). Static HTML, CSS, and JavaScript with zero build step or external font
dependency.

## What it shows

- **Hardware Roofline Envelope (`E22` Verified Live):** MI210 HBM2e (`~1,600 GB/s`),
  EPYC 9655 DDR5-5600 per-quarter / half / full-socket STREAM bandwidth, and optimal
  NUMA placement rules (`24T --membind`, `48T --interleave=0,1`, `96T --interleave=all`
  + `GGML_NOHUGEPAGE=1`).
- **Dual-Track Model Showcase:** Tracks both **Frozen Production `v10`** (`ffc1bac82`
  + `production-speech-v1`) and the **Unified `C25/C26` Champion Candidate**
  (`e2248eb21..3e74a8ef1`) across MI210 GPU, EPYC 9655 CPU, and in-flight Hybrid
  MI210+CPU milestones.
- **Interactive Model Workspaces:** Depth/concurrency breakdowns, side-by-side
  `v10` vs `C25/C26` bars, historical September `v10` split-vs-unified KV heatmaps
  where available, and prompt-sensitivity notes.
- **Kernel Breakthrough Ledger:** Verified `C25 → C26` levers with commit SHAs,
  measured gains, and TBO/KLD/SHA verification gates.

## Sync & Publication

`data/catalog.json` is exported from `epyc-root/data/serving_scoreboard.json` using:

```bash
python3 /workspace/scripts/dashboard/export_amd_ai_lab.py
```

The script strips internal-only paths/handoff IDs, updates `epyc-web/data/catalog.json`,
and syncs the publication snapshot to `epyc-root/dashboard/static/amd-ai-lab/` (served
at `/amd-ai-lab/`).

## Validation

- `node --check app.js` and `git diff --check`
- `node tests/browser.cjs` (requires Playwright)
