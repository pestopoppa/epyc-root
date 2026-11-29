# Exact F16 stage proposal only

Source inspection identifies a guarded, default-off early wide-MULMAT path for full registered I8PC weights. It would write actual pooled F16 data and use a temporary descriptor only inside the existing F16 BLAS leaf, preserving the source-grounded TN/F16 inputs/F32 output and compute contract. Dtype-sensitive normal routers, views, GET_ROWS, CPY, split and unsupported stream/capture paths retain their incumbent fallback. Actual device F16 byte equality, allocation lifetime and selected Tensile kernel remain unverified.

The proposal specifies actual-packer→old-unpack+H20 versus new bitwise tests and negative guards. No implementation, software/device test, native timing, publication or production change occurred. The stage proxy alone is6.43% atP1024; only measured nonoverlapping GEMM plus stage savings could justify a20% portfolio. Manual impact remains UNKNOWN.

Next: root decides whether measured GEMM results justify the isolated default-off implementation and device oracle.
