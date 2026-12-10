# Wave 3b: DSpark mono decode, InfraRSI and checkpoint abort

Lane head: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969`. Source snapshots: `w3_manifest.json`, extracted intake-3871–3873, supplied PR diff; InfraRSI clone `512f8ea784054f4ca3331d03cc6589267a4cbdf5`; frozen llama.cpp `fdfabc802`, experimental `6d5698f0d`. Stage 1+2 only; source estimates are not local measurements.

## Hardware principles — MI210 and Zen 5

| Dimension | PR #62131: observed | MI210 gfx90a / Zen 5 application |
|---|---|---|
| Fusion and grid | Existing K1/K2 cover each of three draft decoder layers; window-only attention, 128 experts/top 3, one FP4 group per ug task. Decode rows ≤48, TP2/4; five draft rows per request in author description. | Reuse the principle of fewer launches/intermediate transfers, not the CDNA4 kernel. Profile actual Wave 40 shapes and break-even first; CPU Zen 5 requires its own cache/SIMD/thread partition design. |
| Wave/grid schedule | Diff imports `BLOCKS`, `THREADS`, `WAVES` and adapts scratch; does not state their numeric values or launch geometry. | gfx90a wave64; determine actual block/grid and synchronization from full upstream kernel before porting. No claim that CDNA4 scheduling or grid residency fits. |
| LDS | K1/K2 reuse LDS layouts; diff changes expert-shaped scratch. Exact per-workgroup LDS use and barrier protocol are absent from this diff. | MI210 has 64 KiB LDS per CU; measure compiled LDS/registers and active blocks; reject layouts over budget or with unsafe grid-wide barriers. CPU uses caches, not GPU LDS. |
| Precision | BF16 activations, FP4 expert layout, E4M3 and `fp8_ds_mla` 584-byte records; packed scale metadata; SWA test stride 192 (128 window plus draft, padded). | gfx90a lacks native CDNA4 FP8/FP4 operations: implement and validate conversion/alternative BF16 or existing Q8 path; do not assume native FP8 acceleration. Maintain accumulator precision and noncausal mask. Zen 5 BF16/Q8 approach requires separate measurement. |
| Isolation | Separate runner, scratch, epoch and peer buffers per expert shape; target ISA unchanged. | Preserve target/draft buffer isolation and rank semantics; MI210 single-device/host hybrid differs from TP2/4. |

**Claim verification.** The PR's graph profile reports ~227 vs ~640 µs draft kernel time per step, TP4 c1 on MI355X; 1.8% ITL comparison uses different node/image/commit and is confounded. No MI210 transfer of those results. Existing `DF2-SINGLE-SYNC-RING-1` already removes most host synchronization (hybrid 4.385→10.819 t/s; 11.873 with SpecFit, workload and run details in speculative-decoding handoff). Fusion is complementary only if profiling identifies substantial draft GPU compute/launch cost; `DF2-HIPGRAPH-VERIFY-1` found only 1.13% capturable H2D/sync ceiling for Ink2. The diff is an adaptation of existing kernels; no source evidence supports an exact LDS allocation or grid number. No hardware run was performed.

## InfraRSI and EVL-14

`infrarsi/project/flow.py:299-344` runs a fresh reference then candidate; invalid receipts fail, fixed/measured log noise gives margin `expm1(2*sigma_pair)` (measured path also applies white floor). `verify/verifier.py:483-555` requires `log(t_ref/t_candidate) > log1p(margin)` and separately checks configured resume, evaluation and tests; unchecked/disabled behavior depends on required configuration. This is a training-speed promotion gate, not a proof of statistical significance for arbitrary quality scores.

`experience/store.py:350-450` requires framework match; for non-kernel mechanisms covered numeric scope also checks GPU, nodes, GPUs/node, model size, layout, and multi-node fabric/band. Joint/dependency-mismatched effects downgrade to partial; readable magnitude must clear twice measured noise (or method floor). **Exception:** kernel class skips GPU/count/size/layout matching, so cross-device evidence can be `covered` when family and sequence length match. Experience orders search and does not itself approve; `experience/runs.py:163-220` excludes promotion-rejected candidates and incorporates valid confirmation observations.

At `epyc-orchestrator@b79e4975`, `evaluate_partitioned_regression_gate` lines 288–307 computes target delta but checks `delta < -tau` only for historical and cluster-adjacent; tau sweep likewise ignores target. Thus even target 1→0 can admit if other partitions pass. The function itself has no positive-target guard; whether every external caller supplies one was not established. Correct the admission contract and tests, then add independent confirmation and calibrated uncertainty; the current fixed tau and sensitivity grid are not a measured A/A noise floor.

## Checkpoint abort

Issue #171 attributes failure to a long chat whose common prefix ended at 28,971: above 8K only the newest ~8K raw indexer keys remain and an older checkpoint omitted the keys at its endpoint. The original server aborted on refused partial `seq_rm`; candidate `9264984` added diagnostic/full-prefill fallback, and issue reports `bce42ef` carries indexer tail; release v0.8.2.3 and user reports indicate resolution. Those commits were unavailable in the supplied local clone; this is issue-author evidence, not an independent patch inspection.

Frozen `fdfabc802` `tools/server/server-context.cpp:6296` already calls `llama_memory_seq_rm` on target, clears the full target and reprocesses the prompt if refused; the draft path immediately afterward still uses aborting `common_context_seq_rm`. The common wrapper aborts on refusal. Experimental `6d5698f0d` retains this target fallback and changes checkpoint selection/position normalization and thinning in server/common, with no `src/` changes: it cannot by itself establish the issue-specific missing indexer-tail repair. Existing 23,212 unit checks and Qwen3.6 controlled replays do not reproduce the Qwen4 >8K ring-tail failure. Do not equate exact checkpoint position with complete checkpoint payload.

## Derived-actionables ledger

- **w3b-a1 — speculative-decoding (intake-3871)**: Profile Wave 40 DSpark layer launches and per-stage costs on gfx90a before a bounded, experimental BF16/Q8 fusion prototype; retain 128-window plus draft noncausal semantics, validate greedy parity and LDS occupancy; compare frozen input baseline and held-out prompts, invalid denominators, stop if launch overhead cannot support a material gain.
- **w3b-a2 — EVL-14 (intake-3872)**: Repair target-score admission: require a predeclared positive target improvement and fail closed on missing/invalid results; test target-drop, ties, tau sweep, and caller path. Add independent confirmation replay and A/A-calibrated uncertainty as separate guards; retain original on failure.
- **w3b-a3 — EVL-14 (intake-3872)**: If reusing experience, persist provenance and confirmation outcomes; scope numeric priors by device, workload, model and software, downgrade cross-device evidence to hypotheses; never let bank evidence promote without local replay.
- **w3b-a4 — kv-cache-program (intake-3873)**: Audit target and draft rollback refusal and checkpoint payload for the actual Qwen4 indexer implementation; reproduce long history beyond retention with a shared ~29K prefix, compare fresh prefill logits and prefix reuse, log refusals, and test full-prefill fallback. Preserve needed indexer tail only if that implementation actually has the missing-tail hazard.

These are proposed Stage-3 actions, not applied handoff changes. For empirical screens, freeze the inputs and baseline, retain per-item outputs and complete invalid/failure denominators, reserve a later or held-out window, and predeclare stopping/promotion rules. No production kernel edits or compute runs were made.

## Surfaced sources

- vLLM [#72023](https://github.com/vllm-project/vllm/pull/72023): later mono fusion follow-up, not audited.
- llamAmpere [#181](https://github.com/JakeATX/llamAmpere/pull/181): issue closure, patch not audited.
- InfraRSI [paper](https://arxiv.org/abs/2611.11558): cited by repository, not audited.

Artifact audit: clean
