# W3A: DeltaLog, SparseGDN, Quantizing Recurrent LMs

Entries: intake-3670 (DeltaLog, 2608.15533v1), intake-3671 (SparseGDN, 2610.41420v1), intake-3672 (LoReS, 2611.01864v1). All expanded from intake-3666.
Lane head: `5f735f71884b8264fe1e19ae07d430ff69336808`. All three HTML texts read in full. Kernel code read at `experimental/s2-postv11-cpu-20261203`. No inference was run. None of the papers tests Qwen4, Qwen3.8, gfx90a or any CPU: every transfer statement below is inference.

## 1. DeltaLog (deferred state write-back)

State = dense FP32 base + up to M-1 entries of (k, delta, cumulative log-decay). The base is **read every token**; only the write is deferred, so total state traffic can at best halve (measured 1.64x; writes 7.83x, GDN, M=8, B=128). Results are tolerance-equal, not bit-equal.

**What we already have.** `LLAMA_RS_REPLAY` (PR #31669 form) logs the *inputs* (k, v, gate, beta) of pending tokens and replays them into the state; it still rewrites the state each ubatch and is refused for tree verify. DeltaLog logs the *computed factors* and leaves the base alone.

**Speculative rollback (not in the paper).** Inside the log window, rollback is: shorten L and restore the cumulative decay from the previous entry. No snapshot planes. Merge must only fold accepted entries, so capacity has to cover the draft length.

**Prefix checkpoints: no.** A checkpoint still needs the base. One GDN entry is 772 B (BF16 k) to 1028 B (FP32 k) per head against a 64 KiB head state, so a log longer than about 64-85 tokens costs more than a fresh FP32 snapshot. Only checkpoints closer than M tokens could share a base.

**MI210.** Low value. Paper starts at B=64; serving gain there is 1.08x on an H200. Our fused kernels, replay path and tree kernel already cut state traffic. Value tiles fit 64 KB LDS (128x16 FP32 = 8 KiB per tile), so a port is possible, not justified.

**Zen 5.** The one candidate. The AVX-512 kernel reads each head state, writes it once, and streams every MTP snapshot (its comment: 540 MiB per step with MTP). A factor-log path needs one read-only pass over the base (k^T S and q^T S together) and a few hundred bytes of append. The per-head state (64 KiB) and a 7-entry log fit in L2. NPS4 placement of base and log is untested. The time share is unmeasured, so measure first (W3A-A1).

**Port trap.** Table 1 writes the delta correction against the undecayed S_(t-1). Our recurrence decays first.

## 2. SparseGDN (lossy prefill)

- 1.50-1.94x is **GDN core only**, batch 1, against FLA, on an unnamed GPU. No end-to-end number.
- Quality is RULER aggregate only (+0.017 / -0.115 points at 29% keep). No KLD, no open generation. Random selection at the same budget loses 1.2-1.6 points at 4K, so the selector matters.
- **Much of the kernel gain is already structural here.** The gfx90a chunked kernel (chunk 64) solves via T=(I+A)^-1, never materializes W, and carries state across chunks inside the scan, so there are no per-chunk state snapshots to compact. Deferred-W, compact-state, mapped-output and the memory savings should not be expected to transfer.
- What could transfer: skipping the K S0 and K^T Delta products of dropped chunks (at most about 35% of scan GEMM work at 71% sparsity, my arithmetic) and zeroing three blocks of T.
- **Blocker.** Ranking and budgets depend on how many chunks are selected over at once. With n_ubatch-wise execution the operator would change with n_ubatch, which would also break prefix-replay equality.
- Decode: no change. Zen 5: our GDN kernel is per-token, with no chunked path to sparsify.
- Flash-Next / Qwen4 head geometry was not checked against the paper's 32 value / 16 key heads.

## 3. LoReS against STEPQuant / DAMP / StateTier / LeapQuant

| Work | What is rounded | Reported long-reasoning cost |
|---|---|---|
| LoReS | every token, INT8, value-axis, SR | AIME -2.8 / -2.8 / -1.0 (Qwen-3.5 9B / Nemotron-H / Kimi) |
| DAMP uniform baseline | every token, INT8+SR, **key-row** | Qwen3.6-35B AIME 85.46 -> 63.98 (RTN: 18.48) |
| STEPQuant | every token, mixed 4-8 bit, dual-axis | claims near FP32 at about 6 bits |
| StateTier | resting copies only, value-axis INT8 | running state kept FP32 |
| LeapQuant | once per 16-token window | needs compensators and smoothing |

- DAMP scales each row of a d_k x d_v state, i.e. per key channel. LoReS finds that axis far worse on Qwen-3.5 (GSM8K 47.8 vs 96.4 at INT8 SR). This likely explains part of the gap; models and tasks differ and there is **no head-to-head**.
- Below 8 bits LoReS fails on long tasks: Qwen-3.5 AIME 83.3 -> 50.0 at 6.0 bits, although GSM8K holds to 5 bits. STEPQuant's dual-axis 6-bit result is not reproduced or tested here.
- Round-to-nearest is the dangerous mode: Qwen-3.5 AIME 82.3 -> 54.0.
- Speed is a batch effect: H100 Qwen-3.5 TPOT 7.39 -> 7.20 ms at B=8 (2.6%), 9.60 -> 8.67 at B=64.
- Random key rotation can hurt under repeated rounding; do not add one without a test.

**MI210 and Zen 5.** Keep FP32 running state. For host checkpoints, value-axis INT8 (already the local compressor, see D07) is the right axis. A single rounding does not accumulate, so these running-state tables do not decide the resting-copy gate (D07-A1).

## Verdicts

| Entry | Verdict | Relevance | Credibility |
|---|---|---|---|
| intake-3670 | worth_investigating (CPU measurement only) | medium | 3/6 |
| intake-3671 | worth_investigating (dormant) | low | 3/6 |
| intake-3672 | adopt_patterns | medium | 4/6 |

## Derived-actionables ledger

| ID | Disposition | Owner | Action |
|---|---|---|---|
| W3A-A1 | proposed_task | cpu-decode-roofline-program.md | Zen 5: from a per-op profile of one served hybrid (Qwen3.8-Flash-Next, MTP on and off, shape stated) report GDN state write-back plus snapshot time as a share of the decode step. Stop if under 3% (proposed value). Otherwise prototype a factor-log K=1/verify path (read-only base, append (k, delta), rollback by truncation), gated on KLD vs the A/A floor. |
| W3A-A2 | proposed_note | speculative-decoding.md | DeltaLog-style factor logs are a candidate for tree verify, where LLAMA_RS_REPLAY is refused and snapshot slots are required: keep per-node (k, delta, cumulative decay) and commit the accepted path. Not evaluated by the paper; only with an active tree lane. |
| W3A-A3 | proposed_note | kv-cache-program.md | Factor logs do not replace prefix checkpoints: one GDN entry (772-1028 B per head) reaches the 64 KiB FP32 head state after about 64-85 tokens, and the dense base must still be saved. |
| W3A-A4 | proposed_note | kv-cache-program.md | Extends D07-A2: 2611.01864 shows round-to-nearest INT8 on a repeatedly requantized state drops Qwen-3.5 9B AIME 82.3->54.0; supports excluding speculative rollback checkpoints from LLAMA_RS_CKPT_COMP. Value-axis scaling (the current compressor) is the preferred axis. |
| W3A-A5 | proposed_note | quantization-and-low-bit.md | Narrows W2D-A3: uniform per-token INT8+SR with value-axis scales loses 1.0-2.8 AIME points on three hybrids in 2611.01864; DAMP's collapsed baseline used key-row scales. No head-to-head. Running state stays FP32. |
| W3A-A6 | monitor | quantization-and-low-bit.md | SparseGDN: revisit if the MI210 chunked GDN scan is a measured material share of long prefill; any trial needs n_ubatch-invariance and KLD checks. |

## Dive-surfaced sources

- LoReS code: https://github.com/camail-official/LoReS (linked by 2611.01864, not fetched)
- LinQuant: https://arxiv.org/abs/2610.39418 (cited, not fetched; id present in intake_index)
- TreeWY: https://arxiv.org/abs/2608.20961 (cited by W2D, not fetched; id present in intake_index)
- On state reduction in linear attention: https://arxiv.org/abs/2602.04852 (cited, not fetched; id not in intake_index)
- Nemotron 3 Super (FP16/INT16 state with stochastic rounding): https://arxiv.org/abs/2604.12374 (cited, not fetched; id not in intake_index)
- FPGA persistent-state GDN accelerator: https://arxiv.org/abs/2603.05931 (cited by DeltaLog, not fetched; id not in intake_index)
- FG2-GDN: https://arxiv.org/abs/2604.19021 (cited by SparseGDN, not fetched; id not in intake_index)
- KVBuffer: IO-aware serving for linear attention: no URL (cited by DeltaLog without an id; not fetched, not checked)

Artifact audit: clean
