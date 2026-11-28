# C22 wrap-up evidence and source custody

Audit recorded 2026-11-28T21:11:54.505366+00:00. Evidence checkpoint `0ce87955e3cc27a957a15c79e9bdadfd679f7b92` is on epyc-root PR #6.

## Filings and digests

All 131 tracked artifact hashes match. The five-check packet contributes 63 (summary 12, P1 8, P2/P5 8, P15 18, P3 17). Earlier checkpoints contribute 68 (N10 32, W66 preservation 22, signed campaign 14). The machine receipt contains every path and digest.

| Filed row | Science disposition | Answer |
|---|---|---|
| `codex-c22-p2-p5-dispatch-gpu-20261128` | pass | `CENSUS_CAPTURED` |
| `p1-c22-state-copy-cpu-20261128` | inconclusive | `INVALID_AFFINITY` |
| `p1-c22-state-copy-cpu-barrier-20261128` | inconclusive | `INVALID_AFFINITY` |
| `p1-c22-state-copy-cpu-pinned-20261128` | pass | `CENSUS_COMPLETE` |
| `p1-c22-state-copy-cpu-27b-20261128` | pass | `CENSUS_COMPLETE` |

All five live filing verdicts are byte-identical to their tracked copies. Their live FILED, ready and rc=0 ended records agree. All five native result hashes, four P1 evaluator-evidence hashes and both native MI210 trace hashes match. The invalid and pinned A3B result summaries have identical bytes. Their distinct stored affinity, timing and cleanup receipts support the different filing outcomes.

All 10 captured P1 server PIDs, two P2/P5 server PIDs, 48 accepted P15 fixture PIDs and two Q38FN direct-wrapper PIDs were absent at audit. P2/P5 retained empty run-end KFD, child and leftover-process sets. P3 and P15 grant-release receipts are retained.

## Sources, builds and archives

- Remote `https://github.com/pestopoppa/llama.cpp.git` has `refs/heads/codex/c22-n10-20261128` at `21dee95ae1136f2e797dba329c52358e511991e2`.
- Remote `https://github.com/pestopoppa/llama.cpp.git` has `refs/heads/codex/c22-p15-idle-recovery-20261128` at `ad4f4cae12b9c04f8ccc12af15116cb1ae873a35`.
- Remote `https://github.com/pestopoppa/llama.cpp.git` has `refs/heads/llama.cpp-experimental-c22-q38fn-hostdepth-20261125` at `7816502dc438e7236bc77a0c09b790ebb0f7a140`.
- Remote `https://github.com/pestopoppa/llama.cpp.git` has `refs/heads/codex/llama.cpp-experimental-q8convcore-20261127` at `5c061bf85ea4e3e855216f33bf31cf1febbde6c6`.
- Remote `https://github.com/pestopoppa/epyc-inference-research.git` has `refs/heads/codex/v11-campaign-matrix-20261128` at `ea7a47da746698c9b4680a7be81c906877acc92d`.
- Remote `origin` has `refs/heads/codex/v11-n10-preserve-20261128` at `55418aaa7505e6b0d9c41fe2358ca75cdfb82e07`.
- The frozen production tree remains clean at `ffc1bac82eeca6f9099e1ccd9ba49703c460a115`. The live v10 CPU and HIP serving executables match the ratification. Both C22 store metadata pairs match the signed store receipt. Both isolated N10 build metadata pairs match their committed copies. Live server executables and implementation DSOs match both C22 and N10 manifests, and the corresponding GPU HIP DSOs match. P15 implementation and server archive bytes match the build receipt. The P15 Git series has three isolated feature commits atop the declared C22 base.
- N10 raw custody sits at `/mnt/raid0/llm/artifacts/private/mmid-n10-c22-20261128` with a 165-member manifest. The exact calibration and clean operator successor source seals were verified file by file.
- W66 raw custody sits at `/mnt/raid0/llm/archive/compute-evidence/ap-w66-preserve-quality-20261128`. Its 6,525-member file manifest and custody record match the tracked checkpoint digests. The private archive payload was outside this audit's checksum scope.
- The paused host-depth packet remains at `/mnt/raid0/llm/tmp/ak-q38fn-cpu-hostdepth-gate-20261125-r2`. Its source seal, retained and live ledger and rc=75 boundary match the campaign checkpoint. There is one valid OFF visit, zero paired blocks and no native verdict. The signed matrix has a verified Research source branch and software checkpoint.
- November 27 Q15 and MI210 census archive roots are present under `/mnt/raid0/llm/archive/compute-evidence/` with their inventory receipts. The archive payloads were outside this audit's checksum scope.

## Scratch protection

The scoped planner returned KEEP-MARKED for each of the 14 exact marked roots. Its exit code 1 is the documented retention result. The marker write was additive. No cleanup was applied.

- `/mnt/raid0/llm/tmp/kv-prefix-fork/p1-state-copy-c22-20261128` — P1 raw result and worker affinity evidence for four filed rows, including the two invalid captures and both census controls.
- `/mnt/raid0/llm/tmp/codex-ni-ak-pm16-20261030/p2-p5-c22-dispatch-20261128` — P2/P5 exact native traces, failed smoke sources, placement and device-code custody needed for deterministic replay.
- `/mnt/raid0/llm/tmp/kv-prefix-fork/p15-idle-recovery-c22-20261128` — P15 experimental source, build products, native fixture logs, and control and refused runs.
- `/mnt/raid0/llm/tmp/p3-iq23-sign-c22-20261128` — P3 enumerated arithmetic, raw ISA, exact trace census and replay custody. KEEP.md explains the existing retention request.
- `/mnt/raid0/llm/tmp/codexni-c22-n10-build-20261128` — N10 isolated build configuration, linkage and compilation evidence.
- `/mnt/raid0/llm/tmp/codexni-mmid-n10-aa-gpu-20261128` — N10 original incumbent diagnostic and smoke provenance.
- `/mnt/raid0/llm/tmp/codexni-mmid-n10-aa-gpu-20261128-r2` — N10 withdrawn incumbent retry provenance.
- `/mnt/raid0/llm/tmp/codexni-mmid-n10-aa-gpu-20261128-r3` — N10 prepared retry and exclusion context for the pre-reboot checkpoint.
- `/mnt/raid0/llm/tmp/codexni-mmid-n10-exact-20261128` — N10 exact unrun calibration packet, sealed inputs and capture harness required after authorized host preflight.
- `/mnt/raid0/llm/tmp/codexni-mmid-n10-ops-gpu-20261128` — N10 failed overlapping operator smoke and raw validity witness.
- `/mnt/raid0/llm/tmp/codexni-mmid-n10-ops-gpu-20261128-r2` — N10 clean operator successor packet required after authorized host preflight.
- `/mnt/raid0/llm/tmp/ap-w66-preserve-quality-20261128` — W66 live sealed preservation root, required by the documented resume command and private natural-completion inputs.
- `/mnt/raid0/llm/tmp/ak-q38fn-cpu-hostdepth-gate-20261125-r2` — Q38FN r2 partial native ledger, context, recipes, source seal and paused packet required to stage r3.
- `/mnt/raid0/llm/tmp/codex-v11-campaign-matrix-20261128` — Signed release-matrix preparation source worktree for the verified successor driver and post-host-preflight staging.

### Handoff declarations

- `kv-cache-program.md` — Existing /mnt/raid0/llm/tmp/kv-prefix-fork parent covers P1/P15. List exact child roots for scoped planning and preserve their distinct custody.
- `autokernel-loop.md` — Existing /mnt/raid0/llm/tmp/codex-ni-ak-pm16-20261030 parent covers P2/P5. List exact child and owned host-depth r2 where the gate is tracked.
- `quantization-and-low-bit.md` — P3 root already declared. Recognized marker was added alongside KEEP.md.
- `kernel-champion-and-promotion.md` — Declare the owned N10 source/build-packet and six N10 row roots explicitly. Add private archive and candidate build paths as retained references outside cleanup scope.
- `autopilot-program.md` — Declare the exact W66 working resume root. Add the private W66 archive as a retained reference outside cleanup scope.
- `v11-promotion-checklist.md` — Scratch is recorded as none despite the signed-matrix research worktree and paused host-depth r2 resume state. Declare exact roots where applicable.

Copy P1, P2/P5 and P15 raw evidence to private durable custody with a digest inventory before any future reclaim. Retain the marked live N10, W66 and host-depth roots through their documented resume. The unmarked Q38FN predecessor root belongs to autokernel and was left under that owner’s custody.

Next: Root wrap-up owner records the exact declarations and integrates this custody receipt.
