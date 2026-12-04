# Wave 2B — DeepSeek-V4 architecture (primary), CPU nanokernels, cross-architecture determinism

Lane head `199269dcb51bd329dadf61e0f599a97fc718e49b`. Mapping: draft DS41-VERIFY §§1.1, 5.1, 5.3, 6.2. Evidence: the three `sources_w2` full-text extractions plus `fetch_manifest_w2.json`. Python checked 34 quotes as exact substrings, with offsets recorded in `stage2/w2b_ds4_nano_det.json`. It also checked that some terms do not appear: Engram, DSpark and V4.1 have zero hits in the V4 report, and AMD/ROCm have zero hits in CrossArch.
Hardware lens: EPYC 9655 (Zen5, 96C/192T, NPS4, AVX-512 BW/VNNI/BF16, no AMX, DDR5-5600 ~486–539 GB/s re-attest) and MI210 (gfx90a, 64 GiB HBM2e ~1.6 TB/s, no FP8/FP4 MFMA, ~24 GB/s PCIe).

## intake-3421 — DeepSeek-V4 Technical Report (2606.19348v1) — adopt_as_reference, relevance high
**Architecture, verified against §2 and §4.2.1:**

| | V4-Flash | V4-Pro | DS41F on disk (RT-10 + code) |
|---|---|---|---|
| Layers / d | 43 / 4096 | 61 / 7168 | 40 trunk MoE layers |
| Experts | 1 shared + 256 routed (inter 2048), top-6 | 1 shared + 384 routed (inter 3072), top-6 | 384, top-6 |
| Params | 284B / 13B active | 1.6T / 49B active | ~460B |
| Hash routing | first 3 MoE layers | first 3 MoE layers | **none** (deepseek41.cpp:L109-111) |
| Engram | not in paper | not in paper | yes (code L28-38) |
| MTP / drafter | MTP depth 1, same as V3 | MTP depth 1 | separate DSpark GGUF; paper silent |

- Router: Sqrt(Softplus) affinity replaces Sigmoid; aux-loss-free balancing plus a small sequence-wise balance loss.
- Attention: CSA (m=4 overlapped compression, Lightning Indexer with 64×128 ReLU-scored heads, top-k 512/1024, shared-KV MQA with c=512) interleaves with HCA (m'=128, dense). Each also has a 128-token SWA branch, attention sinks, q/KV RMSNorm, and partial RoPE on the last 64 dims (RoPE(−i) on outputs). V4-Flash layers 0–1 are pure SWA.
- Precision: MXFP4 experts via QAT. The FP4→FP8 dequant is claimed lossless only under an unstated scale-ratio threshold. Indexer QK runs in FP4. BF16 index scores give a 2× top-k selector at 99.7% recall. KV uses BF16 for RoPE dims and FP8 for the rest.
- Determinism (§3.3): bitwise batch-invariant kernels. Split-KV is replaced by a dual kernel with the same accumulation order, DeepGEMM replaces cuBLAS, and split-k is mostly abandoned. These are GPU-only claims with no overhead numbers.
- KV (§3.5.1): a paged cache holds the compressed entries. A per-request state cache holds the SWA window and the uncompressed tail tokens (≤3 for CSA, ≤127 for HCA).

**Corrections:**
1. This report covers V4, not V4.1. The DS41F shape matches neither V4 variant, so no V4 counts, layer indices or KV sizes should be imported.
2. The handoff §1.1 line "hash-routed early layers" is V4 behaviour. Code says V4.1 has none, so fix it (**P0**).
3. Engram and DSpark have no provenance in this paper.

**Actionables:**
- §5.3: rollback witnesses for partial acceptance that crosses CSA and HCA compression boundaries. Compressed entries, pending tail and indexer keys must equal a no-spec replay bitwise (P1).
- §5.3: in the indexer profile, record the stored precision of the indexer keys and scores. Use BF16 scores only with set-recall and KLD evidence (P2).
- §5.1/§6.2: batch-invariance witness, where verify row r equals the same row computed at d=1 (P1).
- Hardware note: FP8 KV has no native arithmetic on Zen5 or MI210. MXFP4 dequant to BF16 is exact; to FP16 on MI210 it needs a scale-range check.

## intake-3411 — Cross-architecture determinism (2609.25624v1) — adopt_patterns, relevance medium
**Method (R1–R4):** fixed-config fused-upcast Triton GEMMs:
- IEEE FMA only (no tensor cores).
- No autotuning. The same search agreed across GPUs on only 33/99 shapes and changed its own answer on 11/99.
- Deterministic split-K with an ascending combine.
- Decode config independent of M.

**Results:**
- Linear layers are bitwise identical on A100, L40S and H100.
- End to end: 0 divergence in 11/12 cells. The 12th cell is 0.08%, a single tie traced to the unpinned layer-0 attention on H100.
- Unmitigated BF16 diverges on 31–100% of problems.
- 1.17–3.1× faster, but only against the slow FP32-compute baseline. Prefill runs at ~0.85× cuBLAS.

**Scope limits:** NVIDIA only, dense BF16 models of 14B or less. Attention, norm and sampler are not pinned.

**Hardware lens:**
- Zen5 vfmadd and gfx90a v_fma_f32 are both IEEE FMA, so a shape-only reduction tree could be bitwise-portable from CPU to MI210. That needs attested FTZ/denormal modes and no compiler contraction.
- MXFP4 int8-VNNI dot sums are exact integers; the risk is in scale multiply order and FP32 block accumulation.
- MI210 runs at ~14 FLOP/B (close to A100), so an FP32-FMA exact lane there is partly compute-bound and needs its own price.

**Actionables:**
- Adopt R1–R4 as the contract for an exact-mode lane in CAFE-7 CPU↔MI210 parity (§6.2, P1).
- Batch-invariance probe on MUL_MAT_ID MXFP4 for m=1..8. Cover the IQK `ne[1]<=4` branch, slabs, and 16/48/96 threads (§5.1/5.3, P1).
- Pin template date strings in every A/A, parity and KLD run. The paper measured up to 37.6% spurious divergence from them (§2.2, P0).
- Find the first divergent layer with per-node hashes (P2).

## intake-3412 — Library Liberation / TPP-MLIR nanokernels (2511.13764v1) — watch, relevance low
**What it is:** compiler-composed BRGEMM microkernels, tested on Intel EMR, SRF and ARL only.

**Results** (MLP at batch 512, compared with libxsmm):
- FP32: 88–97%.
- BF16 AMX: 90–93%.
- BF16 AVX2 Flat: +18–33%.
- Tiles were hand-swept; the best AVX-512 tile was M=8, N=32.

**Why it does not transfer:**
- The AVX-512 BF16 (vdpbf16ps) path, the only one relevant to Zen5, was not evaluated ("Nova Lake").
- No AMD, int8, MXFP4, MoE, or bandwidth-bound decode.
- The DS41 verifier hot path is int8-VNNI MXFP4 near the DDR byte floor, where codegen quality is not the limiter.
- Nothing applies to MI210.

**Action:** none for the verifier. At most, add the M=8/N=32 tile as one point in the existing tile sweep for prefill-shaped dense ops (P3).

## Surfaced (deduped against existing_dedup + w1/w2 manifests)
- Roller et al. Hash Layers (NeurIPS'21, no arXiv id in source): only relevant if a V4 GGUF is ever served.
- Jenga (SOSP'25): hybrid KV manager.
- Yuan et al. (NeurIPS'25): FP32-compute baseline.
- Hawkeye (MLSys'26).
- PARLOOPER 2304.12576.
- LLM-42 2601.17768 was dropped as already surfaced.
