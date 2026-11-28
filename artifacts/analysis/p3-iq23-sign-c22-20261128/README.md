# IQ2 and IQ3 sign decode on C22

**Close IQ23-SWAR-COVERAGE with an arithmetic pass and no serving port nomination.** The draft HIP change matches C22 across all five positive IQ2/IQ3 codebooks. Five exact C22 MI210 request windows exposed zero applicable dispatches. Flash-Next uses IQ3_S in its CPU MoE graph, where C22 applies signs with AVX-512 masked byte subtraction on the Q8 activation operand. Historical Bolt has material IQ2_XXS exposure and supplies a positive control for the trace classification. [Result and source pins](IQ23-SWAR-COVERAGE.json) · [Upstream draft PR](https://github.com/ggml-org/llama.cpp/pull/33207)

## Exhaustive sign comparison

The incumbent is C22 `b1e1864cb6e9f8a012b0be422e6c72ab477ded62`, with the same tree as C22 store source `ce6fcbbde1ee58f165283fbfe74910f47bb2efba`. The CPU oracle runs the original parity, HIP byte compare and signed-saturating subtract helpers, plus the candidate helpers from immutable upstream `a3d75cb79f56a4325be4758cfc179031a6c164b6`. An independent scalar reference counts the seven encoded signs and computes each signed lane with wide integer multiplication and a clamp. The proof includes both MMVQ and MMQ sign masks, all 256 raw parity inputs against the original parity table, and all legal sign and grid selections. IQ2 entries supply both four-byte words. IQ3 selects the two words independently, so the enumeration includes their Cartesian product. [Oracle implementation](sign-oracle.cc) · [Pinned upstream HIP source](https://raw.githubusercontent.com/JVCSampaio/llama.cpp/a3d75cb79f56a4325be4758cfc179031a6c164b6/ggml/src/ggml-cuda/vendors/hip.h)

| Format | Bytes in C22 grid | Canonical vectors | Vectors including caller overlap | Mismatches |
| --- | ---: | ---: | ---: | ---: |
| IQ2_XXS | 8–43 | 32,768 | 65,536 | 0 |
| IQ2_XS | 8–43 | 65,536 | 65,536 | 0 |
| IQ2_S | 8–43 | 262,144 | 262,144 | 0 |
| IQ3_XXS | 4–62 | 8,388,608 | 16,777,216 | 0 |
| IQ3_S | 1–15 | 67,108,864 | 67,108,864 | 0 |
| **Total** | | **75,857,920** | **84,279,296** | **0** |

The caller-overlap cases cover the eighth bit left by shifting the packed XXS sign fields before the parity helper corrects it. The undefined-behavior-sanitized replay produced the same result bytes. The run also passed 1,548,384 synthetic cases spanning every adjacent pair of positive magnitudes, all 16 sign masks, each byte boundary and two surrounding fillers. Per byte, adding 127 to a selected single sign bit stays within 255. The derived mask subtracts within the byte. The final negation adds one to the complemented positive byte and also stays within 255. These bounds rule out cross-byte carry or borrow on the five grids.

All 1,024 excluded-byte cases are retained. Negating a zero byte takes 255 + 1 and can contaminate the next lane. For example, input word `01010100` with the low lane selected becomes `01010200` under SWAR and `01010100` under C22. Selecting `-128` yields `-128` under SWAR and `127` under C22 signed saturation. The two methods differed in 192 of 512 zero-byte cases and 256 of 512 minimum-byte cases. The five real grids contain neither value. IQ4 uses a signed grid and IQ1 uses separate grid and delta logic. [Raw oracle results and exclusions](arith.tsv.gz)

## Serving exposure

| Exact C22 MI210 panel | Request windows | GPU dispatches | Eligible IQ2/IQ3 dispatches |
| --- | ---: | ---: | ---: |
| 27B Q8_0 target and DFlash2 drafter | 3 | 135,001 | 0 |
| A3B Q8_0 target with self-MTP | 2 | 90,777 | 0 |
| **Total** | **5** | **225,778** | **0** |

The GPU census used the precise API windows and the associated residency evidence from P2, including discovery, holdout and plain override. None of the profiled rows crossed a request boundary. The complete two profiler files contain 238,839 dispatches and also have zero eligible rows. The tensor directories independently exclude all five target types from those models. The VL30B Q4_K_M CPU text artifact and its F16 projector sibling also contain zero IQ2/IQ3 tensors. The projector has no captured execution here. [Exact C22 run custody](../p2-p5-c22-dispatch-20261128/README.md) · [Full model tensor directory](tensor-directory.tsv.gz)

The Flash-Next main GGUF has 94 IQ3_S tensors across its three shards, despite the UD-IQ4_XS filename, and no IQ1. All 94 are gate/up expert weights at shape `[2560,640,512]`. The draft contains zero IQ2/IQ3 tensors. Seven retained CPU profiler records identify the 94 main weights with `MUL_MAT_ID` nodes. In the C21 served-layout MTP profiles at 1K and 32K, the slots have 8,376 and 15,736 recorded evaluations and 3.399 and 36.927 ms of summed node-slot wall time per accumulated graph. The profiler records dtype and dimensions from the first accumulated graph and accumulates timings by index across the graph mix. These timings include whole-node compute and barriers, and leave the exact C22 CPU sign cost unknown. C22 x86 signs the Q8 input with a native AVX-512 masked byte subtract and feeds it to unsigned-grid VNNI. Applying the upstream HIP helper to the unsigned grid would change that operand contract. [Retained dispatch and CPU profile joins](trace-census.json.gz) · [Model headers and type counts](tensor-inventory.json.gz)

Historical Bolt C3 `dcc853b5559b` uses IQ2_XXS in 160 stored expert/shared-expert tensors. The accepted pass-B fingerprint recovered 94 complete steady decode graphs. The two width-one MMVQ specializations account for 15,040 eligible launches and 664.877327 ms of summed duration, or 7.073163 ms per steady graph and 34.481419% of summed kernel duration. The complete historical trace also contains 320 MMQ and 400 MMVQ-MoE launches. Its 320 stream-K fixup launches only combine partial results. Raw launch geometry is retained. Logical weight dimensions and tensor names cannot be bound to individual Bolt launches from that trace. The separate Bolt + LiLiCorr raw path was absent, so its type-specific timing remains unknown. [Accepted Bolt graph boundaries](../../../docs/reference/autokernel/nemo-gpu-prof-reseg-20261031/README.md) · [Retained dispatch replay](trace-census.json.gz)

## gfx90a instruction evidence

The ROCm 6.2 offline comparison compiled an artificial kernel that applies each method to the same two input words. For parity encoding, the static vector arithmetic count fell from 70 to 20, with one population count in both versions. For explicit signs, it fell from 64 to 16. Both pairs used three vector memory instructions, with VGPR count falling from 15 to 9 and no spills. The ten historical Bolt kernel symbols joined to the hash-verified C3 library. Its two steady IQ2_XXS symbols use 63 and 78 VGPRs and zero private bytes or compiler-reported spills. Whole-symbol instruction counts and exact code-object hashes are retained. Dynamic instruction counts, candidate whole-kernel resource effects and timing are unknown. [Offline assembly](sign-probe.s.gz) · [Static ISA census](isa-census.json.gz)

## Replay

The host oracle and offline compiler ran at nice 19 on cores 24–27, within q1 grant `build-codex-p3-iq23-sign-c22-20261128T201114Z-bb3c48`. The replay reads only GGUF metadata and tensor directories, saved profiler records, and installed source/binary artifacts. GitNexus reported a stale index, then storage-v41 versus CLI-v40 incompatibility. The source call-path check used the immutable Git objects. It covers the five MMVQ type registrations and the five MMQ tile loaders.

```bash
bash replay.sh /mnt/raid0/llm/tmp/p3-iq23-sign-c22-20261128 24-27
nice -n 19 taskset -c 24-27 python3 -B make-result.py /mnt/raid0/llm/tmp/p3-iq23-sign-c22-20261128 .
```

Next: quantization owner files the bounded screen and retains the historical Bolt geometry as the positive control.
