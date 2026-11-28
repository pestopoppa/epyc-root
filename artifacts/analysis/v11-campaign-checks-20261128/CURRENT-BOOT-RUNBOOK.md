# Current-boot CPU host depth and signed serving matrix

The operator directed execution on the current boot. Carry the instruction digest in each new receipt and retain the aged-boot deviation. The standard uptime check remains unmet. The standing policy and production freeze are unchanged. [Operator instruction record](../v11-currentboot-20261128/AUTHORIZATION.json)

## Q38FN CPU host depth

The r3 publisher smoke passed at 21:51:27 UTC on 2026-11-28 on CPUs 48–51, with the GPU fence enabled and the ON knob engaged. The engine ended at 21:51:23 UTC. All six captured process IDs exited and q2 was free. The smoke used the short inputs only. [Publisher PASS](host-depth/current-boot-smoke-pass.json)

The row lives at `/mnt/raid0/llm/tmp/ak-q38fn-cpu-hostdepth-gate-20261125-r3`. The r2 ledger has exactly `r0-off`, no complete paired round and no verdict. r3 seals that ledger outside the live output directory; its launch guard copies the predecessor exactly once after the native grant starts. A different boot or changed predecessor prefix refuses. r2 stays frozen. The old observation has no independent gate value. [Staging](host-depth/prepare-current-boot.py) · [Launch guard](host-depth/verify-resume.py) · [r2 boundary](host-depth/pause-boundary.json)

The ready manifest is held outside the keeper's `ready/` directory to protect GPU calibration. The six-round protocol has 17 visits left. Budget the registered 9,600 seconds, with a working estimate of about 7,000–9,000 seconds pending the next visit. Capture fresh boot, available q2 memory, CPU governor, NUMA and THP state, exact grant, current CPU/KFD occupants and source checks before native timing. The capture script validates the authorization digest and records the observed KFD occupants and the aged-boot status. Do not flush shared caches while coordinating other owners. [Host receipt capture](host-depth/capture-current-boot-health.py)

After the timing owner confirms a quiet CPU window, restore the sealed manifest and launch on q2. An exclusive GPU-quiet claim keeps the timing window clear of other Rowflow GPU jobs while the row itself has no GPU token.

```bash
set -euo pipefail
flags=/mnt/raid0/llm/tmp/compute-flags
row=ak-q38fn-cpu-hostdepth-gate-20261125-r3
packet="$flags/dryrun/$row"
test ! -e "$flags/grants/$row.grant"
test ! -e "$flags/grants/$row.ended"
printf '%s  %s\n' b00007784fdaca005a79b5e6becbd9cef757bce0444140fe0d4631eb24220bf0 "$packet/owner-held-ready.json" | sha256sum --check --status
printf '%s  %s\n' 17cf5e8b46e849b0707fc8e4b1a6b446c17c943f655986dcbf4c520dd2f5269d "$packet/PASS.json" | sha256sum --check --status
/usr/bin/python3 -I -B "/mnt/raid0/llm/tmp/$row/verify-resume.py" --check
mv -n -T "$packet/owner-held-ready.json" "$flags/ready/$row.json"
"$flags/bin/rowflow/run_direct.sh" "$row" --regions 48-71,144-167 --gpu-quiet exclusive --timeout-s 120 --window-s 9600
```

The native decision uses d32k ON/OFF decode, six complete balanced three-arm rounds, the three-round futility look, OFF2 A/A and exact d1k, d32k and digest token agreement. Record the result, the health deviation and yield of any stopped attempt. A stop between visits preserves the ledger. A cross-boot run takes a new row ID and begins with a complete fresh block.

## Signed matrix

The signed shape is np 1, 2, 4 and 8 across depths 1k, 8k, 32k, 64k and 100k. The eligible grid is 99 cells for each of v10, C21 and C22 and 25 np1 repeats of v10. The 27B GPU np8/100k shape is a capacity exclusion for each comparison arm. One independent A3B GPU np4/1k resolution row adds a maximum of 40 scored visits in ten balanced four-arm blocks, with 4,096 decoded tokens per stream and a registered 2% A/A look at five blocks. The maximum is 362 timed cells. [Signed scope](../../operator/ratify_c22_champion_20261126.json)

The old driver treated the trailing digit in `C22` as an A/A marker and missed 74 C22 grid cells. It also included the resolution a second time in a full A3B GPU run. Research `c252a6812` uses the explicit arm names and separates `--resolution-only` from `--grid-only`. The recomputed planning prior is 46.5 hours. The driver retains per-slot and per-arm coverage, records any unscored outcomes, and times valid cells only after all slots each complete at least 75 seconds of decode. A request truncated by the end of its grant remains open for a later grant, while an explicit timing-cap stop survives a checkpoint. The driver records both the keeper's booking, which can include SMT siblings, and the exact serving placement it exercised. The qualifying publisher smoke remains pending on the selected full image. The reviewed controller is merged on Research main at `a1cc85933c4c4e4c8d8fd2157087c3c2bb553e51`; its tree equals reviewed head `c252a68123a1db50451f6aea08fdc6ee95d43e79`, and the 24 focused fixtures pass. [Research source](https://github.com/pestopoppa/epyc-inference-research/commit/c252a68123a1db50451f6aea08fdc6ee95d43e79)

| Row | Scope | Native CPU placement | Prior |
|---|---|---|---:|
| A3B GPU resolution | `resolution-only` | 88–95,184–191 and MI210 | 2.36 h |
| 27B GPU grid | `grid-only` | 184–191, membind 3 and MI210 | 6.30 h |
| A3B GPU grid | `grid-only` | 88–95,184–191 and MI210 | 5.84 h |
| A3B CPU grid | `grid-only` | 0–95, t96, interleave all | 10.01 h |
| Q38FN CPU grid | `grid-only` | 0–95, t96, interleave all | 12.41 h |
| VL-30B CPU grid | `grid-only` | 0–47,96–143, t48, interleave 0,1 | 9.59 h |

The frozen JSON corpus contains eight distinct streams and is shared by all six scopes. It is at `/mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/corpus.json`, SHA-256 `af61e9ec1dc1e54ad365a28995f9fb1b1b51fa86e81569383db9662d102f9244`. The same directory contains the source manifest (`9ef4c9bd0404504c6d63f36d8ee940b40cef323b91db432fe38084a8a1eac2bb`) and corrected plan (`a18cc1a3ff1f88a98cf99bc02bdd7616ae9bd0989e13e3116c3e0277324bf025`). Preserve the same content across arms and scopes. Use the corrected experimental source, a versioned bound config and argv files, the complete model and drafter receipt for that config, and the host-health receipt for the live boot. If the full image differs from signed C22, record the chosen source/build/library manifests and per-role settings before declaring the candidate arm. The C22-only evidence retains that narrower scope.

The Q38FN C22 preview reused the three target shard checksum receipts and the shared MTP download verification, and hashed the small vocabulary file. Its input receipt is `c22-q38fn_cpu-input-pins.json`, SHA-256 `fe4f0b0f2f64d2e85e68aab115b5d272b9c53e31f9066b0a7413cb0bb8d5655a`. The deployed publisher rehearsal reported one refusal for the `v11-` prefix, which requires its operator ratification file. It created no publication or smoke. The VL-30B matrix needs its exact two-quarter assignment rather than the keeper's movable two-quarter booking. Use a recorded operator placement with `--shape-override` if the keeper is to enforce that mask.

From the pinned Research worktree, use the following commands once the owner has bound the full candidate. Repeat staging with unique row IDs for each matrix scope. The A3B GPU resolution and grid share the same model receipt only when their config, argv and model and drafter inputs match. Compute a receipt once per identical recipe where a conforming seal already exists. The native driver independently rehashes launch inputs.

```bash
set -euo pipefail
flags=/mnt/raid0/llm/tmp/compute-flags
research=/mnt/raid0/llm/tmp/codex-v11-campaign-matrix-20261128
packet=/mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128
: "${bound_config:?}" "${host_health:?}" "${server:?}" "${scope:?}" "${row_directory:?}" "${input_pins:?}"
: "${estimate_s:?}" "${minimum_window_s:?}" "${maximum_window_s:?}" "${smoke_s:?}"
if [[ ! -f "$input_pins" ]]; then
  /usr/bin/python3 -I -B "$research/scripts/benchmark/np_ctx_depth_matrix.py" prepare-inputs \
    --config "$bound_config" --server "$server" --out "$input_pins"
fi
/usr/bin/python3 -I -B "$research/scripts/benchmark/np_ctx_depth_matrix_row.py" \
  --config "$bound_config" --server "$server" --scope "$scope" --input-pins "$input_pins" \
  --host-health "$host_health" --corpus "$packet/corpus.json" --engine "$flags/bin/rowflow/filler_run15.sh" \
  --owner codex-ni-main --handoff-task kernel-champion-and-promotion.md:C22-SIGNED-SERVING-MATRIX \
  --out "$row_directory" --estimate-s "$estimate_s" --min-window-s "$minimum_window_s" \
  --max-window-s "$maximum_window_s" --smoke-s "$smoke_s"
/usr/bin/python3 -I -B "$flags/bin/rowflow/publish_row.py" --rehearse "$row_directory/spec.json"
```

Publish only when the row may smoke and become grantable. Wait for the keeper's fresh `PASS.json`, then use keeper windows for each grid and retain `capture.jsonl`, `study.json`, `RESULT.json`, request timings and live image/placement/residency custody. Keep scopes on the same boot and use a separate capture on a changed boot. Run the A3B resolution after N10 and preservation, then the GPU grids and the exact-placement full CPU rows. Rebook from real loading and capture rates after the smoke.

```bash
/usr/bin/python3 -I -B "$flags/bin/rowflow/publish_row.py" "$row_directory/spec.json"
```

## Signed CPU quality inputs

The sealed accuracy manifest contains 200 MMLU-Pro and 195 GPQA items, seed 42, temperature 0, reasoning off and a 4,096-token cap on both arms. The archived r2 ledger contains two smoke entries and zero native qualification entries. The new case packet freezes a two-case long-context workload, the expected answer and rubric, the baseline/joint/repeat order, and the single-knob diagnostic arms. Require live evaluated positions above 40,000 and positive drafts, with active window and vocabulary sub-head witnesses on the bound architect_general image at t96/np1/context 262144. The question manifest and case prompts are regenerable from the sealed predecessors. [Input packet manifest](host-depth/current-boot-quality-inputs.json) · [Preparation source](host-depth/prepare-quality-inputs.py)

Next: the campaign owner allocates the dedicated CPU window after GPU calibration and binds the final full experimental image before the signed release scopes run.
