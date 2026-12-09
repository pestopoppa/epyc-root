# w2a: LoD priors (RetroInfer + Double-P)

Lane HEAD: 88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262

Both papers read PARTIAL from HTML extracts; quotes machine-verified against the extracts.

## Per-claim table

| Entry | # | Claim | Anchor | Status |
|---|---|---|---|---|
| intake-3795 | 0 | Wave index = tripartite attention approximation (steady/retrieval/estimation zones) + accuracy-bound estimation + segmented clustering. | `tripartite attention approximation, accuracy-bound attention estimatio` | verified |
| intake-3795 | 1 | Estimation zone weights each centroid by cluster size s_j (a size-weighted centroid softmax) and stores per-cluster summed values, so no per-token V access; a FlashAttention kernel is modified for weighted attention. | `We modify FlashAttention ( Dao et al., 2022 ) kernel to support weight` | verified |
| intake-3795 | 2 | Wave buffer = GPU-CPU buffer manager; 5% GPU cache of KV vectors gives 0.79-0.94 cache hit ratio. | `With a GPU cache size equal to 5% of the total KV vectors, the average` | verified |
| intake-3795 | 3 | Up to 4.4x decode throughput vs full attention at 120K and 12.2x vs sparse baselines at 1M, with accuracy gains of 1.40-46.47% over sparsity baselines at the same retrieval budget. | `RetroInfer outperforms existing sparsity-based baselines by 1.40–46.47` | verified |
| intake-3795 | 4 | Evaluated only on A100 + AMD EPYC 7V12 (4 NUMA nodes) over PCIe 4.0; budgets are fixed retrieval counts, not adaptive. | `We run experiments on a VM server with NVIDIA A100 GPUs (80GB memory) ` | verified |

| intake-3796 | 0 | Fixed-budget sparsity violates target attention-mass recall on 91.9% of LongBench samples; Double-P uses hierarchical adaptive top-p. | `recommended fixed budget, 91.9% of samples fail to recover sufficient ` | verified |
| intake-3796 | 1 | Intro reports 2.27x attention / 1.26x end-to-end speedup (abstract cites 1.8x / 1.3x — narrowed). | `that Double-P achieves up to 2.27× self-attention speedup and 1.26× en` | narrowed |
| intake-3796 | 2 | Evaluated on H100 PCIe with 8B models only; no MI210 or Zen 5 runs and no LoD baseline. | `equipped with one NVIDIA H100 PCIe GPU (80GB memory) and an Intel(R) X` | verified |

## Hardware check: MI210 (gfx90a) vs Zen 5

- RetroInfer tested on A100 + AMD EPYC 7V12 (PCIe 4.0); Double-P on H100 PCIe + Xeon Gold 5416S. No AMD GPU or Zen 5 numbers in either paper.
- Wave buffer: a PCIe-offload manager, so no benefit when KV is in MI210 HBM. On Zen 5 NPS4 the cluster-granular layout is the only thing that carries over.
- Double-P top-p: sort + prefix sum over K cluster scores; plausible on both, but CUDA kernels would need rewriting. Unmeasured here.

## Corrections

- intake-3795 claim 2: Wave buffer exists to hide PCIe transfers to CPU RAM; on a single MI210 with the KV cache in HBM (or CPU-only decode) it has no job. Only the cluster-granular layout/hit-ratio idea transfers.
- intake-3795: Source is HTML-extracted v3 text, read PARTIAL (abstract, intro, 4.2-4.3 estimation/kernel, 5.1, hit-ratio and accuracy passages); section 5.3/5.4 throughput tables not read.
- intake-3795: Not verified: the prior-art link to LoD Attention (intake-3757) and its fixed top-8; intake-3757 text was out of scope for this lane.
- intake-3795: No MI210/gfx90a or Zen 5 result exists in the paper; hardware fit below is inference.

## Derived-Actionables Ledger

- W2A-A1 (intake-3796): Add an adaptive-top-p arm (p1=0.95,p2=0.7 starting point) alongside fixed top-8 in LOD-OFFLINE-FRONTIER-SCREEN-1 (D01-A1); report mass-violation rate and mean tokens per head vs top-8 at equal average budget. [proposed]
- W2A-A2 (intake-3795): Use RetroInfer eq.(2) (size-weighted estimation zone with summed-V per cluster) as the reference formula when checking LoD estimation-zone math offline. [proposed]
- W2A-A3 (intake-3795): Decline porting the wave buffer (PCIe offload) to MI210/Zen 5; revisit only if KV spills out of HBM. [declined-for-now]
- W2A-A4 (intake-3796): Do not cite the paper abstract speedups; cite 2.27x attention / 1.26x e2e on H100 only. [accepted]

## Dive-Surfaced Sources List

- https://github.com/microsoft/RetrievalAttention: decline, Code, not a paper; a read-only look is enough when W2A-A2 runs.

Artifact audit: clean
