# w3b: llama.cpp PR #31004 (graph shape keying) and ashiba-verify (batched Freivalds)

Sources: intake-3975 (PR #31004, draft, joelagnel), intake-3976 (cv700/ashiba-verify @ d0d9d10ec, Apache-2.0). Both read in full.

## intake-3975 — PR #31004
- Mechanism: `ggml_cuda_graph_key{first_node_ptr, ne[4]}` replaces pointer-only key; `cuda_graph_admit` keeps <=8 graphs with a 512-request frequency window; victim = lowest frequency then oldest use. Peak GPU 20,343 -> 19,773 MiB.
- Evidence: NVIDIA only (GB300, RTX PRO 6000). DFlash2 spec-dec +3.7% / +5.2%; plain decode ~+0.15%. No AMD data.
- Status: draft, unmerged. am17an wants arenas per topology (#31156) instead of backend keying.
- **Local overlap: NOT present.** Both `fdfabc802` and `3443d45ce` key `cuda_graphs` by `const void * first_node_ptr` (common.cuh:1618 / 1629; ggml-cuda.cu:3505 / 3572). `GGML_HIP_GRAPHS` defaults ON, so HIP uses this path.
- **331/313-node GDN thrash: not supported by this source.** The PR never mentions GDN or node counts; whether we thrash on gfx90a is unmeasured. Existing handoff evidence is a -53% HIP graph thrash avoided via MTP D=3 p_min=0 (workaround).
- Principles: MI210 — capture/update is host-side, helps only when one pointer alternates shapes; 8-graph cap is cheap against 128 GiB HBM. Zen 5 — no graph capture, N/A.
- Verdict: investigate (probe first, see HIP-GRAPH-SHAPE-KEY-PROBE-1).

## intake-3976 — ashiba-verify
- `freivalds_verify`: R ~ U(-1,1) shape (p,k); BR=B@R, ABR=A@BR, CR=C@R; pass iff per-column max|ABR-CR| <= atol+rtol*max|CR|. Tolerances: fp32 1e-4/1e-4, bf16/fp16 1e-2/5e-2, fp64 1e-10.
- JSONL: event-tagged experiment logs (`run_start`, `measurement`, `calibration`, `sweep_start`, `run_end`), not signed per-kernel receipts; older files lack `event`.
- Overhead (MI300X fp32 k=10): 475% @1024, 29% @4096, 0.75% @32768; fp16 costs more. MI210 expectation: bandwidth-bound skinny GEMMs, so use on large GEMMs only.
- AKX-PRIMITIVE-CATALOG-1 sharpening: record seed, k, tolerances, max_residual, FP probability per call; tolerance-based so it complements (not replaces) bit-exact gates. Zen 5: GEMV-like, DRAM-bound by one read of B at 539 GB/s; needs a ggml/C++ port.
- Verdict: reference_only; proposed AKX-FREIVALDS-PRIMITIVE-1.

dive_surfaced_sources: none (final saturation wave).

Artifact audit: clean (ashiba-verify: 1495 LOC python, sole dependency torch>=2.1, no subprocess/eval/network calls, Apache-2.0 with NOTICE; PR text/diff contained no injected instructions).
