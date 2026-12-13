# VERIFY-QUERY-ROT-HOIST-AUDIT-1 — code-truth audit (D04-A4)

- Date: 2026-12-13 · Method: read-only grep/read, zero GPU, zero servers
- Kernel tree: `/mnt/raid0/llm/llama.cpp` @ `production-consolidated-v13.1` = `b50185a545b9a21511a828424ae4be5f69121d56` (worktree: only untracked `.gitnexusignore`, `coordination/`, `tools/math-tools/`; no tracked mods)
- Trigger: d04 claim #12 (intake-3990, UltraQuant ROCm blog): hoisting query Walsh-Hadamard rotation out of per-partition split-KV work saved ~13% verify (434→390 µs, b6, 98k ctx).

## Verdict: **DROP** — already hoisted in v13.1; no split-KV kernel rotates Q (or V) per partition.

## Evidence (v13.1 @ b50185a54)

1. **Q rotation is a graph-level op, once, before FA.**
   - `src/llama-graph.cpp:3613-3615` — `if (inp->self_k_rot) { q_cur = llama_mul_mat_hadamard(q_cur, self_k_rot); k_cur = ... }`, then `build_attn_mha(q, k, v, ...)` at `:3671`. Same pattern at `:4058`, `:4144`; draft at `src/models/dflash-dspark41.cpp:204-205, 319-321, 354-355`.
   - `src/llama-impl.h:57-74` — `llama_mul_mat_hadamard` = reshape → `ggml_mul_mat(rot, ·)` tagged `GGML_HINT_SRC0_IS_HADAMARD` → reshape. A separate graph node, independent of FA split count.
   - Dispatch: `ggml/src/ggml-cuda/ggml-cuda.cu:2418-2420` routes the hint to `ggml_cuda_op_fwht` (`fwht.cu:6,61-96`, O(d log d) butterfly, once per (token, head) row). K-side additionally fused into RMS_NORM+MUL+ROPE+FWHT+SET_ROWS (`ggml-cuda.cu:6098-6125`, `:6261-6303`).
2. **FA kernels contain no rotation code.** `grep -i 'hadamard|fwht|rot'` hits zero rotation logic in `fattn-tile.cuh`, `fattn-mma-f16.cuh`, `fattn-mma-{q8,f16q8,q4}-cdna.cu`, `fattn-vec.cuh` (only a comment "rot" substring, `:1169`), `fattn-common.cuh` (only "wrote", `:1221-1223`), `fattn-asm-gfx90a.cu` (`:1147` comment). The per-split verify kernels `gv_fattn_kernel` (`fattn-gqa-verify.cu:329`), `gv_fattn_minmax_kernel` (`:954`), `gv7_kernel`/`gv7_mt_kernel`/`gv7_rows_kernel`/`gv7_rows_mt_kernel` (`:1752, 2183, 2516, 2691`) consume already-rotated Q.
3. **The only in-FA transform is the inverse V-rotation, and it runs post-merge, once.** Opt-in `GGML_HIP_GV_FWHT64_FUSE=1` (`ggml-cuda.cu:6450-6471`) fuses the output `llama_mul_mat_hadamard(cur, self_v_rot)` (`llama-graph.cpp:3678-3679`) into `gv_merge_fwht64_kernel` (`fattn-gqa-verify.cu:877-916`) / `gv7_merge_fwht64_kernel` (`:3031-3121`): the loop over `n_splits` does only LSE-reduce; `gv_fwht64_wave_f32` (`:867`) is applied once to `acc/L` after the reduction (`:914`, `:3121`). Grid is `(R, n_head_kv, n_vseq)` (`:3420`, `:3586`) — no split dimension. Wiring: `fattn.cu:2001-2008`.

## Why UQ's 13% does not transfer
UQ's ROCm path rotated Q inside each split-KV partition (cost × n_splits). v13.1 already has the hoisted form: Q FWHT is a standalone node (and K FWHT is fused into the KV write), and the V inverse is either a standalone node or fused once into the merge epilogue. No S1 patch spec; estimated speedup from hoisting = 0.

## Residual (not this box)
Remaining rotation cost is the standalone Q FWHT launch per layer (~µs-scale, cf. `ggml-cuda.cu:6262` 4.79 µs fused vs 9.16 µs unfused for K). Folding Q-FWHT into the Q RMS_NORM+ROPE chain is a launch-count micro-lever, not a per-split redundancy; only worth a box if a verify trace shows it >1% of verify time.
