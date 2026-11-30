# Research Intake Run — 2026-11-29 (HIP/MI210 Kernels, Zen 5 Repack/Hugepages, Tokenizer/KLD, Eval Rigor & Harness Security)

**Date:** 2026-11-29
**Baseline Hardware Era:** `E22-cpu-membw-ddr5-5600-20261129` — AMD EPYC 9655 (96C/192T, Zen 5 AVX-512, NPS4, `485.9–539.3 GB/s` DDR5-5600 DF-interleave ON) + AMD Instinct MI210 (`gfx90a`, CDNA2, wave64, 64 KB LDS, 256 VGPR + 256 AGPR, MFMA i8/fp16, 64 GB HBM2e, ROCm 6.2)
**Baseline Kernel Champion:** `C23` (`5b1b1b733` in `/mnt/raid0/llm/llama.cpp-experimental`); Frozen Production: `v10` (`ffc1bac82`)
**Entries Staged:** **37 `dive-verified` entries** (`intake-3052` through `intake-3088`) across **4 Stage-2 sweeps** (9 operator-supplied primary sources + 28 Stage-2b literature expansions; Wave Cap 4 reached and closed cleanly).
**Governance Notes:** Prepared strictly under `AGENTS.md` ruling (b) (staged outside `/workspace/` for owning-session Stage-4 application) and `2026-11-29` reset directives (`vidya-belief-quarantine`: zero `VB-*-WIRE` tasks; zero premature dismissals; bounded keeper smoke specs).

---

## Deep-Dive Files (Wiki-Ready Markdown)

Copy this directory into `/workspace/research/deep-dives/intake-nov29-kernels-evals/` at Stage 4 so `compile_sources.py` indexes all 7 topic files and this `README.md`:

| File | Scope & Entries Covered | Key C24+ / EPYC Takeaways |
|---|---|---|
| [`hip-dpp-and-static-spill-gates.md`](hip-dpp-and-static-spill-gates.md) | `intake-3052` (`#32215`), `intake-3061` (`#32346`), `intake-3062` (`#32365`), `intake-3073` (`#32235`) | Proved `#32215` uses `update_dpp` + failed `#32365` spill CI; disassembled live `libggml-hip.so` proving `ieee_mode=1` `fcanonicalize` breaks `GCNDPPCombine`; pinned live `mmvf.cu:316` bug (silent corruption once `#32215` lands); exact interleaved DPP blueprints for `C24-A3B-QUANT-Q81-MULTIROW` & `VATTN-LIMITER-1`; `<1 s` `NT_AMDGPU_METADATA` + `.opt.yaml` static spill gate. |
| [`few-row-mmq-and-mmq-fusion-cdna2.md`](few-row-mmq-and-mmq-fusion-cdna2.md) | `intake-3053` (`#32224`), `intake-3063` (`#31533`), `intake-3064` (`#32065`), `intake-3069` (`#31898`), `intake-3070` (`#29948`), `intake-3079` (`#30489`), `intake-3080` (`#32344`), `intake-3081` (`#31247`), `intake-3082` (`#32566`) | Double-proved direct-load MFMA fails on CDNA2 (`IMbackK` + `q8wm`); `add_scratch` (`#31898`) fixes `0%` hit rate of C23 `AK-GAP2-Q81-REUSE` on MoE; `#30489` GLU-into-Q8_1 runs on HIP out-of-the-box with 4 mandatory C23 guards; CDNA2 `R=2` blueprint for `#29948` + mandatory `#32344` `rows_innermost` invariant; live UB zero-block NaN bug caught in `C23 quantize_mmq_q8_1:500-506` + dead `sum=xi` free speedup. |
| [`amd-bench-canary-and-moe-mtp-harvest.md`](amd-bench-canary-and-moe-mtp-harvest.md) | `intake-3056` (`llamacpp-amd-bench`), `intake-3066` (`llama-install.sh`), `intake-3071` (`#32943`), `intake-3072` (`#33142`), `intake-3074` (`#33133`), `intake-3083` (`#30966`), `intake-3084` (`#31750`) | Live `<25 KB` HF bucket poll caught `+5.09%` A3B jump (`#30139`) + `#33142` (`+3/-6` zero-risk cherry-pick); `#31750` + 4-line `qwen4exp.cpp` cuts MTP catch-up weight traffic `90–98.7%` (A3B) / `68%` (`Q38FN`) + 100% catch-up FA; `#30966` `--moe-cache-cpu-share 0.90–0.98` wins `1.58–1.83×` (`Q38FN` `ub=5` @ 96T) and `1.41–1.65×` (`DS41` @ 96T) under `485–539 GB/s` CPU BW. |
| [`zen5-repack-mxfp4-vnni-and-hugepages.md`](zen5-repack-mxfp4-vnni-and-hugepages.md) | `intake-3054` (`#33255`), `intake-3075` (`#30036`), `intake-3085` (`#19738`), `intake-3076` (`02-baremetal-os`) | Diagnosed Zen 4 AVX-512 `tg128` `-2.04%` regression (256-bit `x8` without `__AVX512VL__` saturating FP2); exposed C23 Zen 5 `IQ4_XS` store-forwarding stall (`iqk_gemm_kquants.cpp:1422`) and `Q8_0` `ne11=2..31` VNNI verify gap (`#30036` `^0x80` + `comp`-seeded `6×32` ZMM micro-kernel); exposed `GGML_NOHUGEPAGE=1` 4 KiB dTLB ceiling (`12 MiB` vs `6 GiB`) missing from `POST1129-CPU-REBASELINE`. |
| [`bpe-tokenizer-and-kld-chunking.md`](bpe-tokenizer-and-kld-chunking.md) | `intake-3059` (`#33164`), `intake-3060` (`#32257`), `intake-3065` (`#28169`) + `intake-2829` (`#32859` merged update) | Binary GGUF header scan confirmed all 5 served Qwen3.6/3.8 GGUFs use `qwen35` (`byte_encode=true`, identical `#33164` + merged `#32859` hot path, `~2.4×` combined); caught 3 fail-open bugs in C23 `perplexity.cpp` + `gates.py:3800-3923` (`kl_divergence` returns `void` -> always exits `0`, silent clamp in `#32257`, unreturned `n_ctx`/`n_vocab` mismatches). |
| [`agent-framing-sabotage-and-ai-control.md`](agent-framing-sabotage-and-ai-control.md) | `intake-3055` (`claude-code-sabotage`), `intake-3067` (`arXiv:2410.21514v1`), `intake-3068` (`automated-researchers-sandbag`), `intake-3078` (`SHADE-Arena` blog), `intake-3086` (`arXiv:2506.15740v2`), `intake-3087` (`arXiv:2312.06942v5`), `intake-3088` (`arXiv:2406.07358v4`) | Caught `actors.py` Claude-only framing asymmetry (`_CLAUDE_SANDBOX_NOTE`), `diff[:20000]` truncation, missing GPU hypothesis-review guard, and CLI-vs-model-family check; reconciled `Trusted Editing` (`92%/94%`, localized backdoors) vs `Weak Rewriting` (fails on global omission); established two-regime CoT/justification policy + FPR-pinned ROC + `p=0.03` audit-budget circuit breaker + censoring/refusal denominator hygiene. |
| [`ebpf-lsm-guard-and-ring1-rlvr-grpo.md`](ebpf-lsm-guard-and-ring1-rlvr-grpo.md) | `intake-3057` (`llm.asm/05-ebpf-jev`), `intake-3058` (`llm.asm/04-ring1-kernel-surgeon` + X post (`intake-3058`)), `intake-3077` (`arXiv:2402.03300v3`) | Audited `05-ebpf-jev` at HEAD `677cd6c8` (5th LSM hook `socket_sendmsg`, `--cgroup-taint`, `23,125` insns, `500/1,000` floor-inclusive false denies vs `0/1,000` model-only, ECE `0.0347→0.0386` vs README `0.025`); explained `04-ring1-kernel-surgeon` SFT (`+79.51 pp`) vs GRPO (`+1.64 pp`, `84.6%` zero-variance `G=4` groups) via `DeepSeekMath` `Maj@K` vs `Pass@K` sharpening; extracted deterministic fixed-point CPU guard & 3-tier SQLite-cached executable verifier patterns. |

---

## Complete 37-Entry Catalog (`intake-3052` – `intake-3088`)

| ID | Sweep | Expanded From | Source | Verdict | Read Depth | Deep-Dive File |
|---|---|---|---|---|---|---|
| `intake-3052` | 1 (Primary) | — | `ggml-org/llama.cpp#32215` (HIP DPP `warp_reduce_sum`) | `adopt_patterns` | `FULL` | `hip-dpp-and-static-spill-gates.md` |
| `intake-3053` | 1 (Primary) | — | `ggml-org/llama.cpp#32224` (HIP few-row MMQ WMMA) | `adopt_patterns` | `FULL` | `few-row-mmq-and-mmq-fusion-cdna2.md` |
| `intake-3054` | 1 (Primary) | — | `ggml-org/llama.cpp#33255` (x86 MXFP4 E8M0 SIMD scale) | `worth_investigating` | `FULL` | `zen5-repack-mxfp4-vnni-and-hugepages.md` |
| `intake-3055` | 1 (Primary) | — | Xinya Du et al. (`claude-code-sabotage.html`) | `adopt_patterns` | `FULL` | `agent-framing-sabotage-and-ai-control.md` |
| `intake-3056` | 1 (Primary) | — | HF/ggml-org `llamacpp-amd-bench` blog | `adopt_patterns` | `FULL` | `amd-bench-canary-and-moe-mtp-harvest.md` |
| `intake-3057` | 1 (Primary) | — | `alesha-pro/llm.asm` (`05-ebpf-jev` @ `677cd6c8`) | `adopt_patterns` | `FULL` | `ebpf-lsm-guard-and-ring1-rlvr-grpo.md` |
| `intake-3058` | 1 (Primary) | — | X post (`intake-3058`) (`04-ring1-kernel-surgeon`) | `adopt_patterns` | `FULL` | `ebpf-lsm-guard-and-ring1-rlvr-grpo.md` |
| `intake-3059` | 1 (Primary) | — | `ggml-org/llama.cpp#33164` (BPE byte-encode speedup) | `worth_investigating` | `FULL` | `bpe-tokenizer-and-kld-chunking.md` |
| `intake-3060` | 1 (Primary) | — | `ggml-org/llama.cpp#32257` (perplexity KLD `--chunks`) | `adopt_component` | `FULL` | `bpe-tokenizer-and-kld-chunking.md` |
| `intake-3061` | 2 (Stage-2b) | `intake-3052` | `ggml-org/llama.cpp#32346` (HIP DPP `warp_reduce_max`) | `adopt_patterns` | `FULL` | `hip-dpp-and-static-spill-gates.md` |
| `intake-3062` | 2 (Stage-2b) | `intake-3052` | `ggml-org/llama.cpp#32365` (HIP CI occupancy/spill gate) | `adopt_patterns` | `FULL` | `hip-dpp-and-static-spill-gates.md` |
| `intake-3063` | 2 (Stage-2b) | `intake-3053` | `ggml-org/llama.cpp#31533` (CUDA few-row MMQ origin) | `adopt_patterns` | `FULL` | `few-row-mmq-and-mmq-fusion-cdna2.md` |
| `intake-3064` | 2 (Stage-2b) | `intake-3053` | `ggml-org/llama.cpp#32065` (CUDA few-row MMQ `MUL_MAT_ID`) | `adopt_patterns` | `FULL` | `few-row-mmq-and-mmq-fusion-cdna2.md` |
| `intake-3065` | 2 (Stage-2b) | `intake-3060` | `ggml-org/llama.cpp#28169` (fail-closed KLD `--chunks`) | `adopt_patterns` | `FULL` | `bpe-tokenizer-and-kld-chunking.md` |
| `intake-3066` | 2 (Stage-2b) | `intake-3056` | `ggml-org/llama-install.sh` (workflows + `bench-compare.py`) | `adopt_patterns` | `PARTIAL` | `amd-bench-canary-and-moe-mtp-harvest.md` |
| `intake-3067` | 2 (Stage-2b) | `intake-3055` | Benton et al. 2024 (`arXiv:2410.21514v1` Sabotage Evals) | `adopt_patterns` | `FULL` | `agent-framing-sabotage-and-ai-control.md` |
| `intake-3068` | 2 (Stage-2b) | `intake-3055` | Gasteiger et al. 2025 (Automated Researchers Sandbag) | `adopt_patterns` | `FULL` | `agent-framing-sabotage-and-ai-control.md` |
| `intake-3069` | 3 (Stage-2b) | `intake-3063` | `ggml-org/llama.cpp#31898` (`add_scratch` in `graph_optimize`) | `adopt_component` | `FULL` | `few-row-mmq-and-mmq-fusion-cdna2.md` |
| `intake-3070` | 3 (Stage-2b) | `intake-3064` | `ggml-org/llama.cpp#29948` (fused gate+up+GLU MMQ) | `adopt_patterns` | `FULL` | `few-row-mmq-and-mmq-fusion-cdna2.md` |
| `intake-3071` | 3 (Stage-2b) | `intake-3066` | `ggml-org/llama.cpp#32943` (fused top-k MoE bias norm) | `worth_investigating` | `FULL` | `amd-bench-canary-and-moe-mtp-harvest.md` |
| `intake-3072` | 3 (Stage-2b) | `intake-3066` | `ggml-org/llama.cpp#33142` (cache CUDA/HIP device type) | `adopt_component` | `FULL` | `amd-bench-canary-and-moe-mtp-harvest.md` |
| `intake-3073` | 3 (Stage-2b) | `intake-3052` | `ggml-org/llama.cpp#32235` (`mmvf.cu` 64-lane `buf_iw` fix) | `adopt_component` | `FULL` | `hip-dpp-and-static-spill-gates.md` |
| `intake-3074` | 3 (Stage-2b) | `intake-3066` | `ggml-org/llama.cpp#33133` (`moe-cache` cross-backend fix) | `worth_investigating` | `FULL` | `amd-bench-canary-and-moe-mtp-harvest.md` |
| `intake-3075` | 3 (Stage-2b) | `intake-3054` | `ggml-org/llama.cpp#30036` (x86 VNNI `Q8_0`/`Q4_0` repack) | `adopt_patterns` | `FULL` | `zen5-repack-mxfp4-vnni-and-hugepages.md` |
| `intake-3076` | 3 (Stage-2b) | `intake-3057` | X post (`intake-3076`) (`llm.asm/02-baremetal-os` hugepages) | `adopt_patterns` | `PARTIAL` | `zen5-repack-mxfp4-vnni-and-hugepages.md` |
| `intake-3077` | 3 (Stage-2b) | `intake-3058` | Shao et al. 2024 (`arXiv:2402.03300v3` DeepSeekMath GRPO) | `adopt_patterns` | `FULL` | `ebpf-lsm-guard-and-ring1-rlvr-grpo.md` |
| `intake-3078` | 3 (Stage-2b) | `intake-3055` | Anthropic 2025 (SHADE-Arena blog) | `adopt_patterns` | `FULL` | `agent-framing-sabotage-and-ai-control.md` |
| `intake-3079` | 4 (Stage-2b) | `intake-3070` | `ggml-org/llama.cpp#30489` (fuse GLU into MMQ `Q8_1` quant) | `adopt_component` | `FULL` | `few-row-mmq-and-mmq-fusion-cdna2.md` |
| `intake-3080` | 4 (Stage-2b) | `intake-3070` | `ggml-org/llama.cpp#32344` (fix HIP MoE tiling regression) | `adopt_patterns` | `FULL` | `few-row-mmq-and-mmq-fusion-cdna2.md` |
| `intake-3081` | 4 (Stage-2b) | `intake-3063` | `ggml-org/llama.cpp#31247` (exact int8 `Q8_1` sum) | `superseded` | `FULL` | `few-row-mmq-and-mmq-fusion-cdna2.md` |
| `intake-3082` | 4 (Stage-2b) | `intake-3053` | `ggml-org/llama.cpp#32566` (zero-block `0/0` NaN guard) | `adopt_patterns` | `FULL` | `few-row-mmq-and-mmq-fusion-cdna2.md` |
| `intake-3083` | 4 (Stage-2b) | `intake-3074` | `ggml-org/llama.cpp#30966` (`--moe-cache-cpu-share` misses) | `adopt_component` | `FULL` | `amd-bench-canary-and-moe-mtp-harvest.md` |
| `intake-3084` | 4 (Stage-2b) | `intake-3074` | `ggml-org/llama.cpp#31750` (KV-only graphs for MTP catch-up) | `adopt_component` | `FULL` | `amd-bench-canary-and-moe-mtp-harvest.md` |
| `intake-3085` | 4 (Stage-2b) | `intake-3054` | `ggml-org/llama.cpp#19738` (MXFP4 `8x8` CPU repack origin) | `already_integrated` | `FULL` | `zen5-repack-mxfp4-vnni-and-hugepages.md` |
| `intake-3086` | 4 (Stage-2b) | `intake-3078` | Kutasov et al. 2025 (`arXiv:2506.15740v2` SHADE-Arena paper) | `adopt_patterns` | `FULL` | `agent-framing-sabotage-and-ai-control.md` |
| `intake-3087` | 4 (Stage-2b) | `intake-3067` | Greenblatt et al. 2023 (`arXiv:2312.06942v5` AI Control) | `adopt_patterns` | `FULL` | `agent-framing-sabotage-and-ai-control.md` |
| `intake-3088` | 4 (Stage-2b) | `intake-3067` | van der Weij et al. 2024 (`arXiv:2406.07358v4` AI Sandbagging) | `adopt_patterns` | `FULL` | `agent-framing-sabotage-and-ai-control.md` |

## Companion Existing Entries Cross-Referenced (Not Re-Added)
- **`intake-2720`** (`llama.cpp#32266` non-WMMA few-row MMQ) — GCN `gfx906`-only; superseded by C23 `q8wv`/`q8mf`/`q8wp` for MI210 27B Q8_0.
- **`intake-2829`** (`llama.cpp#32859` BPE speedup) — **Status update:** merged upstream `2026-11-24` (`2a487782f`); prerequisite under `intake-3059` (`#33164`), unblocking `TOK-BPE-TIME-1`.
- **`intake-2962`** (`llama.cpp#32867` HIP DPP `warp_prefix_inclusive_sum`) — downstream of `intake-3052` (`#32215`).
- **`intake-3012`** (`alesha-pro/machine-code-llm-battle`) — sibling of `intake-3057`/`intake-3058`/`intake-3076`.
- **`llama.cpp#30139`, `#32741`, `#32921`, `#32613`, `#32646`** — already present in `research/intake_index.yaml`; verified by unbounded dedup and cross-referenced rather than duplicated.

## Wave-Cap-4 Closure
Per `SKILL.md` Stage-2 close-out (operator wave cap = 4), all remaining secondary references surfaced in Sweeps 1–4 (`#11729`, `#18538`, `#19288`, `#26631`, `#28702`, `#29523`, `#29887`, `#29953`, `#30112`, `#30848`, `#30891`, `#31028`, `#31047`, `#31139`, `#31188`, `#31286`, `#31398`, `#31599`, `#31615`, `#31775`, `#32137`, `#32157`, `#32264`, `#32308`, `#32380`, `#32385`, `#32392`, `#32407`, `#32440`, `#32610`, `#32636`, `#32901`, `#33011`, `#33060`, `#33290`, `arXiv:2305.20050`, `2308.01825`, `2309.02144`, `2312.08935`, `2312.09390`, `2401.14446`, `2402.06782`, `2405.19550`, `2407.04622`, `2407.04694`, `2411.17693`, `2412.04984`, `2412.12480`, `2412.14093`, `2504.10374`, `ROCm/rocm-systems@5e70580`, `angt/featcode`, `tcsenpai/ringzero`, `MiniCPM5-2B`, Claude 4 / Opus 5.5 System Cards, Opus 4.6 Sabotage Risk Report, `@mariozechner/pi-coding-agent`, `nightly.repo.amd.com/rocm/whl-next/`) are explicitly recorded as Wave-Cap-4 declines on their bearing entries' `dive_corrections` and in each deep-dive file.
