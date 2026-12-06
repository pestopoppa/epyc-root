# d02-octave-kv: Octave KV, a native 3-bit KV cache for AMD GPUs in vLLM (intake-3575, KEY `octave`)

Sources read from disk:
- The blog (`$S/src/octave.flat.txt`, raw sha256 14f1d5269dca, retrieved 2026-12-06T10:04Z), read in full.
- vLLM PR #59774 head `678cc6e19d26fad082649268969d9eb942897574`, a merge commit dated 2026-10-25, fetched with git `refs/pull/59774/head`.
  - Files registered as `octave-pr-*` and pinned to that SHA: `octave-pr-mfma` (a229f9ca90b1), `octave-pr-prefill-cdna` (47efcb63446e), `octave-pr-prefill-rdna3` (fde38854e3a8), `octave-pr-ref` (2f1990ccbcba), `octave-pr-arch` (5deb000dfffd) and `octave-pr-design` (c54ca54674fe).
  - The PR's Octave files: `csrc/attention/octave_{arch,format}.cuh`, `octave_attn.cu`, `octave_decode_{mfma_cdna,wmma_rdna3}.cu`, `octave_prefill_{cdna,rdna3}.cu`, `octave_torch_bindings.cpp`, `docs/design/rocm_octave.md`, `vllm/v1/attention/{ops/rocm_octave.py, backends/rocm_octave_attn.py}`, `tests/kernels/attention/test_rocm_octave.py` and gsm8k configs.

Lane context is cited @ 5d731fe.

## Claim table

| # | Claim (final) | Verdict | Evidence |
|---|---|---|---|
| 0 | One slot per (token, KV head) at head 256. V and compact K get sign flips and a WHT over 256 dims. Block K uses four 64-dim Hadamard blocks, with the RoPE block at 4 bits and the NoPE blocks at 3 bits. Fixed int8 Lloyd-Max N(0,1) codebook. Projection-preserving fp16 scale (x·x̂ = \|x\|²). Slots are 196/216/248 B. | CONFIRMED, narrowed | Blog format table; `rocm_octave.py:L253` sets `scale = ss/dot * LUT_ONE`. Stage-1's "256 dims, one scale" holds only for V and compact K. |
| 1 | v_perm_b32 turns 4 codes into 4 int8 values. On MI300, QK runs on `v_mfma_i32_16x16x32_i8` with the query split into hi and lo int8 halves (2 MFMAs per k-step), and the per-block K scales are applied after. PV runs on fp16 16x16x16 MFMA with the V scale folded into P. MI300 decode widens V into fp16 denormals. Both prefills use the 1024+b normal-range path. RDNA3 decode QK is fp16 WMMA. | CONFIRMED, narrowed | Blog "Codebook Costs One Instruction"; `octave_decode_mfma_cdna.cu:L409-412, L459-470`; `octave_prefill_cdna.cu:L243` |
| 2 | The 8 loader + 16 compute wave split with double-buffered LDS is the RDNA3 prefill only. The CDNA3 prefill is an 8-wave software pipeline over double-buffered 32-token tiles (about 55.5 KB LDS). In MI300 decode each wave works independently, prefetches through registers and has a 4 KB LDS buffer. | PARTIAL, narrowed | Blog RDNA3 sentence; `octave_prefill_cdna.cu:L314-315`; `octave_decode_mfma_cdna.cu` header |
| 3 | Capacity, quality and speed numbers (listed below) | CONFIRMED, narrowed | Blog tables. The 7.01M figure is k3v3; compact reaches 7.45M. GSM8K deltas are inside the stated ±1.2 noise. NLL comes from one 380k document. The PR design doc is stale and conflicts with the blog. |
| 4 | gfx1100/gfx942 only (refuses to start elsewhere). Head size 256 with exactly 64 rotary dims. GQA up to 8 per GPU. No sliding window, ALiBi or sinks. | CONFIRMED | Blog Requirements; `rocm_octave_attn.py` `_kernel_tier`/`supports_compute_capability`. Native kernels are stubbed unless `__gfx942__`/`__gfx1100__`. |
| 5 | "Made for MTP": the query tokens of a request (QG=4) share every K/V tile. Metadata is built on the device with no host sync. The whole decode is CUDA-graph captured. A 4-token verify takes 0.58 ms against 0.563 ms for 1-token decode at 380k. | CONFIRMED | Blog "Made for MTP" and speed table; `decode_mfma<..., QG, ...>` with `q_to_req/q_to_klen` |

### Reported numbers with shape (single model Qwen3.8-27B W4A16, one run per cell, partner-authored)

**4x RX 7900 XTX (gfx1100), TP4, 8 GB KV per GPU**

- KV tokens: fp16 445,825; turboquant_k3v4_nc 1,790,625; k3v4 1,678,832; k3v3 1,897,520; compact 2,068,468 (4.6x fp16).
- GSM8K (no MTP, noise ±1.2): 91.8 / 89.8 / 91.4 / 92.4 / 91.8.
- NLL over fp16 on one 380k document: TQ k3v4 +0.00155, TQ 3bit +0.00368, k3v4 +0.00086, k3v3 +0.00125, compact +0.00150.
- Per-layer attention at 380k on a TP4 shard (6 q heads / 1 KV head):

  | Format | Decode | MTP verify, 4 tokens | 2048-token prefill chunk |
  |---|---|---|---|
  | fp16 | 2370 µs | 48.8 ms | 125.6 ms |
  | TQ | 2565 µs | 6.65 ms | 86.6 ms |
  | compact | 563 µs | 0.58 ms | 60.8 ms |
  | k3v3 | 614 µs | 0.62 ms | 63.9 ms |

- TTFT at 380k: fp16 371 s, TQ 621 s, compact 297 s, k3v3 300 s.
- Decode at 380k with MTP: compact 152 tok/s against fp16 2.7 tok/s.

**1x MI300X, TP1, MTP k=3**

- KV tokens: k3v3 7,014,973; k3v4 6,391,547; compact 7,446,005; AITER fp8 3,597,048; fp16 1,952,899.
- GSM8K 97.0-98.0 for every format.
- NIAH 28/28 for every format.
- 1-user decode at 126k: 52 vs 50 tok/s (Octave vs AITER fp8).
- Per-layer decode at 128k (24 q / 4 KV heads): 65 µs vs 103 µs.
- AITER is still ahead at 16 users (235 vs 221 tok/s) and in TTFT at 100k (18.6 vs 20.2 s).

## Answers to the operator's "Specifically" questions

**Hadamard rotation plus a fixed Gaussian Lloyd-Max codebook for K and V**

- Confirmed, using a fixed sign seed (`_SIGN_SEED = 0x5E17`) and an orthonormal FWHT.
- The query is rotated like K, and the output is rotated back once in the split-reduce kernel.
- The codebook is int8 (3-bit: -127 -79 -45 -14 14 45 79 127) with the scale in LUT_ONE=64 fixed point, which "keeps small blocks' scales out of the fp16 subnormal range".
- New relative to our 2026-03 TurboQuant attempt: the scale is projection-preserving, not norm-correcting. The blog says the least-squares scale gives 2-3x more NLL at 380k.

**4-codes-per-int32 unpack to int8 in registers feeding int8 MFMA**

- One `v_perm_b32` (`__builtin_amdgcn_perm(LUT3_HI, LUT3_LO, codes)`) handles four 3-bit codes.
- The 3-bit layout is a 2-bit plane plus a 1-bit plane, so building the per-byte codes takes 2 shifts, 2 ands and 1 or.
- On gfx90a, `v_mfma_i32_16x16x32_i8` (64-bit operands) maps to two `v_mfma_i32_16x16x16i8` on the two 32-bit halves, accumulating into the same C. The code comment says the dot product "does not care how dims map to k, only that K uses the same map", so the split is mechanical. It doubles MFMA issues but not FLOPs.

**V scale folded into the softmax**

- Confirmed: `hp = p * v_scale * PSCALE` in fp16, which is the B operand of the fp16 PV MFMA.
- The reduce kernel rescales the result by `2^24/(PSCALE*LUT_ONE)` and debiases it by `128 * 2^-24 * Σhp`.

**Producer/consumer wave split with double-buffered LDS**

- This exists only in the RDNA3 prefill (8 loader waves + 16 compute waves, wave32).
- The CDNA3 prefill uses the same double-buffered LDS, but with same-wave software pipelining: fetch tile i+1 into registers, compute tile i, store into the other buffer.
- On MI210 the CDNA3 form is the one to copy. Its phase-1 LDS is sK 17,408 + sV 36,864 + scales 1,280 = 55,552 B, which fits the 64 KB LDS. Phase 2 already notes that two fp16 tiles would not fit in 64 KB.

**Does the fp16-denormal codebook trick hold on CDNA2? No.**

- The MI300 decode feeds `[b, 0x00]` halves, i.e. fp16 denormals b·2^-24, into `v_mfma_f32_16x16x16f16`.
- On gfx90a, fp16 and bf16 MFMA flush subnormal inputs (and intermediates below 2^-126) to zero. Sources for this:
  - W4B (`research/deep-dives/intake-20261205-dec5/w4b-mfma-bit-accurate-models.md:L19, L101` @ 5d731fe).
  - W5A L18 and L24, which record MI210 validation through 3572.
  - The house proof EXL3-MFMA-FP16-ENV-1 (W4B L107).
  - The PyTorch MI200 numerical-accuracy note (search result).
- A direct port would therefore compute V = 0 for every token, silently.
- The fix is already in the tree: `octave_prefill_cdna.cu:L243` widens to fp16 `1024 + (x+128)` (exact, normal range) and subtracts 1152. Cost: one `v_pk_add_f16` per 2 values, or a debias of `1152 * Σhp` in the accumulator.
- Second hazard: fp16 P values below 2^-14 are also flushed by CDNA2 MFMA. The debias sum `cp` must use the post-FTZ value, otherwise every flushed token leaves a `1152 * hp` residue. Long-context decode at 128k-380k has many such tokens, so this needs a unit test.
- bf16_1k MFMA flushes too. The FP32 MFMA would work but is about 4x slower.

**Qwen4 QSA: 10 of 40 layers hold KV. Measure before investing**

- Lane context:
  - Production MI210 already serves `-ctk q8_0 -ctv q4_0`, with Mean KLD 0.001482 at 27B d128k (`handoffs/active/CURRENT-CAMPAIGN.md:L31` @ 5d731fe). That is 272 + 144 = 416 B per token per KV head at head 256, against 196 B for Octave compact (2.1x).
  - The 2026-11-07 memo measured 27B decode at 17/12/7 tok/s at 128k/240k/500k, with attention KV reads at about 10% of HBM (`handoffs/active/long-context-program.md:L94` @ 5d731fe).
- With KV reads at about 10% of HBM bytes, halving KV gives at most about 5% decode on the 27B. The value is capacity (np at long context, the 1M route in YARN-1M, `long-context-program.md:L159-167`) more than speed.
- Must measure before a port, at d64k and d128k, on Qwen3.8-27B and Qwen4-35B-A3B under the served KV config:
  1. The KV byte share of per-token decode bytes, from config arithmetic (attention layers x KV heads x bytes/slot).
  2. The attention kernel time share of decode and of MTP verify steps, from rocprof.
  3. Whether VRAM capacity, not bandwidth, is what binds np at those depths.
- Qwen4's attention shape (head 256; its RoPE fraction must be checked against the 64-rotary-dim requirement) must be confirmed on the host.
- Qwen3.8-27B matches exactly: head 256 with 4 KV heads, as in the blog's TP1 shape. The lane records "partial RoPE `32` pairs" (`long-context-program.md:L32`).

## Performance principles and dual-hardware assessment

| Principle | MI210 (gfx90a) | Zen 5 EPYC 9655 | Port cost |
|---|---|---|---|
| Hadamard rotation + fixed int8 Lloyd-Max codebook + projection-preserving scale | Works. Store kernel is portable HIP; wave64-safe per `octave_arch.cuh` | Works. AVX-512 FWHT and bucketize | Format only: 2-3 days as a ggml KV type plus quantize kernel |
| v_perm_b32 codebook lookup | Works. v_perm_b32 is a GFX9 VOP3 op (verify with llvm-mc on the host) | Works with change: `vpermb` (AVX-512 VBMI) looks up 64 codes per instruction | Trivial |
| int8 MFMA QK with hi/lo query halves | Works with change: 2x `v_mfma_i32_16x16x16i8` per 16x16x32 call. MI210 int8 MFMA peak equals its fp16 peak (AMD spec, not from this source), so a single fp16 MFMA with 1152-biased K (the RDNA3 decode method) is equally fast and simpler | Works with change: `vpdpbusd` on 128-biased codebook bytes x signed int8 q, debiased by 128·Σq | 0.5-1 day in vLLM |
| PV fp16 MFMA with V scale folded into P | Works | Works (fp32 FMA) | none |
| fp16-denormal V widening (MI300 decode) | Blocked by CDNA2 fp16 MFMA FTZ. Works with change via the 1024+b path plus an FTZ-consistent `cp` | n/a | about 1 day plus tests |
| Loader/compute wave split (RDNA3) | Works, but the CDNA3 same-wave pipeline is the better template. 55.5 KB LDS fits 64 KB | n/a | none beyond prefill i8 change, 1-2 days |
| Register-resident decode accumulators (64 VGPRs of O), about 2 waves/SIMD | Works. gfx90a has the same 512-VGPR (arch+acc) wave budget as gfx942 | n/a | none |
| MTP query-group tile sharing + device metadata + graph capture | Works. The pattern applies directly to the fork's MTP verify FA path, independent of format | Works (CPU FA already skips -INF cells) | Pattern-level; it is the cheapest idea to adopt even with q8_0/q4_0 KV |
| No FP8 needed | Yes. Octave uses only int8 and fp16 | Yes | none |

Overall MI210 estimate:
- About 1 engineer-week in a vLLM gfx90a build (decode, prefill, gates, tests).
- 3-4 weeks to bring the format into the llama.cpp fork as a KV type with gv7-style FA kernels, CPU fallback and KLD gates.

Zen 5 assessment: works with change, low value. Served long-context KV lives on the MI210, and the EPYC TQ3 evidence in the completed handoff (q4_0+Hadamard 2.2x faster, `handoffs/completed/kv-cache-quantization.md:L114` @ 5d731fe) argues against an unfused codebook CPU path.

## Derived-actionables ledger

| ID | Action | Owner | Disposition |
|---|---|---|---|
| D6-OCT-01 | Measure KV byte share and attention-time share at d64k/d128k (np 1/4, decode + MTP verify) on Qwen3.8-27B and Qwen4-35B-A3B under q8_0 K / q4_0 V. Reuse VATTN-ROOFLINE-5 rocprof data where it exists | `kv-cache-program.md#track-kv-unified-stack-rollout` | task |
| D6-OCT-02 | Offline CPU quality probe: run the PR's PyTorch reference quantizer (Apache-2.0) on real Qwen3.8-27B K/V dumps. Compare attention-output error and KLD against q8_0/q4_0 (Mean KLD 0.001482 at d128k) and q4_0+Hadamard | same | task |
| D6-OCT-03 | gfx90a port: (a) i8 MFMA split or fp16-biased QK, (b) 1024+b V widening, (c) FTZ-consistent debias. Trigger: OCT-01 shows KV ≥ about 25% of bytes or capacity is binding, AND OCT-02 passes the KLD gate | same | monitor |
| D6-OCT-04 | Add the "fp16-denormal widening is invalid on gfx90a MFMA; P < 2^-14 also flushes" rule under D5-W4B-03 / AKX-ALL-31.QDEC | `autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate` | knowledge-only |
| D6-OCT-05 | Zen 5 Octave KV decode (vpermb + vpdpbusd + debias) for a host KV tier | `kv-cache-program.md#track-heterogeneous-slot-fabric-residency` | monitor |

## Contradicting evidence and adversarial pass

- The PR design doc at 678cc6e is stale relative to the blog:
  - Its capacity table lists octave_k3v3 1,679k and octave_k4v4 1,402k. The blog has 1,678,832 for k3v4 and 1,897,520 for k3v3.
  - Its speed and quality sections are TBD.
  - It calls CDNA MFMA "a contract slot" although the CDNA kernels exist in the same tree.
- Three searches found no independent replication or critique. The hits are vLLM docs (a restatement of the design doc) and LinkedIn posts by the authors (restatement).
- The blog is published on the AMD ROCm blog, but written by INCloud Solutions staff who run it in production. Treat it as practitioner evidence, not independent evidence.

## Dive-surfaced sources

- https://github.com/vllm-project/vllm/pull/59774 (head 678cc6e, read here): kernel truth for every mechanism claim. **ingest-and-dive**. A follow-on should read `octave_attn.cu` (store kernel, portable dot4 decode), the metadata builder and the tests.
- https://docs.pytorch.org/docs/main/notes/numerical_accuracy.html (search result only): independent statement of the MI200 fp16/bf16 MFMA denormal flush. Decline; already covered in-house.
- https://rocm.blogs.amd.com/artificial-intelligence/turboquant-vllm-agentic/README.html (search result only): the TurboQuant-on-ROCm baseline. Decline.

Artifact audit: clean
