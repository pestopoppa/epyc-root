# AITER issue draft (INF-88 L297) — NOT FILED

**Status:** ready to file after operator approval and the gates at the bottom. Duplicate search of `ROCm/aiter` is **external-maintainer-check-required**: not performed. Fill `<AITER_SHA>` and `<date>` at filing time. The operator must read every line and file under their own account.

---

**Title:** [Question] gfx90a (MI210) support status and dispatch/quantization semantics for GGUF-style block formats (Q8_0, Q4_K, IQ4_XS, MXFP4)

**Body**

Hi AITER maintainers. We run LLM inference on a single AMD Instinct MI210 (gfx90a) with a llama.cpp fork and want to avoid duplicating work. This is a question issue, not a patch offer.

**Environment (read from our host)**
- ROCm `6.2.0-66`, HIP `6.2.41133-dd7f95766`, AMD clang `18.0.0git` (roc-6.2.0), Python 3.12.3, 1x MI210 gfx90a.
- AITER: `<AITER_SHA>` (we have not yet built it on this host; ROCm < 6.3).

**What we measured (indicative only)**
In earlier internal runs on MI210, AITER `topk_softmax` was 8.39x and an i8 GEMM 1.49x faster than our hand-written kernels. These were kernel-time vs graph-time comparisons on a non-quiet host and are not benchmark-grade; we are not asking you to act on them. Raw data is not yet in a durable artifact; we will attach a clean re-measure if useful.

**Semantic mapping we derived** (llama.cpp `b50185a54`, `ggml-common.h`)

| ggml type | block | bytes | scale | zero/min | packing |
|---|---|---|---|---|---|
| Q8_0 | 32 | 34 | fp16 per block | none | int8 |
| Q4_K | 256 (8x32) | 144 | fp16 `d` x 6-bit sub-scales | fp16 `dmin` x 6-bit sub-mins | nibbles; 12 B packed scales |
| IQ4_XS | 256 (8x32) | 136 | 6-bit split across `scales_l`/`scales_h` | none | 4-bit index into 16-entry non-linear LUT |
| MXFP4 | 32 | 17 | E8M0 | none | E2M1 nibbles |

Full table: `docs/reports/amd-upstream/aiter-support-census-and-semantic-map.md`.

**Questions**
1. Is gfx90a an intended supported target for any AITER operator family? If so, which (GEMM i8/bf16, MoE, attention, topk, quant)? Is there a support matrix?
2. What is the intended behaviour on gfx90a for FP8 and block-scaled (MX) paths: compile error, runtime raise, or silent fallback? We saw community reports of failures but have not reproduced one at a pinned SHA.
3. Is an INT8 CK/asm path for gfx90a something you would accept as a gate relaxation (we know of community patches), or is gfx90a out of scope?
4. For per-group quantization, does AITER support (a) group size 32, (b) fp16 scale interleaved with data in a 34-byte block, or only separate scale tensors? Do you see a path to consuming Q8_0-layout weights without a repack?
5. Does AITER have, or plan, nested-scale (6-bit scale x fp16 super-scale with sub-block minimum) int4 GEMM like Q4_K, or a LUT-based non-linear int4 like IQ4_XS?
6. For MXFP4, is gfx942/gfx950 the only supported hardware, or is software emulation on older CDNA expected to work?
7. Maintainer/hardware: would AITER CI be able to run a correctness check on gfx90a, or should we treat MI210 results as community-only? We can run MI210 checks if you tell us the test entry point.

**What we can offer**
MI210 correctness/timing runs of specified ops on ROCm 6.2.x; a precise ggml-to-AITER layout map; reproduction logs for any gfx90a failure you point us at.

**Not claimed:** no performance improvement to AITER, no new kernel, no verified gfx90a failure yet.

---

## Pre-filing gates (not done)
- [ ] `external-maintainer-check-required`: search `ROCm/aiter` issues and PRs (all states) for `gfx90a`, `MI210`, `MI250`, `CDNA2`, `int8`, `Q8_0`; re-read `CONTRIBUTE.md`.
- [ ] Pin and record `<AITER_SHA>`; reproduce at least one concrete gfx90a build/dispatch error under ROCm >= 6.3 container, or drop Q2.
- [ ] Re-measure the 8.39x / 1.49x numbers quietly with durable receipt, or delete that section.
- [ ] Fill every `UNVERIFIED` cell in the census, or leave the questions as-is.
- [ ] Operator approval; G1 public first (ledger sequence).
