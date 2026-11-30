# Stage-2 Deep Dive: AMD Benchmark Canary, Upstream MoE Cache (`--moe-cache-cpu-share`), Router/Device Hygiene & KV-Only MTP Catch-Up

**Date:** 2026-11-29 · **Intake IDs Covered:** `intake-3056`, `intake-3066`, `intake-3071`, `intake-3072`, `intake-3074`, `intake-3083`, `intake-3084`  
**Champion Baseline Inspected:** `C23` = `/mnt/raid0/llm/llama.cpp-experimental @ 5b1b1b733334e7ec703672b38d0ee085cd6f21b0` · Production frozen `v10` = `ffc1bac82`  
**Hardware Era Grounding (`E22-cpu-membw-ddr5-5600-20261129`):**
- **Host CPU:** AMD EPYC 9655 (96C/192T Zen 5, native 512-bit AVX-512 + VNNI, NPS4, 12×96 GB DDR5-5600 + DF channel interleave ON: verified STREAM **`539.3 GB/s`** 96T local / **`485.9 GB/s`** 96T `--interleave=all` / **`248.8 GB/s`** 48T half / **`117.8–124.8 GB/s`** 24T quarter).
- **Host GPU:** AMD Instinct MI210 (`gfx90a`, CDNA2, 104 CUs, wave64, 64 GB HBM2e `1.64 TB/s` peak / `~1.1 TB/s` effective, 64 KB LDS, 16 KB L1/CU, 8 MB L2, PCIe Gen4 x16 `~22–25 GB/s` pinned / `~9–12 GB/s` unpinned `mmap`, host ROCm 6.2 `libamdhip64.so.6` / `libhipblas.so.2` / `librocblas.so.4`).

---

## Executive Synthesis & Stage-3 Action Posture

| Intake ID | Source | Upstream State | `C23` (`5b1b1b733`) Status | MI210 (`gfx90a`) Impact | Zen 5 EPYC 9655 Impact | Recommended Stage-3 Posture |
|---|---|---|---|---|---|---|
| **`intake-3056`** | [`huggingface.co/blog/ggml-org/llamacpp-amd-bench`](https://huggingface.co/blog/ggml-org/llamacpp-amd-bench) | Live (`2026-11-26`) | External monitoring surface | **PARTIAL CANARY:** shared host/graph/HIP paths only; blind to CDNA2 MFMA, `q8wv`/`q8mf`/`q8wp`, wave64 DPP, `q8_0` KV FA, `ub=3..16` verify | Methodology reference (`samples_ns`, `-fa 0,1`, `-d 512-32768*2`) | **`adopt_patterns`**: pair with `intake-3066` for zero-GPU pre-rebase upstream HIP canary |
| **`intake-3066`** | [`ggml-org/llama-install.sh`](https://github.com/ggml-org/llama-install.sh) `@ 108fbe14` | Live (`master`, MIT) | Prebuilt `gfx90a` binary **ABI-incompatible** (`ROCm 7+ .so.7` vs host `ROCm 6.2 .so.6`) | Anonymous HF bucket canary validated live (caught `#30139` `+1.7%` 27B / `+5.09%` A3B jump in `<2 s`) | Adopt `scripts/bench-compare.py` exact sign permutation + Holm-Bonferroni comparator (fixed for `MEASUREMENT.md`) | **`adopt_patterns`**: build `<100`-line canary reader + adapt statistical comparator |
| **`intake-3071`** | [`ggml-org/llama.cpp#32943`](https://github.com/ggml-org/llama.cpp/pull/32943) | **MERGED** (`2026-11-26`, `51ab45e3c`) | Absent (`8/15` hunks exact-clean; C23 `deepseek41.cpp:1343` still emits `CLAMP`) | **0% today on A3B/Q38FN** (`SOFTMAX+CLAMP`); pre-rebase prep for DS41/Inkling 2 (`-4` kernels/layer, `-2.17%` ungraphed) | None (`ggml-cuda` only) | **`worth_investigating`**: fold when syncing upstream `build_moe_ffn` `ggml_scale_bias`, preserving `node_idx >= n_nodes` & adding `!args.norm_bias` asm guard |
| **`intake-3072`** | [`ggml-org/llama.cpp#33142`](https://github.com/ggml-org/llama.cpp/pull/33142) | **MERGED** (`2026-11-27`, `002019745`) | **Bug CONFIRMED present** at `ggml-cuda.cu:5202-5211` (`2/3` hunks exact-clean) | **IMMEDIATE HYGIENE + LANDMINE FIX:** removes `82–128` `hipGetDeviceProperties` calls/MoE graph rebuild; prevents multi-GPU/`-ot`/`--n-cpu-moe` cliff | None (`ggml-cuda` only) | **`adopt_component`**: immediate zero-risk `+3/-6` C24 cherry-pick |
| **`intake-3074`** | [`ggml-org/llama.cpp#33133`](https://github.com/ggml-org/llama.cpp/pull/33133) | **MERGED** (`2026-11-27`, `e7ec6361d`) | Absent (entire upstream `src/llama-moe-cache.cpp` stack absent from C23) | Mandatory crash fix (`GGML_ASSERT`) for cross-backend router placement (`-ot`) & P4 2nd-GPU rollout | Enables CPU-router + GPU-cache splits | **`worth_investigating`**: bundle inside 8-PR upstream `llama-moe-cache` rebase package |
| **`intake-3083`** | [`ggml-org/llama.cpp#30966`](https://github.com/ggml-org/llama.cpp/pull/30966) | **MERGED** (`2026-11-07`, `e95426f16`) | Absent (requires 8-PR `llama-moe-cache` stack + 6-line `repack.cpp:4480` negative-ID fix) | **HARD PREREQUISITE** for MI210 dynamic MoE cache: unlocks `18–22 GB` (`Q38FN`) & `40–45 GB` (`DS41`) HBM2e hot-expert caching | **11×–16× BW advantage** (`485–539 GB/s` DDR5 vs `22 GB/s` PCIe4): `share=0.90–0.98` wins `1.58–2.63×` on `Q38FN` MTP/slices & `1.41–2.20×` on `DS41` | **`adopt_component`**: anchor of 8-PR `llama-moe-cache` rebase package (fixing `common/arg.cpp:2760` NaN UB + `repack.cpp:4480` assert) |
| **`intake-3084`** | [`ggml-org/llama.cpp#31750`](https://github.com/ggml-org/llama.cpp/pull/31750) | **OPEN** (`0cfbb4380`, `2026-11-22`) | Absent (all prerequisite null-buffer guards ALREADY in `C23`!) | Cuts `Qwen3.8-27B` MTP catch-up weights `-85.2%` (`-3.65%` 131k prefill / `-2.19%` decode on W7800) | **HIGH VALUE on live CPU MTP roles:** cuts `A3B` catch-up weights `-90%` decode / `-98.7%` prefill; **+4-line `qwen4exp` extension** cuts `Q38FN` catch-up `-68%` + 100% catch-up FA | **`adopt_component`**: immediate low-risk `~45`-line C24 cherry-pick + 4-line `qwen4exp.cpp` extension |

---

## 1. AMD Benchmark Dashboard & Harness (`intake-3056` + `intake-3066`)

### 1.1 Primary-Source Verification (`llamacpp-amd-bench.html` & `ggml-org/llama-install.sh @ 108fbe14`)

- **Blog post (`intake-3056`):** Published `2026-11-26` by Adrien Gallouët (`angt`), Simon Pagezy (`pagezyhf`), and Abdennacer Badaoui (`badaoui`). Contains **zero throughput figures in prose**; announces the public HF Space explorer backed by the public Hugging Face Storage Bucket `ggml-org/install.sh-benches-data`.
- **Backing repository (`intake-3066`):** `ggml-org/llama-install.sh` pinned at `108fbe14f58293ac8bdf2e3d9efaf492d716c69d` (`master`, `2026-11-22`, MIT, 55 blobs). Full audit of workflows, helper scripts, and binary requirements:
  1. **Weekly scheduled AMD runners (`bench-gfx1151.yml` & `bench-gfx1201.yml`):**
     - Schedule: `cron: '0 0 * * 3'` (Wednesday 00:00 UTC) + `workflow_dispatch` / `workflow_call`. *(Code-reading bug caught: both workflows declare `inputs.target` at lines 12–15 but never reference it in the job after PR `#177` split `bench.yml`.)*
     - Hardware runners (verified from live `b12826` JSONL metadata):
       - `gfx1151`: `[self-hosted, Linux, devlab-dispatch, strix-halo]` — `AMD RYZEN AI MAX+ 395 w/ Radeon 8060S` (RDNA3.5 APU, wave32, unified LPDDR5X), **112 targets across 12 models** (`224` JSONL files/build), including our exact served models `unsloth/Qwen3.8-27B-GGUF` (`Q8_0` + 8 quants) and `unsloth/Qwen3.6-35B-A3B-GGUF` (`Q8_0`, `MXFP4_MOE`, +8 quants).
       - `gfx1201`: `[self-hosted, Linux, devlab-dispatch, radeon-r9700]` — `AMD EPYC 9655 96-Core Processor` + `AMD Radeon AI Pro R9700S` (RDNA4 discrete 32 GB GDDR6, wave32), **94 targets across 11 models** (`188` JSONL files/build; omits `gpt-oss-120b`, 27B/35B/26B `BF16`, `A3B Q8_0`, and limits `Inkling-2-Mini` to `IQ4_NL`).
       - **Zero CDNA / Instinct (`gfx90a`) benchmark runners exist.**
     - Exact benchmark invocation (identical on both workflows; `-pp.jsonl` prompt sweeps were retired per HF Space `bucket-data.mjs:14`):
       > SOURCE-QUARANTINE: {url: "https://raw.githubusercontent.com/ggml-org/llama-install.sh/108fbe14f58293ac8bdf2e3d9efaf492d716c69d/.github/workflows/bench-gfx1151.yml", retrieved: "2026-11-30T00:06:14Z", sha256: "37b0cbd67e4d"}
       ```text
       bench() { ~/.llama-app/llama bench -v -fa 0,1 -hf "$MODEL:$QUANT" -o jsonl -r 10 "$@"; }
       bench > "output/$NAME/$QUANT.jsonl"
       bench -p 0 -n 128 -d 512-32768*2 > "output/$NAME/$QUANT-tg.jsonl"
       ```
     - Uploader (`scripts/upload.py`, 41 lines): wraps `httpx.HTTPTransport` in `RetryTransport(max_retries=5)` retrying HTTP `429`, `>= 500`, and `httpx.TransportError` with `min(2**attempt, 30)` s backoff, then runs `HfApi().sync_bucket("output", f"hf://buckets/{sys.argv[1]}")`.
  2. **Hidden gem — zero-dependency paired statistical regression gate (`scripts/bench-compare.py`, 185 lines, pure stdlib):**
     - Interleaved randomized pairing: `NUM_ROUNDS = 20`, deterministic `SEED = 42`; each round flips `base_first = random.Random(SEED + i).random() < 0.5` and runs `llama bench --offline -fa 0,1 -hf <tag> -o jsonl -r 10`.
     - **Exact one-sided sign permutation test** (`sign_perm_test(base, cur)` enumerating all `2^n = 1,048,576` exact sign flips for `H1: mean(base - cur) > 0`), **Holm-Bonferroni** adjustment across 4 keys (`pp512/fa0`, `pp512/fa1`, `tg128/fa0`, `tg128/fa1`) at `ALPHA = 0.05`, and practical drop gate `DROP_TOLERANCE = 0.05`.
     - **Four defects to fix before reusing under `MEASUREMENT.md`:** (1) averages raw `avg_ts` (retaining sample-0 cold/thermal outlier) instead of trimmed/median `samples_ns`; (2) pure-Python `O(2^n)` stalls for `n >= 24` without Monte Carlo fallback; (3) exits `0` (fails open) when `not any(cur_s.values())`; (4) omits GPU residency/thermal witnesses and two-sided gain reporting.
  3. **Host ABI incompatibility of prebuilt `gfx90a` ROCm binaries (`REQUIREMENTS.md:12`, `build-any-linux-rocm.yml`, `rocm/probe.cc`):**
     - `llama-install.sh` **does** build `gfx90a` Linux binaries (`GGML_HIP=ON`, `GGML_HIP_ROCWMMA_FATTN=ON`, compiled via pip-installed AMD nightly wheels `rocm[devel,libraries,device-gfx90a]==10.3.0a20261104` from `https://nightly.repo.amd.com/rocm/whl-next/`).
     - However, `REQUIREMENTS.md:12` pins `GLIBC 2.35` plus ROCm 7+/10.x SONAMEs **`libamdhip64.so.7`**, **`libhipblas.so.3`**, **`librocblas.so.5`**, whereas our MI210 host `/opt/rocm/lib/` runs ROCm 6.2 (**`libamdhip64.so.6`**, **`libhipblas.so.2`**, **`librocblas.so.4`**). Prebuilt `llama-install.sh` binaries **cannot** run on host `/opt/rocm` (and would bypass frozen `v10`/custom `C23`).

### 1.2 Live Canary Proof-of-Signal & `gfx1151`/`gfx1201` → MI210 (`gfx90a`) Transfer Boundary

Anonymous live probing of `https://huggingface.co/api/buckets/ggml-org/install.sh-benches-data/tree` (zero auth, zero GPU/CPU compute, `< 2 s`) confirmed **35 builds (`b9744`..`b12826`, 412 files/build, sub-weekly cadence)** and caught a real shared-HIP jump between `b12765` (`9c003a97a`, `2026-11-26`) and `b12826` (`8e23278c7`, `2026-11-28`):

| Hardware | Model/Quant | Metric | `b12652` (`212c547fe`) | `b12765` (`9c003a97a`) | `b12826` (`8e23278c7`) | `b12765 → b12826` Δ | Within-Run CV |
|---|---|---|---:|---:|---:|---:|---:|
| `gfx1151` | `Qwen3.8-27B/Q8_0` | `tg128/fa0` | `7.77 ± 0.01` | `7.76 ± 0.00` | **`7.89 ± 0.00`** | **`+1.68%`** | `0.01–0.07%` |
| `gfx1151` | `Qwen3.8-27B/Q8_0` | `tg128/fa1` | `7.80 ± 0.00` | `7.79 ± 0.00` | **`7.92 ± 0.00`** | **`+1.67%`** | `0.01–0.06%` |
| `gfx1201` | `Qwen3.8-27B/Q8_0` | `tg128/fa0` | `19.75 ± 0.01` | `19.82 ± 0.00` | **`20.17 ± 0.01`** | **`+1.77%`** | `0.02–0.04%` |
| `gfx1201` | `Qwen3.8-27B/Q8_0` | `tg128/fa1` | `19.84 ± 0.01` | `19.92 ± 0.00` | **`20.26 ± 0.01`** | **`+1.71%`** | `0.01–0.03%` |
| `gfx1151` | `Qwen3.6-35B-A3B/Q8_0` | `tg128/fa0` | — | `47.33` | **`49.74`** | **`+5.09%`** | — |
| `gfx1201` | `Qwen3.8-27B/Q8_0` | `pp512/fa0` | `1500.31 ± 52.30` | `1505.35 ± 42.49` | `1516.16 ± 39.10` | `+0.72%` | **`2.58–3.49%`** *(drops to `0.53%` without sample 0!)* |

- **Noise calibration:** On discrete `gfx1201`, `pp512/fa0` runs first (`samples_ts[0] = 1407.03` vs `mean(samples_ts[1:]) = 1528.29`); dropping sample 0 collapses CV **4.9× (`2.58% → 0.53%`)**. On APU `gfx1151`, `samples_ts[0] = 413.02` is faster than sustained-TDP `samples_ts[1:] = 391.63`. By contrast `tg128` has **`0.01–0.04%` CV** on both devices.
- **Exact predictive boundary (`RDNA → MI210 gfx90a`):**
  - **HIGH predictive power:** Graph/host/allocator/HIP-graph/fusion matching (`ggml-cuda.cu`, `llama-graph.cpp`, `llama-memory-recurrent.cpp`) — proven by `#30139` (`intake-3035`, in-place GDN recurrent state reads) moving both `gfx1151` and `gfx1201` in lockstep (`+1.67–1.77%` on 27B, `+5.09%` on A3B).
  - **LOW / BLIND:** CDNA2 MFMA MMQ (`mmq-config-cdna.cuh`), our custom C23 kernels (`q8wv`/`q8mf`/`q8wp`/`gv_fattn`), wave64 DPP (`width == 64` is dead code on wave32 RDNA), `Q8_0` KV FlashAttention (bucket runs `type_k/v=f16` only), and speculative verify widths (`ub = 3..16`; bucket runs `ub = 512` and `tg128 np = 1` only).
  - **Operational conclusion:** Use the HF bucket as a **free weekly/pre-rebase upstream HIP triage canary** (`< 40 KB` download across 4 fleet proxies, dropping sample 0, requiring `gfx1151 + gfx1201` sign consensus), never as a replacement for local MI210 paired gates.

---

## 2. Canary-Surfaced Upstream Harvest (`intake-3071` & `intake-3072`)

Inspecting the `b12765..b12826` (`9c003a97a...8e23278c7`, 61 commits) canary window surfaced three merged upstream PRs (`#32943`, `#33142`, `#33133`) alongside already-indexed `#30139` (`intake-3035`).

### 2.1 `intake-3071` (`ggml-org/llama.cpp#32943`) — Fused Top-K MoE Additive Sum Bias

- **Metadata:** Merged `2026-11-26T09:30:43Z` (`51ab45e3c`, author `am17an`, approved by `anujj`, `+39/-16` across `ggml-cuda.cu`, `topk-moe.cu`, `topk-moe.cuh`). Compiles directly into `ggml-hip` (`gfx90a`). Zero CPU files touched.
- **Mechanism:** Previously `ggml_cuda_topk_moe_fusion` only matched `SUM_ROWS -> GGML_OP_CLAMP -> DIV -> RESHAPE`. DeepSeek-V4.1 and Inkling 2 use `ggml_scale_bias(sum, 1, eps)` (`GGML_OP_SCALE` with `scale == 1.0f`, `bias == eps`), causing fusion to abort after `GET_ROWS` and leaving 4 unfused kernels/MoE layer. `#32943` adds `norm_bias` and computes `wt_sum = max(wt_sum, clamp_val) + config.norm_bias` (identical to Metal `#31615`; `bias = 0` leaves `CLAMP` models bitwise unchanged).
- **Measured on GB10 (`Inkling 2 Mini IQ4_NL`):** `7351 → 7159` kernels/tok (`-192` across 48 layers, `tg32` graphs off), GPU time `35.03 → 34.27 ms` (`-2.17%`), KLD `0.0038` over 40 chunks (same top-p `97.8%`), `test-backend-ops -o TOPK_MOE` `692/692` pass. With CUDA graphs enabled, `tg128` fell within machine noise.
- **Attribution correction & C23 (`5b1b1b733`) audit:**
  1. **Zero hits on A3B / Q38FN / DS41 in `C23` today:** Verified directly in `C23`: `qwen35moe.cpp:509` (A3B) and `qwen4exp.cpp:1167` (Q38FN) use `SOFTMAX + CLAMP` (A3B already runs AK-ASM-H11 AITER asm), and `src/llama-graph.cpp:2674-2688` still emits `CLAMP` even for `deepseek41.cpp:1343`. The HF bucket `+5.09%` A3B jump came **100% from `#30139` (`intake-3035`)** eliminating 30-layer GDN recurrent state copies, **0% from `#32943`**.
  2. **Two mandatory safety catches when porting to C24:**
     - **Upstream null-deref omission (`pr_32943.diff:38-41`):** `#32943` increments `node_idx++` past `denom` without re-checking `node_idx < n_nodes` before dereferencing `nodes[node_idx]->op != GGML_OP_DIV`. `C23` (`ggml-cuda.cu:3266`) already carries the AK-ASM-H11 r2 `node_idx >= n_nodes ||` guard — **must be preserved**.
     - **C23 `topk-moe-asm-gfx90a.cu` guard (`L250-252`):** reads `op_params[0]` assuming `CLAMP`; on `GGML_OP_SCALE`, `op_params[0] = 1.0f` only fails `<= k/E` by accident. **Must add `TOPK_ASM_REQUIRE(!args.norm_bias, "norm bias");`** and port `#31615`'s `norm_bias=1` TBO tests per V6R-4b.

### 2.2 `intake-3072` (`ggml-org/llama.cpp#33142`) — Cache CUDA/HIP Device Type at Init

- **Metadata:** Merged `2026-11-27T14:18:25Z` (`002019745`, author `NoahOksuz` + `JohannesGaessler`, `+3/-6` across `common.cuh` and `ggml-cuda.cu`, fixes `#33132`).
- **Mechanism & Upstream Measurements:** Adds `enum ggml_backend_dev_type type` to `cuda_device_info`, sets it once in `ggml_cuda_init()` from raw `prop.integrated` (not the forced-off `integrated` flag from `#15034`), and returns the cached field in `ggml_backend_cuda_device_get_type()`. On 2 virtual RTX 5090s (`-ts 11/89 -ot`, `Inkling-2-Mini UD-Q4_K_XL tg64`), CUDA 12.9 jumped **`27.0 → 103.1 t/s` (`3.82×`)** (`nsys` 16 tokens: `cudaGetDeviceProperties` `713 calls / 668 ms → 13 init-only calls`; CUDA 13.0 `100.0 → 101.3 t/s`). Author explicitly noted HIP/iGPU/MUSA/multi-physical GPUs were untested.
- **Exact C23 (`5b1b1b733`) audit:**
  - **Bug confirmed byte-identical in `C23`** at `ggml/src/ggml-cuda/ggml-cuda.cu:5202-5211` (invokes `hipGetDeviceProperties` on every `ggml_backend_dev_type()` call).
  - While `C23` lacks upstream's per-token `ggml_backend_sched_copy_input` caller today, `C23` **does** call `ggml_backend_dev_type()` in a hot per-layer loop inside `build_moe_ffn` (`src/llama-graph.cpp:2628`: **82 calls/graph rebuild on A3B, 128 on Q38FN hybrid**), plus `llama-context.cpp`, `fit.cpp`, and `llama-bench.cpp`.
  - **Cherry-pick cleanliness:** `2/3` hunks exact-clean; sole trivial conflict is placing `info.devices[id].type = prop.integrated ? ...` right after `C23`'s `#endif` at `ggml-cuda.cu:348`. **Immediate zero-risk C24 cherry-pick** that also defuses a severe multi-GPU / `-ot` / `llama-moe-cache` rebase landmine.

---

## 3. Upstream Backend-Agnostic MoE Cache (`intake-3074` + `intake-3083`)

### 3.1 The 8-PR Upstream `src/llama-moe-cache.cpp` Stack vs `C23` (`5b1b1b733`)

`C23` (`5b1b1b733`) has **zero** `src/llama-moe-cache.cpp` / `--moe-cache-mib` / `--moe-cache-cpu-share` code — only static layer-level `--n-cpu-moe` / `-cmoe` / `-ot`. Unlike the previously audited `cafe-llama` CUDA-only `moe-cache.cu` (`intake-1925`, which failed HIP compilation on 6 unmapped CUDA runtime symbols), upstream's 8-PR stack (`#29887` base GPU cache → `#30112` multi-GPU → `#30637` SLRU → `#31233` [`intake-2865`] ClassLRU → **`#30966` [`intake-3083`] `--moe-cache-cpu-share`** → `#32157` move to `src/llama-moe-cache.cpp` → `#31775` scheduler split → **`#33133` [`intake-3074`] cross-backend selection**) is **backend-agnostic via `ggml_backend_tensor_{get,set}_async` + `ggml_backend_sched`**, making it cleanly portable to MI210 HIP!

- **`intake-3074` (`#33133`, merged `2026-11-27` `e7ec6361d`, `+9/-3`):** Fixes `#33101` where `llama_moe_cache::impl::copy()` aborted on `GGML_ASSERT(sel->op == GGML_OP_RESHAPE)` when top-k expert selection ran on a different backend than the MoE cache (e.g., multi-GPU split or `-ot "ffn_gate_inp=CPU"`). Stores `n_used` per layer in `build_lookup()` and derives `n_tokens = ggml_nelements(sel) / n_used`. Verified greedy-identical on `Inkling-2-Mini IQ4_NL` (`RTX PRO 6000 + ggml-rpc-server` router, with and without `--moe-cache-cpu-share 0.75`). Cannot be cherry-picked standalone onto C23; **must be bundled in the 8-PR rebase package** (critical for explicit CPU-router overrides and the planned P4 2nd GPU).
- **`intake-3083` (`#30966`, merged `2026-11-07` `e95426f16`, `+1,169/-183`, 18 files, approved by `pwilkin`, `sanmai`, `ggerganov`):**
  1. **Warmup protection & CRF-guided CPU miss filtering (`c6717826c9`, folding `#31853`):** While the cache fills (`n_filled < n_slots`), `100%` of misses upload. Once full, fixed-point carry (`cpu_share_q = lround(share * 65536)`) routes the exact fraction `F` of **lowest-CRF (coldest)** misses to CPU without thrashing GPU ClassLRU slots, while hottest misses upload.
  2. **Zero-slot GPU trick + negative-ID CPU split:** Allocates `n_slots + min(n_expert_used, 64) + 1` cache slots; CPU-handled misses get per-token-distinct zeroed slots on GPU (`0.0f` contribution) while GPU-handled experts get `-1` IDs on CPU (skipped, `0.0f` output); `ggml_add` merges both halves cleanly. `can_cpu_share` (`!weight_before_ffn && loras->empty() && !hdmd->rot`) is verified **`true`** in C23 for both **`Q38FN`** (`qwen4exp.cpp:1167`) and **`DS41`** (`deepseek41.cpp:1343`).
  3. **True CPU/GPU overlap (`ggml_backend_sched_prefetch_inputs`):** Prefetches CPU-split activation inputs asynchronously (`ggml_backend_tensor_get_async`) *before* the GPU host-weight upload callback fires, synchronizing CPU execution on `prefetch_event` alone so **CPU misses execute in parallel with GPU uploads and cached hits**.
  4. **Automated tuner (`scripts/moe-cache-tune.py`, 630 lines):** Fits a 5-parameter OLS model (`base`, `up`, `cpu`, `split`, `overlap`) over 6 calibration runs (`MCT1` traces) and replays float32 `ClassLRU` to pick the lowest share within 5% of peak t/s.
  5. **Broad multi-hardware validation:** `am17an` (`Q38FN IQ4_NL`, `6464 MiB` `24.2 → 47.6 t/s` **`1.97×`**); `satoyon` (RTX 3090 + 5950X on **our exact `Q38FN UD-IQ4_XS`**, `5632 MiB` `19.5 → 31.8 t/s` `+63%`, `0.7%` OLS fit error); `MichaelDietzel` (PCIe 3 + 136 GB/s RAM pinned: 5060Ti `s=0` regressed to `38.8` vs `-cmoe 44.2`, while `s=0.9` hit **`73.7 t/s`**); **`Skyrion9` (AMD RX 6700 `-device Rocm0`: `8 → 16 t/s` `2.0×`, coherent output)**. Negative controls (`sasa7812` R9700 PCIe5, `eapache` RTX PRO 4500 PCIe5) prove the boundary condition: `share > 0` only wins when **`CPU_RAM_BW > PCIe_upload_BW`**.

### 3.2 Quantitative Payoff on EPYC 9655 (`485–539 GB/s`) + MI210 (`64 GB` HBM2e, PCIe Gen4)

On desktop PCIe 5.0 boxes (`50 GB/s` upload ≈ `50–85 GB/s` DDR5), `share = 0` often beats CPU execution. **On our server, that inequality is inverted by an order of magnitude:** 12-channel DDR5-5600 (`485.9–539.3 GB/s` STREAM → `~280 GB/s` effective 96T / `~160 GB/s` 48T / `~80 GB/s` 24T) outruns pinned PCIe Gen4 x16 (`~22 GB/s`; unpinned `~10 GB/s`) by **`11×–16×`**!

Using verified on-disk GGUF sizes (`Q38FN UD-IQ4_XS`: `34.15 GB` non-expert + `59.52 GB` routed `_exps`, leaving `~18–22 GB = 30–37%` MI210 cache; `DS41 MXFP4`: `9.43 GB` non-expert + `288.78 GB` routed `MXFP4` + `203.39 GB` host `I8` Engram, leaving `~40–45 GB = 14–16%` MI210 cache; `split_ms = 2.5 ms`):

| Workload / CPU Slice | Active Routed / Step | All-CPU (`-cmoe`) | Static `--n-cpu-moe` (33% / 15% GPU) | Dynamic Cache `share=0` (Pinned / Unpinned) | Dynamic Cache + `#30966` `share=0.95` (Pinned / Unpinned) | Dynamic vs Static `--n-cpu-moe` |
|---|---:|---:|---:|---:|---:|---|
| **`Q38FN` 96T `ub=1`** (non-spec) | `1.163 GB` | `4.15 ms` | **`3.13 ms`** | `4.42` / `8.54 ms` | `3.83` / `4.37 ms` | Parity/loss (`0.82–0.88×`): `2.5 ms` split tax outweighs `1.16 GB` |
| **`Q38FN` 48T half `ub=1`** | `1.163 GB` | `7.27 ms` | `5.22 ms` | `4.42` / `8.54 ms` | **`3.83`** / `4.37 ms` | **`1.36×` faster** (frees 48 cores!) |
| **`Q38FN` 24T quarter `ub=1`** | `1.163 GB` | `14.53 ms` | `10.08 ms` | `4.42` / `8.54 ms` | **`4.07`** (`s=0.90`) / `4.85 ms` | **`2.48×` faster** (1 quarter + MI210 matches 96T!) |
| **`Q38FN` 96T `ub=5` MTP verify** | `4.418 GB` | `15.78 ms` | `11.90 ms` | `16.8` / `32.5 ms` | **`7.54`** (`6.52` @ `s=0.98`) / `9.59 ms` | **`1.58×–1.83×` faster** (our LIVE serving path!) |
| **`Q38FN` 48T `ub=5` MTP verify** | `4.418 GB` | `27.61 ms` | `19.82 ms` | `16.8` / `32.5 ms` | **`7.54`** / `9.59 ms` | **`2.63×` faster** |
| **`DS41 MXFP4` 96T `ub=1`** (Zipf `72/66%`) | `4.512 GB` | `16.12 ms` | `14.31 ms` | `44.3` / `93.5 ms` | **`8.69`** / `12.88 ms` | **`1.65×` faster** (`5.1×` over `share=0`!) |
| **`DS41 MXFP4` 48T `ub=1`** (Zipf `72/66%`) | `4.512 GB` | `28.20 ms` | `24.59 ms` | `44.3` / `93.5 ms` | **`11.61`** (`11.20` @ `s=0.90`) / `12.88 ms` | **`2.12×–2.20×` faster** |

### 3.3 Mandatory Rebase Fixes & Cross-PR `HIP_Host` vs `CPU_REPACK` Collision

1. **Unfixed post-merge CLI NaN UB (`common/arg.cpp:2760`):** `share < 0.0f || share > 1.0f` lets `--moe-cache-cpu-share nan` exit `0` and trigger UB in `std::lround` (verified post-merge on `b1b770d90` and `31953bcf74ba`). Fix: `!std::isfinite(share) || share < 0.0f || share > 1.0f`. *(Also guard `scripts/moe-cache-tune.py:496,728` for `n_expert_used >= 64` and `--mmproj` VRAM.)*
2. **Negative-ID CPU `MUL_MAT_ID` audit in `C23` (`5b1b1b733`):** `ggml-cpu.c` (`L1960, L2150`) and all three `GGML_IQK=1` paths (`iqk_dispatch.cpp:594, 717, 919`) **already** skip `i02 < 0` and zero outputs — **but `repack.cpp:4480` STILL asserts `GGML_ASSERT(i02 >= 0 && i02 < n_as)`!** Add `#26631`'s ~6-line skip+zero fix to `repack.cpp:4480` before any `--no-host` `CPU_REPACK` run.
3. **`HIP_Host` vs `CPU_REPACK` collision (`#19738` × `#30966`, `C23:src/llama-model.cpp:941-973`):** `Q38FN UD-IQ4_XS` gets **both** pinned `22 GB/s` `HIP_Host` uploads AND full Zen 5 `GGML_IQK=1` CPU misses simultaneously (IQK runs directly on `HIP_Host`). By contrast, `DS41 MXFP4` is excluded from `iqk_typeA_supported()` (`XFER-4b`), so `HIP_Host` bypasses `block_mxfp4x8` (`intake-3085`) and falls back to slower non-repack `vec_dot`. Re-enabling MXFP4 in `GGML_IQK=1` (with `#33255`'s vectorized E8M0 math) resolves this cleanly.

---

## 4. KV-Only Graphs for MTP Draft Catch-Up (`intake-3084`, `ggml-org/llama.cpp#31750`)

- **Metadata:** OPEN (`0cfbb4380`, authored `2026-11-05`, opened `2026-11-22`, author `ravel7524`, `+162/-11` across 6 files, 0 formal reviews, AI disclosure: YES).
- **Mechanism (prunes MTP draft block ONLY — target trunk still runs to produce `h_tgt`):**
  1. Adds 25-line `llm_graph_context::build_attn_kv_store()` (`src/llama-graph.cpp:3322-3345`) applying optional `self_k_rot`/`self_v_rot`, expanding `v_cur` then `k_cur` (preserving RoPE-to-KV-write fusion), and calling `mctx_cur->cpy_k`/`cpy_v`.
  2. In `graph_mtp` (`qwen35.cpp`, `qwen35moe.cpp`, `qwen3next.cpp`), moves `build_inp_out_ids()` below an early-return guard after `Kcur` RoPE: when `n_outputs == 0 && (!cparams.embeddings_nextn || cparams.embeddings_nextn_masked)`, calls `build_attn_kv_store(inp_attn, Kcur, Vcur, il); return;`.
  3. Pull-based graph dead-code elimination prunes `wq`, Q-norm, `gate`, `RoPE(Q)`, full quadratic MTP FlashAttention, `sigmoid(gate)`, `wo`, `attn_post_norm`, the **entire MTP MoE/dense FFN + shared expert**, `head_norm`, and LM head.
- **Verification & Benchmarks:**
  - `tests/test-llama-archs.cpp` (`+103/-5`): `check_mtp_catchup()` proves bit-identical F16 and Q8_0 KV slot state with strictly fewer graph nodes (`149/149` CPU + W7800/Vulkan at seeds 1 & 42; 8 decode seeds identical tokens & acceptance; 32k F16 / 8k Q8_0 checkpoint rollback verified).
  - Author (`W7800/RADV`, `Qwen3.8-27B Q8_0 + Q4_0 MTP`, `ub=2240`, `131,072` tok A/B/B/A): cumulative prompt **`414.76 → 399.60 s` (`-3.65%`)**, decode/spec-step **`106.75 → 104.41 ms` (`-2.19%`)**.
  - Independent (`sorasoras`, `Tesla P40 sm_61`, `Qwen3.5-9B`, `draft-n 2`, `q8_0` KV, `25,663`-tok prompt, 3 runs): prompt **`45,905 ± 13 → 42,812 ± 20 ms` (`-6.7%`, prefill `+7.2%` `559.0 → 599.4 tok/s`)**, decode **`37.45 → 37.94 tok/s` (`+1.3%`)**.
- **Exact `C23` (`5b1b1b733`) Audit & Critical `qwen4exp` Discovery:**
  - Absent from `C23`, while **all prerequisite null-buffer guards already exist in `C23`** (`self_kq_mask->buffer` at `src/llama-graph.cpp:805-819`, `kv_rows_used` `:718`, `dca_sel/pos` `:824/829`, `n_outputs > 0` in `llama-context.cpp`).
  - **CRITICAL CATCH — Upstream `#31750` MISSES `Q38FN` (`arch=qwen4exp`):** `C23:src/models/qwen4exp.cpp:544-552` already puts `inp_out_ids` after `wo` (skipping FFN/head), **but still executes `wq` (`33.42 MB`), Q-norm, `gate`, `RoPE(Q)`, full quadratic MTP FlashAttention (`64 MB` KV @ 32k, `256 MB` @ 131k), and `wo` (`16.71 MB`) on every catch-up!** Adding the exact same 4-line guard after `Kcur` RoPE at `qwen4exp.cpp:531` closes this gap completely.
  - **Measured on-disk GGUF catch-up traffic savings:**
    - `Qwen3.6-35B-A3B-MTP Q8_0` (`qwen35moe`, direct hit): retains `11.14 MB` (`eh_proj + wk + wv`), eliminates `wq + wo + full FA + 256-expert Q8_0 MoE FFN + shared expert` → **`~90%` decode catch-up weight cut (`~100–120 → 11.1 MB`), `~98.7%` prefill catch-up weight cut**.
    - `Q38FN UD-IQ4_XS + mtp-shared-Q8_0` (`qwen4exp`, **+4-line extension**): retains `23.68 MB`, eliminates `50.14 MB` (`wq + wo`, **`-68%`**) + **100% of catch-up FlashAttention**.
    - `Qwen3.8-27B Q8_0 + mtp-Q8_0` (`qwen35`, direct hit): eliminates `384.37 MB` (`-85.2%`); secondary on MI210 where `DFlash2` already uses KV-only injection.
  - **Only 2 trivial C23 adaptations (~45 lines total):** use C23's single `inp->self_k_rot`/`self_v_rot` pointers (not `[il]` arrays), skip absent `qwen3next::graph_mtp`, and extend to `qwen4exp.cpp`. Cleanly orthogonal to C23 cold-pos-0 MTP reset, `LLAMA_MTP_DRAFT_VOCAB`, `LLAMA_MTP_DRAFT_HEAD_SVD`, and `LLAMA_MTP_DRAFT_WINDOW`.

---

## 5. Derived-Actionables Ledger

| Action ID | Source(s) | Proposed Owner Handoff | Concrete Action / Probe or Decline |
|---|---|---|---|
| `ACT-B2-1` | `intake-3056`, `intake-3066` | `benchmark-suites.md` / `rocm-kernel-authoring.md` | Add `<100`-line read-only weekly/pre-rebase upstream HIP canary script polling `ggml-org/install.sh-benches-data/tree` on 4 fleet proxies (`Qwen3.8-27B/Q8_0`, `A3B/Q8_0+Q6_K`, `gpt-oss-20b/Q4_K_M`, `Inkling-2-Mini/IQ4_NL`), dropping sample 0 and requiring dual-RDNA (`gfx1151`+`gfx1201`) sign consensus (`>= 1.5%` `tg128` / `>= 2.0%` `pp512/fa1`). |
| `ACT-B2-2` | `intake-3066` | `benchmark-suites.md` | Adapt `scripts/bench-compare.py`'s exact sign permutation + Holm-Bonferroni gate into local AB/BA harnesses with `MEASUREMENT.md` fixes (trimmed/median `samples_ns`, Monte Carlo fallback for `n > 20`, fail-closed on empty output, residency/thermal witness). |
| `ACT-B2-3` | `intake-3072` | `rocm-kernel-authoring.md` / `kernel-champion-and-promotion.md` | Immediate zero-risk C24 cherry-pick of `#33142` (`+3/-6`, place `info.devices[id].type` after `#endif` at `ggml-cuda.cu:348`). |
| `ACT-B2-4` | `intake-3084` | `speculative-decoding.md` / `kernel-champion-and-promotion.md` | Immediate low-risk C24 cherry-pick of `#31750` (`~45` lines, single `self_k_rot`/`self_v_rot` pointers) **extended by 4 lines to `src/models/qwen4exp.cpp::graph_mtp`** + `check_mtp_catchup` unit test; paired prefill/decode A/B on `A3B-MTP` and `Q38FN+MTP`. |
| `ACT-B2-5` | `intake-3083`, `intake-3074` | `deepseek-v41-flash-evaluation.md` / `kernel-champion-and-promotion.md` | Plan unified 8-PR upstream backend-agnostic `llama-moe-cache` rebase package (`#29887..#33133` incl. `#30966` `--moe-cache-cpu-share` & `#33133`), bundling four mandatory fixes: `!std::isfinite(share)` (`common/arg.cpp:2760`), `#26631` negative-ID skip (`repack.cpp:4480`), `#33142` cached dev type, and `#33133` cross-backend router fix; target `Q38FN` MTP `ub=5` / 24T-48T slices and `DS41 MXFP4`. |
| `ACT-B2-6` | `intake-3071` | `rocm-kernel-authoring.md` / `deepseek-v41-flash-evaluation.md` | Queue `#32943` for next upstream `build_moe_ffn` sync (preserving `node_idx >= n_nodes` at `ggml-cuda.cu:3266`, adding `TOPK_ASM_REQUIRE(!args.norm_bias)` to `topk-moe-asm-gfx90a.cu`, and porting `#31615` TBO tests). |
| `DEC-B2-1` | `intake-3066` | *(declined)* | **Decline** installing prebuilt `llama-install.sh` `gfx90a` binaries on host: ROCm 7+ SONAME mismatch (`libamdhip64.so.7` vs host ROCm 6.2 `.so.6`) and incompatible with frozen `v10`/custom `C23`. |

---

## 6. Surfaced & Declined / Wave-Cap-4 Source Ledger

- **Bearing on `intake-3056`:** `https://github.com/stew675/llama-cpp-rdna-boosts/discussions/393` (declined: community `gfx1100` RDNA3 benchmark thread, non-CDNA monitor-only).
- **Bearing on `intake-3066`:** `https://github.com/angt/featcode` (declined: compact CPU ISA feature fingerprint utility, low-priority portability reference); `https://nightly.repo.amd.com/rocm/whl-next/` (declined as standalone intake: AMD nightly per-target ROCm SDK wheels noted inside `intake-3066` for potential isolated container toolchain tests).
- **Bearing on `intake-3071`:** `https://github.com/ggml-org/llama.cpp/pull/31615` (declined as standalone: Metal norm-bias + TBO test cases — port tests alongside `#32943`); `https://github.com/ggml-org/llama.cpp/pull/33011` (declined: draft op-list dedup refactor); `https://github.com/ggml-org/llama.cpp/pull/33060` (declined: Inkling 2 conv/loop CUDA chain fusion, low-priority reference).
- **Bearing on `intake-3074`:** `https://github.com/ggml-org/llama.cpp/pull/29887`, `#30112`, `#30637`, `#32157`, `#31775` (declined as separate intakes: tracked inside the 8-PR upstream `llama-moe-cache` rebase package alongside `intake-3074`, `intake-3083`, `intake-2865`); `https://github.com/ggml-org/llama.cpp/pull/32407` (FA K/V L2 rotation) and `#32137` (k-pool prefix preservation) (declined at Sweep 4 prioritization).
- **Wave-cap-4 declines bearing on `intake-3083` (final sweep):** `https://github.com/ggml-org/llama.cpp/pull/26631` (negative-ID CPU `mmid`: C23 `ggml-cpu.c`/`iqk_dispatch.cpp` already covered, only ~6-line `repack.cpp:4480` needed), `#31286` (adaptive share follow-up), `#30848` (small-cache improvements), `#31139` (RADV/Vulkan 4 GiB split, irrelevant to MI210 HIP), `#31853` (CRF miss selection — already folded into `#30966` `c6717826c9`).
- **Wave-cap-4 declines bearing on `intake-3084` (final sweep):** `https://github.com/ggml-org/llama.cpp/pull/29523` (earlier K/V-only work — null-buffer guards already in `C23`), `#30891` (test-harness `get_gguf_ctx` signature conflict, test-only).
