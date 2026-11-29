# Q38FN joint r4 launch review

The current-boot experiment qualifies both draft knobs together on the selected full `5b1b1b733` CPU image. The publisher smoke establishes launch and capture plumbing. The six primary visits establish the scoped quality outcome after blinded grading. The smoke and native run each need the owning session's explicit release and a clear GPU/CPU boundary.

## Confirm before going

- Verify GPU attribution or other timed work has retired, its owner has released the window, and KFD is empty. Confirm a free smoke pocket, then obtain a dedicated CPU 0–95 and exclusive GPU-quiet window for native work. Record the effective links, not just the requested reservations.
- Confirm current boot matches the packet's `AUTHORIZATION.json`, with the operator-directed aged-boot deviation recorded. Record live uptime, NUMA balancing `0`, global THP enabled/defrag `[always]`, all scaling policies `performance`, storage headroom and relevant interruption or background-load evidence. The packet reserves 300 GiB RAM and 2 GiB scratch. Leave the published row's port 28568 unoccupied.
- Confirm the canonical r4 seal, exact approved spec and selected joint-on binding. Capture any refusal from the deployed publisher before admitting a model smoke. Rehearsal includes a live hub-view refresh and can create host activity. Run it only in the coordinated quiet window.
- Capture the explicit smoke grant, PASS, terminal status, native synthetic visit and process retirement. A CPU `--smoke-now` call can queue when the allocator sees contention. This does not start a model or imply a PASS. With the keeper absent, resolve a queued smoke through the owner and deployed deterministic placement path before moving forward.
- Confirm the canonical native ledger is absent before the first run. Keep the original primary ledger, raw receipts and blind key under owner custody across pauses. Preserve any completed evidence and terminal/error receipt.

## Commands after the corresponding GO

The canonical packet and deployed engine stay at their absolute launch paths. Use a new owner-writable directory for command receipts.

```bash
set -euo pipefail
packet=/mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128
flags=/mnt/raid0/llm/tmp/compute-flags
engine="$flags/bin/rowflow"
rid=codexni-q38fn-joint-draft-quality-20261128-r4
row="$packet/joint-quality-r4"
reap="$packet/offline-command-custody/run_and_reap.py"
logdir=$(/usr/bin/mktemp -d "$row/operator-review-XXXXXX")
cd "$row"
test -z "$(find /sys/class/kfd/kfd/proc -mindepth 1 -maxdepth 1 -print -quit)"
/usr/bin/sha256sum --check --status SOURCE.sha256
cmp -s spec.json spec.approved.json
test "$(/usr/bin/sha256sum SOURCE.sha256 | cut -d ' ' -f 1)" = c4106a6760b2fefd55a0ce0f9f56e152532aea1fc01138d8c4e49f763968d450
test "$(/usr/bin/sha256sum spec.approved.json | cut -d ' ' -f 1)" = 67cae4524ee6a169ec410a5093d91b6ca43a9d1af666c5545af28e13c42be108
test ! -e STOP
test ! -e out/TERMINAL-smoke.json
test ! -s out/results.jsonl
/usr/bin/python3 -I -B "$reap" --receipt "$logdir/rehearsal-reap.json" -- \
  /usr/bin/python3 -I -B "$engine/publish_row.py" --rehearse "$row/spec.json" \
  > "$logdir/rehearsal.log" 2>&1

# After clean rehearsal, explicit smoke GO and a current host check.
/usr/bin/python3 -I -B "$reap" --receipt "$logdir/publisher-smoke-reap.json" -- \
  /usr/bin/python3 -I -B "$engine/publish_row.py" --smoke-now "$row/spec.json" \
  > "$logdir/publisher-smoke.log" 2>&1
```

Require PASS for the exact launcher and a clean synthetic visit before any direct run. A smoke admission can use SMT-only 116–119. The worker uses the actual booked set and the smaller of offered threads and CPU count, with context 4096 and one slot. The synthetic prompt uses a 26-token completion cap and a 600-second first-progress budget. Keep the scope, measured smoke, outcome and exact reaped-process receipt. Preserve the smoke marker/evidence if the attempt fails or is truncated. The smoke predicate tests file presence, so independently require the actual worker terminal verdict and retirement.

```bash
dry="$flags/dryrun/$rid"
pass="$dry/PASS.json"
shim="$engine/state/gpu_fence-c58f0dee6a21.so"
launch_sha=$(/usr/bin/sha256sum "$row/launch.sh" | cut -d ' ' -f 1)
jq -e --arg rid "$rid" --arg sha "$launch_sha" \
  '.id == $rid and .launcher_sha256 == $sha and (.first_progress | length > 0)' "$pass"
jq -e '.ok == true and .verdict == "PASS" and .rc == 0' "$row/out/TERMINAL-smoke.json"
jq -e --arg rid "$rid" '.id == $rid and (.pids | length > 0)' "$dry/SMOKE-EXITED.json"
test ! -e "$dry/RUNNING.json"
test ! -e "$flags/grants/$rid.grant"
test ! -e "$flags/grants/$rid.ended"
test ! -e "$flags/grants/$rid.complete"
test -s "$flags/ready/$rid.json"
jq -e --arg rid "$rid" '.id == $rid and .ports == [28568]' "$flags/ready/$rid.json"
test ! -e "$row/STOP"
test -s "$shim"
test -z "$(find /sys/class/kfd/kfd/proc -mindepth 1 -maxdepth 1 -print -quit)"

# After dedicated native GO. Capture direct.out and DIRECT.json once direct.started exists.
env FILLER_GPU_FENCE=1 ROCR_VISIBLE_DEVICES= HIP_VISIBLE_DEVICES=-1 GPU_DEVICE_ORDINAL=-1 CUDA_VISIBLE_DEVICES=-1 \
  GGML_VK_VISIBLE_DEVICES=-1 HSA_ENABLE_SDMA=0 LD_PRELOAD="$shim" \
  "$engine/run_direct.sh" "$rid" --regions 0-95 --gpu-quiet exclusive --timeout-s 120 --window-s 21600 --no-wait

# Status and controlled STOP if needed. Verify the captured PID birth identities, listener and leases retire.
"$engine/run_direct.sh" status "$rid"
jq '{pid,child_pid,child_birth,ended,result,regions,cpus,gpu_quiet}' "$dry/DIRECT.json"
# "$engine/run_direct.sh" stop "$rid"
```

The direct runner detaches and `--no-wait` returns before lock acquisition. Treat `direct.started` as actual start. Direct applies the explicit GPU fence because the direct path omits the keeper injection. The worker records start/end live server and mapped CPU DSO hashes, CPU thread masks, the invocation environment, grant, raw stream and retired PID. Require the declared CPU lane, inherited denial shim, exact scope, and empty KFD sampled during service. Preserve each `out/native/*/visit.json` and the append-only `out/results.jsonl`.

Native uses six fresh-model/cold-context visits at 96 threads, one slot, 262144 context, split f16 KV, interleaved NUMA, T0, seed 42 and reasoning disabled in rendering. Retrieval and continuation caps are 384 and 512. An initial four-hour planning prior covers the primary cohort; the authorized first request allows up to six hours with a 3000-second cap per visit. The first native grant rehashes pinned inputs before launch. Reset the ETA from the first valid long visit. Each valid visit witnesses identical tokenization across same-case arms, actual native depth above 40000, zero cache, positive draft count, draft-window/vocab settings and output token IDs.

## Grading boundary and risks

- `rc=75 reason=direct-run` with six retired visits, a complete primary ledger and `AWAITING_BLIND_GRADING` is the expected phase boundary. A timeout/STOP before all six visits needs a separately reviewed primary recovery scope. A pre-start lock timeout remains same-ID retryable.
- After worker retirement send only `out/blind-primary.json` to the independent grader. Keep private keys, arm/visit paths and logs in custody. Run `/usr/bin/python3 -I -B "$row/job.py" --grade primary "$assessment"` with the returned sealed assessment. The grader sees opaque IDs, the rendered content and frozen rubric. The exact retrieval oracle and existing code determine pass.
- If the canonical result requires diagnostics, use the versioned, fenced direct-continuation procedure at the exact r4 path. A direct terminal prevents same-ID restart. Stage the diagnostic successor only after the actual primary grade and ledger are sealed.

```bash
/usr/bin/python3 -I -B "$packet/quality-direct-continuation.py" \
  --stage joint --canonical "$row" --predecessor "$rid"
# The successor must pass its own source review, publication smoke and fenced CPU96 direct grant.
# After its native diagnostic phase ends and the assessment is sealed:
# /usr/bin/python3 -I -B "$row/job.py" --grade diagnostic "$diagnostic_assessment"
# /usr/bin/python3 -I -B "$successor/bridge.py" --record-graded
```

A live snapshot can change between review and admission. Verify port, health, amount of RAM, disk and precise process boundaries at launch. The earliest technical risks are publisher hold/placement/owner lint, an unavailable CPU smoke pocket, a stale smoke marker, slow model/drafter load on the small pocket, and cold native content-pin time. A native witness or terminal custody failure leaves the outcome unscored. Completed smoke, model-free tests and build provenance do not establish scored quality or performance. Signed accuracy remains gated by the exact r4 grade. The six raw-token matrix rows need their own new runtime receipt for the selected repaired image and final settings.
