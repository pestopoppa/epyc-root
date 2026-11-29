# Direct continuation of Q38FN quality

The deployed direct runner writes `rc=75 reason=direct-run` when its launched worker returns 75. It refuses a second run of that ID. The owner resume command accepts only `stopped`, `released-early`, and `partial-*` reasons at rc75. Keep the keeper state and predecessor terminal receipt intact. A lock timeout before `direct.started` leaves the same row ID retryable.

The canonical sealed job, original output directory and append-only ledger remain in custody. A continuation creates a successor Rowflow ID with a private launcher, port, STOP file, smoke mirror and result pointer. The unchanged native worker runs with the original canonical absolute working packet and output paths. The bridge substitutes the newly allocated port through the worker's in-memory binding read. The original runtime receipt containment check therefore covers the same directory and the original receipts still pass their recorded hashes. The existing grant contract records the successor's actual `FILLER_ID`, quiet execution deadline, placement and port per new runtime/visit. For joint diagnostics the bridge also appends a grant-specific health file and retains the original health file.

## Stage after a closed boundary

Accuracy needs a completed rc75 direct terminal, an incomplete 790-item ledger without technical errors, and the same boot, exact source, corpus, signed bindings and recipe. Joint diagnostics need the closed primary direct phase and its independent sealed primary grade. Stage only when the original joint regression rule writes `DIAGNOSTICS_REQUIRED`. A primary cohort interrupted before grading is a separate recovery case. An already captured diagnostic cohort proceeds to blinded grading.

The stage operation verifies the published predecessor, ended receipt and captured lock-owner retirement, seals the canonical source manifest, targets, prior runtime and grading receipts, and records the original ledger byte length and digest. The bridge checks exact state before launch and confirms the retained prefix and receipts after the worker returns. Keep previous `STATUS.json` in the wrapper as the original joint grading boundary. Original scientific result files are written by the canonical job or original grader. Rowflow retains a local reference to the exact canonical result and grant identity.

Run only the applicable command following the owning session's timing boundary. These commands stage source and metadata and print the fresh successor directory. The same command with the most recent ended ID can stage a subsequent continuation against the original canonical directory.

```bash
packet=/mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128
accuracy=ak-c22-prodcfg-quality-q38fn-cpu-20261126-r3
/usr/bin/python3 -I -B "$packet/quality-direct-continuation.py" \
  --stage accuracy --canonical "$packet/accuracy/$accuracy" --predecessor "$accuracy"
```

```bash
packet=/mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128
joint=codexni-q38fn-joint-draft-quality-20261128-r2
/usr/bin/python3 -I -B "$packet/quality-direct-continuation.py" \
  --stage joint --canonical "$packet/joint-quality-r2" --predecessor "$joint"
```

Use the promoted canonical accuracy path and ID if the joint final settings require a fresh accuracy binding. The example above names the currently staged accuracy recipe. Keep a technical or witness error with its canonical terminal outcome. If all 790 requests are already in custody, use the original signed reducer on the pinned records after validating complete request/runtime custody rather than run an extra model visit.

## Publish, admit and close

The successor has its own publisher smoke, using the original signed source files copied to the successor's `smoke/` directory and the same narrow port override. Smoke and completion predicates only read successor-owned paths. Before any publication, review `CONTINUATION.json`, `WRAPPER.sha256`, `spec.json` and the source bridge. The successor-local publication check reads the original security and measurement custody. Hold all execution until the explicit dedicated CPU window.

Use the existing publisher `--smoke-now` and require PASS for this launcher SHA and ID. Observe the exclusive GPU-quiet lock and CPU 0–95 placement for the subsequent fenced direct launch. Reuse the exact shim and visibility shown in `accuracy/EXECUTION-PLAN.md`, setting the successor ID and its own STOP. Capture and retire owned PIDs at the actual boundary. Leave the canonical accuracy `out/kv_slots` in place.

For accuracy, a completed native grant produces the same signed result in canonical `out/RESULT.json` and the successor records its local reference. For joint diagnostics, let the original scorer grade the sealed opaque diagnostic packet by running canonical `job.py --grade diagnostic <judgment-file>` after worker retirement. Then run the successor `bridge.py --record-graded` to bind the original verdict, diagnostic grade and new visits to the local result reference.

Static source review only. No successor was staged, published, rehearsed or run.
