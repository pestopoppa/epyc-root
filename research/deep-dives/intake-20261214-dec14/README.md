# Research Intake Deep Dives — Dec 14, 2026 (Monday Morning Brief)

- **Lane head:** `c3309ebad7cfed7f69b593cea375864df8c4e29c` (live champion `production-consolidated-v13.1@b50185a54`)
- **Coverage:** `27` submitted external sources (`1` dated re-encounter `intake-3881` PiedPiperKV + `26` new entries `intake-4008..intake-4033`) + `8` Stage-2b Wave-1 expansions (`intake-4034..intake-4041`) = **`35` total sources** (`34` brand-new entries).
- **Verification:** `33/34` new entries `dive-verified` with **`154/154` (`100%`)** cryptographically verified raw anchors (`anchor_mark: found=true`); `1` entry (`intake-4016` `gitlab.inria.fr/bramas/treecode-attention`) kept honestly `stage1-unverified` (`PARTIAL`) because `gitlab.inria.fr`'s raw HTTP endpoint served an Anubis Proof-of-Work anti-bot challenge (NOT bypassed; code inspected via standard `git clone @30e765bf175d`; all BIRCH-TC metrics anchored under companion `intake-4015` `arXiv:2612.18616v1`).
- **SC76 Second-Reader Audit (`154/154` pairs across 4 Haiku batches):** `71` entailed, `83` partial (compound claims whose core metric matches the excerpt), **`0` swapped indices**, **`0` contradictions**.

## Dive Reports

| Report | Provider | Scope | Entries |
|---|---|---|---|
| [d01.md](d01.md) | Claude Opus | Upstream `llama.cpp` PRs (`#34606`, `#34649`, `#34639`, `#34584`) & `llm.asm #265` | `intake-4009..4013` |
| [d02.md](d02.md) | Claude Opus | Long-Context KV Systems (`ExLlamaV3 v1.7.4`, `Premix`, `Downshift`) | `intake-4008`, `intake-4025`, `intake-4026` |
| [d03.md](d03.md) | Claude Opus | Sparse & Compressed Attention (`LIGER`, `BIRCH-TC`, `treecode-attention`, `KVCC`) | `intake-4014..4016`, `intake-4018` |
| [d04.md](d04.md) | Claude Sonnet | Cross-Layer KV Compression (`AQUA-KV` + `PiedPiperKV` re-encounter) | `intake-3881*`, `intake-4019`, `intake-4020` |
| [d05.md](d05.md) | Claude Opus | SpecDec & Qwen4 Serving (`Qwen4 H100`, `PivotDraft`, `BudgetSpec`, `MTP audit`) | `intake-4023`, `intake-4024`, `intake-4027..4029` |
| [d06.md](d06.md) | Codex Terra | Kernel Agent, MoE Skipping & Router Features (`QiMeng-KernelAgent`, `CASE`, `MoER`) | `intake-4017`, `intake-4030`, `intake-4031` |
| [d07.md](d07.md) | Claude Sonnet | Harness RSI & Co-Evolution (`SearchEvo`, `Improving the Improver`) | `intake-4021`, `intake-4022` |
| [d08.md](d08.md) | Claude Sonnet | On-Policy Self-Distillation (`MinCPSD` paper + repo) | `intake-4032`, `intake-4033` |
| [w1a.md](w1a.md) | Claude Opus | Wave-1 Expansion: `Liger-DSA`, `DoSA`, `Guess-Verify-Refine` (with QSA trace replay) | `intake-4034..4036` |
| [w1b.md](w1b.md) | Claude Sonnet | Wave-1 Expansion: `TableTune`, `ROCm InferaSim` | `intake-4037`, `intake-4038` |
| [w1c.md](w1c.md) | Claude Sonnet | Wave-1 Expansion: `HIGGS`, `Purified OPSD`, `CATS` | `intake-4039..4041` |
