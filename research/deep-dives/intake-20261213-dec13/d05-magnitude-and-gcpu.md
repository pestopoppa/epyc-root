# d05 — Magnitude, GCPU and Theory

lane_head: b804b1e970e5852ecff83e37da81f34e9f800062  
Assigned: intake-1979 (re-encounter), intake-3992 (inline), intake-3993, intake-3994.  
Pinned source revisions: Magnitude `61035d0bb25b60a8943b09f6bf5c556a570bc9ae`; GCPU `ef6cfbfdf996985dfa1f06dc0793df7989f6329b`; Theory `221018c61d0493b7d1f6a4745b7a164709ce071f`. Champion comparison: `v13.1@b50185a54`. Inspected repositories and extracts; no binaries built or benchmarks run.

## Claim audit

Paths in this table are relative to the named pinned repository. Status establishes what the source contains, not independent correctness or performance.

| Claim | Audit | Evidence |
|---|---|---|
| Magnitude's Seismic DSL and chip-aware compiler are only promised for Dec 15 | OVERTURNED as a statement about the pinned Dec 13 checkout | `inference/seismic/examples/native/elementwise.seismic:1`, `inference/seismic/compiler/src/compiler.rs`, `inference/Cargo.toml:51`–65 and `inference/docs/seismic/compiler/overview.md:3`–59 contain language, compiler, candidate construction, target and evaluation machinery. Presence does not prove the posted screenshot's exact lowering works for every model. |
| Compiler targets AMD ROCm and x86 AVX-512 | PARTIAL | `docs/hardware.mdx:33`–35 explicitly says AMD via Vulkan and “does not use ROCm”; CPU tiers name AVX-512 and VNNI in `inference/seismic/cpu-tiers/src/lib.rs:43`–49 and AVX-512BW implementation exists in `inference/seismic/native-cpu/src/repack/program.rs:1586`–1601. This corrects the older scalar-only intake-1979 claim, not proof every generated op uses SIMD. |
| Zero tuning, instant startup and claimed 2x/20–30% acceleration | NOT-FOUND-IN-SOURCE as verified results | Inline paste attributes them to Greenwald, without baseline or per-chip tables. Magnitude `README.md` FAQ says it tunes automatically when a model is downloaded; `inference/docs/seismic/compiler/overview.md:38`–59 describes analytical estimates and feedback measurements. These do not establish which exact runtime path always times candidates, or any of the advertised gains. |
| GCPU schedules agents in a graph and retains conversation state | CONFIRMED as implementation/author design | `core/csrc/engine.cu:7`, `:718`, `:1511`–1517 show scheduler, cached KV and conditional graph controls; `README.md` §How it works describes graph schedule/think/act/resume. Not evidence of a single continuously executing kernel; it is a graph containing kernels. |
| GPU CoW forking is available and 130x faster generally | PARTIAL | `sandbox/csrc/sbx_sandbox_gpu.cu:218` implements `k_fork_cow`; `sandbox/csrc/vfs_fork_bench.cu:66` runs fork. `docs/SANDBOX_BENCHMARK.md:5`–20 reports A100 sm_80, 500-file 3.9 MiB patch matrix, 0.33 vs 24.36 s and 1,000 turns 0.72 vs 93.96 s. Copytree/bwrap/worktree work differs; no equivalent-security, real compilation or EPYC measurement established. |
| GCPU supports MI210 directly and arbitrary binaries up to 64 KiB | NOT-FOUND-IN-SOURCE | `Makefile:8` and `core/build.sh:8` default `sm_80`; README requires CUDA 12.8 and NVIDIA. A universal 64 KiB binary limit was not found in inspected source. `docs/STATUS.md:201`–209 instead documents a **per-thread stack** limit and large VRAM cost; do not conflate this with binary size. Native compilation and extensions have limitations (`docs/SANDBOX_BENCHMARK.md:42`–46). |
| Theory resolves P vs NC or supplies inference optimization | OVERTURNED / NOT-FOUND-IN-SOURCE | `README.md:5`–22 describes working mathematical manuscripts, calls the question open; `:24`–41 inventories circuit/reachability manuscripts and notes. Inspected inventory and README contain no inference mechanism. `:52`–59 limits the stated Lean scope; no independent proof audit performed. |

## Hardware and local baseline

**MI210 gfx90a:** wave64, 64 KiB LDS, 64 GiB HBM per GPU, no native FP8/FP4. Magnitude's Vulkan path is not a HIP/ROCm backend; cooperative-matrix extension availability and emitted instruction coverage on this exact device need proof, and a Vulkan result cannot be assumed to match MFMA-backed HIP. Compare an identical quant, tensors, context, precision and numerical output against v13.1 before attributing benefit. GCPU's CUDA conditional graph, memory APIs and NVIDIA-specific kernels require substantial HIP redesign, not a recompile. Resident KV can save recomputation or migration, but consumes HBM and can compete with two-GPU placement and inference occupancy; wave64 scheduling, GPU communication, fairness, graph support, VRAM and p95 inter-token latency require measurement. Champion `tools/server/server-context.cpp:9349` and `:9385` has file-backed slot save/restore; this is migration/persistence, not equivalent to warm resident KV. Orchestrator `src/backends/concurrency_aware.py:14`–20 and `src/scheduling/migration_transaction.py:3` use that flow; `src/api/routes/chat_pipeline/scout_stage.py:1092`–1103 also contains a capability-gated slot fork path. Separate warm-slot reuse from scheduler changes.

**EPYC 9655:** AVX-512/VNNI and NPS4 make Magnitude's CPU tier material, but native tier presence does not establish full-model speedup over champion's CPU kernels; control thread placement, memory policy and DDR5-5600 measurement era. GCPU GPU scheduling cannot run on the CPU unchanged. Its CoW principle transfers to disposable CPU candidate workspaces: user namespaces and overlayfs upper layers can isolate modifications, while memfd can carry transient inputs/results rather than replace a filesystem or security boundary. Existing orchestrator harness `src/harness_loop/substrate.py:83` and slot-fork code are relevant infrastructure, not proof of workspace CoW. Compare realistic patch/apply/test/diff workloads against worktrees and existing sandbox with equal isolation, filesystem semantics, failure cleanup, namespace availability, memory pressure and NPS placement. Check hostile symlinks, write escape and resource limits before use.

## Tier-2b adversarial pass

Both performance datasets are promoter reports, not independent replication. GCPU's A100 Llama-3.1-8B 16-user p50 TTFT 80 vs 193 ms depends on its vLLM setup and RDMA path; the README also reports worse p95 later-token gaps (38 vs 13 ms). Sandbox comparisons include copying on one side and batch amortization; `docs/SANDBOX_BENCHMARK.md:19` reports Python/SQLite 12.77 vs 12.03 s, not a universal win. Sample console imagery is marked sample data in the README. A100 encryption and 72/72 attack claims do not prove hardware attestation or production security; `docs/CONFIDENTIAL_AGENTS.md:59` states A100 lacks hardware confidential computing. Magnitude's own README and source confirm existence/design only, not Greenwald's speedups, baseline or independent results. Inline is a distilled operator paste, remains stage1-unverified with no anchors; the available checkout already predates the claimed promised release. Theory's author-provided verification scripts are not independent review.

## Derived-Actionables Ledger

| ID | Owner | Posture | Action / gate |
|---|---|---|---|
| D05-A1 | `handoffs/active/autokernel-akx-program.md` | cheap-screen-now | Screen pinned Seismic legality and emitted Vulkan/CPU code for one relevant quant against v13.1; establish capability and bit-exactness before matched measurements. Respect the autonomous-loop hold. |
| D05-A2 | `handoffs/active/stack-lifecycle-program.md` | cheap-screen-now | Measure warm resident KV reuse versus existing save/restore, with matched turns, p50/p95, VRAM, concurrency and correctness; only scope HIP scheduler work if scheduling dominates. |
| D05-A3 | `handoffs/active/harness-program.md` | primitive-now | Screen disposable userns/overlayfs candidate forks and memfd payloads against worktrees and existing isolation on realistic best-of-N patches, including semantic, containment and cleanup controls. |
| D05-A4 | `handoffs/active/autokernel-akx-program.md` | monitor | Verify original thread and immutable release evidence, baseline and measurements before adopting its speed claims. |
| D05-A5 | no handoff | knowledge-only | Retain Theory as mathematical background; inspected inventory supplies no inference change. This does not judge its mathematical value. |

## Dive-Surfaced Sources List

| URL | Settles | Bearing entry | Recommendation |
|---|---|---|---|
| https://magnitude.dev/benchmarks | Promoter's benchmark setup and comparator; not independent validation | intake-1979 | ingest-and-dive; observed `text/05_magnitude_repo_README.md.txt` |

Artifact audit: clean
