# AMD AI Lab dashboard publication

This directory is the explicit publication snapshot served by the EPYC dashboard
hub at `/amd-ai-lab/`.

- Source repository: `epyc-web`
- Source commit: `d89c8b1` (`epyc-web: complete 12/12 Inkling-2-Mini matrix (np=4 d128k 65.4 sum) & update README`) + `epyc-root@cf0ffc860` (`dashboard: sync 12/12 complete Pure-CPU DeepSeek-V4.1-Flash 48T matrix`)
- Catalog schema & timestamp: `data/catalog.json` (`amd-ai-lab.catalog.v2`, `as_of: 2026-12-03`, `generated_at: 2026-12-03T22:22:20+00:00`)
- Snapshot purpose: outward-facing project status & hardware achievement page
  showcasing verified serving speeds for unified `production-consolidated-v11`
  (`32a68f07a`, `b10944`, built with `-DLLAMA_LLGUIDANCE=ON`; `production-speech-v1`
  `whisper.cpp@b30737922` / `qwentts.cpp@2c1b5182e`) across MI210 GPU, hybrid,
  and Pure-CPU matrices in the post-2026-11-29 DDR5-5600 `E22` memory-bandwidth era.
- Internal minutiae (exact artifact paths, TBO/KLD/SHA verification gates, kernel
  env flags, and handoff links) are intentionally stripped from this public export
  and served on the internal `/benchmarks` dashboard via `/api/serving_scoreboard`.
- Any preview or pre-E22 cells carry explicit status badges and are never
  presented as verified E22 production measurements.
