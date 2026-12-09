# Operator Brief — Dec 9, 2026 Morning Brief (`intake-3757..intake-3814`)

## 1. Pre-v12 Squeeze-In Verdict (`fdfabc802` Frozen Champion)
**Recommendation: Keep `fdfabc802` frozen for v12 promotion — DO NOT squeeze any of the three items in pre-v12.**

| Candidate | Verdict | Code- & ISA-Pinned Basis against `fdfabc802` | Recommended Path |
|---|---|---|---|
| **LoD Attention** (`intake-3757/3758`, `d01`+`w2a`) | **NO pre-v12** | 27B decode Amdahl ceiling is ≤4–8% at 32–64K; KV-memory claim (-51.9%/-57.3%) is vs BF16 (negative vs our `q4_0` KV); 3-tier loses -13 to -20 pp on RULER MK2/3; A3B `D=256/GQA=8` unsupported by release. | Zero-champion-contact offline screen (`P1` `LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1`) comparing QSA/LSA vs LoD vs Double-P adaptive top-p (`p1=0.95, p2=0.7`) + semantic page-mean INT4. |
| **Kimi Delta Attention** (`intake-3761/3786/3787`, `d02`) | **NO pre-v12** | Wave 13–25 CPU (`ops.cpp:22735`, `23388`) and MI210 `gdn-sublayer.cu:1-16` already fuse almost everything; ~3 remaining CPU decode barriers ≈ `0.26 ms/tok` (~0.3%, below noise); Zen 5 1 MiB L2 cannot hold 2.25 MiB/core/tok across layers; FlashKDA chunk-16 BF16 requires KDA's `-5` gate clamp absent in Qwen GDN. | Post-v12 (`P2` `CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1`): measure already-written `OPT-229` chunked CPU prefill with KLD gate first. |
| **AITER `6590a4f` LDS Swizzle** (`intake-3765`, `d03`) | **NO pre-v12** | Wave 39 (`48ed21a46`) already cut MI210 HC `4.35 -> 2.39 ms/step`. Exact gfx90a ISA probe + 32-bank phase math confirmed residual 2-way BF16 read & 4-way gather conflicts, but conditional total bank-service ceiling across 80 HC pairs/step is only **`0.041–0.119 ms/step` (~0.3–0.8%)** with **zero occupancy gain** (stage pad saves 2,048 B/block, still >32 KiB). | Post-v12 (`P2` `HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1`): `rocprofv3` LDS-stall audit + adapted `logical_chunk XOR (row & 3)` swizzle smoke if stalls >0.15 ms/step. |

## 2. Proposed Stage-3 Action Plan Summary (`7` Packets, `12` Boxes, `5` Monitors, `6` Closures)
- **Immediate Offline / Non-Champion Work (`P1`, `P3`, `P4`, `P5`, `P6`, `P7` — 9 boxes, zero v12 freeze risk):**
  - `P1` (`INF-59`): LoD vs Double-P vs QSA offline frontier + semantic page-mean INT4 (`LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1`), plus CalKV key-token KLD & jointly calibrated per-head constant-bias control `C2` (`INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1`) feeding the approved `1–2 G4-h` `COLAB-PHOTON-KV-COMPRESSOR-27B-1` smoke.
  - `P3` (`INF-80`): Port `#34170` `MUL_MAT_IQ_EXACT` regression guard + `#33585` signed-Q8 `int8_t` portability audit (`HIP-IQ-EXACT-AND-SIGNED-Q8-GUARD-1`).
  - `P4` (`RTG-58`): Port `#28302`/`#34101` min-step checkpoint thinning + `#25592` exact-position restore + Linux `mmap`/`--no-mmap` refault replay (`KPF-CKPT-THINNING-25592-RESTORE-1`), plus attention-only QCFuse/ProphetKV chunk-selector screen (`KPF62-COMPRESSED-ANCHOR-SELECTOR-1`).
  - `P5` (`UFH-01`): Zero-decode archived trace census (`Q4_K_M`/`IQ4_XS` vs `Q8_0`) measuring non-termination, CTIR, `commit_gap`, and 20-gram commit-on-loop replay (`HARNESS-LOWBIT-TRACE-CENSUS-1`), gating any live `CAL48` Think-Budget/s1 A/B.
  - `P6` (`RTG-08`): Recoverable typed-pointer Context Bookmarking offline replay vs `CM-COMPACT` / REPL spill with explicit prefix-cache hit tracking (`CM-BOOKMARK-RECOVERABLE-POINTER-1`).
  - `P7` (`EVL-14`): EvoSkillQA partitioned-replay admission gate + RLVR eval-infra/schema-drift guard (`EVL14-SKILL-REGRESSION-GATE-1`) and MemDelta/LongMemEval controlled memory-eval matrix (`EVL14-MEMDELTA-CONTROLLED-MATRIX-1`).
- **Post-v12 Experimental Kernel Queue (`P2` — 3 boxes, strictly post-freeze):** `HC-W39-LDS-STALL-AUDIT-AND-SWIZZLE-1`, `CPU-GDN-OPT229-KLD-AND-PREFILL-PROBE-1`, `CPU-FA-QUANT-ASYM-PREFILL-33664-1`.
- **Colab (`INF-89`):** Zero new Colab training jobs added; `C2` control enriches the `1–2 G4-h` PHOTON smoke; Qwen4 own-harness RL remains BLOCKED (`-8.00 pp` `NO_GO`).
