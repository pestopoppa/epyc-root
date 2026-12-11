# Research Intake Deep Dives — Dec 11, 2026 Morning Brief (`intake-3874..intake-3907`)

- **Session:** `dec11-2026-morning-brief` | **Lane HEAD:** `c887004f4e4e6382a29effad82190f434dd7ee1f`
- **Corpus:** 23 submitted sources (`18` new external `intake-3874..3891`, `2` quarantined inline `intake-3892..3893`, `3` KB re-encounters `intake-116`, `intake-2547`, `intake-3348`) + `14` Stage-2b expansions across **3 waves** (`11` Wave 2 `intake-3894..3904`, `3` Wave 3 `intake-3905..3907`; `+1` Wave-2 KB re-encounter `intake-660`) = **34 new entries** (`31` `dive-verified`, `3` `stage1-unverified` [`3878` PDF wrapper paired with `dive-verified` `3894` `paper.tex`, plus quarantined inline `3892`/`3893`]).
- **Anchor Custody & Second-Reader Audit:** `182/182` (`100%`) raw anchors stamped `found: True` (`validate_intake.py --check-anchors` exit `0`); independent `haiku` per-claim entailment audit: **`90` yes / `85` partial / `7` no** (all `7` `no` items excluded from Stage-3 affirmative proof).
- **Stage-3 Plan:** [`stage3-plan.md`](stage3-plan.md) (`7` Packets, `10` Boxes, `5` Monitors, `5` Closures; `0` new Colab training jobs added).

## Dive Index

### Wave 1 — Submitted Sources (`intake-3874..3891`)
- [`d01-weave-and-llamacpp-qsa-fattn.md`](d01-weave-and-llamacpp-qsa-fattn.md) — `intake-3874` Weave, `intake-3875` `llama.cpp#33007` QSA row lists, `intake-3876` `llama.cpp#34262` `fattn-tile` LDS stride (`opus high`)
- [`d02-async-attn-and-piedpiperkv.md`](d02-async-attn-and-piedpiperkv.md) — `intake-3877` Async Attention, `intake-3881` PiedPiperKV (`gpt-6.1-sol medium`)
- [`d03-lexotomy-obliteratus.md`](d03-lexotomy-obliteratus.md) — `intake-3878` / `intake-3894` Control-Boundary Lexotomy (`paper.pdf` + `paper.tex`) & `intake-116` `OBLITERATUS` (`sonnet medium`)
- [`d04-looped-qwen4-and-self-rewrite.md`](d04-looped-qwen4-and-self-rewrite.md) — `intake-3879` Adaptive-Looped-Qwen4-35B-A3B (`intake-2547` re-encounter), `intake-3880` Self-Rewriting Weights (`opus medium`)
- [`d05-assay-and-freehand.md`](d05-assay-and-freehand.md) — `intake-3882` ASSAY, `intake-3883` `ymeng3/assay`, `intake-3348` Freehand re-encounter (`sonnet medium`)
- [`d06-autokforge-and-ammo.md`](d06-autokforge-and-ammo.md) — `intake-3884` Auto-KForge, `intake-3885` AMMO, `intake-3886` `amazon-science/ammo` (`gpt-6.1-terra medium`)
- [`d07-nemotron-cascade-and-activation-contexts.md`](d07-nemotron-cascade-and-activation-contexts.md) — `intake-3887` Nemotron-Cascade paper, `intake-3888` project page, `intake-3891` Activation Contexts (`sonnet low`)
- [`d08-qwen-svg.md`](d08-qwen-svg.md) — `intake-3889` Qwen-SVG paper, `intake-3890` `QwenLM/Qwen-SVG` repo (`haiku low`)

### Wave 2 — Stage-2b Dive-Surfaced Expansions (`intake-3894..3904`)
- [`w2a-llamacpp-hip-kvrows-ple.md`](w2a-llamacpp-hip-kvrows-ple.md) — `intake-3895` `#33992` AMD `kv_rows` MMA, `intake-3896` `#33600` internal ops, `intake-3897` `#33976` hot PLE RAM cache (`opus medium`)
- [`w2b-bellowskv-fsq-hgca.md`](w2b-bellowskv-fsq-hgca.md) — `intake-3898` BellowsKV, `intake-3899` Transformer-FSQ, `intake-3900` HGCA (`gpt-6.1-sol medium`)
- [`w2c-rrsi-racing-randomness.md`](w2c-rrsi-racing-randomness.md) — `intake-3901` RRSI, `intake-3902` SSR Racing, `intake-3903` On Randomness in Agentic Evals (`sonnet medium`)
- [`w2d-precision-search-kernelbench.md`](w2d-precision-search-kernelbench.md) — `intake-3904` `TimoSaemann/precision-search-kernelbench` (`gpt-6.1-terra low`)

### Wave 3 — Stage-2b Companion Repositories (`intake-3905..3907`, Natural Saturation)
- [`w3a-bellowskv-fsq-repos.md`](w3a-bellowskv-fsq-repos.md) — `intake-3905` `MorrisZJ/BellowsKV`, `intake-3906` `ASzecsenyi/transformer-fsq` (empty) (`sonnet low`)
- [`w3b-kernelbench-repo.md`](w3b-kernelbench-repo.md) — `intake-3907` `ScalingIntelligence/KernelBench` (`intake-660` re-encounter) (`gpt-6.1-terra low`)

Artifact audit: clean
