# GPU prefill exposure and source preparation

The bounded retained-event audit reconciles all368/736 staging-to-GEMM joins. P1024 joined BLAS has706.039ms exclusive time; FFN down plus gate/up has454.781ms. Both FFN shapes require about1.415× local speed with the unmeasured83.725ms fused-stage proxy, or1.913× from GEMM alone. Gate/up alone misses even the ideal matrix floor. A boundedN512-down solution screen after QKV baseline parity is the next falsifier, not a20% qualification.

The exact C22 N2048 down override is preserved. The private client compiles with strict warnings, GPU-fenced help/host tests and ten controller fixtures pass; actual GPU query/workspace/selected kernels and timing remain untested. The caught runtime-teardown fence failure and repair are retained. No model, publisher, booking or native GPU run occurred. All raw source/audit/host checks are losslessly archived, with original hashes in MEMBERS.json.gz. Current source is a proposal until owner review and sealed publication.

Next: kernel owner reviews the bounded solution screen and qualifying exposure before a dedicated MI210 window.
