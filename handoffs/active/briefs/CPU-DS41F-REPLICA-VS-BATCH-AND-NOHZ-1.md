---
schema: epyc.brief.v1
id: CPU-DS41F-REPLICA-VS-BATCH-AND-NOHZ-1
box_text_sha: t:a490d82cc343f3c8
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-root:handoffs/active/cpu-decode-roofline-program.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0k.md
approach: '1) Run matched 2-concurrent and 4-concurrent request workloads on Nodes 2+3 (48T max total, strictly cooling-safe)
  comparing single-instance batched slots against independent NUMA-pinned 2x24T DS41F replicas, logging active expert union
  and aggregate tok/s. 2) Sample /proc/interrupts timer IRQ rate and Zen 5 effective boost frequencies with C6 enabled versus
  restricted (read-only audit + kernel boot-arg assessment for nohz_full without mutating host boot params unsafely). 3) Measure
  warm 16K/40K prompt hydration latency using llama-server --cache-ram across repeated turns.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_cpu_ds41f_replica_batch_nohz.py
new_tests:
- tests/test_cpu_ds41f_replica_batch_nohz.py
non_goals:
- Do not run 96T full-box benchmarks or reboot/mutate host GRUB boot parameters without explicit operator sign-off.
tier: terra
grounded:
  at: '2026-12-25'
  blobs:
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: cfe77f82b0d502b6ebd2feb0845a79e0a0546e00
    epyc-root:research/deep-dives/intake-20261225-dec25/w0k.md: bebd1b23c43ee17b33bfc2d3a38e1d1f31217fe5
---
