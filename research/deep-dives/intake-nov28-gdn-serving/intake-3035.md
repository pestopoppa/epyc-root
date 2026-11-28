# graph: read recurrent states in place instead of copying (#28841)

intake-3035#record · Sweep 1. [Primary source](https://github.com/ggml-org/llama.cpp/pull/30139)

## Evidence

Merged as 7b74cb92. Direct cache-row views remove an identity gather when row ownership and snapshot layout permit it. The RTX 5090 single-stream results for 27B and A3B were 1.019× and 1.029×; the 27B 32-sequence panel rose from 704.39 to 818.40 tok/s. Reported 209 and 108 μs/token are attributed copy costs, not promised wall-time savings.

- The in-place branch avoids moving the main recurrent rows. [build_rs move count](https://raw.githubusercontent.com/luciusacarr/llama.cpp/d33c0e10b24e849252b15637faf180ed4e3a065a/src/llama-graph.cpp)
- The 32-sequence 27B panel reports a 1.162× throughput ratio. [parallel sequence throughput table](https://github.com/ggml-org/llama.cpp/pull/30139)

## Applicability and uncertainty

History of the change documents cache-clear graph reuse and recurrent read/write ordering defects in simpler versions. Preserve rollback and nonidentity gathers, dtype conversions and RWKV ordering. This is distinct from the C22 write-side snapshot shortcut. Both CPU and HIP can save copy bytes when the fast predicate actually selects. A separate RTX PRO 6000 reader reported about +1% single-stream and +2.7% at four sequences; concurrency and graph shape differ from the 32-stream table.

Both backends can elide the bytes of an identity gather through an alias with the required lifetime and dtype. For CPU place state on the same NUMA node and time reads/writes separately. For HIP retain graph capture/replay and alias-hazard controls.

Read extent — Complete upstream PR, changed graph, recurrent memory, regression test and backend hunks; discussion reviewed. No local timing.

## Derived actionables

**P1 · KPF-STATE-COPY-CENSUS**. Extend the existing census with an eligibility column for the upstream read-side cache-row view; annotate each retained CPU/HIP dispatch with gather bytes, time, dtype and alias/ownership exclusions.

C22 invokes the main gather. Its write-side snapshot optimization answers a different question. The existing census already owns rollback, slot reuse and phase transitions. Freeze the 27B/A3B request traces, graph and store hashes. Split by request, retain a later window and report eligible/total, missing/inconclusive and bytes/time per forward. Baseline is the actual C22 gather. Keep full preallocation, reset/zeroing, nonidentity, extra state, custom/BF16 conversion, rollback snapshots and packed replay inputs separate. For a surviving candidate compare recurrent/conv and output hashes after reset, reuse, replay and rollback, plus non-fused chunk ordering and real wall time. Stop if eligible cost cannot clear the existing serving noise floor.

Owner and inspected implementation — [kv-cache-program](../../../handoffs/active/kv-cache-program.md). llama.cpp b1e1864cb src/llama-graph.cpp::build_rs, src/models/delta-net-base.cpp; root handoff KPF-STATE-COPY-CENSUS.

## Sources surfaced

Implementation and tests reviewed within the primary source. No further independent source was selected.
