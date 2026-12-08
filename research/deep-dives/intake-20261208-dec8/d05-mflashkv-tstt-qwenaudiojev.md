# MFlashKV, tstt and Qwen-Audio-Jev

Intake: intake-3694, intake-3695, intake-3730 · 2026-12-08 · lane_head: 204d5bb540ca46a5484b8304b159790418ef9de5

Sources: https://github.com/MiniMax-AI/MFlashKV · https://github.com/spelabs-ai/tstt · https://qwenaudio.github.io/qwen-audio-jev/

1. Could DRAM-tier KV or CPU speech inference reduce MI210 contention while preserving quality and latency?
2. Which queue ownership, batch synchronization, SIMD dispatch and streaming decision principles transfer to MI210 and Zen 5?
3. Would transfer overhead, speech quality, measured latency or position sensitivity overturn the headline?

## Verification

| Claim | Verdict | Exact locator & evidence |
|---|---|---|
| MFlashKV 4 KiB I/O and queue ownership | CONFIRMED | README introduction: each IoLink owns one NVMe I/O queue pair; accelerator reads and writes 4 KiB blocks. |
| Two stages and device request counts | CONFIRMED | README introduction/data path: grouped by link, submit issues the first wave and finish drains; common descriptors carry device-side counts and per-request status. |
| MI210 DRAM-tier KV speedup | NOT-FOUND-IN-SOURCE | README describes CUDA RoCE and Ascend UDMA, not HIP or a DRAM-tier KV benchmark; target DRAM is transport buffering. |
| tstt binary, mmap and one-core Parakeet speed | CONFIRMED | README Why tstt / Benchmarks: 235–310 KB stripped; ~25 s/hour on Core Ultra 7 265K, 8-bit, median three runs on 22 minutes LibriSpeech. |
| LayerNorm folded into int8 weights | PARTIAL | README Quick start uses `--quant q8 --fold-ln`; it does not explain the transformation or establish equivalence. |
| AVX-512 VNNI and true streaming | OVERTURNED | README lists AVX-VNNI, not AVX-512 VNNI; Limitations says full-context offline inference and demo redecoding. Extension is a proposal. |
| Jev-Tiny streaming at 160 ms | CONFIRMED | Model family: 160 ms local attention; introduction describes speech probability every 160 ms. |
| 46–48 ms CPU latency | NOT-FOUND-IN-SOURCE | Fetched landing-page text contains no such latency; cadence is not wall-clock inference time. |
| TTS judge 15/32 versus 32/32 | CONFIRMED | Listening lab: second recording wins under two option orders; 16 pairs heard twice, first row includes a tie, no listener ratings. This example does not establish general causality. |

## Hardware & Local Codebase Grounding

At lane head `204d5bb`, `research/kpf-analysis/ak-intake-20261121/cacheclip-DESIGN.md:36` describes KV placement and rotation concerns; queueing cannot bypass correctness of positions and cache layout. `research/intake-stage3-plan-2026-10-31-ws58.md:130` identifies a realtime voice adapter option and line 131 records a prior Parakeet comparison; these historical notes are context, not proof of current deployment. No application implementation or source repository revision was inspected.

MI210 gfx90a: prototype stream-ordered submit/finish and request descriptors, assessing wave64 synchronization, queue ownership, pinned host memory and transfer costs; 64 KB LDS and register pressure constrain fused staging. Device-side NVMe transport requires new ROCm plumbing; the source does not prove GPU-initiated host-DRAM transfer is feasible or faster. No native FP8/FP4 is assumed. Speech inference on MI210 remains a contention baseline.

Zen 5 EPYC 9655: compare NPS4-local pinned DRAM and asynchronous CPU-managed copies against GPU staging, including decode bandwidth interference. For tstt, mmap and dispatch transfer directly; AVX-512 VNNI is a proposal requiring signedness/packing and bit-exact checks. Measure latency and WER on representative voice traffic; full-utterance redecoding, English-only coverage and lack of timestamps may prevent a drop-in replacement. Jev-Tiny cadence is not a latency guarantee; evaluate CPU core usage, VAD recall and quality scores against labeled audio and MI210 contention.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-D05-1 | intake-3694 | RTG-58 / KVU | Compare queue-batched DRAM KV transfers with CPU-managed copies, correctness and latency. | MI210 + Zen 5 |
| A-D05-2 | intake-3695 | INF-79 / KVU-11c | Compare CPU STT WER and utterance latency with whisper; check VNNI parity. | Zen 5, MI210 baseline |
| A-D05-3 | intake-3730 | INF-79 | Test streaming VAD/quality gate on labeled traffic and measure end-to-end latency. | Zen 5 + MI210 |
| A-D05-4 | intake-3730 | EVL-14 | Swap randomized answer order, retain ties and compare human judgments. | Zen 5 + MI210 |

## Dive-Surfaced Sources

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://huggingface.co/nvidia/parakeet-tdt_ctc-110m/resolve/main/parakeet-tdt_ctc-110m.nemo | intake-3695 | Checkpoint provenance and availability for STT evaluation. | ingest-and-dive |

Artifact audit: clean
