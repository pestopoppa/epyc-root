# D03 — AITER LDS XOR swizzle and HIP correctness/fusion PRs

Lane HEAD: `88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262` (verified unchanged). Frozen champion: `fdfabc802`; all champion code inspected through `git show`, without editing/building in that tree. Date: 2026-12-09.

**Pre-v12 decision: NO — do not squeeze the AITER swizzle into the frozen v12 candidate.** Wave39 already incorporates the large coalescing/padding improvement in `48ed21a46`, but it is **not entirely bank-conflict-free**. Residual two-way transpose loads and scalar gathers are real optimization candidates. This audit supports a small, isolated post-boundary smoke, not an unmeasured promotion change. No source establishes an exact MI210 microseconds/call saving.

Scope: all four supplied extracted texts and complete patches/diffs read. The actual W39, W31C, W32O, fuse dispatcher, GDN kernel/planner, IQ dot consumers, backend tests, signed-Q8 consumers and relevant CMake paths were inspected at the frozen revision. No handoff/index update, GPU run, production edit, commit or push occurred. External material was treated as data. This packet proposes actionables; it does not file or execute them.

## Per-claim audit

Indices below match `key_claims` / `claim_anchors` in [d03.json](/mnt/raid0/llm/tmp/dive-20261209/wave1/d03.json). Exact source substrings were checked mechanically; local-code conclusions are separate dive corrections, not invented source quotes.

| Entry / claim | Primary evidence | Finding against fdfabc802 | Status |
|---|---|---|---|
| 3765 / 0: GF(2) XOR | AITER patch, `mhc_kernels.cu`, added lines 2857–2874 | Both masks are involutions over **16-byte chunks**, not sixteen chunks; row128 has eight chunks, row64 four | Verified |
| 3765 / 1: enable guard | Same patch `use_lds_swz` | wave64, two-byte type, K=32/64, no residual shuffle/direct decode, not gfx1250; **not a CDNA3-only whitelist** | Verified; overturn Stage-1 MI210 exclusion |
| 3765 / 2: producers, consumers, stalls | X/residual async-load and LDS read hunks; added comments | Source reports CDNA3 56/24 and CDNA4 12/4 stalls becoming zero; no MI210 timing/counter protocol | Mechanism verified; numbers attributed only |
| 3759 / 0: half-wave prologue | Full #34076 diff; pinned merged `98c7da3` .cu/.cuh | `lane%32`, `warp_reduce_sum<32>`, device/host guards removed; our generic GDN has no equivalent upstream prologue interface | Verified; partial local overlap |
| 3759 / 1: merge | Supplied PR snapshot, merge `98c7da3` | Snapshot reports Dec 8 merge and 19/21 checks; no timing claim | Verified as snapshot |
| 3763 / 0: lost IQ fractions | #34170 four arithmetic hunks | Local `9f1f83d38` already fixes all four formats | Verified; integrated |
| 3763 / 1: exact integer numerator | Full diff and source bound | Same rational arithmetic locally; local grouped-G4 IQ2_XXS fix adds coverage | Verified; equivalent math, broader coverage |
| 3763 / 2: exact regression | Full test class and registration diff | `MUL_MAT_IQ_EXACT` absent; newer precision setter needs API adaptation | Verified; test-port opportunity |
| 3763 / 3: platform evidence | Supplied PR test narrative | CUDA-tested, HIP/MUSA untested by author; author numbers are not our MI210 evidence | Verified with scope qualification |
| 3764 / 0: unsigned-char defect | Full #33585 diff and signed-code rationale | Installed x86-64/gfx90a compiler defaults are signed; portability defect remains in local source | Verified; no current MI210 failure reproduced |
| 3764 / 1: int8/aligned I/O | convert/quantize hunks plus local consumers | Local extra `fattn-common.cuh` converter and correction sums must be included in any port | Verified; upstream diff is not full local coverage |
| 3764 / 2: gfx1100/riscv64 tests | Supplied body and targeted matrix | 10/15 baseline vs 15/15 initial patch; follow-up five cases; cannot transfer those failure rates to MI210 | Reported, not reproduced |

## AITER exact swizzle and bank math

Let `r` be row, `c` a BF16/FP16 element column, `j=floor(c/8)` the 16-byte chunk and `d=floor((c%8)/2)` its dword within the chunk. The patch is exactly:

```text
128-byte row (tile_k=64): a(r)=(r&7) XOR ((r>>3)&1)
                         c' = c XOR (8*a(r)); j'=j XOR a(r)
 64-byte row (tile_k=32): b(r)=(r>>1)&3
                         c' = c XOR (8*b(r)); j'=j XOR b(r)
```

The row does not change, so applying either transform twice cancels its mask: `S_r(S_r(c))=c XOR m(r) XOR m(r)=c`. Over GF(2), the 128-byte mask bits are `(r0 XOR r3,r1,r2)`; the 64-byte mask is `(r1,r2)`. The low three element-column bits never change; each 16-byte vector remains intact and aligned.

For **MI210's 32 banks of four bytes**, bank `B=(byte_address/4)%32`. Relative to a common aligned base:

```text
128B: B = 4*(j XOR a(r)) + d                  (mod 32)
 64B: B = 16*(r&1) + 4*(j XOR b(r)) + d       (mod 32)
```

For r=0..15, `a=[0,1,2,3,4,5,6,7,1,0,3,2,5,4,7,6]`; `b=[0,0,1,1,2,2,3,3,0,0,1,1,2,2,3,3]`. A fixed chunk in an unswizzled 128-byte row aliases one four-bank group across rows; XOR distributes it across eight groups. At 64 bytes the row-parity bit plus the two mask bits cover all eight groups. Which simultaneous lanes become conflict-free still depends on the instruction phases and lane→row map. CDNA4 has 64 banks: the patch's CDNA4 stall counts cannot be proved using the MI210 32-bank equations.

The producer keeps its ordinary LDS slot but permutes the **global** chunk it loads; the consumer permutes its LDS column. Both paths must agree. Copying only the read XOR corrupts values. Patch guards also require `!res_shuf && !decode_direct_store`. AITER's 64/128-byte two-byte-element rows are not W39's packed-Q8 scale/quant layout or FP32 activation staging; a direct formula transplant is incorrect.

Hardware sources: [MI200/CDNA2 ISA chapter 11](https://www.amd.com/content/dam/amd/en/documents/instinct-tech-docs/instruction-set-architectures/instinct-mi200-cdna2-instruction-set-architecture.pdf), [AMD CK phase tables](https://rocm.docs.amd.com/projects/composable_kernel/en/develop/conceptual/ck_tile/hardware/lds_bank_conflicts.html), [HIP bank organization and broadcasts](https://rocm.docs.amd.com/projects/HIP/en/docs-7.2.0/understand/hardware_implementation.html). The ISA describes waterfall dispatch and serialized conflicting accesses. Bank collision degree is not itself a measured stall-counter value.

## Exact W39 address audit

Source: `fdfabc802:ggml/src/ggml-cuda/qwen4-hc-mfma-w39.cuh`. Write `l=16k+t`, `t=l&15`, `k=l>>4`; all following addresses are **dword indices**, with common base terms removed where they merely rotate banks. Distinct addresses in one bank conflict; repeated reads of the same address are broadcasts.

The source allocates `st.b[16*17]` as uint4: 272 bytes per row and 4,352 bytes per wave. It also pads up activations to `los[MT][65]` float4s. Thus `48ed21a46` already removes the former large power-of-two column alias. The source comment's proof using eight **adjacent** lanes does not prove the actual `ds_read_b128` access conflict-free.

AMD CK's eight read phases are `{0..3,20..23}`, `{4..7,16..19}`, `{8..11,28..31}`, `{12..15,24..27}`, and those four groups +32. `ds_write_b128` uses contiguous eight-lane phases. The enumerator counts distinct **word addresses per bank**, deduplicating broadcasts; it does not count all 64 lanes as one conflict group.

| W39 access (down/up/cdown) | Exact word address, component c | Bank consequence |
|---|---|---|
| BF16 stage write, each g | `4*((4g+k)*17+t)+c`, c=0..3 | Contiguous eight lanes cover all 32 banks once: degree 1 |
| BF16 stage read, each m | `4*(17t+4k+m)+c` | Bank `4*(t+4k+m)+c mod32`; **degree 2 in every documented b128 read phase** |
| Q8 stage writes | `4*(64j+l)+c` | Degree 1 for full phases and final 16-lane tail |
| Q8 stage reads, word h=0..16 | `68t+17k+h` | Bank `4t+17k+h mod32`; **degree 2** for each scalar subread, under both 16-lane waterfall slices and 32-lane service grouping |
| Activation transpose write | `4*(token*LD+owner_k*NQ+owner_q%NQ)+c`; active `owner_q/NQ==round` | Degree 1 in active contiguous-eight write groups, for both weight owner maps |
| Activation transpose read | `4*(t*LD+k*NQ+m)+c`, `NQ=64/MT`, `LD=4NQ+1` | MT4: active t<4, degree 1; MT8: active t<8, degree 1; **MT16: degree 2** |
| `sm.acc[w][l]` vector write | `1024w+4l+c` | Degree 1, contiguous vector writes |
| Down/cdown partial gather | `1024i+4l+w`, i=0..7, active w<4 | Bank `(4l+w)%32`: **4 distinct addresses/bank in each 32-lane half**, or 2 in each 16-lane waterfall slice |
| `ssq[token][wave]` write | `8l+w`, active l<MT | MT4 degree 1, MT8 degree 2, MT16 degree 4 within its active scalar phase |
| RMS at fixed rg | `8rg+4h+c`, h=0,1 | All lanes read identical vectors: broadcasts, degree 1 |
| RMS during partial gather | `8*(4k+w)+4h+c` | Adjacent k groups differ by 32 words; **two distinct same-bank vectors** in each active paired b128 phase; masks remove the collision when only one k is live |
| Up `los` scalar writes | `260token+k0` | Consecutive scalar words, degree 1 |
| Up `los` vector read | `4*(65*(t&(MT-1))+quad(k,q))+c` | MT8/16 degree 1; **MT4 degree 2** because repeated token rows have different k chunks |
| Up `gl` vector write | `4*(w*MT*4+l)+c`, active k<MT/4 | Degree 1 |
| Up final mean gather, stream s | `16*MT*((el>>4)*4+s)+64*(token>>2)+4*(el&15)+(token&3)` | MT multiple of 4 makes first two terms 0 mod32. Four distinct addresses/bank per 32-lane half, or two per 16-lane slice. Distinct stream/column values are **not broadcasts** |

For the BF16 transpose, phase `{0..3,20..23}` has `(t,k)=(0..3,0)` and `(4..7,1)`. With m=0, the bank-group bases in both subsets are `[0,4,8,12]`: two different row addresses per touched bank. A contiguous-eight calculation would incorrectly predict `[0,4,8,12,16,20,24,28]` and declare it clean. This is the concrete residual hidden by the source comment.

For Q8 scalar reads, lane t and t+8 with the same k differ by 544 words, a multiple of 32; lane-group k+1 shifts the bank residue by 17 and fills a different modulo-four class. Hence two-way alias, not a 16/32-way column conflict. Four-byte alignment is intentional: W39's `u4_a4` cannot be assumed to lower to `ds_read_b128`.

For down partials, lanes 0,8,16,24 read indices 0,32,64,96 plus the same component w. They are four different words in one bank. For up mean, el=0,8,16,24 likewise has four different addresses despite repeating low column bits. Padding the weight stage alone cannot repair either gather.

The cdown specialization is `q4w39_down_role<WT,true,...>`: combine res/bo/inj is built in registers and written globally; it uses the **same LDS addresses** as plain down. There is no separate W39 cdown tile with an AITER-style residual LDS buffer.

### ISA witness and limits

A standalone address probe copied the frozen indexing expressions into four small HIP kernels and compiled device-only for gfx90a with installed ROCm 6.2 / AMD clang 18, `-O3 -S`. It produced:

- BF16 stage: `ds_write_b128`, `ds_read_b128`.
- Q8 stage: `ds_write_b128`, scalar `ds_read_b32` plus `ds_read2_b32`; the four-byte-aligned read is not a b128 transaction.
- Acc gather: four `ds_read2st64_b32` instructions for the eight scalar words.
- Gl gather: two `ds_read2st64_b32` instructions for the four scalar words.

Evidence: [probe source](/mnt/raid0/llm/tmp/dive-20261209/wave1/d03-audit/w39-address-probe.hip), [assembly](/mnt/raid0/llm/tmp/dive-20261209/wave1/d03-audit/w39-address-probe.s), [enumerated phase degrees](/mnt/raid0/llm/tmp/dive-20261209/wave1/d03-audit/bank-math.json), [receipt](/mnt/raid0/llm/tmp/dive-20261209/wave1/d03-audit/audit-receipt.json). These are **address-expression ISA witnesses, not the champion binary's full disassembly**. A compiler can combine/reorder accesses in the complete kernel; actual full-kernel ISA and concurrent counters are the first gate of D03-A1. The bank tables state their phase model explicitly; no unmeasured replay count is presented as an MI210 observation.

An adapted packed BF16 candidate can use 16 chunks/row with physical chunk `logical_chunk XOR (row&3)`. For the read above the bank group becomes `(4k XOR (t&3))`, so the two four-lane subsets hit groups 0..3 and 4..7; the row-major writer also remains clean. This differs from blindly copying AITER's mask. It is an algebraically checked candidate, not an implemented or validated replacement. Scalar acc/gl layouts require their own component/column permutation or component-major layout.

### Other hot HC LDS paths

Source: frozen `qwen4-hc-batch-w31c.cuh` and `qwen4-hc-fuse.cu`.

| Path | Actual local access | Result in same phase model |
|---|---|---|
| W31C down gamma | float4 index `j*256+2*l+(k>>1)*128+(k&1)` | Word bank `8*l+constant+c`; degree 2 for a vector read phase; scalarized component reads have their own narrower-phase degree |
| W31C/W32O up `los` | float4 indices `2*(l&31)` and `2*(l&31)+1`, fixed token | Word stride 8; degree 2 under b128 phases, despite unpadded power-of-two row. Row padding alone cannot change a within-row stride |
| W31C/W32O up `xs` final mean | scalar `[token][16*s+el]`, el=0..15, token changes every 16 threads | Each 32-lane half has two different token rows in the same 16 banks: degree 2; 16-lane waterfall slices are clean |
| W32O combined down `x` | float4 `[token&1][chunk][k][l]` | Contiguous lane vector reads/writes; degree 1. Power-of-two row stride is harmless because lanes do not traverse rows |
| Base fuse up, R=256 | `los[token][2*kg]`, kg=l&31 | Same vector stride-8 degree-2 issue as W31C; no AITER row mask can fix it without changing per-lane column layout |
| Base fuse down ssq | wave leader stores; each wave reads one fixed chunk sum per loop iteration | Broadcasts rather than a column-transpose hotspot; do not swizzle merely because an array dimension is a power of two |

W39's real default is **mode 2**, read from `q4hc_env_int(...,2)` at W31C line 711; nearby header comments still say default 0. T=2..16, E=2048, H=4, R=256, Rout=256/260, matched BF16 or Q8_0 and CDNA2/wave64 use its launch pair. T=1 uses the existing fuse/mix8 family; other types/shapes retain fallbacks. T=17..32 can be sliced; count actual launches rather than assuming one pair for every model step.

### Time ceiling: what can and cannot be calculated

The operator's 4.35→2.39 ms/step is corroborated by the `48ed21a46` commit subject, which also reports 8× less LDS conflict. That record gives no per-kernel event trace, shape manifest, call denominator, clock sample, counter attribution or error bars in this packet. It cannot support an **exact remaining µs/call or ms/step wall-time ceiling**. Neither zero stalls in another architecture's AITER kernel nor an integer conflict degree supplies those missing facts.

A useful **conditional bank-service budget**, not a latency measurement or guaranteed end-to-end bound, can still size the candidate. At an **assumed** 1.7 GHz, 1 cycle = 0.588235 ns. One W39 block has eight waves and normally one resident block/CU: down LDS=43,520 B; up LDS=`34,816+1,552*MT` = 41,024 / 47,232 / 59,648 B for MT4/8/16. Removing the stage pad saves only 2,048 B/block, leaving all these variants above 32 KiB: **no second resident block follows merely from that saving**.

Count each scalar offset of read2 independently. Under a two-half-wave service model, removable phase-work cycles/block are:

```text
Q8 weight reads:  17 words * 2 phases * (2-1) * 8 waves = 272
BF16 reads:       8 vectors * 8 phases * (2-1) * 8 waves = 512
MT16 x transpose:16 vectors * 8 phases * (2-1) * 8 waves = 1024
Down acc gather:  8 words * 2 phases * (4-1) * 4 waves = 192
Up mean gather:   4 words * 2 phases * (4-1) * ceil(T/2) waves = 24*ceil(T/2)
MT4 up los:      16 vectors * 8 phases * (2-1) * 8 waves = 1024
```

Include down ssq stores (0/8/24 extra cycles at MT4/8/16) and partial-RMS reads (0/32/64 at T4/8/16). This produces the following **all-listed-conflicts-removable** service estimate; a stage-only XOR recovers only part of it:

| WT / T endpoint | Down or cdown µs/call | Up µs/call | Pair µs | Conditional 80 pairs/step, ms |
|---|---:|---:|---:|---:|
| Q8 / 4 | 0.273 | 0.791 | 1.064 | 0.0851 |
| BF16 / 4 | 0.414 | 0.932 | 1.346 | 0.1077 |
| Q8 / 8 | 0.296 | 0.216 | 0.513 | 0.0410 |
| BF16 / 8 | 0.438 | 0.358 | 0.795 | 0.0636 |
| Q8 / 16 | 0.927 | 0.273 | 1.200 | 0.0960 |
| BF16 / 16 | 1.068 | 0.414 | 1.482 | 0.1186 |

The ISA describes four waterfall dispatch cycles; using 16-lane scalar slices instead changes scalar conflict-service accounting. With the same b128 model the pair estimates become approximately 1.336/1.299 µs (Q8/BF16,T4), 0.776/0.739 µs (T8), and 1.445/1.407 µs (T16). These two explicit models bracket the service assumptions instead of fabricating exact replay latency. Scheduling overlap, address arithmetic, MFMA dependency chains, finite HBM bandwidth and incomplete kernel coverage can change realized savings, including erasing them. Actual clocks may differ from 1.7 GHz. The conditional 80-pair scenario is **not a discovered workload count**.

If the captured trace eventually has `N` pairs/step, use `sum(call_savings_us)/1000` for ms/step. If one assumes 80 pairs solely to normalize the supplied total, 2.39 ms means 29.875 µs/pair (14.9375 µs averaged over 160 role launches), not a measured per-role duration. The only unconditional bound supplied by that historical total is that eliminating the entire counted HC contribution cannot save more than its 2.39 ms/step; that is far looser than the conditional service budget.

**Squeeze-in verdict remains NO.** ISA witnesses and exact addresses expose useful residual work, but the prior large conflict/coalescing improvement is already present, padding removal does not change occupancy, and there is no matched gfx90a timing showing the new address work wins. D03-A1 provides a bounded experimental route after the freeze. This is not a hardware-inapplicability verdict.

## #34076: exact GDN overlap and uncovered cases

The frozen generic `gated_delta_net.cu` does **not** contain `gdn_rms_norm_scale`, the upstream `prologue` template parameter, `ggml_cuda_gated_delta_net_prologue_supported`, or a prologue/cache launch interface. Thus removing guards alone is not a valid local port.

Our `gdn_sublayer_cuda` already fuses conv state handling, DCONV=4 conv+SiLU, Q/K L2 norm, softplus gate, beta sigmoid, GDN, and gated output norm. The planner requires T=1..16, S_v=64/128, H_v divisible by H_k, a matched gate chain, conv input channel partition, suitable output norm/SiLU or supported sigmoid form, and buffer-lifetime safety. It rejects tree and replay. It supports retained-state snapshots beyond K=1, which #34076's prologue explicitly excludes. This is broader work per launch, but narrower graph coverage.

Pinned upstream merged `98c7da3` confirms:

- The prologue requires S_v=128, scalar/non-KDA gate, K<=1.
- For ordinary calls it returns supported only when its MMA path is not eligible.
- For replay it allows fusion only when `cache.in_dst[0]` exists, because the required input stores preserve the ubatch's tokens.
- Its norm is RMS of a 128-element row plus a scale; both half-waves redundantly evaluate the same row using lane modulo 32 and a 32-lane reduction.

Consequently **our sublayer does not cover everything #34076 enables**. A concrete gap is an eligible recurrent S_v=128, K=1 call at **T=17..63**, below the default chunked/MMA threshold but above our sublayer cap. Another is a suitable norm/gate prologue graph at T<=16 lacking DCONV=4 or the specific fused epilogue, or rejected by whole-chain consumer/lifetime guards. Supported upstream replay is a third gap. Calls still execute via existing unfused paths; the gap is launch/fusion efficiency, not incorrect GDN or unsupported models. No named newly accelerated local model is established without an observed graph.

KDA, S_v=64 and K>1 are **not** #34076 newly enabled cases. Nor should every T>=64 call be counted: upstream's own MMA eligibility gate excludes ordinary prologue use there when MMA is supported. A residual long-T shape failing MMA eligibility remains a possible prologue consumer and needs an explicit graph witness.

RMS-plus-scale and our L2 expression must not be conflated: `scale/sqrt(sum/128+eps_rms)` equals `1/sqrt(sum+eps_l2)` only with compatible scale/epsilon, e.g. scale=1/sqrt(128), eps_rms=eps_l2/128. D03-A2 must match the graph's actual parameters and summation order. A prologue fallback can coexist with our faster whole-sublayer path.

## #34170: equivalent arithmetic, stronger local coverage, missing test

Let signed integer dot numerator be s, odd subblock scale a, activation/weight scale product D. IQ2_XXS requires `D*(s*a)/8`; IQ3_XXS requires `D*(s*(2a+1))/4`. IQ2_XS and IQ2_S require `D*(s0*(2a0+1)+s1*(2a1+1))/8`. Integer truncation before conversion changes these values, especially negative fractions.

Upstream moves the factor into D; frozen local code converts the bounded numerator first, multiplies by 0.125 or 0.25, then multiplies by D. They are the **same rational expression**. The cited worst product 7,872,512 is below 2^24, so integer→float conversion is exact. Powers of two scale these finite terms exactly; ordinary finite half scales avoid FP32 range problems here. No intrinsic mathematical-accuracy superiority is claimed for a different parenthesization. Compiler contraction and later accumulation order must still be checked in real outputs.

`9f1f83d38` also corrected local `vec_dot_iq2_xxs_q8_1_grid_g4` in `mmvq.cu`, all count=1..4 activation accumulators. Upstream's four `vecdotq.cuh` hunks do not address that fork-specific consumer. Local grid wrappers and non-grid paths now share the corrected math. Therefore **already_integrated** is the kernel verdict; retain the broader local implementation.

The exact regression to port is the complete `test_mul_mat_iq_exact` class plus its registration loop:

| Field | Exact upstream fixture |
|---|---|
| Geometry | m=64, k=256, F32 activations, n=1/8/16; four IQ types = 12 cases |
| Weight bytes | All zero except half d=1 and: IQ2_XXS x[4]=1,x[9]=0x10; IQ2_XS x[6]=1,x[66]=0x10; IQ2_S x[4]=1,x[74]=0x10; IQ3_XXS x[6]=5,x[69]=0x10 |
| Activations | Every row b[0]=-127, b[16]=9; all others zero; activation quantization lossless |
| Accumulation / error | F32 accumulation; maximum absolute difference, tolerance exactly 0, both max_err overloads |
| Expected scalar results | IQ2_XXS -235.875; IQ2_XS and IQ2_S 18.125; IQ3_XXS 37.5 |
| Routes | n=1/8 MMVQ control and n=16 MMQ control; prove actual local routing |
| API adaptation | Replace newer `ggml_prec_set_acc(t,GGML_PREC_F32)` with frozen `ggml_mul_mat_set_prec(t,GGML_PREC_F32)` |

The test is absent in frozen `tests/test-backend-ops.cpp`. Register outside overly narrow quant-selection guards as appropriate to the local suite, and add an exact grouped-G4/MUL_MAT_ID fixture so the broader consumer has a guard too. The upstream max-absolute-error override is essential: a relative error metric can conceal tiny fractional losses. Author-reported 4/12→12/12 and CUDA performance gains are not MI210 measurements. The PPL confidence interval spans zero, so it is not evidence of improved model quality.

## #33585: current signedness and remaining cleanup

No `-fsigned-char` or `-funsigned-char` appears in the frozen root, ggml, HIP or CUDA CMake paths inspected. The installed ROCm 6.2 toolchain's **default** x86-64 host-only and gfx90a device-only builds pass assertions that plain char, `char2.x` and `char4.x` are signed, without `-fsigned-char`. Thus signedness is currently furnished by the target/compiler defaults, not by an explicit CMake protection. These probes are not a recovered champion compile command; an injected build flag would need its own manifest check.

Remaining frozen consumers:

- `convert.cu:88`: `char2` Q8_0-to-half pair; port the aligned signed int8 pair / `ggml_cuda_memcpy_1<2>` semantics.
- `fattn-common.cuh:941`: a second Q8_0 pair converter outside the supplied PR's changed files. Include it in the local cleanup.
- `quantize.cu:718`: `char4 q` in regular MMQ, packed write at 752–753, and **DS4 exact integer qsum** at 729–735. Q8 byte bit patterns alone are not sufficient: promoting an unsigned component representing -1 produces 255 and corrupts the correction sum.
- `quantize.cu:320`: local `char4 q4` with int8 casts in assignments, but ds_mode=2 promotes q4 components to int at 327. Casting before assignment to an unsigned component does not preserve signed promotion later. Use explicit signed components end to end.
- `mmq.cuh:78–79`: Q2_K uses D2S6, Q4_K uses DS4, Q8_0 D4. Preserve all three layouts when adapting the upstream tests. The local DS4 raw integer-sum encoding must survive the port.

The frozen code has custom quantizers and lacks the newer upstream few-store helper, so apply the signed-storage principle at actual local sites, not by assuming an upstream patch applies cleanly. Negative-code tests should include raw -128/-1/0/127 V at one KV row (attention must return V), Q2_K n=43 D2S6, Q4_K n=8 and 43, and Q8_0 n=43. Check default and forced-unsigned experimental builds, plus byte layout and local qsum invariants. The author tested gfx1100 with a riscv64 host; that cannot establish a current x86-64/MI210 failure. Explicit int8 types remain worthwhile portability work with no claimed throughput gain.

## Hardware Principles Matrix

| Principle / mechanism | MI210 gfx90a | Zen 5 CPU | Decision implication |
|---|---|---|---|
| LDS bank geometry | wave64; 32 four-byte banks, opcode-specific phases; same-address broadcasts differ from conflicts | No GPU LDS or wave64 phases; caches/DRAM/NUMA have different mapping constraints | Transfer address reasoning to MI210; do not attach GPU stall counts to CPU |
| AITER XOR | Relevant bank-distribution pattern; adapt to W39's own packing and lane layout | No direct LDS-kernel benefit; a CPU repack must justify extra bytes/instructions separately | Bounded MI210 smoke; preserve CPU build/test compatibility |
| W39 MFMA + staging | FP32 MFMA, coalesced loads, padded per-wave staging already integrated; scalar gathers remain | Existing CPU kernels have their own vector/memory bandwidth limits | No predicted Zen 5 speedup from this HIP-only change |
| Norm/gate prologue | Can remove launches for generic GDN graphs outside matched sublayer | Graph-equivalence and state-lifetime principles transfer; separate CPU fusion implementation required | Treat GPU and CPU activation paths independently |
| IQ exact fraction | Correct all generic and grouped-G4 GPU consumers | Rational correctness applies equally; CPU is useful independent exact-fixture reference | Port exact tests; do not duplicate already-landed arithmetic fix |
| Signed Q8 contract | Device char defaults and host toolchain both matter; explicit int8 protects portability | x86-64 signed-char default is not an all-host-language guarantee | Compile-time signedness probes plus negative-code tests; preserve packed layout |
| Measurements | Bank conflict counts, live clock, occupancy, emitted ISA and matched events needed | E22 bandwidth era and placement controls needed before any CPU timing | This audit ran no CPU/GPU throughput benchmark; no cross-era extrapolation |

## Derived-Actionables Ledger

All rows are **Stage-3 review candidates**, with exact implementation/probe/activation detail retained in JSON. No handoff or task ownership claim was applied.

| ID | Owner | Concrete operational outcome | Gate / disposition |
|---|---|---|---|
| D03-A1 | MI210 experimental kernel session | Adapt W39 BF16 and activation transpose layouts; separately repair acc/gl gathers if profitable | Post-v12 bounded smoke; exact-value check first, full ISA/hazard/spill gate, matched events/counters, held-out T=3/7/15; stop on regression/futility |
| D03-A2 | GDN HIP fusion session | Generic prologue fallback for eligible T>16, non-matching graph and supported replay cases | Keep current sublayer path; match norm epsilon/scale, cache writes and lifetimes; compare normal/replay state/output with held-out graph and T |
| D03-A3 | HIP quantization regression session | Port 12 exact IQ fixtures with local precision API plus grouped-G4 control | Zero max-absolute error; old truncating arithmetic must fail intended negative controls; no duplicate kernel fix |
| D03-A4 | HIP signed-Q8 portability session | Explicit int8 vectors at local converters and quantizers, including correction sums and extra attention converter | Signed/forced-unsigned builds; negative-code attention and D2S6/DS4/D4 cases; preserve raw sum encoding |

No item is declined because upstream plumbing is absent. The GDN integration and signedness port have real build/validation costs, made explicit in their rows. D03-A1 has no authority to alter production promotion scope.

## Dive-Surfaced Sources List

| ID | Source | Disposition |
|---|---|---|
| D03-S1 | [MI200/CDNA2 ISA chapter 11](https://www.amd.com/content/dam/amd/en/documents/instinct-tech-docs/instruction-set-architectures/instinct-mi200-cdna2-instruction-set-architecture.pdf) | Used for bank organization, DS semantics and waterfall limitations; section-only read |
| D03-S2 | [AMD CK LDS phase documentation](https://rocm.docs.amd.com/projects/composable_kernel/en/develop/conceptual/ck_tile/hardware/lds_bank_conflicts.html) | Used for exact b128 phase enumeration; source-level phase model, not captured full-kernel counters |
| D03-S3 | [HIP 7.2 hardware implementation](https://rocm.docs.amd.com/projects/HIP/en/docs-7.2.0/understand/hardware_implementation.html) | Used for CDNA2/CDNA4 bank-count distinction and broadcasts; relevant section read |
| D03-S4 | [Pinned upstream GDN source](https://github.com/ggml-org/llama.cpp/blob/98c7da3/ggml/src/ggml-cuda/gated_delta_net.cu) and companion .cuh | Used to establish replay/MMA/prologue gates; copies saved in audit directory; relevant sections inspected |
| D03-S5 | [GCN simultaneous Q/K normalization draft](https://github.com/thelittlefireman/llama.cpp/pull/13) | Discovery only from #34076 snapshot; candidate Stage-2b source, unread implementation, no claimed speed or required dependency |

No new intake IDs were minted. D03-S5 remains explicitly a source for the integrator's Stage-2b selection, not an unexecuted engineering blocker.

## Artifact audit

Artifact audit: clean

Both requested artifacts were written. All 12 JSON anchor quotes are exact substrings of their own supplied extraction, with zero quotes duplicated across entries. Source/diff SHA-256 digests, compiler/probe scope, affinity and nice level are recorded in the audit receipt. Commands ran under `nice -n 19 taskset -c 20-23`. The ledger parses and required fields/enums are checked. Local code was read at the named frozen commit; production was neither modified nor built. The standalone ISA probe launches no GPU work. Existing lane intake/index entries and handoffs were not changed. No forbidden policy file or `/workspace` was read; no stash, commit, push or checkpoint hook was run.

Next: Stage-2 integrator reviews D03-A1..A4 and the surfaced-source gate; experimental owners execute only subsequently approved scope.
