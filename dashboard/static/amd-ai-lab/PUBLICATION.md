# AMD AI Lab dashboard publication

This directory is the explicit publication snapshot served by the EPYC dashboard
hub at `/amd-ai-lab/`.

- Source repository: `epyc-web`
- Source commit: `74b7eda` (`AMD AI Lab: unified single+concurrent cards, clickable ctx x np popups & historical era accordions`)
- Scoreboard export source: `data/serving_scoreboard.json` (`as_of: 2026-11-30`)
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
