# Research Intake Stage-3 Plan — Dec 12, 2026 Morning Brief (`intake-3908..intake-3976`)

- **Session:** `dec12-2026-morning-brief` | **Lane HEAD:** `d740a2bd71b0f0e77efb0e1ce46eca987903d065` | **Orchestrator Ref:** `15f627f1` | **Live Champion:** `production-consolidated-v12` (`fdfabc802`) | **v13 Candidate:** `s1-v13-candidate` (`3443d45ce`)
- **Corpus:** `55` submitted sources (`51` new external `intake-3908..3958`, `2` quarantined inline `intake-3959..3960`, `2` KB re-encounters `intake-563` v3 re-dived & `intake-3877`) + `16` Stage-2b literature expansions across **3 waves** (`12` Wave 2 `intake-3961..3972`, `4` Wave 3 `intake-3973..3976`, natural saturation) = **`69` new entries** (`66` `dive-verified`, `3` `stage1-unverified`: `intake-3944` standalone PDF, `intake-3959` & `intake-3960` inline threads).
- **Verification Gates:** `validate_intake.sh --check-anchors --write-marks` **exit 0** (`250/250` new anchors `found: true`, `0` `quote_not_found`); `validate_intake.sh` **exit 0**; independent `haiku` per-claim second-reader audit: **`185` yes (`74.0%`) / `64` partial (`25.6%`) / `1` no (`0.4%`)** — the single `no` item (`intake-3936[1]`) is excluded from plan proof, and ZERO numbers from `stage1-unverified` entries (`intake-3944`, `intake-3959`, `intake-3960`) are cited.
- **Subagent Model Breakdown:** `3` Claude Opus (`d01` md, `d08`, `w2c`), `7` Claude Sonnet (`d01` JSON, `d09`, `d10`, `d11`, `d12`, `w2d`, `w3b`), `5` Claude Haiku (`d13` + `4` second-reader audit batches `a1`–`a4`), `8` Codex `gpt-6.1-sol` (`d02`, `d03`, `d04`, `d05`, `d06`, `w2a`, `w2b`, `w3a`), `1` Codex `gpt-6.1-terra` (`d07`) = **24 worker runs total** across 3 Stage-2 waves + second-reader audit.

## Work packets

| Packet | Owner Handoff | Boxes | Core Decision / Deliverable |
|---|---|---|---|
| P1 | `handoffs/active/kernel-champion-and-promotion.md` | `HIP-MULTIGPU-RECEIVER-PROMPT-1`, `HIP-AR-SDMA-AND-LAYOUT-PROXY-1` | Profile 2x MI210 `-sm layer` prompt launch starvation & HIP graph `first_node_ptr`-only thrashing (`3443d45ce` lacks `#34389` & `#31004` with `GGML_HIP_GRAPHS` ON), run quarter-model layout proxy, and measure rocprofv3 engine-attributed CU vs staged vs SDMA AllReduce crossover (`intake-3961` MI210 `11.3%` avg / `23%` peak overlap slowdown). |
| P2 | `handoffs/active/speculative-decoding.md` | `DSPARK-ANCHOR-STRIDED-VIEW-1`, `DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1` | Port PR `#34357` to remove confirmed CPU `ggml_cont_1d` anchor copy on Inkling/DSpark; run clean-room OPQSpec composite-sensitivity `--tensor-type-file` mixed-quant drafter A/B across `d1k`/`d26k` (no vendored code; PEARL scheduler excluded for shared-KV drafters). |
| P3 | `handoffs/active/deepseek-v41-flash-evaluation.md` | `DS41F-PREFETCH-BYPASS-REPLAY-1` | Extend `DS41-VERIFY-1` offline replay on DS41F 468B traces fixing `capacity-law-serving`'s missing bypass arm, `lag-2==LRU` at `cap=2k`, and uncounted prefetch bytes, plus NUMA1/2 PCIe vs Zen 5 AVX-512 overflow branch crossover model. |
| P4 | `handoffs/active/quantization-and-low-bit.md` | `LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1`, `ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1` | Offline Qwen4 8-octile RCO per-expert axis audit + `gfx90a` 8 KiB LDS LUT screen (`intake-3965` proved whole-tensor GGUF loses expert axes); offline 1-layer Zen 5 VNNI + `gfx90a` wave64 occupancy screen for `rot-lut4+6` vs `IQ4_XS` (`strix-trellis` rejects `gfx90a`). |
| P5 | `handoffs/active/long-context-program.md` | `QSA-1M-CEILING-AND-CLOCK-REPLAY-1` | Stage 0 offline 1,024-pool CLOCK miss-rate replay on 32K/130K QSA dumps; Stage 1 single-MI210 Qwen4 `q8_0 K + q4_0 V` resident decode ceiling & top-k share at 256K/512K/1M gating any BasinKV/Strata PCIe KV offload port. |
| P6 | `handoffs/active/autokernel-akx-program.md` | `AKX-PRIMITIVE-CATALOG-CONTRACTS-1` | Build provenance-keyed `gfx90a` + Zen 5 AVX-512 tested primitive catalogue adopting Kernel Contracts' 8-part record, stub/bad/good calibration triple, and Apache-2.0 `ashiba-verify` JSONL/Freivalds schema (fully respects `op-ak-hold`). |
| P7 | `handoffs/active/harness-program.md` | `UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1` | Add tail-preserving shell output spill-to-file and enforce fail-closed refusal on `tool_policy.py`/`side_effect_journal.py` write failure plus monotonic child-agent policy tightening in `epyc-orchestrator`. |
| P8 | `handoffs/active/colab-training-program.md` | `CDOPD-OPSD-GATES-AND-ES-ARM-1` | Harden held `COLAB-DISTILL-DWC-CDOPD-PILOT-1` offline with OPSD thinking-collapse/jailbreak kill gates G1–G6 (`intake-3949`) + optional forward-only ES v3 third arm (`intake-563` re-encounter; ZERO new Colab jobs or GPU-hours). |
| P9 | `handoffs/active/speech-and-multimodal.md` | `SPEECH-GPU1-PLACEMENT-SLO-CHECK-1` | Verify physical GPU1/CPU speech separation on 2x MI210 meets LLM p95 + `whisper.cpp`/`qwentts.cpp` SLOs before considering any Edro cooperative HIP throttle port. |
| P10 | `handoffs/active/colab-training-program.md` | `COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1` | Operator-exempted closed-form Woodbury ridge Colab smoke (`~2–3 G4-h`, throwaway VM isolating `0.0.0.0` proxy) with G1–G6 OPSD collapse gates, multi-seed non-self-authored eval, and post-v13 `Q4_K_M` vs mixed `Q4_K_M + 80-dense-Q8_0` GGUF merge survival check. |
| P11 | `handoffs/active/speech-and-multimodal.md` | `VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1` | Zero-GPU Zen 5 CPU ONNX screen of NeuDecide (`43 MB`, SHA-256 pinned) behind VAD over `<=10` preselected English commands (`surface_cap.py` `4–12` cap) + `no_action` fallback to `whisper.cpp -> /v1/voice/turn`. |

## Monitor & deferral registry

| Token | Owner Handoff | Scope | Basis for Monitor / Deferral |
|---|---|---|---|
| M2 | `handoffs/active/kv-cache-program.md` | `Flash-GDN2` (`intake-3930`) & `FlashQLA` (`intake-3970`) | Qwen4 serves GDN1 (not GDN2's decoupled erase/write); local `gdn_ch_scan` already yields ~256 blocks across 104 MI210 CUs; `FlashQLA` truncation is approximate and reintroduces `1/gamma` our `C8-6` avoids. |
| M3 | `handoffs/active/speculative-decoding.md` | `HC-Cascade v4.0`, `MixLoop`, `LoopBit`, `LoopExit` (`intake-3938..3941`) | HC-Cascade v4.0 cut tokens `-10.3%` and beat stock wall-clock on `3/5` apps (`0.76x–0.96x`, `0.48x` on tight 16k XML), but `3.5k`-cap SFT saturated late routers causing uncapped LiveCodeBench regression (`76.7% -> 71.7%`) and `1.09x` total 5-app wall-clock. **Mandatory policy:** judge ALL future looped/cascade models (`v4.1+`) on **paired wall-clock `s/completed-task` (tokens x s/tok incl. DFlash2 lift) + quality across capped (`4k–6k`) and uncapped regimes vs post-v13 `Qwen4-35B-A3B-Q4_K_M`** — never raw decode tok/s alone. |
| M4 | `handoffs/active/quantization-and-low-bit.md` | `llama.cpp #34392` & `GPTQModel #7977/#7966` (`intake-3925, 3926, 3929, 3967`) | Served models/drafters use `Q4_K_M`/`Q8_0`/`IQ4_XS`/`MXFP4` (zero hot BF16 short-K GEMVs); no local GPTQ Torch consumer (`#7977` also contains a confirmed all-False unused-triangle unit-test defect; `#7966` needs `#7970`). |
| M5 | `handoffs/active/speech-and-multimodal.md` | `UCCL-EP`/`mKernel`, `SEC-ROTLUT` sidecars (`intake-3913, 3914, 3963, 3964`) | `UCCL-EP`/`mKernel` target multi-node EP (`mKernel` has unsafe remote pattern-kill cleanup); `SEC-GGUF` already covers artifact SHA-256 integrity (`NeuDecide` promoted to `P11`). |
| M6 | `handoffs/active/colab-training-program.md` | `INF-89` Colab backlog, quarantined sources (`intake-3944, 3959, 3960`), `intake-3936[1]` `no` audit, `intake-3877` re-encounter | **`+2–3 G4-h` committed for operator-approved `P10` Tsuki smoke** (`0.0/200 G4-h` burned to date; `COLAB-PHOTON-KV-COMPRESSOR-27B-1` stays DEFERRED until `Qwen4-27B`; `COLAB-DF2-BLOCK16-SWEEP-1` & `COLAB-SELECTOR-FIT-1` stay Ready). Zero numbers cited from `stage1-unverified` PDF/inline entries or `no`-audited anchor; `intake-3877` adds no new evidence (`INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1` closed DROP). |

## Declines

| Token | Owner Handoff | Declined Items | Basis |
|---|---|---|---|
| K1 | `handoffs/active/colab-training-program.md` | `CoVeR` layer pruning (`intake-3942`) | Unservable non-linear low-rank pruned-layer residual in `llama.cpp`; 20% pruning loses `4.22 pp` (`68.00 -> 63.78`) for `<=1.25x` decode — strictly dominated by `Q4_K_M`/`IQ4_XS`. |
| K2 | `handoffs/active/quantization-and-low-bit.md` | `NanoQuant` sub-1-bit (`intake-3923, 3924`) | Binary-weight/float-activation does not reduce to AVX-512 popcount (`d04` analytical counterexample), lags IQ3/IQ4 quality, and repo has unsafe `weights_only=False` fallback + remote-code loading. |
| K3 | `handoffs/active/autokernel-akx-program.md` | `blackwellsmatter` hardware claims (`intake-3934, 3935`) | Cloned repo holds publication markdown only with ZERO underlying CUDA/PTX/SASS probe source plus privileged `sudo` NVIDIA instructions; probe discipline only absorbed into P6. |
| K4 | `handoffs/active/research-evaluation-index.md` | `StepJEPA` (`intake-3946, 3947`) & `TransLatent` (`intake-3950, 3951`) | StepJEPA is supervised `<=1B` only with unreleased code (CoT wins GSM8k `+15.3` and Sym. Deduction); TransLatent needs a second model's forward pass and measures loss-gap recovery. |
| K5 | `handoffs/active/research-evaluation-index.md` | `Code as Pixels` (`intake-3952..3954`) & `MPEG-Diffusion` (`intake-3955..3958`) | Out-of-scope image/video diffusion (`relevance: none`); `code_as_pixels` AST blocklist around `exec()` flagged as insecure boundary — never execute on credentialed host. |

## Hardware principles extraction (MI210 `gfx90a` & Zen 5 EPYC 9655)

| Kernel Slice | Extracted Performance Principles | MI210 (`gfx90a`, CDNA2, wave64, 64 KB LDS, no FP8/FP4, 2x PCIe Gen4) | Zen 5 EPYC 9655 (`AVX-512`, NPS4, 1 MiB L2, 384 MiB L3, `539 GB/s`) |
|---|---|---|---|
| **BasinKV / Strata / nanoattention** (`3908, 3909, 3921, 3922`) | Fixed GPU working set + host-RAM KV + Quest INT8 block scoring; CLOCK exact KV streaming; 64-block radix top-512 select. | PCIe Gen4 (~24 GB/s sustained vs 1,600 GB/s HBM2e) caps offload to `<=48 MB/step` for `<=2 ms/tok`; measure resident `q8_0 K + q4_0 V` 256K–1M ceiling + top-k share first (`P5`). | 1.13 TB DDR5 (`539 GB/s` NPS4) comfortably holds host KV & CLOCK simulation; offline replay (`Stage 0`) costs 0 GPU. |
| **Strix Halo `rot-lut4+6` & `strix-trellis`** (`3910..3914, 3966`) | 256-wide Walsh-Hadamard rotation + per-matrix signed int8 LUT (`8`/`32` levels) + deterministic K32 integer fold; wave32 gfx1151 kernels. | Needs full wave32 -> wave64 remap (`strix-trellis` explicitly rejects `gfx90a`); check VGPR/occupancy vs Wave 39/40 `IQ4_XS` `v_dot4_i32_i8`; target-pack quality gate unrun (`P4`). | Hoisted Hadamard + AVX-512 VNNI signed int8 LUT decode maps directly; 1-layer KLD + speed screen vs `IQ4_XS` (`P4`). |
| **UMA-MoE / Capacity-Law / Alcor** (`3915..3918, 3968`) | Single-copy expert tiering; bypass vs charged-LRU prefetch; causal next-layer prediction; CPU execution of `5.77–8.89%` hot/overflow branches. | Discrete PCIe Gen4 invalidates UMA zero-copy assumptions; must count ALL demand+prefetch bytes across `ROCm0->NUMA1` / `ROCm1->NUMA2` (`P3`). | Single host copy across NPS4 + AVX-512 MXFP4/Q4_K overflow execution viable only if latency stays under GPU layer deadline (`P3`). |
| **LookAtMyQuant v4 / NanoQuant / GPTQModel** (`3919, 3920, 3923..3926, 3965, 3967`) | 8-octile live-routing RCO (`1,043` groups); 8 KiB FP16 12-bit LUT in LDS + 32-step Viterbi; binary-weight factorization; lane-per-RHS FP64 triangular solve (no `__syncthreads`). | 8 KiB LUT fits 64 KB LDS (`56 KB` left) but random 12-bit gathers risk 32-bank conflicts vs cached-global `exl3.cu` (`P4`); `gfx90a` has strong 1:2 FP64 for `#7977` if GPTQ runs locally (`M4`). | Whole-tensor GGUF drops per-expert axes (`intake-3965`, `P4`); binary-weight/float-activation does NOT reduce to `VPOPCNTDQ` (`d04`, `K2`). |
| **llama.cpp `#34357/#34389/#34392/#31004` & Flash-GDN2 / FlashQLA** (`3927..3930, 3969, 3970, 3975`) | Strided `get_rows` draft anchor; multi-GPU receiver prompt graph capture (`<=4` execs) & shape-keyed graph cache; warp-per-row BF16 short-K; `kkt_frob` warp-register GDN2 & tiled-16 decode. | `3443d45ce` still uses eager prompt warmup + `first_node_ptr`-only graph keys under default-ON `GGML_HIP_GRAPHS` (`P1`); `gdn_ch_scan` already yields ~256 blocks / 104 CUs (`M2`); zero BF16 short-K hot tensors (`M4`). | `#34357` directly removes confirmed all-thread CPU `ggml_cont_1d` copy on Inkling/DSpark (`P2`); sequence-parallel GDN prefill only if scan >15% TTFT (`M2`). |
| **Edro / NCCL CTA / MI210 Overlap / MSCCL++ / K3.1P** (`3931..3933, 3961..3964, 3973, 3974`) | Persistent latency-probe wavefront + cooperative throttle; SDMA/copy-engine offload (`zero` CTA); quarter-model layer proxy; HIP proxy FIFO + release/acquire semaphores. | `intake-3961` measured MI210 `11.3%` avg / `23%` peak overlap slowdown; `hipMemcpyAsync` SDMA selection is runtime-dependent and needs `rocprofv3` engine traces (`P1`); test GPU1 physical speech isolation first (`P9`). | Zen 5 hosts staged AllReduce buffers and proxy threads — pin NUMA-local to `ROCm0->NUMA1` / `ROCm1->NUMA2` (`P1`). |
| **blackwellsmatter / Alloy / Kernel Contracts / ashiba-verify** (`3934..3936, 3971, 3976`) | Microbenchmark issue/LDS/P2P probe design; execution-tested primitive catalogue; 8-part silicon-agnostic contract + 3-state calibration; `k=10` batched Freivalds JSONL trace. | Applies directly to `gfx90a` VALU/MFMA/LDS contracts + provenance receipts alongside strict bit-exact gates (`P6`; zero `op-ak-hold` violation). | Same 8-part contract schema + JSONL trace covers Zen 5 AVX-512 (`quants.c`/`repack.cpp`) primitives (`P6`). |

## Evaluation & verification gates per box

| Packet | Box ID | Class | Exact Verification / Kill Gate | Lane / Compute Partition |
|---|---|---|---|---|
| P1 | `HIP-MULTIGPU-RECEIVER-PROMPT-1` | `[inference]` | rocprofv3 launch-queue/graph-rebuild profile receipt filed; if <5% close DROP; if >=5%, targeted HIP graph prototype passes bit-exact parity, bounded-VRAM soak, >=3% warm TTFT gain, and <=2% decode regression. | S1 (post-v12-freeze / s1-v13-candidate) |
| P1 | `HIP-AR-SDMA-AND-LAYOUT-PROXY-1` | `[inference]` | Paired 2x MI210 layout proxy receipt (-sm layer vs -sm tensor vs DP2) + rocprofv3 engine-attributed AllReduce/SDMA crossover receipt filed with KEEP/DROP decision against >=3% latency and <=2% p95 thresholds. | S1 (2x MI210) |
| P2 | `DSPARK-ANCHOR-STRIDED-VIEW-1` | `[inference]` | Patch on s1-v13-candidate removes ggml_cont_1d anchor copy, passes targeted unit + bit-exact greedy parity tests, and files paired ABBA Inkling-2-Mini decode receipt with unchanged acceptance. | S1 / S2 (s1-v13-candidate) |
| P2 | `DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1` | `[non-inference]` | Clean-room composite sensitivity ranker + --tensor-type-file manifest + paired d1k/d26k acceptance and decode A/B receipt filed with KEEP/DROP verdict against -0.005 acceptance and >=2% decode gates. | S2 (CPU/offline) |
| P3 | `DS41F-PREFETCH-BYPASS-REPLAY-1` | `[non-inference]` | Offline DS41F trace replay script + unit test + demand+prefetch byte-accounting comparison table (LRU vs bypass vs second-touch vs predictor + CPU overflow crossover) filed with KEEP/DROP verdict (>=5% byte reduction gate). | S2 (offline replay) |
| P4 | `LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1` | `[non-inference]` | Offline Qwen4 RCO allocation audit + per-expert GGUF axis gap note + gfx90a 8 KiB LDS lookup analysis receipt filed with explicit GO/DROP recommendation. | S3 / S2 (offline) |
| P4 | `ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1` | `[non-inference]` | 1-layer Zen 5 AVX-512 VNNI microbench + KLD vs IQ4_XS/Q4_K + gfx90a wave64 VGPR/occupancy analysis receipt filed with KEEP/DROP decision (zero llama.cpp production changes). | S2 (offline CPU screen) |
| P5 | `QSA-1M-CEILING-AND-CLOCK-REPLAY-1` | `[inference]` | Stage 0 offline CLOCK miss-rate/PCIe-budget receipt + Stage 1 MI210 Q4_K_M 256K/512K/1M resident ceiling and top-k share receipt filed with GO/DROP gate for any BasinKV/Strata offload port. | S2 (Stage 0 offline) -> S1 (Stage 1 MI210) |
| P6 | `AKX-PRIMITIVE-CATALOG-CONTRACTS-1` | `[non-inference]` | Provenance-keyed gfx90a + AVX-512 primitive catalogue + JSONL contract validator schema + unit tests (including stub/bad/good calibration triple) pass offline with zero op-ak-hold violation. | S3 (offline, respects op-ak-hold) |
| P7 | `UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1` | `[non-inference]` | Targeted pytest + ruff clean on tail-spill truncation tests, fail-closed journal/policy write-error refusal tests, and monotonic child-policy inheritance tests in epyc-orchestrator. | S3 (offline) |
| P8 | `CDOPD-OPSD-GATES-AND-ES-ARM-1` | `[non-inference]` | Updated COLAB-DISTILL-DWC-CDOPD-PILOT-1 spec in handoffs/active/colab-training-program.md (and prep manifest if present) embeds G1-G6 collapse/jailbreak kill gates + optional ES v3 arm with 0 added Colab GPU-hours. | S3 (offline governance — 0 Colab GPU-h) |
| P9 | `SPEECH-GPU1-PLACEMENT-SLO-CHECK-1` | `[non-inference]` | Bounded placement/SLO check receipt filed documenting GPU1/CPU speech isolation vs LLM p95 SLOs and closing Edro HIP throttle as unnecessary unless co-location SLO breach is reproduced. | S3 / S1 (placement audit) |
| P10 | `COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1` | `[non-inference]` | Isolated Colab prep package + smoke receipt (~2-3 G4-h) reporting multi-seed held-out delta, G1-G6 OPSD/jailbreak/length checks, and local MI210 KLD/eval parity of pure Q4_K_M vs mixed Q4_K_M+80-dense-Q8_0 merged GGUF. | Colab Ultra 20x (~2-3 G4-h, throwaway VM) |
| P11 | `VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1` | `[non-inference]` | CPU ONNX benchmark script + pinned-SHA receipt measuring EPYC latency, noise/conversational false-trigger rate, tool accuracy, and argument exact-match vs whisper.cpp cascade with GO/DROP verdict. | S2 / S3 (CPU ONNX offline screen) |

## Second-reader entailment audit summary

- **Scope:** All `250` newly added machine-anchored claims across `intake-3908..3976` (excluding `stage1-unverified` `intake-3944`, `3959`, `3960` which carry `claim_anchors: []`), audited in 4 disjoint parallel `claude -p --model haiku` batches (`a1`–`a4`).
- **Tally:** **`185 yes` (`74.0%`)**, **`64 partial` (`25.6%`)**, **`1 no` (`0.4%`)**.
  - `a1` (`3908..3924`): `44 yes / 16 partial / 0 no` (`60` total)
  - `a2` (`3925..3941`): `50 yes / 12 partial / 1 no` (`63` total)
  - `a3` (`3942..3958`): `37 yes / 22 partial / 0 no` (`59` total)
  - `a4` (`3961..3976`): `54 yes / 14 partial / 0 no` (`68` total)
- **Explicit `no` disclosure & exclusion:** `intake-3936[1]` (*Beyond the Headers / Alloy*, claim `"The reported performance improvement concerns the research accelerator and a particular model."` vs quote `"correct and run at least 80% as fast as the best-known implementation from 5% to 55%"`) was marked `no` because the verbatim quote reports share of kernels reaching 80% speed without naming the accelerator/model. **Excluded from Stage-3 proof** (`P6` rests on `intake-3936`'s verified catalogue methodology, `intake-3971`, and `intake-3976`).
- **Quarantined `stage1-unverified` exclusion:** Zero numeric claims from `intake-3944` (`loop-technical-report.pdf`), `intake-3959` (`inline:cobrax91310-basinkv-vs-strata`), or `intake-3960` (`inline:kireistudios-strix-halo-qwen4`) are cited anywhere in this plan.

## Colab Ultra 20x `INF-89` governance & burn accounting

- **Month-1 Pool (`2026-12`):** `~200.0 G4-h` (`0.0 h` burned; `0 / 2,000` units). **`1` new bounded Colab smoke added today (`P10`, `~2–3 G4-h`, operator-approved non-GRPO exemption), raising committed ceiling from `6–15 h` to `8–18 h`.**
- **Updated Ready / Held / Deferred Queue:**
  1. `COLAB-DF2-BLOCK16-SWEEP-1` (`Qwen4-35B-A3B` DFlash2, `~1 G4-h` Phase-1 / `16–32 G4-h` full) — **Ready**.
  2. `COLAB-SELECTOR-FIT-1` (`Qwen4-35B-A3B` DFlash2 top-16 selector, `4–12 G4-h`) — **Ready**.
  3. **`COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1` (`P10`, `~2–3 G4-h` throwaway VM, G1–G6 OPSD gates + `Q4_K_M` vs `Q4_K_M+80-dense-Q8_0` merge check)** — **NEW (Operator-Approved)**.
  4. `COLAB-PHOTON-KV-COMPRESSOR-27B-1` (`1–2 G4-h` smoke) — **DEFERRED** (2026-12-11 operator ruling until `Qwen4-27B`; `COLAB-PHOTON-DISTILL-OBJECTIVE-PREP-1` DONE).
  5. `COLAB-DF2-FT1-REALIGN-PILOT-1` (`8–16 G4-h`) — **HOLD** (post-lineup-swap traces).
  6. `COLAB-DISTILL-DWC-CDOPD-PILOT-1` (`8–32 G4-h`) — **HOLD** (enriched offline by `P8` `CDOPD-OPSD-GATES-AND-ES-ARM-1` with G1–G6 OPSD collapse gates + optional ES v3 third arm; `0` added GPU-h).
  7. `COLAB-FLASHHEAD-QWEN4-CLUSTER-FIT-1` (`2–6 G4-h`) — **PARKED**.
  8. **Qwen4 own-harness LoRA-GRPO RL (`~6.76 h`)** — **BLOCKED** by `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp)` (`P10` Tsuki closed-form ridge overlay explicitly exempted).
- **Dec 12 Colab Candidate Dispositions:** `Tsuki` (`intake-3937`) -> **Promoted `P10`** (`~2–3 G4-h` throwaway VM); `CoVeR` (`intake-3942`) -> **Declined `K1`**; `NanoQuant` (`intake-3923/3924`) -> **Declined `K2`**; `OPSD` (`intake-3949`) + `ES v3` (`intake-563`) -> **Offline spec enrichment `P8`** inside held `CDOPD`.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D12-01 | research/deep-dives/intake-20261212-dec12/d05-llamacpp-prs-and-flash-gdn2.md | Profile 2x MI210 -sm layer prompt micro-batch launch-queue starvation and HIP graph first_node_ptr-only thrashing on 3443d45ce before porting PR #34389 or #31004. | P1 -> HIP-MULTIGPU-RECEIVER-PROMPT-1 |
| D12-02 | research/deep-dives/intake-20261212-dec12/w2a-mi210-overlap-sdma-uccl.md | Benchmark 2x MI210 parallelism layout proxy (-sm layer vs -sm tensor vs DP2) and rocprofv3 engine-attributed CU vs host-staged vs SDMA AllReduce crossover under MoE GEMM overlap. | P1 -> HIP-AR-SDMA-AND-LAYOUT-PROXY-1 |
| D12-03 | research/deep-dives/intake-20261212-dec12/d05-llamacpp-prs-and-flash-gdn2.md | Replace confirmed all-thread CPU ggml_cont_1d anchor-ID materialization in local Inkling-2-Mini / DSpark draft path with ggml_get_rows + strided view (PR #34357). | P2 -> DSPARK-ANCHOR-STRIDED-VIEW-1 |
| D12-04 | research/deep-dives/intake-20261212-dec12/w2d-kernel-contracts-and-opqspec-code.md | Run zero-training mixed-precision drafter quantization A/B via llama-quantize --tensor-type-file comparing Q8_0 vs KLD+imatrix vs clean-room OPQSpec composite sensitivity ranking (no code vendoring; exclude PEARL scheduler). | P2 -> DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1 |
| D12-05 | research/deep-dives/intake-20261212-dec12/w2c-caplaw-issue34388-flashqla.md | Extend DS41-VERIFY-1 offline cache replay with bypass/staging prefetch, admit-on-second-touch, causal predictor counting demand+prefetch bytes, and NUMA1/2 CPU-vs-PCIe branch crossover. | P3 -> DS41F-PREFETCH-BYPASS-REPLAY-1 |
| D12-06 | research/deep-dives/intake-20261212-dec12/w2b-lookatmyquant-strix-trellis-trsm.md | Audit LookAtMyQuant v4 8-octile live-routing RCO allocation on Qwen4-35B-A3B (preserving per-expert axes lost by whole-tensor GGUF mapping) and gfx90a 8 KiB LDS LUT lookup overhead. | P4 -> LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1 |
| D12-07 | research/deep-dives/intake-20261212-dec12/d02-strix-halo-rot-lut.md | Run offline Zen 5 AVX-512 VNNI 1-layer KLD/throughput screen and gfx90a wave64 VGPR/occupancy budget check for rot-lut4+6 (256-wide Hadamard + signed int8 LUT + fixed K32 fold) vs IQ4_XS. | P4 -> ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1 |
| D12-08 | research/deep-dives/intake-20261212-dec12/d01-basinkv-strata-nanoattention.md | Execute two-stage INF-59 long-context KV gate: Stage 0 offline 1,024-pool CLOCK miss-rate/PCIe replay on recorded 32K/130K QSA dumps; Stage 1 single-MI210 256K/512K/1M resident ceiling + top-k share. | P5 -> QSA-1M-CEILING-AND-CLOCK-REPLAY-1 |
| D12-09 | research/deep-dives/intake-20261212-dec12/d07-blackwellsmatter-and-alloy.md | Build provenance-keyed gfx90a and Zen 5 AVX-512 tested primitive catalogue using Kernel Contracts' 8-part schema, stub/bad/good calibration triple, and Apache-2.0 ashiba-verify JSONL/Freivalds trace under op-ak-hold. | P6 -> AKX-PRIMITIVE-CATALOG-CONTRACTS-1 |
| D12-10 | research/deep-dives/intake-20261212-dec12/d11-loop-harness-and-neudecide.md | Add tail-preserving bounded shell output spill to file and enforce fail-closed refusal on policy/journal write failure plus monotonic child-agent policy inheritance in epyc-orchestrator. | P7 -> UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1 |
| D12-11 | research/deep-dives/intake-20261212-dec12/d08-tsuki-opsd-es-colab.md | Embed OPSD thinking-collapse kill gates G1-G6 (intake-3949) and optional ES v3 forward-only third arm (intake-563 re-encounter) into held COLAB-DISTILL-DWC-CDOPD-PILOT-1 with zero added Colab GPU-hours. | P8 -> CDOPD-OPSD-GATES-AND-ES-ARM-1 |
| D12-12 | research/deep-dives/intake-20261212-dec12/d06-edro-nccl-cta-k31p-prefill.md | Verify whether physical GPU1/CPU speech separation on 2x MI210 already meets LLM p95 and whisper.cpp/qwentts.cpp latency SLOs before considering any Edro cooperative HIP throttle port. | P9 -> SPEECH-GPU1-PLACEMENT-SLO-CHECK-1 |
| D12-13 | research/deep-dives/intake-20261212-dec12/d08-tsuki-opsd-es-colab.md | Run bounded ~2-3 G4-h Colab smoke of Tsuki Woodbury null-space ridge overlay (operator-exempted from LoRA-GRPO NO_GO) in a throwaway VM with G1-G6 OPSD gates, multi-seed held-out eval, and pure Q4_K_M vs mixed Q4_K_M+80-dense-Q8_0 GGUF merge survival check. | P10 -> COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1 |
| D12-14 | research/deep-dives/intake-20261212-dec12/d05-llamacpp-prs-and-flash-gdn2.md | Keep Flash-GDN2 Part 1 (intake-3930) and FlashQLA (intake-3970) monitor-only until a GDN2 checkpoint is served or profiling proves GDN scan >15% of TTFT. | M2 |
| D12-15 | research/deep-dives/intake-20261212-dec12/d09-hc-cascade-mixloop-loopbit-loopexit.md | Keep HC-Cascade v4.0, MixLoop, LoopBit, and LoopExit (intake-3938..3941) monitor-only until v4.1+ fixes uncapped coding regression; judge ALL future looped/cascade evaluations on paired wall-clock s/completed-task (incorporating token reduction + DFlash2 acceptance lift) and quality across both tight-budget (4k-6k) and uncapped regimes against post-v13 Q4_K_M (never raw decode tok/s alone). | M3 |
| D12-16 | research/deep-dives/intake-20261212-dec12/d04-lookatmyquant-nanoquant-gptqmodel.md | Keep llama.cpp PR #34392 (BF16 short-K mat-vec) and GPTQModel PRs #7977/#7966 (FP64/unit-lower triangular solve) monitor-only; no hot BF16 short-K tensors or local GPTQ Torch consumer today. | M4 |
| D12-17 | research/deep-dives/intake-20261212-dec12/d11-loop-harness-and-neudecide.md | Screen NeuDecide (intake-3945) on Zen 5 EPYC CPU behind VAD over <=10 preselected English orchestrator commands (matching surface_cap.py 4-12 tool caps) with a no_action fallback to whisper.cpp -> /v1/voice/turn. | P11 -> VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1 |
| D12-18 | research/deep-dives/intake-20261212-dec12/w2a-mi210-overlap-sdma-uccl.md | Keep UCCL-EP/mKernel (intake-3963, 3964) and source-bound sidecar SHA-256 note (intake-3913, 3914) monitor-only; existing SEC-GGUF covers artifact integrity and UCCL-EP/mKernel target multi-node EP. | M5 |
| D12-23 | research/deep-dives/intake-20261212-dec12/d08-tsuki-opsd-es-colab.md | Record INF-89 Colab burn governance (+2-3 G4-h committed for operator-approved P10 Tsuki smoke -> 8-18 G4-h committed ceiling out of ~200 G4-h pool; 0.0 h burned; PHOTON-27B DEFERRED; LoRA-GRPO Qwen4 RL stays BLOCKED) and quarantine stage1-unverified sources (intake-3944, 3959, 3960), intake-3936[1] no-audit item, and intake-3877 re-encounter. | M6 |
| D12-19 | research/deep-dives/intake-20261212-dec12/d10-cover-and-opqspec.md | Decline CoVeR layer-pruning Colab pilot (intake-3942): unservable non-linear low-rank residual in llama.cpp and 4.22 pp accuracy loss at 20% pruning is strictly dominated by Q4_K_M/IQ4_XS. | K1 |
| D12-20 | research/deep-dives/intake-20261212-dec12/d04-lookatmyquant-nanoquant-gptqmodel.md | Decline NanoQuant sub-1-bit compression and AVX-512 popcount kernel work (intake-3923, 3924): binary-weight/float-activation does not reduce to popcount, quality lags IQ3/IQ4, and repo has unsafe weights_only=False fallback. | K2 |
| D12-21 | research/deep-dives/intake-20261212-dec12/d07-blackwellsmatter-and-alloy.md | Decline blackwellsmatter Blackwell SASS claims as verified hardware evidence (intake-3934, 3935): cloned repo contains publication markdown only with no CUDA/PTX/SASS probe source plus sudo NVIDIA driver instructions. | K3 |
| D12-22 | research/deep-dives/intake-20261212-dec12/d12-stepjepa-and-translatent.md | Decline StepJEPA (intake-3946, 3947), TransLatent (intake-3950, 3951), Code as Pixels (intake-3952..3954), and MPEG-Diffusion (intake-3955..3958) as out-of-scope or non-actionable for EPYC/MI210 LLM serving. | K4, K5 |

## Paste-ready `handoff_box.py --brief` specs (post-approval Stage 4)

- **HIP-MULTIGPU-RECEIVER-PROMPT-1** (`P1`, `--where epyc-llama`, owner `handoffs/active/kernel-champion-and-promotion.md`, lane `S1 (post-v12-freeze / s1-v13-candidate)`): `handoff_box.py add --handoff handoffs/active/kernel-champion-and-promotion.md --where epyc-llama --brief` -> `- [ ] **HIP-MULTIGPU-RECEIVER-PROMPT-1** [inference] Profile 2x MI210 -sm layer prompt micro-batch launch-queue starvation (rocprofv3) and HIP graph first_node_ptr-only thrashing on s1-v13-candidate (3443d45ce ggml-cuda.cu:3505,3572,7701 lacks both PR #34389 receiver prompt capture and PR #31004 shape-keyed multi-graph cache while GGML_HIP_GRAPHS defaults ON); prototype bounded shape-keyed HIP graph cache and/or capture-safe receiver prompt graphs ONLY if launch blocking or graph rebuild accounts for >=5% of split-prompt wall time (require bit-exact parity, bounded VRAM over alternating-topology soak, >=3% warm TTFT improvement, <=2% decode regression).`
- **HIP-AR-SDMA-AND-LAYOUT-PROXY-1** (`P1`, `--where epyc-inference-research`, owner `handoffs/active/kernel-champion-and-promotion.md`, lane `S1 (2x MI210)`): `handoff_box.py add --handoff handoffs/active/kernel-champion-and-promotion.md --where epyc-inference-research --brief` -> `- [ ] **HIP-AR-SDMA-AND-LAYOUT-PROXY-1** [inference] Run a two-part 2x MI210 multi-GPU measurement gate on s1-v13-candidate (3443d45ce): (a) quarter-model representative-layer parallelism proxy comparing -sm layer vs -sm tensor vs DP2 on cached-prefix agent traffic before further kernel tuning (intake-3933); (b) measure CU-kernel vs host-staged vs SDMA copy-engine AllReduce payload crossover under live MoE GEMM overlap with rocprofv3 engine attribution (intake-3932, 3961 MI210 11.3% avg / 23% peak overlap slowdown, 3962, 3973, 3974; 6 warmups + 9 paired samples; adopt ONLY if an arm improves dependent latency >=3% with <=2% serving p95 regression).`
- **DSPARK-ANCHOR-STRIDED-VIEW-1** (`P2`, `--where epyc-llama`, owner `handoffs/active/speculative-decoding.md`, lane `S1 / S2 (s1-v13-candidate)`): `handoff_box.py add --handoff handoffs/active/speculative-decoding.md --where epyc-llama --brief` -> `- [ ] **DSPARK-ANCHOR-STRIDED-VIEW-1** [inference] Port upstream llama.cpp PR #34357 (intake-3927) onto s1-v13-candidate (3443d45ce) to replace confirmed all-thread CPU ggml_cont_1d anchor-ID materialization in the Inkling-2-Mini / DSpark draft path with ggml_get_rows plus strided view while preserving norm, mask, and reservation contracts; require bit-exact greedy token parity, unchanged acceptance length, and paired ABBA decode speedup (no regression >0.5%) on Inkling-2-Mini.`
- **DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1** (`P2`, `--where epyc-inference-research`, owner `handoffs/active/speculative-decoding.md`, lane `S2 (CPU/offline)`): `handoff_box.py add --handoff handoffs/active/speculative-decoding.md --where epyc-inference-research --brief` -> `- [ ] **DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1** [non-inference] Run a zero-training mixed-precision drafter quantization A/B via existing llama-quantize --tensor-type-file (3443d45ce quantize.cpp:124,150) comparing Q8_0 vs KLD+imatrix vs cleanly reimplemented OPQSpec-style composite sensitivity ranking (saliency-weighted error + KL + cosine; DO NOT vendor intake-3972 code which lacks a repo LICENSE; PEARL pre-verification scheduler ruled out for shared-KV DFlash2/MTP) on Qwen4-35B-A3B DFlash2/MTP drafter at d1k and d26k; adopt ONLY if acceptance holds within -0.005 and paired decode improves >=2% at both d1k and d26k.`
- **DS41F-PREFETCH-BYPASS-REPLAY-1** (`P3`, `--where epyc-inference-research`, owner `handoffs/active/deepseek-v41-flash-evaluation.md`, lane `S2 (offline replay)`): `handoff_box.py add --handoff handoffs/active/deepseek-v41-flash-evaluation.md --where epyc-inference-research --brief` -> `- [ ] **DS41F-PREFETCH-BYPASS-REPLAY-1** [non-inference] Extend DS41-VERIFY-1 offline cache replay on recorded DS41F 468B routing traces (intake-3915, 3917, 3918, 3968) to reconcile UMA-MoE vs Capacity-Law Serving (intake-3968 proved lag-2 equals LRU at cap=2k and its simulator lacked a bypass arm and excluded prefetch bytes): compare LRU, bypass/staging prefetch, admit-on-second-touch, and a causal next-layer predictor counting ALL demand+prefetch bytes, plus offline NUMA1/2 PCIe Gen4 mapped-vs-staged vs Zen 5 AVX-512 hot/overflow branch crossover model; stop as DROP unless a policy cuts total transferred bytes >=5% vs LRU.`
- **LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1** (`P4`, `--where epyc-inference-research`, owner `handoffs/active/quantization-and-low-bit.md`, lane `S3 / S2 (offline)`): `handoff_box.py add --handoff handoffs/active/quantization-and-low-bit.md --where epyc-inference-research --brief` -> `- [ ] **LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1** [non-inference] Audit LookAtMyQuant v4 8-octile live-routing RCO allocation (intake-3919, 3920, 3965; 1,043 groups) on Qwen4-35B-A3B without mutating production GGUFs: intake-3965 showed standard GGUF --tensor-type assignment loses per-expert dimensions on stacked 3D MoE tensors; quantify whole-tensor RCO KLD delta vs IQ4_XS/IQ3_XXS, scope exact per-expert quant extension cost if needed, and compute wave64 gfx90a LDS bank-conflict overhead for an 8 KiB FP16 trellis LUT vs cached-global EXL3 (exl3.cu) before any kernel work (stop if whole-tensor RCO delta <0.005 KLD or LDS stall overhead >10%).`
- **ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1** (`P4`, `--where epyc-inference-research`, owner `handoffs/active/quantization-and-low-bit.md`, lane `S2 (offline CPU screen)`): `handoff_box.py add --handoff handoffs/active/quantization-and-low-bit.md --where epyc-inference-research --brief` -> `- [ ] **ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1** [non-inference] Run an offline CPU-first feasibility screen of rot-lut4+6 (intake-3910, 3911, 3912; 256-wide Walsh-Hadamard rotation + per-matrix signed int8 LUT 8/32 levels + fixed K32 fold order; target-pack quality gate still unrun upstream and strix-trellis intake-3966 rejects gfx90a): benchmark a 1-layer calibrated Zen 5 AVX-512 VNNI decode + hoisted Hadamard microkernel and KLD against our IQ4_XS/Q4_K baseline, plus wave64 gfx90a VGPR/occupancy budget check; stop as DROP unless rot-lut beats IQ4_XS on both KLD and Zen 5 throughput.`
- **QSA-1M-CEILING-AND-CLOCK-REPLAY-1** (`P5`, `--where epyc-inference-research`, owner `handoffs/active/long-context-program.md`, lane `S2 (Stage 0 offline) -> S1 (Stage 1 MI210)`): `handoff_box.py add --handoff handoffs/active/long-context-program.md --where epyc-inference-research --brief` -> `- [ ] **QSA-1M-CEILING-AND-CLOCK-REPLAY-1** [inference] Two-stage INF-59 long-context KV residency gate on post-v13 production quant Qwen4-35B-A3B-Q4_K_M (intake-3908 BasinKV, 3909 Strata-DualGPU, 3921/3922 nanoattention): Stage 0 (S2 offline, 0 GPU) replays recorded 32K/130K QSA-TOPK-ORDER-REPEAT-1 index dumps through a 1,024-pool CLOCK residency simulator to bound host-PCIe miss rate vs Strata exact streaming and BasinKV sparse offload; Stage 1 (S1 single MI210) measures Qwen4-35B-A3B-Q4_K_M q8_0 K + q4_0 V resident decode ceiling and top-k kernel share at 256K/512K/1M (consider PCIe KV offload ONLY if HBM2e exhausts before target depth AND Stage 0 proves <=2 ms/tok PCIe transfer budget).`
- **AKX-PRIMITIVE-CATALOG-CONTRACTS-1** (`P6`, `--where epyc-root`, owner `handoffs/active/autokernel-akx-program.md`, lane `S3 (offline, respects op-ak-hold)`): `handoff_box.py add --handoff handoffs/active/autokernel-akx-program.md --where epyc-root --brief` -> `- [ ] **AKX-PRIMITIVE-CATALOG-CONTRACTS-1** [non-inference] Inventory existing tested gfx90a (exl3.cu, fattn-gqa-verify.cu, wave64_s_memrealtime_probe.hpp) and Zen 5 AVX-512 (quants.c, repack.cpp) primitives and build a provenance-keyed primitive catalogue adopting Kernel Contracts' 8-part silicon-agnostic contract record (intake-3971: id, scope, pre, post, tolerance, oracle, measurement_protocol, violation_signature) + stub/bad/good three-state calibration + Apache-2.0 ashiba-verify-style JSONL trace & optional k=10 batched Freivalds tolerance check alongside our strict bit-exact gates (intake-3936, 3971, 3976; excludes intake-3936[1] no-audited anchor; zero autonomous AutoKernel loop activation under op-ak-hold).`
- **UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1** (`P7`, `--where epyc-orchestrator`, owner `handoffs/active/harness-program.md`, lane `S3 (offline)`): `handoff_box.py add --handoff handoffs/active/harness-program.md --where epyc-orchestrator --brief` -> `- [ ] **UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1** [non-inference] Harden epyc-orchestrator tool execution grounded in Loop v0.7.1 source inspection (intake-3943; PDF intake-3944 remains stage1-unverified with zero numbers cited): (a) add tail-preserving bounded shell/tool output truncation that spills full output to a file path returned to the model (complementing open UFH14-TOOLS-1); (b) audit and enforce fail-closed refusal in tool_policy.py + side_effect_journal.py whenever a policy decision record or journal write fails, plus monotonic parent-policy inheritance for child agents.`
- **CDOPD-OPSD-GATES-AND-ES-ARM-1** (`P8`, `--where epyc-root`, owner `handoffs/active/colab-training-program.md`, lane `S3 (offline governance — 0 Colab GPU-h)`): `handoff_box.py add --handoff handoffs/active/colab-training-program.md --where epyc-root --brief` -> `- [ ] **CDOPD-OPSD-GATES-AND-ES-ARM-1** [non-inference] Update held COLAB-DISTILL-DWC-CDOPD-PILOT-1 specification (stays HOLD until serving stack stabilizes; ZERO new Colab jobs or GPU-hours added) with: (a) mandatory OPSD thinking-collapse gates G1-G6 from intake-3949 (forbid own-rollout teacher privileged context, difficulty-tiered reasoning-length/accuracy collapse stop, adversarial malicious-context jailbreak-inheritance delta check, multi-seed held-out gate); and (b) register Evolution Strategies at Scale v3 (intake-563 re-encounter, forward-only N=30 fixed hyperparams, 2PL vs 8PL FLOPs/sample) as an optional backprop-free third comparator arm within the existing held pilot envelope.`
- **SPEECH-GPU1-PLACEMENT-SLO-CHECK-1** (`P9`, `--where epyc-orchestrator`, owner `handoffs/active/speech-and-multimodal.md`, lane `S3 / S1 (placement audit)`): `handoff_box.py add --handoff handoffs/active/speech-and-multimodal.md --where epyc-orchestrator --brief` -> `- [ ] **SPEECH-GPU1-PLACEMENT-SLO-CHECK-1** [non-inference] Before evaluating any Edro-style cooperative HIP memory-throttle or ROCm CU-masking port (intake-3931), verify whether physical device separation on our live 2x MI210 host (GPU1 or Zen 5 EPYC for whisper.cpp / qwentts.cpp vs GPU0/dual-GPU LLM scheduling) already meets both LLM p95 and speech latency SLOs and codify the placement rule in speech-and-multimodal.md and stack-lifecycle-program.md (zero HIP kernel modification unless single-GPU co-location is proven unavoidable).`
- **COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1** (`P10`, `--where epyc-inference-research`, owner `handoffs/active/colab-training-program.md`, lane `Colab Ultra 20x (~2-3 G4-h, throwaway VM)`): `handoff_box.py add --handoff handoffs/active/colab-training-program.md --where epyc-inference-research --brief` -> `- [ ] **COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1** [non-inference] Operator-approved exemption of Tsuki's closed-form Woodbury null-space ridge optimizer (intake-3937; distinct from backprop LoRA GRPO) from the HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO block: run a bounded ~2-3 G4-h Colab Ultra 20x smoke strictly inside an isolated throwaway Colab VM (never bind the unauthenticated 0.0.0.0 logging proxy on a shared/host network), enforcing OPSD collapse/jailbreak gates G1-G6 (intake-3949), multi-seed (>=2) evaluation on non-self-authored held-out tasks, and offline BF16->GGUF merge survival on post-v13 production Qwen4-35B-A3B-Q4_K_M comparing pure Q4_K_M vs mixed Q4_K_M-experts + Q8_0 on only the 80 overlay dense projections (o_proj/out_proj/shared_expert.down_proj via --tensor-type) for local MI210 KLD and held-out verification.`
- **VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1** (`P11`, `--where epyc-inference-research`, owner `handoffs/active/speech-and-multimodal.md`, lane `S2 / S3 (CPU ONNX offline screen)`): `handoff_box.py add --handoff handoffs/active/speech-and-multimodal.md --where epyc-inference-research --brief` -> `- [ ] **VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1** [non-inference] Screen NeuDecide (intake-3945; 55M / 43 MB Apache-2.0 streaming ONNX CPU speech-to-tool-call model, weights pinned by SHA-256) on Zen 5 EPYC CPU behind VAD over a <=10-tool preselected English orchestrator command subset (matching src/tools/surface_cap.py 4-12 per-role tool caps) plus an explicit no_action fallback to whisper.cpp -> /v1/voice/turn; measure single-thread/4T EPYC latency, false-trigger rate on ambient noise and open-ended conversational speech, tool-name accuracy, and JSON argument exact-match accuracy (adopt ONLY if false-trigger <=2%, exact-match >=85% on bounded commands, and latency beats whisper.cpp cascade).`

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-3908",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / QSA-1M-CEILING-AND-CLOCK-REPLAY-1 screens BasinKV host-PCIe KV offload via offline CLOCK replay and MI210 256K-1M resident ceiling."
      ]
    },
    {
      "id": "intake-3909",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / QSA-1M-CEILING-AND-CLOCK-REPLAY-1 compares Strata exact KV streaming miss budget against MI210 resident HBM2e ceiling."
      ]
    },
    {
      "id": "intake-3910",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1 screens Strix Halo rot-lut4+6 math on Zen 5 VNNI + gfx90a wave64; M5 notes checkpoint SHA-256 provenance already aligned with SEC-GGUF."
      ]
    },
    {
      "id": "intake-3911",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1 evaluates rot-lut.md 256-wide Hadamard + signed int8 LUT + K32 fold against IQ4_XS."
      ]
    },
    {
      "id": "intake-3912",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1 tracks Qwen4-35B-A3B rot-lut4+6 pack (upstream quality gate pending)."
      ]
    },
    {
      "id": "intake-3913",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M5 monitor-only: Qwen4-35B-A3B MTP Q8_0 relayout pack provenance noted; local stack already serves native Qwen4 MTP."
      ]
    },
    {
      "id": "intake-3914",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M5 monitor-only: Inkling-2-Mini rot-lut4+6 pack tracked under P4 math screen outcome."
      ]
    },
    {
      "id": "intake-3915",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / DS41F-PREFETCH-BYPASS-REPLAY-1 tests UMA-MoE next-layer prediction with full demand+prefetch byte accounting on DS41F traces."
      ]
    },
    {
      "id": "intake-3916",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / DS41F-PREFETCH-BYPASS-REPLAY-1 evaluates uma-moe single-copy tiering against discrete MI210 PCIe Gen4 staged/mapped paths."
      ]
    },
    {
      "id": "intake-3917",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / DS41F-PREFETCH-BYPASS-REPLAY-1 resolves Capacity-Law lag-2=LRU simulator artifact on DS41F 468B traces."
      ]
    },
    {
      "id": "intake-3918",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / DS41F-PREFETCH-BYPASS-REPLAY-1 models Alcor-style EPYC 9655 AVX-512 hot/overflow branch execution alongside 2x MI210."
      ]
    },
    {
      "id": "intake-3919",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1 evaluates LookAtMyQuant v4 Qwen4 collection allocation principles."
      ]
    },
    {
      "id": "intake-3920",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1 audits 8-octile live-routing RCO (1,043 groups) and 8 KiB LDS LUT cost on gfx90a."
      ]
    },
    {
      "id": "intake-3921",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / QSA-1M-CEILING-AND-CLOCK-REPLAY-1 benchmarks MI210 QSA top-k share at 256K-1M alongside nanoattention v0.3.85 radix top-512 reference."
      ]
    },
    {
      "id": "intake-3922",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / QSA-1M-CEILING-AND-CLOCK-REPLAY-1 uses Standard Harness 4K-1M flatness context as baseline target for single-MI210 ceiling measurement."
      ]
    },
    {
      "id": "intake-3923",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2 declines NanoQuant sub-1-bit binary factorization: binary-weight/float-activation does not reduce to AVX-512 popcount and lags IQ3/IQ4."
      ]
    },
    {
      "id": "intake-3924",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2 declines SamsungLabs/NanoQuant: unsafe weights_only=False fallback + remote-code loading; dominated by IQ3/IQ4/EXL3."
      ]
    },
    {
      "id": "intake-3925",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitor-only: GPTQModel PR #7977 FP64 triangular solve has no local Torch consumer and contains an all-False unused-triangle unit-test defect."
      ]
    },
    {
      "id": "intake-3926",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitor-only: triangular-solve.md lane-per-RHS design indexed if local GPTQ calibration ever enters scope."
      ]
    },
    {
      "id": "intake-3927",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / DSPARK-ANCHOR-STRIDED-VIEW-1 ports PR #34357 strided-view anchor fix onto s1-v13-candidate Inkling/DSpark path."
      ]
    },
    {
      "id": "intake-3928",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / HIP-MULTIGPU-RECEIVER-PROMPT-1 profiles 2x MI210 -sm layer prompt launch starvation ahead of any PR #34389 HIP port."
      ]
    },
    {
      "id": "intake-3929",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitor-only: PR #34392 BF16 short-K mat-vec has zero hot BF16 drafter tensors in our Q8_0/Q4_K/IQ4_XS/MXFP4 serving lineup."
      ]
    },
    {
      "id": "intake-3930",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitor-only: Flash-GDN2 targets GDN2 decoupled erase/write (Qwen4 serves GDN1); local gdn_ch_scan already saturates MI210 CUs."
      ]
    },
    {
      "id": "intake-3931",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 / SPEECH-GPU1-PLACEMENT-SLO-CHECK-1 verifies physical 2x MI210 GPU1/CPU speech separation before any Edro HIP throttle port."
      ]
    },
    {
      "id": "intake-3932",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / HIP-AR-SDMA-AND-LAYOUT-PROXY-1 tests SDMA copy-engine vs CU AllReduce crossover under MoE GEMM overlap on 2x MI210."
      ]
    },
    {
      "id": "intake-3933",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / HIP-AR-SDMA-AND-LAYOUT-PROXY-1 applies K3.1P quarter-model representative-layer parallelism-first proxy on 2x MI210."
      ]
    },
    {
      "id": "intake-3934",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 declines blackwellsmatter claims as unverified hardware evidence (no probe source code in repo; general probe discipline absorbed into P6)."
      ]
    },
    {
      "id": "intake-3935",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 declines kacper-daftcode/blackwellsmatter: contains publication markdown only without CUDA/PTX/SASS probe source + sudo NVIDIA driver commands."
      ]
    },
    {
      "id": "intake-3936",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / AKX-PRIMITIVE-CATALOG-CONTRACTS-1 applies Alloy execution-tested primitive catalogue pattern to gfx90a + Zen 5 AVX-512 under op-ak-hold (excludes no-audited anchor intake-3936[1])."
      ]
    },
    {
      "id": "intake-3937",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 / COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1 tests Tsuki closed-form Woodbury ridge overlay (~2-3 G4-h throwaway Colab VM, G1-G6 OPSD gates, pure Q4_K_M vs 80-dense-Q8_0 GGUF merge survival)."
      ]
    },
    {
      "id": "intake-3938",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitor-only: HC-Cascade v4.0 regresses uncapped 32k LiveCodeBench v6 (76.7%->71.7% at 0.79x tok/s) on single-author NVFP4 TandemEngine."
      ]
    },
    {
      "id": "intake-3939",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitor-only: MixLoop depth-specific LoRA/loop scheduling requires engine changes unwarranted while looped Qwen4 regresses coding."
      ]
    },
    {
      "id": "intake-3940",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitor-only: LoopBit 4B ternary looped model recovers only 43% of bf16 AIME and is non-MoE."
      ]
    },
    {
      "id": "intake-3941",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitor-only: LoopExit prefill early exit requires retrofit training (cannot apply to frozen sidecars)."
      ]
    },
    {
      "id": "intake-3942",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 declines CoVeR layer-pruning Colab pilot: unservable non-linear low-rank residual in llama.cpp and 4.22 pp loss at 20% pruning dominated by Q4_K_M/IQ4_XS."
      ]
    },
    {
      "id": "intake-3943",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1 extracts tail-preserving shell output spill, fail-closed journal/policy refusal, and monotonic child policy inheritance from repos/loop source."
      ]
    },
    {
      "id": "intake-3944",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M6 quarantined stage1-unverified standalone PDF technical report (pre-release v0.7.0 allow-all/no-sandbox numbers excluded from Stage-3 proof)."
      ]
    },
    {
      "id": "intake-3945",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speech-and-multimodal.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 / VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1 screens NeuDecide 55M ONNX CPU model behind VAD over <=10 preselected English commands (matching surface_cap.py 4-12 caps) + no_action fallback."
      ]
    },
    {
      "id": "intake-3946",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4 declines StepJEPA: supervised <=1B only, code unreleased, CoT wins GSM8k +15.3 and Sym. Deduction."
      ]
    },
    {
      "id": "intake-3947",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4 declines StepJEPA project page: companion to declined intake-3946."
      ]
    },
    {
      "id": "intake-3948",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1 tests clean-room composite sensitivity ranking via --tensor-type-file (narrowed EAGLE-4 gain +1.7% apples-to-apples)."
      ]
    },
    {
      "id": "intake-3949",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / CDOPD-OPSD-GATES-AND-ES-ARM-1 embeds OPSD collapse/jailbreak-inheritance kill gates G1-G6 into held COLAB-DISTILL-DWC-CDOPD-PILOT-1."
      ]
    },
    {
      "id": "intake-3950",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4 declines TransLatent: interpretability focus requiring second-model forward pass; low serving relevance."
      ]
    },
    {
      "id": "intake-3951",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K4 declines poloclub/TransLatent repo: companion to declined intake-3950."
      ]
    },
    {
      "id": "intake-3952",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 declines Code as Pixels (relevance: none): image diffusion only, zero LLM serving value."
      ]
    },
    {
      "id": "intake-3953",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 declines code_as_pixels site (relevance: none): companion to intake-3952."
      ]
    },
    {
      "id": "intake-3954",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 declines Hongyang-Du/code_as_pixels repo (relevance: none; AST exec sandbox flagged unsafe)."
      ]
    },
    {
      "id": "intake-3955",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 declines Roblox/MPEG-Diffusion repo (relevance: none): video diffusion only."
      ]
    },
    {
      "id": "intake-3956",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 declines Roblox/mpeg-diffusion HF card (relevance: none): video diffusion weights."
      ]
    },
    {
      "id": "intake-3957",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 declines mpeg-diffusion project page (relevance: none): video diffusion only."
      ]
    },
    {
      "id": "intake-3958",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 declines MPEG-Diffusion paper (relevance: none): video diffusion denoising speedup only."
      ]
    },
    {
      "id": "intake-3959",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M6 quarantined stage1-unverified inline X thread (@cobrax91310 BasinKV vs Strata); zero numbers cited in Stage-3 plan."
      ]
    },
    {
      "id": "intake-3960",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M6 quarantined stage1-unverified inline X post (@KireiStudios Strix Halo); zero numbers cited in Stage-3 plan."
      ]
    },
    {
      "id": "intake-3961",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / HIP-AR-SDMA-AND-LAYOUT-PROXY-1 grounds 2x MI210 overlap study on empirical MI210 11.3% avg / 23% peak compute-comm slowdown."
      ]
    },
    {
      "id": "intake-3962",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / HIP-AR-SDMA-AND-LAYOUT-PROXY-1 adopts MI300X GPU DMA/copy-engine experimental design for MI210 SDMA vs CU crossover."
      ]
    },
    {
      "id": "intake-3963",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M5 monitor-only: mKernel targets multi-node fused compute/comm and audit flagged unsafe remote pattern-kill cleanup."
      ]
    },
    {
      "id": "intake-3964",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M5 monitor-only: UCCL-EP targets multi-node MoE dispatch/combine beyond our 2x MI210 single-node host."
      ]
    },
    {
      "id": "intake-3965",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1 incorporates lookatmyquant finding that whole-tensor GGUF mapping loses per-expert dimensions."
      ]
    },
    {
      "id": "intake-3966",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1 records that strix-trellis explicitly rejects gfx90a, motivating offline screen before any wave64 port."
      ]
    },
    {
      "id": "intake-3967",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitor-only: GPTQModel PR #7966 differentiable unit-lower precursor has no local Torch consumer and requires PR #7970 alignment fix."
      ]
    },
    {
      "id": "intake-3968",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / DS41F-PREFETCH-BYPASS-REPLAY-1 fixes capacity-law-serving simulator gap (no bypass arm, lag-2==LRU at cap=2k, uncounted prefetch bytes)."
      ]
    },
    {
      "id": "intake-3969",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / HIP-MULTIGPU-RECEIVER-PROMPT-1 grounds eager prompt launch-queue starvation profile in #34388 and confirmed 3443d45ce warmup parity."
      ]
    },
    {
      "id": "intake-3970",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitor-only: FlashQLA truncation is approximate, reintroduces 1/gamma avoided by C8-6, and yields ~5% E2E TTFT."
      ]
    },
    {
      "id": "intake-3971",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / AKX-PRIMITIVE-CATALOG-CONTRACTS-1 adopts Kernel Contracts' 8-part silicon-agnostic contract record and three-state calibration."
      ]
    },
    {
      "id": "intake-3972",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1 reimplements composite sensitivity cleanly (no OPQSpec repo LICENSE) and excludes PEARL scheduler for shared-KV drafters."
      ]
    },
    {
      "id": "intake-3973",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / HIP-AR-SDMA-AND-LAYOUT-PROXY-1 applies AMD multi-GPU PCIe/NUMA/coherence measurement controls from 2410.00801v1."
      ]
    },
    {
      "id": "intake-3974",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / HIP-AR-SDMA-AND-LAYOUT-PROXY-1 incorporates MSCCL++ ROCm HIP proxy/semaphore engine-attribution caveats (runtime SDMA selection vs separate accumulate kernel)."
      ]
    },
    {
      "id": "intake-3975",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / HIP-MULTIGPU-RECEIVER-PROMPT-1 covers confirmed absence of PR #31004 shape-keyed multi-graph caching in 3443d45ce under default-ON GGML_HIP_GRAPHS."
      ]
    },
    {
      "id": "intake-3976",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / AKX-PRIMITIVE-CATALOG-CONTRACTS-1 adopts Apache-2.0 ashiba-verify event-tagged JSONL trace schema and optional k=10 batched Freivalds oracle."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Eliminate split-prompt host launch starvation, HIP graph thrashing, and sub-optimal 2x MI210 layout/AllReduce overlap on s1-v13-candidate without mutating frozen production-consolidated-v12.",
      "implementation_ref": "epyc-llama@3443d45ce: ggml/src/ggml-cuda/ggml-cuda.cu:3505,3572,7701, common.cuh:1618,1629 & allreduce path",
      "gap": "3443d45ce lacks PR #34389 receiving-GPU prompt graph capture and PR #31004 shape-keyed multi-graph caching while GGML_HIP_GRAPHS defaults ON; MI210 compute-comm overlap slowdown (11.3% avg / 23% peak in intake-3961) lacks rocprofv3 engine-attributed SDMA vs CU AllReduce crossover and cached-prefix 2x MI210 layout proxy data.",
      "operational_change": "Profile split-prompt launch/graph overhead via rocprofv3 (gating any HIP graph patch at >=5% wall share), benchmark quarter-model -sm layer/-sm tensor/DP2 proxy, and measure CU vs staged vs SDMA AllReduce under MoE GEMM overlap.",
      "benefit_direction": "Higher 2x MI210 warm prompt throughput and lower multi-GPU AllReduce latency interference while keeping frozen v12 untouched.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "S1 2x MI210 on s1-v13-candidate CoW worktree; frozen v12 untouched; bit-exact parity + bounded VRAM soak + >=3% improvement gates.",
      "closure_basis": "Both HIP-MULTIGPU-RECEIVER-PROMPT-1 and HIP-AR-SDMA-AND-LAYOUT-PROXY-1 file verified rocprofv3 + paired measurement receipts with KEEP/DROP verdicts."
    },
    "P2": {
      "project_objective": "Cut CPU-side DSpark draft overhead and test zero-training sensitivity-ranked mixed-precision drafter GGUFs on Qwen4-35B-A3B without introducing unverified code or latency regressions.",
      "implementation_ref": "epyc-llama@3443d45ce: src/models/inkling2-loop.cpp & tools/quantize/quantize.cpp:124,150 (--tensor-type-file)",
      "gap": "Inkling-2-Mini DSpark path still executes all-thread CPU ggml_cont_1d anchor materialization fixed by PR #34357; mixed-precision DFlash2/MTP drafters have not been tested with composite sensitivity tensor-type ranking across d1k and d26k.",
      "operational_change": "Port PR #34357 strided view onto s1-v13-candidate and run a clean-room OPQSpec-style sensitivity-ranked --tensor-type-file A/B on S2.",
      "benefit_direction": "Faster Inkling-2-Mini speculative decode (unchanged acceptance) and higher DFlash2/MTP decode tok/s at matched acceptance.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "S1/S2 paired ABBA verification on s1-v13-candidate; clean-room ranker (no vendored intake-3972 code); PEARL pre-verification excluded for shared-KV drafters.",
      "closure_basis": "DSPARK-ANCHOR-STRIDED-VIEW-1 and DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1 close with paired parity/acceptance/speed receipts."
    },
    "P3": {
      "project_objective": "Resolve the UMA-MoE vs Capacity-Law Serving MoE prefetch discrepancy on real DS41F 468B routing traces and bound EPYC 9655 CPU hot-expert offload crossover before touching kernels.",
      "implementation_ref": "epyc-inference-research: DS41-VERIFY-1 trace replay & handoffs/active/deepseek-v41-flash-evaluation.md (Wrap-Up #298 22.08/20.80 t/s)",
      "gap": "Capacity-Law's lag-2=LRU finding came from a simulator lacking a bypass arm and omitting prefetch bytes; DS41F 468B lacks a matched demand+prefetch byte accounting replay and NUMA1/2 PCIe vs AVX-512 branch crossover model.",
      "operational_change": "Extend DS41-VERIFY-1 offline replay with bypass/staging, admit-on-second-touch, causal next-layer prediction (all bytes counted), and CPU overflow crossover modeling.",
      "benefit_direction": "Prevents wasted kernel engineering on net-negative prefetchers or unlocks >=5% PCIe+DDR byte savings on DS41F 468B.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "S2 offline CPU replay on existing recorded DS41F routing traces; zero GPU time required; stop if <5% total byte reduction.",
      "closure_basis": "DS41F-PREFETCH-BYPASS-REPLAY-1 files verified trace replay + crossover receipt with KEEP/DROP verdict."
    },
    "P4": {
      "project_objective": "Screen high-leverage low-bit quantization principles (LookAtMyQuant 8-octile live-routing RCO and rot-lut4+6 Hadamard+int8 LUT) offline before committing any gfx90a or Zen 5 kernel engineering.",
      "implementation_ref": "epyc-llama@3443d45ce: ggml/src/ggml-cuda/exl3.cu, ggml/src/ggml-cpu/arch/x86/quants.c & handoffs/active/quantization-and-low-bit.md",
      "gap": "Whole-tensor GGUF --tensor-type mapping drops per-expert routing axes needed by 8-octile RCO (intake-3965), and rot-lut4+6 lacks both an upstream quality gate and any Zen 5 VNNI or gfx90a wave64 measurement.",
      "operational_change": "Run offline Qwen4 RCO allocation/axis audit + gfx90a 8 KiB LDS bank-conflict screen and 1-layer Zen 5 AVX-512 VNNI rot-lut vs IQ4_XS KLD/throughput screen.",
      "benefit_direction": "Identifies whether per-expert RCO or rot-lut delivers genuine quality/speed Pareto gains over IQ4_XS/EXL3 on MI210/Zen 5, or drops them cheaply offline.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "S2/S3 offline scripts only; zero production GGUF or frozen v12 mutations; explicit KLD and throughput kill thresholds.",
      "closure_basis": "LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1 and ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1 file offline receipts with GO/DROP verdicts."
    },
    "P5": {
      "project_objective": "Measure Qwen4-35B-A3B's actual resident MI210 long-context ceiling up to 1M tokens and bound PCIe KV-offload miss cost offline before porting BasinKV or Strata KV streaming.",
      "implementation_ref": "epyc-llama@3443d45ce: QSA W25D_Q8V2 / GGML_HIP_QSA_TOPK_SORT & handoffs/active/long-context-program.md",
      "gap": "Local QSA decode measurements stop at 130K tokens; neither the 256K-1M single-MI210 resident ceiling nor the 1,024-pool CLOCK host-PCIe miss rate on recorded QSA dumps has been measured.",
      "operational_change": "Run Stage 0 offline CLOCK replay on existing 32K/130K index dumps (S2), then Stage 1 single-MI210 256K/512K/1M resident ceiling + top-k share measurement (S1).",
      "benefit_direction": "Establishes whether MI210 64 GiB HBM2e + QSA already covers target depths or justifies a bounded PCIe KV-offload lane.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Stage 0 offline S2 first; Stage 1 S1 single MI210; zero BasinKV/Strata port unless HBM2e exhausts AND Stage 0 miss transfer <=2 ms/tok.",
      "closure_basis": "QSA-1M-CEILING-AND-CLOCK-REPLAY-1 files Stage 0 + Stage 1 receipts with explicit GO/DROP verdict for KV offload."
    },
    "P6": {
      "project_objective": "Improve manual/agentic gfx90a and Zen 5 AVX-512 kernel correctness and authoring efficiency via an execution-tested primitive catalogue and formal contract receipts while keeping op-ak-hold intact.",
      "implementation_ref": "epyc-root: handoffs/active/autokernel-akx-program.md, docs/guides/kernel-performance-runbook.md, scripts/autokernel/wave64_s_memrealtime_probe.hpp",
      "gap": "Tested gfx90a MFMA/LDS and Zen 5 AVX-512 primitives are scattered across source files without a unified provenance-keyed contract schema, three-state calibration triple, or machine-readable JSONL trace format.",
      "operational_change": "Create a provenance-keyed primitive catalogue adopting Kernel Contracts' 8-part record, stub/bad/good calibration, and Apache-2.0 ashiba-verify-style JSONL/Freivalds schema.",
      "benefit_direction": "Reduces kernel-authoring iteration cost and catches subtle precision/FTZ/shape regressions earlier without enabling any autonomous search daemon.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "S3 offline docs/schema/unit-tests in epyc-root; strictly respects op-ak-hold (zero autonomous loop launch); excludes intake-3936[1] no-audited anchor.",
      "closure_basis": "AKX-PRIMITIVE-CATALOG-CONTRACTS-1 passes offline schema + calibration-triple unit tests and lands cleanly in epyc-root."
    },
    "P7": {
      "project_objective": "Harden epyc-orchestrator shell/tool output bounding and policy/journal failure semantics using clean patterns extracted from Loop v0.7.1 source code.",
      "implementation_ref": "epyc-orchestrator@15f627f1: src/tool_policy.py, src/side_effect_journal.py & handoffs/active/harness-program.md",
      "gap": "Shell/tool truncation does not yet systematically preserve output tails while spilling full output to an inspectable file path, and write-failure fail-closed enforcement plus monotonic child-agent policy tightening need explicit regression coverage.",
      "operational_change": "Implement tail-preserving shell output spill and audit/enforce fail-closed refusal on policy/journal write error plus monotonic child-policy inheritance.",
      "benefit_direction": "Lower prompt token waste from verbose shell outputs and stronger safety/audit guarantees in epyc-orchestrator.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "S3 offline implementation + targeted pytest and ruff in epyc-orchestrator; zero reliance on stage1-unverified PDF intake-3944 numbers.",
      "closure_basis": "UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1 passes targeted pytest + ruff covering tail-spill, write-failure refusal, and child policy inheritance."
    },
    "P8": {
      "project_objective": "Prevent OPSD thinking collapse and jailbreak inheritance in future specialist distillation runs and record ES v3 as a zero-backprop comparator inside the held CDOPD pilot without adding Colab burn.",
      "implementation_ref": "epyc-root: handoffs/active/colab-training-program.md (COLAB-DISTILL-DWC-CDOPD-PILOT-1, HOLD)",
      "gap": "Held COLAB-DISTILL-DWC-CDOPD-PILOT-1 lacks explicit rollout-context prohibition, difficulty-tiered reasoning-collapse stop rules, malicious-context jailbreak-inheritance tests, and a backprop-free ES v3 comparator option.",
      "operational_change": "Embed OPSD collapse kill gates G1-G6 (intake-3949) and optional ES v3 third arm (intake-563 re-encounter) into the held pilot specification.",
      "benefit_direction": "Eliminates silent thinking-collapse and safety regression risk if CDOPD ever unblocks, at 0.0 G4-h cost today.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "S3 offline doc/manifest update only; COLAB-DISTILL-DWC-CDOPD-PILOT-1 remains HOLD; ZERO new Colab jobs or GPU-hours.",
      "closure_basis": "CDOPD-OPSD-GATES-AND-ES-ARM-1 updates colab-training-program.md with G1-G6 gates and optional ES v3 comparator."
    },
    "P9": {
      "project_objective": "Protect LLM serving p95 SLOs alongside whisper.cpp/qwentts.cpp using simplest hardware isolation on 2x MI210 before investing in Edro-style GPU contention throttling.",
      "implementation_ref": "epyc-root: handoffs/active/speech-and-multimodal.md & stack-lifecycle-program.md",
      "gap": "Speech-to-GPU placement SLO margin on our newly expanded 2x MI210 topology has not been codified against single-GPU co-location contention.",
      "operational_change": "Verify GPU1/CPU physical speech placement against LLM p95 and speech latency SLOs and record placement policy.",
      "benefit_direction": "Avoids invasive HIP kernel throttle/CU-masking complexity if physical device isolation already meets all SLOs.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "S3/S1 placement audit; zero HIP kernel rewriting unless single-GPU co-location SLO breach is empirically reproduced.",
      "closure_basis": "SPEECH-GPU1-PLACEMENT-SLO-CHECK-1 files placement/SLO receipt and closes Edro port as deferred/unneeded if isolated SLOs pass."
    },
    "P10": {
      "project_objective": "Test Tsuki's closed-form Woodbury null-space ridge overlay on Qwen4-35B-A3B under an operator-approved non-GRPO exemption in a throwaway Colab VM, verifying multi-seed held-out gain, OPSD safety, and post-v13 Q4_K_M merge survival.",
      "implementation_ref": "epyc-root: handoffs/active/colab-training-program.md & Qwen4-35B-A3B-Q4_K_M (--tensor-type mixed 80-dense-Q8_0 option)",
      "gap": "Tsuki's single-seed self-authored evaluation (+7.29 pts) lacks independent multi-seed verification, G1-G6 OPSD collapse/jailbreak checks, and proof that its ~1% BF16 delta survives Q4_K_M requantization (or requires holding only the 80 overlay dense projections at Q8_0).",
      "operational_change": "Run a bounded ~2-3 G4-h Colab Ultra 20x smoke strictly inside a throwaway VM, then validate pure Q4_K_M vs mixed Q4_K_M-experts + 80-dense-Q8_0 merged GGUFs locally on MI210.",
      "benefit_direction": "Tests backprop-free continual adaptation for Qwen4-35B-A3B at tiny Colab budget (~2-3 G4-h) while isolating security/OPSD risks and preserving post-v13 Q4_K_M serving throughput.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Isolated throwaway Colab VM ONLY (never bind 0.0.0.0 proxy on host/shared network); mandatory G1-G6 OPSD collapse/jailbreak gates; multi-seed non-self-authored held-out tasks; local MI210 KLD/eval verification.",
      "closure_basis": "COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1 files Colab replication + G1-G6 + pure Q4_K_M vs 80-dense-Q8_0 local MI210 survival receipt with GO/DROP verdict."
    },
    "P11": {
      "project_objective": "Empirically screen NeuDecide as an English-majority <=10-tool fast-command voice pre-router behind VAD on Zen 5 EPYC CPU matching our orchestrator's 4-12 per-role tool caps.",
      "implementation_ref": "epyc-orchestrator@15f627f1: src/tools/surface_cap.py (max_tools=4..12) & handoffs/active/speech-and-multimodal.md",
      "gap": "NeuDecide's actual Zen 5 EPYC latency, false-trigger rate on ambient/conversational speech with a no_action tool, and JSON argument exact-match accuracy on our English preselected commands are unmeasured.",
      "operational_change": "Run an offline CPU ONNX screen on EPYC with SHA-256 pinned weights behind VAD over <=10 orchestrator commands + no_action fallback to whisper.cpp -> /v1/voice/turn.",
      "benefit_direction": "Could unlock sub-50 ms CPU voice-command dispatch for common English orchestrator commands while falling back cleanly to whisper.cpp for conversational speech.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Zero GPU; CPU ONNX Runtime on S2/S3; SHA-256 weight pinning; strict false-trigger <=2% and argument exact-match >=85% adoption gates.",
      "closure_basis": "VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1 files latency, false-trigger, and exact-match receipt vs whisper.cpp cascade with GO/DROP verdict."
    },
    "M2": {
      "project_objective": "Track GDN2 spectral bounding and sequence-parallel GDN linear-attention techniques without redundant kernel work on GDN1.",
      "implementation_ref": "epyc-llama@3443d45ce: ggml/src/ggml-cuda/gated_delta_net.cu (gdn_ch_scan, C8-6)",
      "gap": "Served Qwen3.x/Qwen4 models use GDN1 (not GDN2), local gdn_ch_scan already launches ~256 blocks across 104 MI210 CUs, and FlashQLA reintroduces 1/gamma.",
      "operational_change": "No task filed; monitor-only.",
      "benefit_direction": "Prevents redundant GDN kernel churn while retaining FlashQLA/GDN2 math if GDN2 models or >15% scan TTFT bottlenecks appear.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Reopen only if a GDN2 checkpoint enters model-evaluation-queue or Zen 5/MI210 profiling shows GDN scan >15% of TTFT.",
      "closure_basis": "Closed-with-basis as monitor-only (M2) in intake_index.yaml."
    },
    "M3": {
      "project_objective": "Avoid porting an unfinished looped-Qwen4 v4.0 checkpoint (~8-15 agent-days) while enforcing wall-clock seconds-per-completed-task + quality as the mandatory evaluation metric for all future looped/cascade models.",
      "implementation_ref": "epyc-llama@3443d45ce: LLM_KV_LOOP_* / inkling2-loop.cpp, Qwen4-35B-A3B-Q4_K_M & LOOPED-QWEN38-K0-SMOKE",
      "gap": "HC-Cascade v4.0 cut tokens -10.3% and beat stock wall-clock on 3/5 apps (plus 0.48x on tight 16k XML write), but 3.5k-cap SFT saturated late routers (L31/L35/L39), causing uncapped LiveCodeBench v6 regression (76.7% -> 71.7%) and 1.09x total 5-app wall-clock.",
      "operational_change": "No task filed yet; monitor v4.1+ retraining (and test training-free router-damping / adaptive depth levers once an uncapped-parity checkpoint lands).",
      "benefit_direction": "Prevents multi-week engine work on v4.0 while locking in fair wall-clock s/task (tokens x s/tok incl. DFlash2 lift) + capped/uncapped quality gating against post-v13 Q4_K_M.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Reopen immediately when HC-Cascade v4.1+ (or equivalent looped Qwen4 adapter) demonstrates uncapped coding parity AND net wall-clock s/completed-task speedup vs Qwen4-35B-A3B-Q4_K_M across capped (4k-6k) and uncapped regimes.",
      "closure_basis": "Closed-with-basis as monitor-only (M3) in intake_index.yaml."
    },
    "M4": {
      "project_objective": "Track upstream BF16 short-K mat-vec and FP64 triangular-solve kernels without building unused paths.",
      "implementation_ref": "epyc-llama@3443d45ce: model_registry.yaml (Q8_0/Q4_K/IQ4_XS/MXFP4 weights)",
      "gap": "No served model/drafter has hot BF16 short-K GEMVs (#34392), and no local GPTQ Torch pipeline consumes #7977/#7966 (moreover #7977's unused-triangle test is an all-False no-op).",
      "operational_change": "No task filed; monitor-only.",
      "benefit_direction": "Keeps kernel focus on active Q8_0/Q4_K/IQ4_XS/MXFP4 hot paths.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Reopen only if BF16 short-K drafters or local GPTQ/Torch GDN calibration enters active scope.",
      "closure_basis": "Closed-with-basis as monitor-only (M4) in intake_index.yaml."
    },
    "M5": {
      "project_objective": "Track multi-node EP dispatch and sidecar provenance patterns without duplicating live controls.",
      "implementation_ref": "epyc-orchestrator@15f627f1: artifact_integrity.py & 2x MI210 single-node topology",
      "gap": "UCCL-EP/mKernel target multi-node EP clusters (and mKernel uses unsafe remote pattern-kill cleanup); SEC-GGUF already pins GGUF artifact SHA-256 integrity.",
      "operational_change": "No task filed; monitor-only (NeuDecide promoted to P11).",
      "benefit_direction": "Avoids low-fit multi-node churn while keeping provenance references indexed.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Reopen only if multi-node EP hardware is added.",
      "closure_basis": "Closed-with-basis as monitor-only (M5) in intake_index.yaml."
    },
    "M6": {
      "project_objective": "Maintain clean INF-89 Colab burn accounting (+2-3 G4-h committed for operator-approved P10 Tsuki smoke) and strict External Content Quarantine across unverified and re-encountered sources.",
      "implementation_ref": "epyc-root: handoffs/active/colab-training-program.md & intake-3877",
      "gap": "Three Dec 12 sources lack verifiable HTML anchors (intake-3944 PDF-only, intake-3959/3960 inline threads), intake-3936[1] failed second-reader entailment, and intake-3877 repeated Dec 11 claims.",
      "operational_change": "Commit ~2-3 G4-h for P10 Tsuki smoke (0.0/200 G4-h burned to date); zero numbers from quarantined/no-audited items used as plan proof.",
      "benefit_direction": "Tracks Month-1 Colab quota transparently while upholding strict epistemic verification gates.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Permanent governance standard.",
      "closure_basis": "Closed-with-basis as governance record (M6)."
    },
    "K1": {
      "project_objective": "Screen CoVeR layer pruning for Colab training viability against our existing quantization stack.",
      "implementation_ref": "epyc-llama@3443d45ce: Q4_K_M/IQ4_XS quantization suite (no low-rank pruned-layer residual op)",
      "gap": "CoVeR loses 4.22 pp average accuracy at 20% layer removal (<=1.25x decode) and produces checkpoints unservable in llama.cpp.",
      "operational_change": "Explicitly declined; zero Colab or engine spend.",
      "benefit_direction": "Avoids wasted Colab G4-h on a compression method strictly dominated by quantization.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Closed unless llama.cpp adds pruned-layer restoration ops and pruning closes the quality gap vs IQ4_XS.",
      "closure_basis": "Closed-with-basis as explicit decline (K1)."
    },
    "K2": {
      "project_objective": "Screen NanoQuant sub-1-bit binary factorization for Zen 5 / MI210 quantization value.",
      "implementation_ref": "epyc-root: handoffs/active/quantization-and-low-bit.md",
      "gap": "Binary-weight/float-activation GEMV does not reduce to AVX-512 popcount (d04 counterexample), sub-1-bit quality trails IQ3/IQ4, and repo has unsafe weights_only=False checkpoint fallback.",
      "operational_change": "Explicitly declined; zero kernel or Colab spend.",
      "benefit_direction": "Focuses low-bit effort on viable IQ3/IQ4/EXL3/RCO lanes.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Closed.",
      "closure_basis": "Closed-with-basis as explicit decline (K2)."
    },
    "K3": {
      "project_objective": "Audit blackwellsmatter ISA probe claims before adopting any hardware conclusions.",
      "implementation_ref": "epyc-root: handoffs/active/autokernel-akx-program.md",
      "gap": "Cloned repository contains publication markdown only with zero underlying CUDA/PTX/SASS probe source plus sudo NVIDIA driver instructions.",
      "operational_change": "Declined as hardware evidence; general probe methodology folded into P6.",
      "benefit_direction": "Prevents unverified vendor/blog microbenchmark claims from polluting AKX hardware documentation.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Closed unless reproducible source probes are published.",
      "closure_basis": "Closed-with-basis as explicit decline (K3)."
    },
    "K4": {
      "project_objective": "Evaluate StepJEPA and TransLatent for local 27B-468B LLM serving relevance.",
      "implementation_ref": "epyc-root: handoffs/active/research-evaluation-index.md",
      "gap": "StepJEPA is supervised <=1B with unreleased code (CoT beats it on GSM8k +15.3); TransLatent requires a second model's forward pass and measures loss-gap recovery.",
      "operational_change": "Explicitly declined as knowledge-only.",
      "benefit_direction": "Keeps execution queues focused on deployed serving bottlenecks.",
      "owner": "handoffs/active/research-evaluation-index.md",
      "execution_conditions": "Closed.",
      "closure_basis": "Closed-with-basis as explicit decline (K4)."
    },
    "K5": {
      "project_objective": "Screen Code as Pixels and MPEG-Diffusion for EPYC/MI210 LLM inference applicability.",
      "implementation_ref": "epyc-root: handoffs/active/research-evaluation-index.md",
      "gap": "Pure image/video diffusion with relevance=none for LLM serving (and code_as_pixels AST exec sandbox is flagged unsafe).",
      "operational_change": "Explicitly declined (not_applicable).",
      "benefit_direction": "Zero scope creep into non-LLM diffusion workloads.",
      "owner": "handoffs/active/research-evaluation-index.md",
      "execution_conditions": "Closed.",
      "closure_basis": "Closed-with-basis as explicit decline (K5)."
    }
  },
  "actionable_additions": [
    {
      "ledger_id": "D12-01",
      "source": "research/deep-dives/intake-20261212-dec12/d05-llamacpp-prs-and-flash-gdn2.md",
      "action": "Profile 2x MI210 -sm layer prompt micro-batch launch-queue starvation and HIP graph first_node_ptr-only thrashing on 3443d45ce before porting PR #34389 or #31004.",
      "terminal_mapping": "P1 -> HIP-MULTIGPU-RECEIVER-PROMPT-1"
    },
    {
      "ledger_id": "D12-02",
      "source": "research/deep-dives/intake-20261212-dec12/w2a-mi210-overlap-sdma-uccl.md",
      "action": "Benchmark 2x MI210 parallelism layout proxy (-sm layer vs -sm tensor vs DP2) and rocprofv3 engine-attributed CU vs host-staged vs SDMA AllReduce crossover under MoE GEMM overlap.",
      "terminal_mapping": "P1 -> HIP-AR-SDMA-AND-LAYOUT-PROXY-1"
    },
    {
      "ledger_id": "D12-03",
      "source": "research/deep-dives/intake-20261212-dec12/d05-llamacpp-prs-and-flash-gdn2.md",
      "action": "Replace confirmed all-thread CPU ggml_cont_1d anchor-ID materialization in local Inkling-2-Mini / DSpark draft path with ggml_get_rows + strided view (PR #34357).",
      "terminal_mapping": "P2 -> DSPARK-ANCHOR-STRIDED-VIEW-1"
    },
    {
      "ledger_id": "D12-04",
      "source": "research/deep-dives/intake-20261212-dec12/w2d-kernel-contracts-and-opqspec-code.md",
      "action": "Run zero-training mixed-precision drafter quantization A/B via llama-quantize --tensor-type-file comparing Q8_0 vs KLD+imatrix vs clean-room OPQSpec composite sensitivity ranking (no code vendoring; exclude PEARL scheduler).",
      "terminal_mapping": "P2 -> DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1"
    },
    {
      "ledger_id": "D12-05",
      "source": "research/deep-dives/intake-20261212-dec12/w2c-caplaw-issue34388-flashqla.md",
      "action": "Extend DS41-VERIFY-1 offline cache replay with bypass/staging prefetch, admit-on-second-touch, causal predictor counting demand+prefetch bytes, and NUMA1/2 CPU-vs-PCIe branch crossover.",
      "terminal_mapping": "P3 -> DS41F-PREFETCH-BYPASS-REPLAY-1"
    },
    {
      "ledger_id": "D12-06",
      "source": "research/deep-dives/intake-20261212-dec12/w2b-lookatmyquant-strix-trellis-trsm.md",
      "action": "Audit LookAtMyQuant v4 8-octile live-routing RCO allocation on Qwen4-35B-A3B (preserving per-expert axes lost by whole-tensor GGUF mapping) and gfx90a 8 KiB LDS LUT lookup overhead.",
      "terminal_mapping": "P4 -> LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1"
    },
    {
      "ledger_id": "D12-07",
      "source": "research/deep-dives/intake-20261212-dec12/d02-strix-halo-rot-lut.md",
      "action": "Run offline Zen 5 AVX-512 VNNI 1-layer KLD/throughput screen and gfx90a wave64 VGPR/occupancy budget check for rot-lut4+6 (256-wide Hadamard + signed int8 LUT + fixed K32 fold) vs IQ4_XS.",
      "terminal_mapping": "P4 -> ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1"
    },
    {
      "ledger_id": "D12-08",
      "source": "research/deep-dives/intake-20261212-dec12/d01-basinkv-strata-nanoattention.md",
      "action": "Execute two-stage INF-59 long-context KV gate: Stage 0 offline 1,024-pool CLOCK miss-rate/PCIe replay on recorded 32K/130K QSA dumps; Stage 1 single-MI210 256K/512K/1M resident ceiling + top-k share.",
      "terminal_mapping": "P5 -> QSA-1M-CEILING-AND-CLOCK-REPLAY-1"
    },
    {
      "ledger_id": "D12-09",
      "source": "research/deep-dives/intake-20261212-dec12/d07-blackwellsmatter-and-alloy.md",
      "action": "Build provenance-keyed gfx90a and Zen 5 AVX-512 tested primitive catalogue using Kernel Contracts' 8-part schema, stub/bad/good calibration triple, and Apache-2.0 ashiba-verify JSONL/Freivalds trace under op-ak-hold.",
      "terminal_mapping": "P6 -> AKX-PRIMITIVE-CATALOG-CONTRACTS-1"
    },
    {
      "ledger_id": "D12-10",
      "source": "research/deep-dives/intake-20261212-dec12/d11-loop-harness-and-neudecide.md",
      "action": "Add tail-preserving bounded shell output spill to file and enforce fail-closed refusal on policy/journal write failure plus monotonic child-agent policy inheritance in epyc-orchestrator.",
      "terminal_mapping": "P7 -> UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1"
    },
    {
      "ledger_id": "D12-11",
      "source": "research/deep-dives/intake-20261212-dec12/d08-tsuki-opsd-es-colab.md",
      "action": "Embed OPSD thinking-collapse kill gates G1-G6 (intake-3949) and optional ES v3 forward-only third arm (intake-563 re-encounter) into held COLAB-DISTILL-DWC-CDOPD-PILOT-1 with zero added Colab GPU-hours.",
      "terminal_mapping": "P8 -> CDOPD-OPSD-GATES-AND-ES-ARM-1"
    },
    {
      "ledger_id": "D12-12",
      "source": "research/deep-dives/intake-20261212-dec12/d06-edro-nccl-cta-k31p-prefill.md",
      "action": "Verify whether physical GPU1/CPU speech separation on 2x MI210 already meets LLM p95 and whisper.cpp/qwentts.cpp latency SLOs before considering any Edro cooperative HIP throttle port.",
      "terminal_mapping": "P9 -> SPEECH-GPU1-PLACEMENT-SLO-CHECK-1"
    },
    {
      "ledger_id": "D12-13",
      "source": "research/deep-dives/intake-20261212-dec12/d08-tsuki-opsd-es-colab.md",
      "action": "Run bounded ~2-3 G4-h Colab smoke of Tsuki Woodbury null-space ridge overlay (operator-exempted from LoRA-GRPO NO_GO) in a throwaway VM with G1-G6 OPSD gates, multi-seed held-out eval, and pure Q4_K_M vs mixed Q4_K_M+80-dense-Q8_0 GGUF merge survival check.",
      "terminal_mapping": "P10 -> COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1"
    },
    {
      "ledger_id": "D12-14",
      "source": "research/deep-dives/intake-20261212-dec12/d05-llamacpp-prs-and-flash-gdn2.md",
      "action": "Keep Flash-GDN2 Part 1 (intake-3930) and FlashQLA (intake-3970) monitor-only until a GDN2 checkpoint is served or profiling proves GDN scan >15% of TTFT.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "D12-15",
      "source": "research/deep-dives/intake-20261212-dec12/d09-hc-cascade-mixloop-loopbit-loopexit.md",
      "action": "Keep HC-Cascade v4.0, MixLoop, LoopBit, and LoopExit (intake-3938..3941) monitor-only until v4.1+ fixes uncapped coding regression; judge ALL future looped/cascade evaluations on paired wall-clock s/completed-task (incorporating token reduction + DFlash2 acceptance lift) and quality across both tight-budget (4k-6k) and uncapped regimes against post-v13 Q4_K_M (never raw decode tok/s alone).",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "D12-16",
      "source": "research/deep-dives/intake-20261212-dec12/d04-lookatmyquant-nanoquant-gptqmodel.md",
      "action": "Keep llama.cpp PR #34392 (BF16 short-K mat-vec) and GPTQModel PRs #7977/#7966 (FP64/unit-lower triangular solve) monitor-only; no hot BF16 short-K tensors or local GPTQ Torch consumer today.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "D12-17",
      "source": "research/deep-dives/intake-20261212-dec12/d11-loop-harness-and-neudecide.md",
      "action": "Screen NeuDecide (intake-3945) on Zen 5 EPYC CPU behind VAD over <=10 preselected English orchestrator commands (matching surface_cap.py 4-12 tool caps) with a no_action fallback to whisper.cpp -> /v1/voice/turn.",
      "terminal_mapping": "P11 -> VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1"
    },
    {
      "ledger_id": "D12-18",
      "source": "research/deep-dives/intake-20261212-dec12/w2a-mi210-overlap-sdma-uccl.md",
      "action": "Keep UCCL-EP/mKernel (intake-3963, 3964) and source-bound sidecar SHA-256 note (intake-3913, 3914) monitor-only; existing SEC-GGUF covers artifact integrity and UCCL-EP/mKernel target multi-node EP.",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "D12-23",
      "source": "research/deep-dives/intake-20261212-dec12/d08-tsuki-opsd-es-colab.md",
      "action": "Record INF-89 Colab burn governance (+2-3 G4-h committed for operator-approved P10 Tsuki smoke -> 8-18 G4-h committed ceiling out of ~200 G4-h pool; 0.0 h burned; PHOTON-27B DEFERRED; LoRA-GRPO Qwen4 RL stays BLOCKED) and quarantine stage1-unverified sources (intake-3944, 3959, 3960), intake-3936[1] no-audit item, and intake-3877 re-encounter.",
      "terminal_mapping": "M6"
    },
    {
      "ledger_id": "D12-19",
      "source": "research/deep-dives/intake-20261212-dec12/d10-cover-and-opqspec.md",
      "action": "Decline CoVeR layer-pruning Colab pilot (intake-3942): unservable non-linear low-rank residual in llama.cpp and 4.22 pp accuracy loss at 20% pruning is strictly dominated by Q4_K_M/IQ4_XS.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "D12-20",
      "source": "research/deep-dives/intake-20261212-dec12/d04-lookatmyquant-nanoquant-gptqmodel.md",
      "action": "Decline NanoQuant sub-1-bit compression and AVX-512 popcount kernel work (intake-3923, 3924): binary-weight/float-activation does not reduce to popcount, quality lags IQ3/IQ4, and repo has unsafe weights_only=False fallback.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "D12-21",
      "source": "research/deep-dives/intake-20261212-dec12/d07-blackwellsmatter-and-alloy.md",
      "action": "Decline blackwellsmatter Blackwell SASS claims as verified hardware evidence (intake-3934, 3935): cloned repo contains publication markdown only with no CUDA/PTX/SASS probe source plus sudo NVIDIA driver instructions.",
      "terminal_mapping": "K3"
    },
    {
      "ledger_id": "D12-22",
      "source": "research/deep-dives/intake-20261212-dec12/d12-stepjepa-and-translatent.md",
      "action": "Decline StepJEPA (intake-3946, 3947), TransLatent (intake-3950, 3951), Code as Pixels (intake-3952..3954), and MPEG-Diffusion (intake-3955..3958) as out-of-scope or non-actionable for EPYC/MI210 LLM serving.",
      "terminal_mapping": "K4, K5"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "ts": "2026-12-12T09:20:33Z",
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed 3 Stage-2 waves (13 Wave-1 + 4 Wave-2 + 2 Wave-3 workers = 19 deep dives, 69 new entries, 250 verified anchors) reaching natural saturation below the 4-wave ceiling; process directive only."
    },
    {
      "seq": 2,
      "stage": 1,
      "ts": "2026-12-12T09:20:33Z",
      "verbatim": "Extract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules. Check: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Extracted hardware principles across all 13 kernel/low-level steering slices and evaluated every principle on both MI210 (gfx90a, wave64, 64 KB LDS, no FP8/FP4, 2x MI210 PCIe Gen4) and Zen 5 EPYC 9655 (AVX-512, NPS4, 539 GB/s) in the Stage-3 hardware principles table and deep-dive reports."
    },
    {
      "seq": 3,
      "stage": 1,
      "ts": "2026-12-12T09:20:33Z",
      "verbatim": "Operator steering (context for Stage 1 ranking and Stage 3 grounding, not authorization to write handoffs): Dec 12 morning brief covering 24 requested X posts (53 external URLs + 2 inline X threads) plus Colab INF-89 Tsuki/CoVeR/ES screening.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Used strictly as Stage-1 ranking and Stage-3 grounding context with zero handoffs mutated before approval; CoVeR declined (K1) and OPSD gates + ES v3 folded into held CDOPD pilot (P8)."
    },
    {
      "seq": 4,
      "stage": 3,
      "ts": "2026-12-12T10:36:46Z",
      "verbatim": "Promote M1 (Tsuki) to P10 (COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1, exempting closed-form Woodbury ridge overlay from LoRA-GRPO NO_GO); judge looped-layer models on wall-clock s/completed-task accounting for token reduction rather than raw tok/s; compare against post-v13 Q4_K_M production quant; add P11 (VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1) for English <=10-tool preselected fast voice commands behind VAD.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Promoted Tsuki to P10 (COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1 with Q4_K_M + 80-dense-Q8_0 survival test), added P11 (VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1 behind VAD over <=10 preselected English tools), pinned post-v13 Q4_K_M production baseline, and updated M3 to require paired wall-clock s/completed-task + quality across capped and uncapped regimes."
    }
  ],
  "opportunity_scan": [
    {
      "scan_id": "SCAN-D12-01",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d05-llamacpp-prs-and-flash-gdn2.md",
      "implementation_ref": "epyc-llama@3443d45ce: ggml/src/ggml-cuda/ggml-cuda.cu:3505,3572,7701 & common.cuh:1618,1629",
      "mechanism": "Receiving-GPU prompt micro-batch graph capture (#34389) and shape-keyed multi-graph cache (#31004)",
      "consumer": "2x MI210 -sm layer split-prompt prefill and hybrid-GDN graph replay",
      "application": "Gate HIP graph capture/shape-keying on measured >=5% launch blocking or graph rebuild via rocprofv3",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-01"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-02",
      "source_ref": "research/deep-dives/intake-20261212-dec12/w2a-mi210-overlap-sdma-uccl.md",
      "implementation_ref": "epyc-llama@3443d45ce: ggml/src/ggml-cuda/allreduce + Wrap-Up #275/#298 dual-MI210 receipts",
      "mechanism": "Quarter-model parallelism-first layout proxy (K3.1P) + MI210 overlap characterization (11.3% avg / 23% peak) + SDMA vs CU AllReduce crossover",
      "consumer": "2x MI210 -sm tensor AllReduce and multi-GPU layout selection",
      "application": "Run bounded representative-layer layout proxy and rocprofv3 engine-attributed SDMA/CU crossover on 2x MI210",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-02"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-03",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d05-llamacpp-prs-and-flash-gdn2.md",
      "implementation_ref": "epyc-llama@3443d45ce: src/models/inkling2-loop.cpp / DSpark draft input path",
      "mechanism": "Strided view + ggml_get_rows eliminating all-thread CPU ggml_cont_1d copy",
      "consumer": "Inkling-2-Mini DSpark speculative decode on Zen 5 / MI210",
      "application": "Port PR #34357 onto s1-v13-candidate with bit-exact greedy parity and paired ABBA decode verification",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-03"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-04",
      "source_ref": "research/deep-dives/intake-20261212-dec12/w2d-kernel-contracts-and-opqspec-code.md",
      "implementation_ref": "epyc-llama@3443d45ce: tools/quantize/quantize.cpp:124,150 (--tensor-type-file) & speculative-decoding.md",
      "mechanism": "Acceptance-oriented composite sensitivity mixed-precision drafter tensor type assignment",
      "consumer": "Qwen4-35B-A3B DFlash2/MTP drafters on Zen 5 and MI210 at d1k and d26k",
      "application": "Clean-room sensitivity ranker + --tensor-type-file A/B gated on acceptance delta >= -0.005 and >=2% decode gain",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-04"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-05",
      "source_ref": "research/deep-dives/intake-20261212-dec12/w2c-caplaw-issue34388-flashqla.md",
      "implementation_ref": "epyc-inference-research: DS41-VERIFY-1 trace replay & handoffs/active/deepseek-v41-flash-evaluation.md",
      "mechanism": "Bypass/staging MoE prefetch with full byte accounting + Alcor-style CPU hot/overflow branch crossover model",
      "consumer": "DS41F 468B MXFP4 dynamic MoE expert cache across 2x MI210 + EPYC 9655 NPS4",
      "application": "Reconcile UMA-MoE vs Capacity-Law lag-2 simulator artifact on real DS41F traces before any kernel change",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-05"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-06",
      "source_ref": "research/deep-dives/intake-20261212-dec12/w2b-lookatmyquant-strix-trellis-trsm.md",
      "implementation_ref": "epyc-llama@3443d45ce: ggml/src/ggml-cuda/exl3.cu & handoffs/active/quantization-and-low-bit.md",
      "mechanism": "8-octile live-routing RCO per-expert bit allocation + 8 KiB FP16 trellis LUT in LDS",
      "consumer": "Qwen4-35B-A3B low-bit GGUF quantization mix (INF-80)",
      "application": "Quantify whole-tensor vs per-expert RCO KLD delta and gfx90a LDS bank-conflict overhead offline before kernel work",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-06"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-07",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d02-strix-halo-rot-lut.md",
      "implementation_ref": "epyc-llama@fdfabc802: ggml/src/ggml-cpu/arch/x86/quants.c & Wave 39/40 IQ4_XS MMVQ",
      "mechanism": "256-wide Walsh-Hadamard rotation + per-matrix signed int8 LUT (8/32 levels) with deterministic K32 fold",
      "consumer": "Zen 5 AVX-512 VNNI and MI210 wave64 low-bit GEMV (INF-80)",
      "application": "Gate any format investment on beating IQ4_XS on both 1-layer KLD and Zen 5 VNNI throughput",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-07"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-08",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d01-basinkv-strata-nanoattention.md",
      "implementation_ref": "epyc-llama@3443d45ce: QSA W25D_Q8V2 / GGML_HIP_QSA_TOPK_SORT & handoffs/active/long-context-program.md",
      "mechanism": "Resident HBM2e long-context ceiling + 1,024-pool CLOCK host-PCIe miss-rate simulation (BasinKV / Strata / nanoattention)",
      "consumer": "Qwen4-35B-A3B q8_0 K + q4_0 V long-context serving up to 1M on MI210 + 1.13 TB EPYC",
      "application": "Establish empirical resident ceiling and <=2 ms/tok PCIe miss budget before any BasinKV/Strata offload port",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-08"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-09",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d07-blackwellsmatter-and-alloy.md",
      "implementation_ref": "epyc-root: handoffs/active/autokernel-akx-program.md & scripts/autokernel/wave64_s_memrealtime_probe.hpp",
      "mechanism": "Execution-tested hardware primitive catalogue + 8-part contract schema + three-state calibration + k=10 batched Freivalds JSONL trace",
      "consumer": "Manual/agentic gfx90a and Zen 5 AVX-512 kernel authoring and AKX verification (no autonomous loop)",
      "application": "Inventory existing tested kernels and establish formal contract/receipt catalogue while strictly respecting op-ak-hold",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-09"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-10",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d11-loop-harness-and-neudecide.md",
      "implementation_ref": "epyc-orchestrator@15f627f1: src/tool_policy.py & src/side_effect_journal.py",
      "mechanism": "Tail-keeping shell output truncation with spill path + fail-closed decision-record/journal write refusal + monotonic child policy inheritance",
      "consumer": "epyc-orchestrator user-facing harness (UFH / harness-program.md)",
      "application": "Land bounded output spill and fail-closed policy/journal hardening with targeted pytest + ruff",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-10"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-11",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d08-tsuki-opsd-es-colab.md",
      "implementation_ref": "epyc-root: handoffs/active/colab-training-program.md (COLAB-DISTILL-DWC-CDOPD-PILOT-1, HOLD)",
      "mechanism": "OPSD rollout-context collapse/jailbreak-inheritance gates G1-G6 + forward-only ES (N=30 fixed HP) comparator arm",
      "consumer": "Held Colab specialist distillation pilot (INF-89)",
      "application": "Harden held distillation pilot spec offline with zero new Colab jobs or GPU-hours",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-11"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-12",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d06-edro-nccl-cta-k31p-prefill.md",
      "implementation_ref": "epyc-root: handoffs/active/speech-and-multimodal.md & stack-lifecycle-program.md",
      "mechanism": "Physical 2x MI210 / EPYC device separation SLO verification ahead of Edro GPU memory-bandwidth throttling",
      "consumer": "Live whisper.cpp / qwentts.cpp co-location with LLM serving",
      "application": "Confirm device isolation meets SLOs first; avoid unnecessary HIP kernel rewriting",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-12"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-13",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d08-tsuki-opsd-es-colab.md",
      "implementation_ref": "epyc-root: handoffs/active/colab-training-program.md (operator-exempted non-GRPO closed-form overlay) & Qwen4-35B-A3B-Q4_K_M",
      "mechanism": "Closed-form Woodbury null-space ridge BF16 overlay on 80 dense weights (o_proj/out_proj/shared_expert.down_proj)",
      "consumer": "Colab Ultra 20x Qwen4-35B-A3B continual adaptation (INF-89) targeting post-v13 Q4_K_M serving",
      "application": "Isolated throwaway Colab VM smoke with G1-G6 collapse gates, multi-seed held-out eval, and Q4_K_M vs 80-dense-Q8_0 merge survival",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-13"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-14",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d05-llamacpp-prs-and-flash-gdn2.md",
      "implementation_ref": "epyc-llama@3443d45ce: ggml/src/ggml-cuda/gated_delta_net.cu (gdn_ch_scan ~256 blocks / 104 CUs; C8-6 avoids 1/gamma)",
      "mechanism": "kkt_frob ellipsoid projection (GDN2) and decay-aware affine-summary context parallelism (FlashQLA)",
      "consumer": "GDN linear-attention layers in Qwen3.x/Qwen4 hybrids",
      "application": "Monitor only; Qwen4 uses GDN1, gdn_ch_scan already saturates MI210 CUs, and FlashQLA reintroduces 1/gamma",
      "disposition": "covered",
      "ledger_ids": [
        "D12-14"
      ],
      "basis": "Qwen4 serves GDN1 (not GDN2); local gdn_ch_scan already splits value columns (~256 blocks across 104 CUs) and C8-6 deliberately avoids 1/gamma instability."
    },
    {
      "scan_id": "SCAN-D12-15",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d09-hc-cascade-mixloop-loopbit-loopexit.md",
      "implementation_ref": "epyc-llama@3443d45ce: LLM_KV_LOOP_* / inkling2-loop.cpp, Qwen4-35B-A3B-Q4_K_M & LOOPED-QWEN38-K0-SMOKE",
      "mechanism": "Phase-gated middle-layer MoE cascade sidecar (36.7 MB, 18.2M params) + training-free router damping / adaptive loop depth",
      "consumer": "Qwen4-35B-A3B-Q4_K_M tight-budget and uncapped reasoning wall-clock latency",
      "application": "Monitor only; reopen immediately if v4.1+ holds uncapped coding parity AND delivers net wall-clock s/task gain (tokens x s/tok) across capped/uncapped regimes",
      "disposition": "context-only",
      "ledger_ids": [
        "D12-15"
      ],
      "basis": "HC-Cascade v4.0 cut tokens -10.3% and beat stock wall-clock on 3/5 apps (0.76x-0.96x) plus 0.48x on tight 16k XML write, but 3.5k-cap SFT caused uncapped LiveCodeBench regression (-5.0 pp) and 1.09x total 5-app wall; wait for v4.1+ before 8-15 agent-day llama.cpp port, enforcing wall-clock s/task metric."
    },
    {
      "scan_id": "SCAN-D12-16",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d04-lookatmyquant-nanoquant-gptqmodel.md",
      "implementation_ref": "epyc-llama@3443d45ce: served Q4_K_M/Q8_0/IQ4_XS/MXFP4 model registry & quantization-and-low-bit.md",
      "mechanism": "Warp-per-row BF16 short-K mat-vec (64<K<=512) and lane-per-RHS FP64 triangular solve",
      "consumer": "Drafter mat-vec and offline GPTQ quantization tooling",
      "application": "Monitor only; reopen only if BF16 short-K drafters or local GPTQ/Torch GDN training enter scope (fix #7977 no-op mask test first)",
      "disposition": "context-only",
      "ledger_ids": [
        "D12-16"
      ],
      "basis": "Served drafters use Q8_0/Q4_K (zero BF16 short-K hot tensors); no local GPTQ Torch consumer and PR #7977 contains an all-False unused-triangle unit-test defect."
    },
    {
      "scan_id": "SCAN-D12-17",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d11-loop-harness-and-neudecide.md",
      "implementation_ref": "epyc-orchestrator@15f627f1: src/tools/surface_cap.py (4-12 tools/role) & handoffs/active/speech-and-multimodal.md",
      "mechanism": "55M streaming FastConformer + tool JSON encoder + GQA decoder ONNX CPU speech-to-tool-call fast path",
      "consumer": "English-majority orchestrator voice fast-command routing behind VAD",
      "application": "Measure EPYC CPU latency, ambient/conversational false-trigger rate, and JSON argument exact-match accuracy vs whisper.cpp cascade",
      "disposition": "actionable",
      "ledger_ids": [
        "D12-17"
      ],
      "basis": ""
    },
    {
      "scan_id": "SCAN-D12-18",
      "source_ref": "research/deep-dives/intake-20261212-dec12/w2a-mi210-overlap-sdma-uccl.md",
      "implementation_ref": "epyc-orchestrator@15f627f1: artifact_integrity.py & 2x MI210 single-node topology",
      "mechanism": "Multi-node EP dispatch/combine and source-bound sidecar SHA-256 metadata",
      "consumer": "Multi-node EP clusters and artifact provenance",
      "application": "Monitor only; SEC-GGUF already pins GGUF integrity and UCCL-EP/mKernel exceed single-node 2x MI210 scope",
      "disposition": "covered",
      "ledger_ids": [
        "D12-18"
      ],
      "basis": "Existing SEC-GGUF covers artifact SHA-256 integrity; mKernel/UCCL-EP target multi-node EP clusters (and mKernel has unsafe remote pkill cleanup)."
    },
    {
      "scan_id": "SCAN-D12-19",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d08-tsuki-opsd-es-colab.md",
      "implementation_ref": "epyc-root: handoffs/active/colab-training-program.md & intake-3877 (INF59-SYNC-SPLIT-AND-BELLOWS-SCREEN-1 DROP)",
      "mechanism": "INF-89 Colab budget accounting + External Content Quarantine enforcement",
      "consumer": "Month-1 Colab Ultra 20x queue governance and intake epistemic hygiene",
      "application": "Track +2-3 G4-h P10 Tsuki commitment; zero numbers cited from stage1-unverified PDF/inline sources or no-audited anchor",
      "disposition": "context-only",
      "ledger_ids": [
        "D12-23"
      ],
      "basis": "Enforces Dec 8 Colab approval boundary, Dec 11 PHOTON deferral, operator P10 Tsuki exemption, and zero proof reliance on stage1-unverified sources (3944/3959/3960) or intake-3936[1]."
    },
    {
      "scan_id": "SCAN-D12-20",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d10-cover-and-opqspec.md",
      "implementation_ref": "epyc-llama@3443d45ce: no non-linear low-rank pruned-layer residual op; Q4_K_M/IQ4_XS quantization suite",
      "mechanism": "Copula-veto layer pruning with low-rank restoration modules",
      "consumer": "Model compression for local serving",
      "application": "Decline Colab pilot; strictly inferior to existing quantization at higher engineering cost",
      "disposition": "declined",
      "ledger_ids": [
        "D12-19"
      ],
      "basis": "No llama.cpp graph node for non-linear low-rank pruned-layer residuals on hybrid MoEs; 20% pruning costs 4.22 pp (68.00->63.78) for <=1.25x decode, strictly dominated by Q4_K_M/IQ4_XS."
    },
    {
      "scan_id": "SCAN-D12-21",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d04-lookatmyquant-nanoquant-gptqmodel.md",
      "implementation_ref": "epyc-root: handoffs/active/quantization-and-low-bit.md (IQ3_XXS / IQ4_XS / Q4_K champion lane)",
      "mechanism": "Sub-1-bit low-rank binary factorization with ADMM initialization",
      "consumer": "Ultra-low-bit CPU/GPU weight compression",
      "application": "Decline Colab job and kernel prototype; unsafe checkpoint loading and dominated quality/speed",
      "disposition": "declined",
      "ledger_ids": [
        "D12-20"
      ],
      "basis": "Binary-weight/float-activation operator does not reduce to AVX-512 popcount (analytical counterexample in d04), sub-1-bit lags IQ3/IQ4 quality, and repo uses unsafe weights_only=False fallback + remote code."
    },
    {
      "scan_id": "SCAN-D12-22",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d07-blackwellsmatter-and-alloy.md",
      "implementation_ref": "epyc-root: handoffs/active/autokernel-akx-program.md",
      "mechanism": "SASS-level microbenchmark probe claims on NVIDIA Blackwell",
      "consumer": "Hardware microbenchmark verification",
      "application": "Decline hardware claims as unverified; retain only general probe-design discipline inside P6",
      "disposition": "declined",
      "ledger_ids": [
        "D12-21"
      ],
      "basis": "Cloned repo holds publication text only with zero probe source code to verify claims, plus privileged NVIDIA sudo instructions unsuitable for this AMD host."
    },
    {
      "scan_id": "SCAN-D12-23",
      "source_ref": "research/deep-dives/intake-20261212-dec12/d12-stepjepa-and-translatent.md",
      "implementation_ref": "epyc-root: active LLM serving stack (27B-468B MI210 + Zen 5)",
      "mechanism": "<=1B latent reasoning (unreleased code), cross-model residual translation, and image/video diffusion",
      "consumer": "Local LLM inference serving",
      "application": "Decline all 11 entries as knowledge-only/out-of-scope; flag code_as_pixels AST exec sandbox as unsafe",
      "disposition": "declined",
      "ledger_ids": [
        "D12-22"
      ],
      "basis": "StepJEPA is supervised <=1B with unreleased code (CoT wins GSM8k +15.3); TransLatent requires second-model forward pass; Code as Pixels and MPEG-Diffusion are image/video diffusion (relevance: none; code_as_pixels AST exec is not a security boundary)."
    }
  ],
  "outcome_reviews": {
    "D12-01": {
      "required_outcome": "Profile 2x MI210 -sm layer prompt micro-batch launch-queue starvation and HIP graph first_node_ptr-only thrashing on 3443d45ce before porting PR #34389 or #31004.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox HIP-MULTIGPU-RECEIVER-PROMPT-1 in handoffs/active/kernel-champion-and-promotion.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "HIP-MULTIGPU-RECEIVER-PROMPT-1",
          "task_text": "- [ ] **HIP-MULTIGPU-RECEIVER-PROMPT-1** [inference] Profile 2x MI210 -sm layer prompt micro-batch launch-queue starvation (rocprofv3) and HIP graph first_node_ptr-only thrashing on s1-v13-candidate (3443d45ce ggml-cuda.cu:3505,3572,7701 lacks both PR #34389 receiver prompt capture and PR #31004 shape-keyed multi-graph cache while GGML_HIP_GRAPHS defaults ON); prototype bounded shape-keyed HIP graph cache and/or capture-safe receiver prompt graphs ONLY if launch blocking or graph rebuild accounts for >=5% of split-prompt wall time (require bit-exact parity, bounded VRAM over alternating-topology soak, >=3% warm TTFT improvement, <=2% decode regression).",
          "acceptance": "rocprofv3 launch-queue/graph-rebuild profile receipt filed; if <5% close DROP; if >=5%, targeted HIP graph prototype passes bit-exact parity, bounded-VRAM soak, >=3% warm TTFT gain, and <=2% decode regression."
        }
      ]
    },
    "D12-02": {
      "required_outcome": "Benchmark 2x MI210 parallelism layout proxy (-sm layer vs -sm tensor vs DP2) and rocprofv3 engine-attributed CU vs host-staged vs SDMA AllReduce crossover under MoE GEMM overlap.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox HIP-AR-SDMA-AND-LAYOUT-PROXY-1 in handoffs/active/kernel-champion-and-promotion.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "HIP-AR-SDMA-AND-LAYOUT-PROXY-1",
          "task_text": "- [ ] **HIP-AR-SDMA-AND-LAYOUT-PROXY-1** [inference] Run a two-part 2x MI210 multi-GPU measurement gate on s1-v13-candidate (3443d45ce): (a) quarter-model representative-layer parallelism proxy comparing -sm layer vs -sm tensor vs DP2 on cached-prefix agent traffic before further kernel tuning (intake-3933); (b) measure CU-kernel vs host-staged vs SDMA copy-engine AllReduce payload crossover under live MoE GEMM overlap with rocprofv3 engine attribution (intake-3932, 3961 MI210 11.3% avg / 23% peak overlap slowdown, 3962, 3973, 3974; 6 warmups + 9 paired samples; adopt ONLY if an arm improves dependent latency >=3% with <=2% serving p95 regression).",
          "acceptance": "Paired 2x MI210 layout proxy receipt (-sm layer vs -sm tensor vs DP2) + rocprofv3 engine-attributed AllReduce/SDMA crossover receipt filed with KEEP/DROP decision against >=3% latency and <=2% p95 thresholds."
        }
      ]
    },
    "D12-03": {
      "required_outcome": "Replace confirmed all-thread CPU ggml_cont_1d anchor-ID materialization in local Inkling-2-Mini / DSpark draft path with ggml_get_rows + strided view (PR #34357).",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox DSPARK-ANCHOR-STRIDED-VIEW-1 in handoffs/active/speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "DSPARK-ANCHOR-STRIDED-VIEW-1",
          "task_text": "- [ ] **DSPARK-ANCHOR-STRIDED-VIEW-1** [inference] Port upstream llama.cpp PR #34357 (intake-3927) onto s1-v13-candidate (3443d45ce) to replace confirmed all-thread CPU ggml_cont_1d anchor-ID materialization in the Inkling-2-Mini / DSpark draft path with ggml_get_rows plus strided view while preserving norm, mask, and reservation contracts; require bit-exact greedy token parity, unchanged acceptance length, and paired ABBA decode speedup (no regression >0.5%) on Inkling-2-Mini.",
          "acceptance": "Patch on s1-v13-candidate removes ggml_cont_1d anchor copy, passes targeted unit + bit-exact greedy parity tests, and files paired ABBA Inkling-2-Mini decode receipt with unchanged acceptance."
        }
      ]
    },
    "D12-04": {
      "required_outcome": "Run zero-training mixed-precision drafter quantization A/B via llama-quantize --tensor-type-file comparing Q8_0 vs KLD+imatrix vs clean-room OPQSpec composite sensitivity ranking (no code vendoring; exclude PEARL scheduler).",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1 in handoffs/active/speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1",
          "task_text": "- [ ] **DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1** [non-inference] Run a zero-training mixed-precision drafter quantization A/B via existing llama-quantize --tensor-type-file (3443d45ce quantize.cpp:124,150) comparing Q8_0 vs KLD+imatrix vs cleanly reimplemented OPQSpec-style composite sensitivity ranking (saliency-weighted error + KL + cosine; DO NOT vendor intake-3972 code which lacks a repo LICENSE; PEARL pre-verification scheduler ruled out for shared-KV DFlash2/MTP) on Qwen4-35B-A3B DFlash2/MTP drafter at d1k and d26k; adopt ONLY if acceptance holds within -0.005 and paired decode improves >=2% at both d1k and d26k.",
          "acceptance": "Clean-room composite sensitivity ranker + --tensor-type-file manifest + paired d1k/d26k acceptance and decode A/B receipt filed with KEEP/DROP verdict against -0.005 acceptance and >=2% decode gates."
        }
      ]
    },
    "D12-05": {
      "required_outcome": "Extend DS41-VERIFY-1 offline cache replay with bypass/staging prefetch, admit-on-second-touch, causal predictor counting demand+prefetch bytes, and NUMA1/2 CPU-vs-PCIe branch crossover.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox DS41F-PREFETCH-BYPASS-REPLAY-1 in handoffs/active/deepseek-v41-flash-evaluation.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41F-PREFETCH-BYPASS-REPLAY-1",
          "task_text": "- [ ] **DS41F-PREFETCH-BYPASS-REPLAY-1** [non-inference] Extend DS41-VERIFY-1 offline cache replay on recorded DS41F 468B routing traces (intake-3915, 3917, 3918, 3968) to reconcile UMA-MoE vs Capacity-Law Serving (intake-3968 proved lag-2 equals LRU at cap=2k and its simulator lacked a bypass arm and excluded prefetch bytes): compare LRU, bypass/staging prefetch, admit-on-second-touch, and a causal next-layer predictor counting ALL demand+prefetch bytes, plus offline NUMA1/2 PCIe Gen4 mapped-vs-staged vs Zen 5 AVX-512 hot/overflow branch crossover model; stop as DROP unless a policy cuts total transferred bytes >=5% vs LRU.",
          "acceptance": "Offline DS41F trace replay script + unit test + demand+prefetch byte-accounting comparison table (LRU vs bypass vs second-touch vs predictor + CPU overflow crossover) filed with KEEP/DROP verdict (>=5% byte reduction gate)."
        }
      ]
    },
    "D12-06": {
      "required_outcome": "Audit LookAtMyQuant v4 8-octile live-routing RCO allocation on Qwen4-35B-A3B (preserving per-expert axes lost by whole-tensor GGUF mapping) and gfx90a 8 KiB LDS LUT lookup overhead.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1 in handoffs/active/quantization-and-low-bit.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1",
          "task_text": "- [ ] **LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1** [non-inference] Audit LookAtMyQuant v4 8-octile live-routing RCO allocation (intake-3919, 3920, 3965; 1,043 groups) on Qwen4-35B-A3B without mutating production GGUFs: intake-3965 showed standard GGUF --tensor-type assignment loses per-expert dimensions on stacked 3D MoE tensors; quantify whole-tensor RCO KLD delta vs IQ4_XS/IQ3_XXS, scope exact per-expert quant extension cost if needed, and compute wave64 gfx90a LDS bank-conflict overhead for an 8 KiB FP16 trellis LUT vs cached-global EXL3 (exl3.cu) before any kernel work (stop if whole-tensor RCO delta <0.005 KLD or LDS stall overhead >10%).",
          "acceptance": "Offline Qwen4 RCO allocation audit + per-expert GGUF axis gap note + gfx90a 8 KiB LDS lookup analysis receipt filed with explicit GO/DROP recommendation."
        }
      ]
    },
    "D12-07": {
      "required_outcome": "Run offline Zen 5 AVX-512 VNNI 1-layer KLD/throughput screen and gfx90a wave64 VGPR/occupancy budget check for rot-lut4+6 (256-wide Hadamard + signed int8 LUT + fixed K32 fold) vs IQ4_XS.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1 in handoffs/active/quantization-and-low-bit.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1",
          "task_text": "- [ ] **ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1** [non-inference] Run an offline CPU-first feasibility screen of rot-lut4+6 (intake-3910, 3911, 3912; 256-wide Walsh-Hadamard rotation + per-matrix signed int8 LUT 8/32 levels + fixed K32 fold order; target-pack quality gate still unrun upstream and strix-trellis intake-3966 rejects gfx90a): benchmark a 1-layer calibrated Zen 5 AVX-512 VNNI decode + hoisted Hadamard microkernel and KLD against our IQ4_XS/Q4_K baseline, plus wave64 gfx90a VGPR/occupancy budget check; stop as DROP unless rot-lut beats IQ4_XS on both KLD and Zen 5 throughput.",
          "acceptance": "1-layer Zen 5 AVX-512 VNNI microbench + KLD vs IQ4_XS/Q4_K + gfx90a wave64 VGPR/occupancy analysis receipt filed with KEEP/DROP decision (zero llama.cpp production changes)."
        }
      ]
    },
    "D12-08": {
      "required_outcome": "Execute two-stage INF-59 long-context KV gate: Stage 0 offline 1,024-pool CLOCK miss-rate/PCIe replay on recorded 32K/130K QSA dumps; Stage 1 single-MI210 256K/512K/1M resident ceiling + top-k share.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox QSA-1M-CEILING-AND-CLOCK-REPLAY-1 in handoffs/active/long-context-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "QSA-1M-CEILING-AND-CLOCK-REPLAY-1",
          "task_text": "- [ ] **QSA-1M-CEILING-AND-CLOCK-REPLAY-1** [inference] Two-stage INF-59 long-context KV residency gate on post-v13 production quant Qwen4-35B-A3B-Q4_K_M (intake-3908 BasinKV, 3909 Strata-DualGPU, 3921/3922 nanoattention): Stage 0 (S2 offline, 0 GPU) replays recorded 32K/130K QSA-TOPK-ORDER-REPEAT-1 index dumps through a 1,024-pool CLOCK residency simulator to bound host-PCIe miss rate vs Strata exact streaming and BasinKV sparse offload; Stage 1 (S1 single MI210) measures Qwen4-35B-A3B-Q4_K_M q8_0 K + q4_0 V resident decode ceiling and top-k kernel share at 256K/512K/1M (consider PCIe KV offload ONLY if HBM2e exhausts before target depth AND Stage 0 proves <=2 ms/tok PCIe transfer budget).",
          "acceptance": "Stage 0 offline CLOCK miss-rate/PCIe-budget receipt + Stage 1 MI210 Q4_K_M 256K/512K/1M resident ceiling and top-k share receipt filed with GO/DROP gate for any BasinKV/Strata offload port."
        }
      ]
    },
    "D12-09": {
      "required_outcome": "Build provenance-keyed gfx90a and Zen 5 AVX-512 tested primitive catalogue using Kernel Contracts' 8-part schema, stub/bad/good calibration triple, and Apache-2.0 ashiba-verify JSONL/Freivalds trace under op-ak-hold.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox AKX-PRIMITIVE-CATALOG-CONTRACTS-1 in handoffs/active/autokernel-akx-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-PRIMITIVE-CATALOG-CONTRACTS-1",
          "task_text": "- [ ] **AKX-PRIMITIVE-CATALOG-CONTRACTS-1** [non-inference] Inventory existing tested gfx90a (exl3.cu, fattn-gqa-verify.cu, wave64_s_memrealtime_probe.hpp) and Zen 5 AVX-512 (quants.c, repack.cpp) primitives and build a provenance-keyed primitive catalogue adopting Kernel Contracts' 8-part silicon-agnostic contract record (intake-3971: id, scope, pre, post, tolerance, oracle, measurement_protocol, violation_signature) + stub/bad/good three-state calibration + Apache-2.0 ashiba-verify-style JSONL trace & optional k=10 batched Freivalds tolerance check alongside our strict bit-exact gates (intake-3936, 3971, 3976; excludes intake-3936[1] no-audited anchor; zero autonomous AutoKernel loop activation under op-ak-hold).",
          "acceptance": "Provenance-keyed gfx90a + AVX-512 primitive catalogue + JSONL contract validator schema + unit tests (including stub/bad/good calibration triple) pass offline with zero op-ak-hold violation."
        }
      ]
    },
    "D12-10": {
      "required_outcome": "Add tail-preserving bounded shell output spill to file and enforce fail-closed refusal on policy/journal write failure plus monotonic child-agent policy inheritance in epyc-orchestrator.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1 in handoffs/active/harness-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1",
          "task_text": "- [ ] **UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1** [non-inference] Harden epyc-orchestrator tool execution grounded in Loop v0.7.1 source inspection (intake-3943; PDF intake-3944 remains stage1-unverified with zero numbers cited): (a) add tail-preserving bounded shell/tool output truncation that spills full output to a file path returned to the model (complementing open UFH14-TOOLS-1); (b) audit and enforce fail-closed refusal in tool_policy.py + side_effect_journal.py whenever a policy decision record or journal write fails, plus monotonic parent-policy inheritance for child agents.",
          "acceptance": "Targeted pytest + ruff clean on tail-spill truncation tests, fail-closed journal/policy write-error refusal tests, and monotonic child-policy inheritance tests in epyc-orchestrator."
        }
      ]
    },
    "D12-11": {
      "required_outcome": "Embed OPSD thinking-collapse kill gates G1-G6 (intake-3949) and optional ES v3 forward-only third arm (intake-563 re-encounter) into held COLAB-DISTILL-DWC-CDOPD-PILOT-1 with zero added Colab GPU-hours.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox CDOPD-OPSD-GATES-AND-ES-ARM-1 in handoffs/active/colab-training-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "CDOPD-OPSD-GATES-AND-ES-ARM-1",
          "task_text": "- [ ] **CDOPD-OPSD-GATES-AND-ES-ARM-1** [non-inference] Update held COLAB-DISTILL-DWC-CDOPD-PILOT-1 specification (stays HOLD until serving stack stabilizes; ZERO new Colab jobs or GPU-hours added) with: (a) mandatory OPSD thinking-collapse gates G1-G6 from intake-3949 (forbid own-rollout teacher privileged context, difficulty-tiered reasoning-length/accuracy collapse stop, adversarial malicious-context jailbreak-inheritance delta check, multi-seed held-out gate); and (b) register Evolution Strategies at Scale v3 (intake-563 re-encounter, forward-only N=30 fixed hyperparams, 2PL vs 8PL FLOPs/sample) as an optional backprop-free third comparator arm within the existing held pilot envelope.",
          "acceptance": "Updated COLAB-DISTILL-DWC-CDOPD-PILOT-1 spec in handoffs/active/colab-training-program.md (and prep manifest if present) embeds G1-G6 collapse/jailbreak kill gates + optional ES v3 arm with 0 added Colab GPU-hours."
        }
      ]
    },
    "D12-12": {
      "required_outcome": "Verify whether physical GPU1/CPU speech separation on 2x MI210 already meets LLM p95 and whisper.cpp/qwentts.cpp latency SLOs before considering any Edro cooperative HIP throttle port.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox SPEECH-GPU1-PLACEMENT-SLO-CHECK-1 in handoffs/active/speech-and-multimodal.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "SPEECH-GPU1-PLACEMENT-SLO-CHECK-1",
          "task_text": "- [ ] **SPEECH-GPU1-PLACEMENT-SLO-CHECK-1** [non-inference] Before evaluating any Edro-style cooperative HIP memory-throttle or ROCm CU-masking port (intake-3931), verify whether physical device separation on our live 2x MI210 host (GPU1 or Zen 5 EPYC for whisper.cpp / qwentts.cpp vs GPU0/dual-GPU LLM scheduling) already meets both LLM p95 and speech latency SLOs and codify the placement rule in speech-and-multimodal.md and stack-lifecycle-program.md (zero HIP kernel modification unless single-GPU co-location is proven unavoidable).",
          "acceptance": "Bounded placement/SLO check receipt filed documenting GPU1/CPU speech isolation vs LLM p95 SLOs and closing Edro HIP throttle as unnecessary unless co-location SLO breach is reproduced."
        }
      ]
    },
    "D12-13": {
      "required_outcome": "Run bounded ~2-3 G4-h Colab smoke of Tsuki Woodbury null-space ridge overlay (operator-exempted from LoRA-GRPO NO_GO) in a throwaway VM with G1-G6 OPSD gates, multi-seed held-out eval, and pure Q4_K_M vs mixed Q4_K_M+80-dense-Q8_0 GGUF merge survival check.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1 in handoffs/active/colab-training-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1",
          "task_text": "- [ ] **COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1** [non-inference] Operator-approved exemption of Tsuki's closed-form Woodbury null-space ridge optimizer (intake-3937; distinct from backprop LoRA GRPO) from the HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO block: run a bounded ~2-3 G4-h Colab Ultra 20x smoke strictly inside an isolated throwaway Colab VM (never bind the unauthenticated 0.0.0.0 logging proxy on a shared/host network), enforcing OPSD collapse/jailbreak gates G1-G6 (intake-3949), multi-seed (>=2) evaluation on non-self-authored held-out tasks, and offline BF16->GGUF merge survival on post-v13 production Qwen4-35B-A3B-Q4_K_M comparing pure Q4_K_M vs mixed Q4_K_M-experts + Q8_0 on only the 80 overlay dense projections (o_proj/out_proj/shared_expert.down_proj via --tensor-type) for local MI210 KLD and held-out verification.",
          "acceptance": "Isolated Colab prep package + smoke receipt (~2-3 G4-h) reporting multi-seed held-out delta, G1-G6 OPSD/jailbreak/length checks, and local MI210 KLD/eval parity of pure Q4_K_M vs mixed Q4_K_M+80-dense-Q8_0 merged GGUF."
        }
      ]
    },
    "D12-14": {
      "required_outcome": "Keep Flash-GDN2 Part 1 (intake-3930) and FlashQLA (intake-3970) monitor-only until a GDN2 checkpoint is served or profiling proves GDN scan >15% of TTFT.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed with explicit basis under M2: Qwen4 serves GDN1 (not GDN2); local gdn_ch_scan already splits value columns (~256 blocks across 104 CUs) and C8-6 deliberately avoids 1/gamma instability.",
      "task_refs": []
    },
    "D12-15": {
      "required_outcome": "Keep HC-Cascade v4.0, MixLoop, LoopBit, and LoopExit (intake-3938..3941) monitor-only until v4.1+ fixes uncapped coding regression; judge ALL future looped/cascade evaluations on paired wall-clock s/completed-task (incorporating token reduction + DFlash2 acceptance lift) and quality across both tight-budget (4k-6k) and uncapped regimes against post-v13 Q4_K_M (never raw decode tok/s alone).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed with explicit basis under M3: HC-Cascade v4.0 cut tokens -10.3% and beat stock wall-clock on 3/5 apps (0.76x-0.96x) plus 0.48x on tight 16k XML write, but 3.5k-cap SFT caused uncapped LiveCodeBench regression (-5.0 pp) and 1.09x total 5-app wall; wait for v4.1+ before 8-15 agent-day llama.cpp port, enforcing wall-clock s/task metric.",
      "task_refs": []
    },
    "D12-16": {
      "required_outcome": "Keep llama.cpp PR #34392 (BF16 short-K mat-vec) and GPTQModel PRs #7977/#7966 (FP64/unit-lower triangular solve) monitor-only; no hot BF16 short-K tensors or local GPTQ Torch consumer today.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed with explicit basis under M4: Served drafters use Q8_0/Q4_K (zero BF16 short-K hot tensors); no local GPTQ Torch consumer and PR #7977 contains an all-False unused-triangle unit-test defect.",
      "task_refs": []
    },
    "D12-17": {
      "required_outcome": "Screen NeuDecide (intake-3945) on Zen 5 EPYC CPU behind VAD over <=10 preselected English orchestrator commands (matching surface_cap.py 4-12 tool caps) with a no_action fallback to whisper.cpp -> /v1/voice/turn.",
      "review_status": "preserved",
      "review_basis": "Mapped directly to proposed checkbox VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1 in handoffs/active/speech-and-multimodal.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1",
          "task_text": "- [ ] **VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1** [non-inference] Screen NeuDecide (intake-3945; 55M / 43 MB Apache-2.0 streaming ONNX CPU speech-to-tool-call model, weights pinned by SHA-256) on Zen 5 EPYC CPU behind VAD over a <=10-tool preselected English orchestrator command subset (matching src/tools/surface_cap.py 4-12 per-role tool caps) plus an explicit no_action fallback to whisper.cpp -> /v1/voice/turn; measure single-thread/4T EPYC latency, false-trigger rate on ambient noise and open-ended conversational speech, tool-name accuracy, and JSON argument exact-match accuracy (adopt ONLY if false-trigger <=2%, exact-match >=85% on bounded commands, and latency beats whisper.cpp cascade).",
          "acceptance": "CPU ONNX benchmark script + pinned-SHA receipt measuring EPYC latency, noise/conversational false-trigger rate, tool accuracy, and argument exact-match vs whisper.cpp cascade with GO/DROP verdict."
        }
      ]
    },
    "D12-18": {
      "required_outcome": "Keep UCCL-EP/mKernel (intake-3963, 3964) and source-bound sidecar SHA-256 note (intake-3913, 3914) monitor-only; existing SEC-GGUF covers artifact integrity and UCCL-EP/mKernel target multi-node EP.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed with explicit basis under M5: Existing SEC-GGUF covers artifact SHA-256 integrity; mKernel/UCCL-EP target multi-node EP clusters (and mKernel has unsafe remote pkill cleanup).",
      "task_refs": []
    },
    "D12-23": {
      "required_outcome": "Record INF-89 Colab burn governance (+2-3 G4-h committed for operator-approved P10 Tsuki smoke -> 8-18 G4-h committed ceiling out of ~200 G4-h pool; 0.0 h burned; PHOTON-27B DEFERRED; LoRA-GRPO Qwen4 RL stays BLOCKED) and quarantine stage1-unverified sources (intake-3944, 3959, 3960), intake-3936[1] no-audit item, and intake-3877 re-encounter.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed with explicit basis under M6: Enforces Dec 8 Colab approval boundary, Dec 11 PHOTON deferral, operator P10 Tsuki exemption, and zero proof reliance on stage1-unverified sources (3944/3959/3960) or intake-3936[1].",
      "task_refs": []
    },
    "D12-19": {
      "required_outcome": "Decline CoVeR layer-pruning Colab pilot (intake-3942): unservable non-linear low-rank residual in llama.cpp and 4.22 pp accuracy loss at 20% pruning is strictly dominated by Q4_K_M/IQ4_XS.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed with explicit basis under K1: No llama.cpp graph node for non-linear low-rank pruned-layer residuals on hybrid MoEs; 20% pruning costs 4.22 pp (68.00->63.78) for <=1.25x decode, strictly dominated by Q4_K_M/IQ4_XS.",
      "task_refs": []
    },
    "D12-20": {
      "required_outcome": "Decline NanoQuant sub-1-bit compression and AVX-512 popcount kernel work (intake-3923, 3924): binary-weight/float-activation does not reduce to popcount, quality lags IQ3/IQ4, and repo has unsafe weights_only=False fallback.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed with explicit basis under K2: Binary-weight/float-activation operator does not reduce to AVX-512 popcount (analytical counterexample in d04), sub-1-bit lags IQ3/IQ4 quality, and repo uses unsafe weights_only=False fallback + remote code.",
      "task_refs": []
    },
    "D12-21": {
      "required_outcome": "Decline blackwellsmatter Blackwell SASS claims as verified hardware evidence (intake-3934, 3935): cloned repo contains publication markdown only with no CUDA/PTX/SASS probe source plus sudo NVIDIA driver instructions.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed with explicit basis under K3: Cloned repo holds publication text only with zero probe source code to verify claims, plus privileged NVIDIA sudo instructions unsuitable for this AMD host.",
      "task_refs": []
    },
    "D12-22": {
      "required_outcome": "Decline StepJEPA (intake-3946, 3947), TransLatent (intake-3950, 3951), Code as Pixels (intake-3952..3954), and MPEG-Diffusion (intake-3955..3958) as out-of-scope or non-actionable for EPYC/MI210 LLM serving.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed with explicit basis under K4, K5: StepJEPA is supervised <=1B with unreleased code (CoT wins GSM8k +15.3); TransLatent requires second-model forward pass; Code as Pixels and MPEG-Diffusion are image/video diffusion (relevance: none; code_as_pixels AST exec is not a security boundary).",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **HIP-MULTIGPU-RECEIVER-PROMPT-1** [inference] Profile 2x MI210 -sm layer prompt micro-batch launch-queue starvation (rocprofv3) and HIP graph first_node_ptr-only thrashing on s1-v13-candidate (3443d45ce ggml-cuda.cu:3505,3572,7701 lacks both PR #34389 receiver prompt capture and PR #31004 shape-keyed multi-graph cache while GGML_HIP_GRAPHS defaults ON); prototype bounded shape-keyed HIP graph cache and/or capture-safe receiver prompt graphs ONLY if launch blocking or graph rebuild accounts for >=5% of split-prompt wall time (require bit-exact parity, bounded VRAM over alternating-topology soak, >=3% warm TTFT improvement, <=2% decode regression)."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **HIP-AR-SDMA-AND-LAYOUT-PROXY-1** [inference] Run a two-part 2x MI210 multi-GPU measurement gate on s1-v13-candidate (3443d45ce): (a) quarter-model representative-layer parallelism proxy comparing -sm layer vs -sm tensor vs DP2 on cached-prefix agent traffic before further kernel tuning (intake-3933); (b) measure CU-kernel vs host-staged vs SDMA copy-engine AllReduce payload crossover under live MoE GEMM overlap with rocprofv3 engine attribution (intake-3932, 3961 MI210 11.3% avg / 23% peak overlap slowdown, 3962, 3973, 3974; 6 warmups + 9 paired samples; adopt ONLY if an arm improves dependent latency >=3% with <=2% serving p95 regression)."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **DSPARK-ANCHOR-STRIDED-VIEW-1** [inference] Port upstream llama.cpp PR #34357 (intake-3927) onto s1-v13-candidate (3443d45ce) to replace confirmed all-thread CPU ggml_cont_1d anchor-ID materialization in the Inkling-2-Mini / DSpark draft path with ggml_get_rows plus strided view while preserving norm, mask, and reservation contracts; require bit-exact greedy token parity, unchanged acceptance length, and paired ABBA decode speedup (no regression >0.5%) on Inkling-2-Mini."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **DRAFTER-MIXED-QUANT-SENSITIVITY-AB-1** [non-inference] Run a zero-training mixed-precision drafter quantization A/B via existing llama-quantize --tensor-type-file (3443d45ce quantize.cpp:124,150) comparing Q8_0 vs KLD+imatrix vs cleanly reimplemented OPQSpec-style composite sensitivity ranking (saliency-weighted error + KL + cosine; DO NOT vendor intake-3972 code which lacks a repo LICENSE; PEARL pre-verification scheduler ruled out for shared-KV DFlash2/MTP) on Qwen4-35B-A3B DFlash2/MTP drafter at d1k and d26k; adopt ONLY if acceptance holds within -0.005 and paired decode improves >=2% at both d1k and d26k."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **DS41F-PREFETCH-BYPASS-REPLAY-1** [non-inference] Extend DS41-VERIFY-1 offline cache replay on recorded DS41F 468B routing traces (intake-3915, 3917, 3918, 3968) to reconcile UMA-MoE vs Capacity-Law Serving (intake-3968 proved lag-2 equals LRU at cap=2k and its simulator lacked a bypass arm and excluded prefetch bytes): compare LRU, bypass/staging prefetch, admit-on-second-touch, and a causal next-layer predictor counting ALL demand+prefetch bytes, plus offline NUMA1/2 PCIe Gen4 mapped-vs-staged vs Zen 5 AVX-512 hot/overflow branch crossover model; stop as DROP unless a policy cuts total transferred bytes >=5% vs LRU."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **LAMQ-QWEN4-EXPERT-ALLOC-AUDIT-1** [non-inference] Audit LookAtMyQuant v4 8-octile live-routing RCO allocation (intake-3919, 3920, 3965; 1,043 groups) on Qwen4-35B-A3B without mutating production GGUFs: intake-3965 showed standard GGUF --tensor-type assignment loses per-expert dimensions on stacked 3D MoE tensors; quantify whole-tensor RCO KLD delta vs IQ4_XS/IQ3_XXS, scope exact per-expert quant extension cost if needed, and compute wave64 gfx90a LDS bank-conflict overhead for an 8 KiB FP16 trellis LUT vs cached-global EXL3 (exl3.cu) before any kernel work (stop if whole-tensor RCO delta <0.005 KLD or LDS stall overhead >10%)."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **ROTLUT-GFX90A-ZEN5-MATH-SCREEN-1** [non-inference] Run an offline CPU-first feasibility screen of rot-lut4+6 (intake-3910, 3911, 3912; 256-wide Walsh-Hadamard rotation + per-matrix signed int8 LUT 8/32 levels + fixed K32 fold order; target-pack quality gate still unrun upstream and strix-trellis intake-3966 rejects gfx90a): benchmark a 1-layer calibrated Zen 5 AVX-512 VNNI decode + hoisted Hadamard microkernel and KLD against our IQ4_XS/Q4_K baseline, plus wave64 gfx90a VGPR/occupancy budget check; stop as DROP unless rot-lut beats IQ4_XS on both KLD and Zen 5 throughput."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **QSA-1M-CEILING-AND-CLOCK-REPLAY-1** [inference] Two-stage INF-59 long-context KV residency gate on post-v13 production quant Qwen4-35B-A3B-Q4_K_M (intake-3908 BasinKV, 3909 Strata-DualGPU, 3921/3922 nanoattention): Stage 0 (S2 offline, 0 GPU) replays recorded 32K/130K QSA-TOPK-ORDER-REPEAT-1 index dumps through a 1,024-pool CLOCK residency simulator to bound host-PCIe miss rate vs Strata exact streaming and BasinKV sparse offload; Stage 1 (S1 single MI210) measures Qwen4-35B-A3B-Q4_K_M q8_0 K + q4_0 V resident decode ceiling and top-k kernel share at 256K/512K/1M (consider PCIe KV offload ONLY if HBM2e exhausts before target depth AND Stage 0 proves <=2 ms/tok PCIe transfer budget)."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-PRIMITIVE-CATALOG-CONTRACTS-1** [non-inference] Inventory existing tested gfx90a (exl3.cu, fattn-gqa-verify.cu, wave64_s_memrealtime_probe.hpp) and Zen 5 AVX-512 (quants.c, repack.cpp) primitives and build a provenance-keyed primitive catalogue adopting Kernel Contracts' 8-part silicon-agnostic contract record (intake-3971: id, scope, pre, post, tolerance, oracle, measurement_protocol, violation_signature) + stub/bad/good three-state calibration + Apache-2.0 ashiba-verify-style JSONL trace & optional k=10 batched Freivalds tolerance check alongside our strict bit-exact gates (intake-3936, 3971, 3976; excludes intake-3936[1] no-audited anchor; zero autonomous AutoKernel loop activation under op-ak-hold)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1** [non-inference] Harden epyc-orchestrator tool execution grounded in Loop v0.7.1 source inspection (intake-3943; PDF intake-3944 remains stage1-unverified with zero numbers cited): (a) add tail-preserving bounded shell/tool output truncation that spills full output to a file path returned to the model (complementing open UFH14-TOOLS-1); (b) audit and enforce fail-closed refusal in tool_policy.py + side_effect_journal.py whenever a policy decision record or journal write fails, plus monotonic parent-policy inheritance for child agents."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **CDOPD-OPSD-GATES-AND-ES-ARM-1** [non-inference] Update held COLAB-DISTILL-DWC-CDOPD-PILOT-1 specification (stays HOLD until serving stack stabilizes; ZERO new Colab jobs or GPU-hours added) with: (a) mandatory OPSD thinking-collapse gates G1-G6 from intake-3949 (forbid own-rollout teacher privileged context, difficulty-tiered reasoning-length/accuracy collapse stop, adversarial malicious-context jailbreak-inheritance delta check, multi-seed held-out gate); and (b) register Evolution Strategies at Scale v3 (intake-563 re-encounter, forward-only N=30 fixed hyperparams, 2PL vs 8PL FLOPs/sample) as an optional backprop-free third comparator arm within the existing held pilot envelope."
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **SPEECH-GPU1-PLACEMENT-SLO-CHECK-1** [non-inference] Before evaluating any Edro-style cooperative HIP memory-throttle or ROCm CU-masking port (intake-3931), verify whether physical device separation on our live 2x MI210 host (GPU1 or Zen 5 EPYC for whisper.cpp / qwentts.cpp vs GPU0/dual-GPU LLM scheduling) already meets both LLM p95 and speech latency SLOs and codify the placement rule in speech-and-multimodal.md and stack-lifecycle-program.md (zero HIP kernel modification unless single-GPU co-location is proven unavoidable)."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-TSUKI-QWEN4-REPLICATION-SMOKE-1** [non-inference] Operator-approved exemption of Tsuki's closed-form Woodbury null-space ridge optimizer (intake-3937; distinct from backprop LoRA GRPO) from the HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO block: run a bounded ~2-3 G4-h Colab Ultra 20x smoke strictly inside an isolated throwaway Colab VM (never bind the unauthenticated 0.0.0.0 logging proxy on a shared/host network), enforcing OPSD collapse/jailbreak gates G1-G6 (intake-3949), multi-seed (>=2) evaluation on non-self-authored held-out tasks, and offline BF16->GGUF merge survival on post-v13 production Qwen4-35B-A3B-Q4_K_M comparing pure Q4_K_M vs mixed Q4_K_M-experts + Q8_0 on only the 80 overlay dense projections (o_proj/out_proj/shared_expert.down_proj via --tensor-type) for local MI210 KLD and held-out verification."
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **VOICE-NEUDECIDE-EN-FASTCMD-SCREEN-1** [non-inference] Screen NeuDecide (intake-3945; 55M / 43 MB Apache-2.0 streaming ONNX CPU speech-to-tool-call model, weights pinned by SHA-256) on Zen 5 EPYC CPU behind VAD over a <=10-tool preselected English orchestrator command subset (matching src/tools/surface_cap.py 4-12 per-role tool caps) plus an explicit no_action fallback to whisper.cpp -> /v1/voice/turn; measure single-thread/4T EPYC latency, false-trigger rate on ambient noise and open-ended conversational speech, tool-name accuracy, and JSON argument exact-match accuracy (adopt ONLY if false-trigger <=2%, exact-match >=85% on bounded commands, and latency beats whisper.cpp cascade)."
    }
  ]
}
```
