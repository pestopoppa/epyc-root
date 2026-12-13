# Dec 13, 2026 Morning Brief — Deep-Dive Index (`intake-3977..intake-4007` + `intake-1979`)

- **Lane head:** `b804b1e970e5852ecff83e37da81f34e9f800062` (production champion `v13.1@b50185a54`)
- **Submitted sources:** `30` (`28` external URLs + `2` quarantined inline threads) -> `1` dated re-encounter (`intake-1979` `magnitudedev/magnitude@61035d0bb25b`) + `29` new entries (`intake-3977..intake-4005`) + `2` Stage-2b Wave-1 expansions (`intake-4006` `magnitude.dev/benchmarks`, `intake-4007` `LExI` `arXiv:2509.02753v1`).
- **Verification:** `28/31` new entries `dive-verified` (`115/115` raw anchors verified via `validate_intake.sh --check-anchors --write-marks`, exit `0`); `3` entries remain `stage1-unverified` (`intake-3992` inline Magnitude, `intake-3999` `nace.ai` HTTP 429 Vercel Security Checkpoint, `intake-4001` inline Drex Heatmap).

## Dive Reports

| Dive | Model | Entries | Summary |
|---|---|---|---|
| [d01-watch-your-norms-token-alpha.md](d01-watch-your-norms-token-alpha.md) | Opus | `intake-3977..3980` | Eq. 4 token-alpha vs `v13.1` `build_moe_ffn` + `qwen4exp-fused.cpp`; overturned global-alpha k=16 noise claim; DS41F sigmoid caveat |
| [d02-llamacpp-kernel-prs.md](d02-llamacpp-kernel-prs.md) | Codex Sol | `intake-3981..3984` | `#34534` HIP table16 IQ4_XS/MXFP4, `#34472` AVX512-VNNI MSVC-vs-Linux, `#34498` 1M/2M RoPE FP64 vs Cody-Waite, `#34480` QSA bounded re-pool |
| [d03-llamacpp-runtime-and-exllamav3.md](d03-llamacpp-runtime-and-exllamav3.md) | Sonnet | `intake-3985..3987` | `#34538` V=248K `top_p` vs OPT-83, `#34490` np=8 first-user checkpoint gap, `ExLlamaV3 v1.7.3` dynamic draft calibrator (trellis table vs n-gram catch) |
| [d04-rocm-rewind-ultraquant-moat.md](d04-rocm-rewind-ultraquant-moat.md) | Opus | `intake-3988..3991` | `v13.1` already has ReWiND SWA window & direct RoPE; UltraQuant query-rotation hoist audit; MOAT 5 wave64 static fault rules (`-ffp-contract=fast`) |
| [d05-magnitude-and-gcpu.md](d05-magnitude-and-gcpu.md) | Codex Terra | `intake-1979*`, `3992..3994` | Magnitude Seismic + AVX-512 code already landed at `61035d0bb25b` (AMD Vulkan-only); GCPU Linux `userns+overlayfs+memfd` CoW fork transfer; Theory math-only |
| [d06-qwen4-unbound-and-inkling-base.md](d06-qwen4-unbound-and-inkling-base.md) | Sonnet | `intake-3995..3998` | Unbound v1.3 21%-empty-at-low-effort corroboration (weights declined under SEC-GGUF); Inkling-2-Mini-Base unqueued Colab monitor (retired Dec 10) |
| [d07-drex-max-and-memory-bridge.md](d07-drex-max-and-memory-bridge.md) | Sonnet | `intake-3999..4002` | `nace.ai` HTTP 429; DeepInfra Drex v2 (`$0.06/1M`, API-only FP4) folded into Bison-1 M2 monitor; `claude-memory-bridge` BM25F arm only |
| [d08-openai-eval-guides.md](d08-openai-eval-guides.md) | Sonnet | `intake-4003..4005` | `.claude/skills` behavioral trigger CSV/trace eval + failure-trace-to-regression promoter (EDD & judge calibration already covered) |
| [w1a-magnitude-benchmarks.md](w1a-magnitude-benchmarks.md) | Sonnet | `intake-4006` | `magnitude.dev/benchmarks`: Apple Silicon & NVIDIA only, zero AMD/EPYC numbers, zero baseline engine ratios |
| [w1b-lexi-layerwise-moe-budget.md](w1b-lexi-layerwise-moe-budget.md) | Sonnet | `intake-4007` | `LExI` (`2509.02753v1`): `v13.1` already has `hparams.n_expert_used_il(il)`, unwired on Qwen3/Qwen4 builders; composes cleanly with token-alpha |
