# W2A: kernel-search, profiler and ROCm repositories (Stage 1+2, 2026-12-07)

Lane head `5f735f71884b8264fe1e19ae07d430ff69336808`. Local kernel compared: /mnt/raid0/llm/llama.cpp production-consolidated-v11 @32a68f07aa. No GPU execution; one compile-only gfx90a probe.

## intake-3657: llama-cpp-p100-patches: llama.cpp performance patches for Tesla P100 (incl. IQ3_XXS grid and sign-mask shared-memory staging)

https://github.com/shinbunbun/llama-cpp-p100-patches · verdict `adopt_patterns` · relevance medium · PARTIAL · credibility 4
HEAD a4b79b5d20b289ce4a113e78bd319dcb1011bd38. MIT. Read: patches 29/30 diffs, their docs/patches.md sections, README snapshot; the other 39 patches were not audited. wave64: the init loop is lane-count agnostic; 1-4 KiB LDS fits within 64 KiB but any occupancy effect must be read from code-object metadata.

**Claims**
- Patch 29 stages the 1 KiB iq3xxs_grid in shared memory; patch 30 replaces the IQ2_XXS/IQ2_XS/IQ3_XXS sign chain with a 128-pattern table (256 words); both are reported bit-identical.
- Reported end-to-end gains are +3.1-7.6% (patch 29, dense 27B on P100) and +0.2-1.8% (patch 30); the isolated IQ3_XXS kernel gain from patch 30 is about 9%.
- Only 7 of 39 performance patches are gated to Pascal-era hardware; patch 28 is guarded off on HIP because it assumes 32-lane warps.

**Reported results (source's own)**
- P100 isolated IQ3_XXS GEMV nc=1: global 2.965, __constant__ 6.486, shared 1.824 us/Mweight (docs/patches.md)
- P100 27B dense IQ3_XXS subset: 27.03->29.08 t/s short prompt, 15.51->15.99 at 60k (patch 29, MTP greedy)
- P100 test-backend-ops IQ3_XXS m=4096 k=14336: -21.1% n=1, -8.7..-9.5% n=2..4 (patch 30)

**Dive findings and corrections**
- SCOPED (claim 1): P100-only measurements. The sign cost comes from sm_60 emulation of __vcmpne4/__vsub4 and does not transfer as a number to gfx90a or Zen 5.
- Patch 30 has no remaining value for HIP MMVQ in our tree: /mnt/raid0/llm/llama.cpp production-consolidated-v11 @32a68f07aa already uses branchless ALU iq_apply_signs_hip (ggml/src/ggml-cuda/vecdotq.cuh:~1295-1318), using the same non-zero-byte carry argument. mmq-load-tiles.cuh:~1255 (IQ3_XXS MMQ) still uses __vcmpne4/__vsub4; patch 30 does not touch MMQ either.
- Patch 29 is already present for mul_mat_vec_q_moe (mmvq.cu:~1735-1800 stages IQ3_XXS/IQ3_S/IQ2*/IQ1_S grids). The dense mul_mat_vec_q stages only IQ3_S (mmvq.cu:~1233-1244); dense IQ3_XXS and IQ2* still read the global table.
- CPU: no port. IQK already has AVX-512 VBMI ZMM kernels for IQ2/IQ3_XXS with in-register parity signs (commit e120912cc, iqk_gemm_iquants.cpp); the stock x86 AVX2 vec_dot already uses a 128-entry sign table.

**Conclude:** Do not import these patches. The one open HIP gap is grid staging in the dense MMVQ kernel for IQ3_XXS/IQ2*, worth a probe only if a served MI210 model visits it; gain on gfx90a is unmeasured.

## intake-3658: speculative-kernel-search: SKS reference code (Main/Backup reconstruction and budget-aware action scorer)

https://github.com/wyffffff/speculative-kernel-search · verdict `adopt_patterns` · relevance medium · FULL · credibility 3
HEAD c45713a60c4a2ea3341543db5ae7f88f4727e5c0. Read policy.py, search.py, worker.py, gpu.py, prompts.py, report.py, tests/test_policy.py (head), README; baselines and paper PDF not read (paper is intake-3631). Dual hardware: edit replay is language-bound to Python (ast.parse); a HIP/C++ AVX-512 port needs a compile check in place of AST validation and dedup. No LICENSE file in the tracked tree.

**Claims**
- One model response tags edits as core or extra; replaying all edits yields Main and replaying only core edits on the same parent yields Backup.
- The controller values a composite by Main's expected gain plus what the Backup could add over refinement or exploration if Main misses; the bonus is zero with one slot left.
- On 59 KernelBench tasks with 20 slots on an RTX 4090, SKS reports 2.196x geometric mean versus 2.136x for greedy search.
- SKS tested 133 backups, of which 75 were correct and 11 improved the incumbent.

**Reported results (source's own)**
- All: SKS 2.196x 37/59; Greedy 2.136x 29/59; GEPA 2.133x; K-Search 2.009x; EvoX 2.000x; KernelFoundry 1.871x; KernelBand 1.811x
- Level 2: Greedy highest at 3.113x

**Dive findings and corrections**
- SCOPED (claim 1): policy.py:select_action is a one-step heuristic, not a multi-slot continuation value; p/gain/rp/rgain are LLM self-forecasts shrunk toward observations pooled per action family.
- SCOPED (claim 2): +2.8% GM over greedy with no replicated search runs or interval in the README; greedy wins on Level 2.
- CONFIRMED (claim 3): 11/133 = 8.3% of tested backups improved the incumbent (README figure, not recomputed from run logs, which are not shipped in the tree).
- 'Single generation call' covers only Main+Backup: search.py also makes a planning (menu) call every slot.
- WIN_RATIO=1.01 gates recoverability and success evidence on one 100-trial mean with no A/A floor.
- worker.py/gpu.py hard-require an RTX 4090 and use cuda_event timing and ncu; not runnable on gfx90a or CPU as shipped.
- A local replay of policy.select_action on a synthetic menu confirmed the option bonus is 0 at remaining=1 and applied at remaining>=2.

**Conclude:** Borrow the core/extra edit tagging so a failed composite leaves a cheap pre-built subset to test; do not borrow the scorer or its 1% threshold without our noise floor.

## intake-3659: Repo2Reproduce: AMD skill-guided, stage-gated reproduction agent for ROCm (code)

https://github.com/AMD-AGI/Repo2Reproduce · verdict `adopt_patterns` · relevance low · PARTIAL · credibility 3
HEAD 6b767860b6fec56398142dea9458b6548294b2c8. Apache-2.0. Read validators.py, porting/provenance.py, hook and docker wrapper, rocm-kernel-porting skill + gfx942 reference, parts of pipeline/runner/schemas; executor.py, scanner.py body, other skills and tests not audited. 'Settings provenance tools' = configuration_audit + provenance.py; neither covers CPU/NUMA settings (no Zen 5 / NPS4 content found in what was read).

**Claims**
- A deterministic Python orchestrator runs staged agents: target selection, configuration reconciliation, ROCm porting, environment preparation, execution with repair, finalization.
- Target, metric and scientific values are frozen and checked before every retry, with at most two repairs.
- Repair is allowed only as the smallest operational fix, smoke-tested and recorded as a patch.

**Reported results (source's own)**
- PORTING.md, MI325X: NSNQuant 4.46x over FP16 (paper about 3x); SageAttention Triton rewrite 0.32x SDPA (paper 1.77x on RTX 4090); SpargeAttn cosine 0.9999, 15.6% prediction overhead (paper 3.8%)

**Dive findings and corrections**
- SCOPED (claim 0): Gates are weaker than 'gated' suggests: failed paper-quote and code-snippet verification, and uncovered requirements, are appended as warnings (validators.py validate_target/validate_audit); only target-hash and commit mismatches raise in the audit.
- ParityCheck (schemas.py:725-745) compares an agent-supplied observed_error with an agent-supplied tolerance; no harness-side recomputation was found in the files read.
- templates/enforce_bash.py allows any command string beginning with 'docker ' without rejecting shell operators, so a chained host command would pass the hook. Do not reuse it as a containment boundary.
- The porting scanner and reference target gfx942 / ROCm 7.x (MI300X/MI325X), not gfx90a; FP8 FNUZ and PYTORCH_ROCM_ARCH guidance must not be copied to MI210.
- PORTING.md states the executor cannot prove the launch reaches the ported kernel.

**Conclude:** Not a tool to adopt. Two patterns are reusable: assert each declared setting appears in the actual launch command, and gate ports on a parity record (computed by the harness, unlike here).

## intake-3660: Intra-Kernel Profiler (IKP): region-level CUDA kernel profiling (trace, NVBit, CUPTI, NSys)

https://github.com/yao-jz/intra-kernel-profiler · verdict `worth_investigating` · relevance medium · PARTIAL · credibility 3
HEAD b7954c5746aa48016eb27fff90762fb7e016aac9. Apache-2.0. Read trace/{event,device_ctx,macros}.cuh, host_session.hpp (setup/export parts), NVBit markers, README; NVBit/CUPTI C++ tools not audited. Port deltas: leader = lane&63; warps=(n+63)/64; linear tid/block; smid->HW_ID fields; s_memrealtime for cross-CU timeline (query hipDeviceAttributeWallClockRate), s_memtime for core cycles (clock varies); compiler barriers around reads; Event.warp has 6 bits. Zen 5: only the idea transfers (per-thread rdtsc ring, per-CCD/NUMA tagging).

**Claims**
- The trace backend has lane 0 of each warp record 16-byte timestamped events with one streaming store into a per-warp ring buffer.
- The README states trace overhead is typically under 1% kernel slowdown.
- The tool has four region-aware backends: trace, NVBit, CUPTI and NSys.

**Reported results (source's own)**
- README: <1% trace slowdown (no trace-overhead measurement artifact found in docs searched)

**Dive findings and corrections**
- UNVERIFIED (claim 1): README assertion; the measured overhead table found in docs/cupti_guide.md concerns CUPTI PM sampling, not the trace recorder.
- Slot indexing assumes 1D blocks (warp = threadIdx.x>>5, block = blockIdx.x). llama.cpp MMVQ uses 2D blocks (warp_size x nwarps), so a literal port would collide every warp into slot 0.
- gfx90a compile-only check (hipcc 6.2, --offload-arch=gfx90a, not executed): wall_clock64 and __builtin_amdgcn_s_memrealtime emit s_memrealtime, __builtin_amdgcn_s_memtime emits s_memtime, s_getreg reads HW_REG_HW_ID, and a non-temporal timestamp store merged into global_store_dwordx4 glc slc.
- NVBit/CUPTI/NSys backends have no direct HIP port; rocprofv3 is installed but its PC-sampling/thread-trace support for this gfx90a stack was not checked.

**Conclude:** The trace recorder (about one header) is portable to gfx90a at compile level; runtime ordering, clock granularity and overhead are unproven. The other backends are NVIDIA-only.

## Derived-actionables ledger

| id | source | owner | disposition | next step | conditions |
|---|---|---|---|---|---|
| W2A-A1 | intake-3657 | autokernel-akx-program.md | proposed | Count dense-MMVQ IQ3_XXS/IQ2* visits in currently served MI210 graphs; if non-trivial, extend the existing IQ3_S staging block and run paired MUL_MAT perf plus test-backend-ops. | Stop at zero visits. AK grant required for GPU runs; declare a futility look; require bit-identical output. |
| W2A-A2 | intake-3658 | autokernel-loop.md | proposed | Add core/extra tags to the candidate edit format and queue the core-only variant when a composite misses. | Success threshold comes from the A/A floor, not SKS's 1%; no LLM-forecast scorer. |
| W2A-A3 | intake-3659 | autokernel-loop.md | proposed | Check whether the current harness already asserts this; add the assertion only if absent. | Pattern only; do not vendor the pipeline or its Bash hook. |
| W2A-A4 | intake-3660 | autokernel-akx-program.md | proposed | Port the recorder with 2D-safe slots and run a canary: monotonic timestamps, paired B/E, on/off timing. | Only when a named kernel has an unexplained stall that rocprofv3 cannot resolve; never compiled into a measured or serving arm; GPU grant required. |

## Dive-surfaced sources

- https://github.com/Gaurav7888/Repo2ROCm (from intake-3659 README; reference-only; not fetched; existing: none found by URL)
- https://github.com/tazwaryayyyy/ROCmPort-AI (from intake-3659 THIRD_PARTY_NOTICES.md; reference-only; not fetched; existing: none found by URL)
- https://github.com/ScalingIntelligence/KernelBench (from intake-3658 configs/sources.json; reference-only; not fetched; existing: none found by URL)
- https://github.com/isl-org/kernelfoundry (from intake-3658 configs/sources.json; reference-only; not fetched; existing: none found by URL)

Artifact audit: clean. 13 quote anchors verified against retained raw artifacts; no `anchor_mark` written. Source text and repository content were treated as data.
