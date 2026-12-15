# MEGAVERIFY-HIP-CONTRACTS-1 — offline HIP contracts

Implemented an original Python task/link and vector-clock replay gate inspired
by MegaVerify's approach. No upstream code, GPU execution, kernel builds, or
changes to `primitive_contracts.py` are involved.

## Interface and model

`verify(Kernel(...))` returns `VerificationResult`: `passed`, structured
`violations`, `executed_events`, `max_resident_ctas`, and wavefront clock
snapshots. Each `Violation` carries `violation_kind`, `cta_id`, `lane_id`,
`resource`, and `detail`. Immutable `Task`, `Event`, `Link`, and `Residency`
records describe lane programs, alias classes, single-producer payload
permissions, and launch capacity. Malformed modeled operations/topologies fail
closed with `invalid_contract`; impossible resource allocations raise
`ValueError`.

Each lane advances its own vector clock. Wave64 snapshots aggregate lane clocks
for inspection; wave membership never grants implicit synchronization.
Read/write histories retain every access epoch, so replay order alone cannot
hide RAW, WAR, or WAW races. LDS aliases are scoped to one CTA; global aliases
span CTAs. A barrier joins all participating lane clocks only after every active
thread reaches the same barrier site/generation. Omitted lane programs still
owe the barrier; early exits and mismatched sites deadlock.

Counter signals publish absolute, strictly increasing epochs. Polls block until
the threshold is observed. A release signal (or release fence followed by a
relaxed signal) publishes preceding payload writes. Acquire polls (or a relaxed
poll followed by an acquire fence) import the observed publication. Without both
sides, conflicting payload accesses remain unordered. Fixed-point replay reports
unreachable-epoch waits, including cycles with no runnable producer.

Device-scope `atomicAdd`, `atomicCAS`, and `atomicExch` support `relaxed`,
`acquire`, `release`, `acq_rel`, and `seq_cst`. Atomics use the current counter
modification in the supplied replay; release/acquire edges follow that
reads-from relationship. RMWs preserve release-sequence publication; plain
signals replace it. Failed CAS can acquire but never writes or releases.
Unrelated seq_cst atomics do not synchronize payload buffers. Links enforce
declared counter and payload producer/consumer permissions.

## MI210 residency gate

`max_resident_ctas = num_cus * ctas_per_cu`, with `num_cus=104` by default.
`Residency.from_resources` estimates CTA/CU capacity from wave64 VGPR allocation,
four SIMDs with eight wave slots each, 64 KiB LDS/CU, and a 16-CTA ceiling:

```text
waves = ceil(threads_per_cta / 64)
allocated_vgprs = round_up(vgprs_per_thread, 4)
waves_per_simd = min(8, floor(16384 / (64 * allocated_vgprs)))
wave_limit = floor(4 * waves_per_simd / waves)
lds_limit = floor(65536 / round_up(lds_bytes_per_cta, 512))
ctas_per_cu = min(16, wave_limit, lds_limit)
```

Zero LDS does not constrain capacity. This is a resource estimate; compiler and
launch constraints may reduce actual residency. Callers must supply the actual
lower capacity when known.

On an oversubscribed grid, a blocked initially resident CTA that depends on a
producer outside the initial residency window is rejected. Producers come from
explicit links or counter-writing tasks. The planted 208-CTA, one-CTA/CU case
rejects CTA 0 polling CTA 150. A forward dependency from CTA 150 to CTA 0 passes;
oversubscription alone is permitted. Cooperative launches/grid barriers reject
oversubscription outright. Doubling capacity to two CTAs/CU admits all 208 CTAs.

## Verification

Executed from `/mnt/raid0/llm/tmp/wt-s3-megaverify`:

```bash
HIP_VISIBLE_DEVICES=-1 nice -n 19 taskset -c 19 pytest -p no:cacheprovider -o addopts="" --tb=short scripts/autokernel/tests/test_megaverify_hip_contracts.py
HIP_VISIBLE_DEVICES=-1 nice -n 19 taskset -c 19 ruff check scripts/autokernel/megaverify_hip_contracts.py scripts/autokernel/tests/test_megaverify_hip_contracts.py
```

**89 tests passed; ruff: All checks passed.**

| Surface | Accepted evidence | Rejected counterexamples |
| --- | --- | --- |
| Intra-workgroup LDS/barriers | Tiled fixture, repeated barriers, 65-lane cross-wave tile, CTA-local LDS aliases | Missing barrier RAW/WAR/WAW, partial/divergent barriers, missing reuse barrier |
| Global counters/epochs/permissions | Release/acquire persistent fixture, release/acquire fence variants | Missing release or acquire, misplaced fence, stale next-epoch publication, unreachable/decreasing epochs, unauthorized task |
| Cross-workgroup atomics | All three RMWs with acq_rel/seq_cst, release/acquire pairs, release sequences, failed acquire CAS | Relaxed-only or one-sided handoff, failed publishing CAS, overwritten publication, unrelated atomic |
| 104-CU residency | Within-capacity handoff, safe oversubscription, 208 CTAs at two CTAs/CU | Resident-to-nonresident counter/link dependency, cooperative oversubscription |

Canonical builders are `fused_lds_fixture`, `persistent_fixture`, and
`atomic_reduction_fixture`; named bug variants produce deterministic rejection
fixtures. Tests also cover diagnostics, invalid contracts, capacity boundaries,
and repeatable replay without input mutation.

## Limits

This verifies supplied finite programs under one deterministic replay, not all
HIP executions. Addresses/alias classes, active thread counts, barrier site
identities and dynamic generations, device memory scope, link declarations, and
capacity must reflect the kernel. Missing CTAs have empty programs; missing
lanes cannot participate in barriers. Atomic values/counters are modeled, not
payload arithmetic. Spin loops must be expressed as poll events. The initial
CTA-index residency rule is deliberately conservative, not a hardware scheduler
simulation. No compiler lowering, disassembly, numeric correctness, arbitrary
C++ memory-model proof, or on-device synchronization claim follows from PASS.

Next: owning session may use these fixtures as the offline synchronization gate
for future fused/persistent HIP decode contracts.
