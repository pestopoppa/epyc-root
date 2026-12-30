# AMD AI Lab dashboard publication

This directory is the explicit publication snapshot served by the EPYC dashboard
hub at `/amd-ai-lab/`.

- Source repository: `epyc-web`
- Source commit: `b0c4c8a` (`release(v14.2.3): refresh public catalog metadata for v14.2.3 GPU (380a549f0), v14.2.2 CPU (05e7969ab), speech-v2, and MOBIUS-1 Flash v5 2-to-1`)
- Scoreboard export source: `data/serving_scoreboard.json` (`as_of: 2026-12-30`)
- Snapshot purpose: outward-facing project status & hardware achievement page
  showcasing verified serving speeds for both frozen production `v10` (`ffc1bac82`)
  and the unified `C25/C26` champion candidate (`e2248eb21..3e74a8ef1`) in the
  post-2026-11-29 DDR5-5600 `E22` memory-bandwidth era.
- Internal minutiae (exact artifact paths, TBO/KLD/SHA verification gates, kernel
  env flags, and handoff links) are intentionally stripped from this public export
  and served on the internal `/benchmarks` dashboard via `/api/serving_scoreboard`.
- In-flight hybrid milestones (DeepSeek-V4.1-Flash & Qwen3.8-Flash-Next hybrid)
  and pre-E22 baselines (ERNIE-Image-Turbo) carry explicit status badges and are
  never presented as verified E22 measurements.
