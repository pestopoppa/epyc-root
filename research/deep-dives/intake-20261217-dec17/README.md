# Deep-Dive Index — Dec 17, 2026 Morning Brief (`intake-20261217-dec17`)

- **Lane head:** `88b6423d2d314fc2acf6d0e5d54fb520fae001db`
- **Scope:** `79` submitted sources (`61` new external + `6` inline = `67` primary `intake-4168..4234` + `12` exact KB re-encounters) + `5` Stage-2b Wave-1 expansions (`intake-4235..4239`) = **`84` evaluated entries (`72` new)**.
- **Anchors & SC76:** `64/72` new entries cryptographically anchored (**`261/261` `found: true`**); `8` honestly `stage1-unverified` (`6` inline `intake-4229..4234` + `2` PDF-only `intake-4182` SentryWard, `intake-4194` Frames).

| Dive | Model | Coverage |
|---|---|---|
| `d01.md` | Claude Opus | `llama.cpp` PRs `#34386/#34973/#32461/#34959/#34202/#34910` + re-enc `#32741/#34472` |
| `d02.md` | Claude Opus | `vLLM` Radeon attention, `ROCm/plasm`, `qwen4-hyperopt`, `amda`, `EXL3-KFC` + re-enc `buun-llama-cpp`/`basalt` |
| `d03.md` | Codex GPT-6.1-Sol | `Hyperloom`, `Lachesis`, `SentryWard` (PDF-only), `weird-silicon` |
| `d04.md` | Codex GPT-6.1-Sol | `LuckySpec`, `DSpruce`, `Ocyroe`, `ReTree`, `LoopMax`, `Ouro-2.6B`, `Looped pruning` + re-enc `SoloSpec` |
| `d05.md` | Claude Opus | `InferGen`, `SpillKV`, `Frames` (PDF-only), `Voyage ilogs` + re-enc `Semantic Gravity Fields` |
| `d06.md` | Codex GPT-6.1-Sol | Daniele direct questions: `DGX Spark Lean v3`, `MaxCrush DS41F`, `Qwen4-HyperAlignment`, `TableFree`, `FactorioBench`, `Inline 2 EXO` |
| `d07.md` | Claude Sonnet | `Nanocode 1.0`, `ICSL`, `Skill diagnostic`, `Inline 1 CK2084` + re-enc `nanocode`/`traj-analyser`/`harness-leaderboard` |
| `d08.md` | Codex GPT-6.1-Terra | `ArtRL`, `Stochastic rounding RL`, `Transfer law`, `BCA` |
| `d09.md` | Claude Sonnet | `Nemotron 3.5 Decision 8B` (record-only, Note 23), `Code Any Shape`, `Frame Attention` |
| `d10.md` | Codex GPT-6.1-Terra | `brainfuck-inside`, `gpu-profiling`, `diffusers.js`, `VRAMShare`, `SC'26 collectives`, `NVIDIA TFU`, `obliterate-model`, `Kwipu` + re-enc `LittleBit 1/2` |
| `d11.md` | Claude Haiku | `Inlines 3-6` explainers (incl. `memento_sft.py:811` token-weighted grad-accum finding) |
| `w1a.md` | Claude Sonnet | Wave-1: `llama.cpp#34893` (NUMA TP split), `vllm#67445` (`ROCM_RDNA_ATTN`) |
| `w1b.md` | Codex GPT-6.1-Terra | Wave-1: `gpu-verifier/sentryward`, `Yingming-Mao/SpillKV`, `Adamlong3/ReTree` |
