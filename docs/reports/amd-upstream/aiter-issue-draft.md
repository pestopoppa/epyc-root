# AITER issue draft (L303) — NOT FILED, NO AUTOMATIC FILING

**Status:** ready for operator review. Filing, account choice, and any follow-up are the operator's. Nothing was posted.
**Pinned AITER:** `20a190cee1504c7d1a169de1feda4c536f9d1423` (main, 2026-12-24T13:46:58Z). Re-pin at filing time if main has moved.

## Duplicate check (2026-12-24, unauthenticated GitHub search API, `repo:ROCm/aiter`)
Keyword matches only (title/body); top 5-6 results per query were read; the rate limit (10/min) cut some queries short. Not an exhaustive review.

| Query | Issues | PRs |
|---|---|---|
| `gfx90a` | 8 total (open: #4524 ship official gfx90a fmha_v3_fwd builds; #8893 gfx942 s_nop; #2021 layernorm build error; closed: #179 build errors gfx90a/MI250, #900) | 117 total (open: #9261 v_pk_mul_f32 asm guards CDNA2+, #9777 Triton gfx90a MHA configs, #9264 gfx908 in JIT arch validation, #9275 gfx908 INT8 tuned rows) |
| `MI210` | 2 (#4524, #2021, open) | 5 (closed #4525 add gfx90a to GFX_CU_NUM_MAP, #4387 limit attention dispatch to supported GPUs; open #9575) |
| `MI250` | 6 (open #4763 mha_bwd.cu build error, #4524; closed #179, #1945, #1552) | not run |
| `MMVQ` | 0 | **not completed (rate-limited)** |
| `ggml` | 0 | 2 (closed #3034 Triton Q4_K_M MoE matvec; closed #6167) |
| `set_rows` | 0 | 0 |
| `llama.cpp` | 2 (#3425 R9700 target, open; #900 closed) | 5 (all closed; includes #3034, #5728 IQ2R glm53_moe) |
| `GEMV quantized` | 1 (#900) | 4 (all closed, gfx942/gfx1201-oriented) |

Findings: no open or closed issue asks the questions below (gfx90a support policy + GGUF-style block-format semantics). Closest: #4524 (gfx90a ASM FMHA builds, open), #179 (gfx90a build errors, closed), #4525 (closed PR touching gfx90a CU map). Prior art to cite and not duplicate: PR #3034 (closed; a Q4_K_M MoE matvec in Triton, so a ggml-flavoured block format has been discussed before). Open gfx908/gfx90a PRs (#9261, #9264, #9275, #9777) show community gfx9 legacy work; mention them rather than duplicating. **Re-run the `MMVQ` PR query and an `is:open` sweep at filing time.**

---

**Title:** [Question] gfx90a (MI210) support policy and quantization-layout semantics for GGUF-style block formats (Q8_0, Q4_K, IQ4_XS, MXFP4)

**Body**

Hi AITER maintainers. We run LLM inference on a single AMD Instinct MI210 (gfx90a) with a llama.cpp fork and want to avoid duplicating work. This is a question issue, not a patch offer. We searched issues and PRs for gfx90a/MI210/MI250 first and saw #4524, #179, #4525, #9261, #9264, #9275, #9777; this is not intended to duplicate them.

**Environment**
- Host: ROCm `6.2.0-66`, HIP `6.2.41133-dd7f95766`, AMD clang `18.0.0git` (roc-6.2.0), Python 3.12.3, one MI210 (gfx90a). We have **not** built AITER on this host (ROCm < 6.3).
- AITER read (static, no build) at `20a190cee1504c7d1a169de1feda4c536f9d1423`.

**What we read in the source** (no build, no run)
- `fused_moe.py:4180-4218`: a16wmix BF16 MoE is gated off for gfx90a, with a comment that gfx90a fails with `s_waitcnt is not supported on target arch`.
- `gemm_op_a8w8.py:50-69`: block-scale HIP GEMM is limited to gfx940/941/942/950/1250; CK/asm INT8 a8w8 uses a `startswith("gfx9")` guard.
- `test_unified_attention.py:3885`: Triton unified-attention prefill raises on gfx90a ("verified on gfx950, gfx942 only").
- `tuned_gemm.py:500`: the skinny-GEMM default path explicitly lists gfx90a.

**ggml layouts we need to map** (llama.cpp `b50185a54`)
| ggml type | block | bytes | scale | zero/min | packing |
|---|---|---|---|---|---|
| Q8_0 | 32 | 34 | fp16 per block, interleaved | none | int8 |
| Q4_K | 256 (8x32) | 144 | fp16 `d` x 6-bit sub-scales | fp16 `dmin` x 6-bit sub-mins | nibbles; 12 B packed scales |
| IQ4_XS | 256 (8x32) | 136 | 6-bit split `scales_l`/`scales_h` | none | 4-bit index into a 16-entry non-linear LUT |
| MXFP4 | 32 | 17 | E8M0 | none | E2M1 nibbles |

**Questions**
1. Is gfx90a an intended supported target for any operator family (INT8 GEMM, bf16 GEMM, MoE, attention, topk, quant)? Is there a support matrix we should read instead of the source?
2. For the gates above, is raise-on-gfx90a the intended long-term behaviour, or are they just "not yet verified"?
3. Would you accept a gfx90a INT8 CK/asm path as a gate relaxation if we supply MI210 correctness runs, or is gfx90a out of scope?
4. For per-group quantization, is group size 32 supported, and are scales only separate tensors (versus fp16 interleaved in a 34-byte block)? Is there a path to consume Q8_0-layout weights without a repack?
5. Is nested-scale int4 (6-bit scale x fp16 super-scale with sub-block minimum, like Q4_K) or LUT-based int4 (IQ4_XS) planned?
6. Is MXFP4 gfx942/gfx950 only, or is emulation on older CDNA expected to work?
7. Could AITER CI run a gfx90a correctness check, or should MI210 results be considered community-only? We can run specified op tests on MI210 under ROCm 6.2.x (or 6.3+ if the operator provides a container) if you tell us the entry point.

**Not claimed:** no performance improvement to AITER, no new kernel, no verified gfx90a build or runtime failure at this SHA.

---

## Explicit maintainer / hardware dependencies
| Dependency | Owner | Blocks |
|---|---|---|
| Answer on gfx90a scope (Q1-Q3, Q7) | ROCm/aiter maintainers (`REVIEWERS.md`/`CONTACTS.md` in repo) | any gfx90a AITER patch |
| Test entry point + ROCm >= 6.3 container | maintainers + operator (host stays on 6.2; no production upgrade) | reproducing a gfx90a failure |
| MI210 time for correctness runs | operator (GPU queue) | offered runs |
| MI300/MI350 access (hardware agreement) | AMD program / operator | any cross-arch claim |

## Pre-filing gates
- [x] Pin AITER SHA (done above).
- [x] Duplicate search (done; MMVQ PR query incomplete; re-run at filing).
- [x] Drop the unreproduced 8.39x/1.49x timing section (removed; no durable raw file).
- [ ] Re-read `CONTRIBUTE.md` and issue templates at filing time (not done: issue template not inspected).
- [ ] Operator reads every line and files under their own account.
