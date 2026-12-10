# w2c: RIFT (3860), LongSpark (3861), Q38FN DMTP weights (3862), sglang-dmtp (3863)

lane_head: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969` · 2026-12-10

## Bottom line

- **DMTP on Q38FN needs no retraining or Colab spend** (released weights), but it is **not a low-effort test**: the shipped runtime is CUDA SGLang (BF16 target, TP4 recipe), so we need an offline replay or a llama.cpp port. The adapter is one 2H-to-H linear plus two RMSNorms; extracting MTP hidden state and the [A,T1] layout are the work.
- **LongSpark requires training a new drafter per target** and was tested on dense Qwen3 only. Its cheap lesson is that a windowed DSpark can beat full DSpark in TPS at 64K-128K.
- **RIFT does not apply to DFlash2/DSpark**: it scopes out tail-augmented drafters. Its evidence for that is one MTP probe, so it does not refute HiDraft.
- New: the sglang-dmtp README reports released Qwen4-35B-A3B and Qwen3.8-27B DMTP drafters, which d05 did not have.

## Long-context mechanisms vs our lane

| | HiDraft (3825, per d05) | RIFT (3860) | LongSpark (3861) |
|---|---|---|---|
| Training | none | none (stat/dyn/ada); optional KD | new drafter |
| Drafter type | existing block drafters incl. DFlash2/DSpark | external AR, self-spec | new block-diffusion |
| Drafter KV | full, unselected pages in host DRAM | fixed active budget, full history kept for rescoring | none growing; 256 window + 16 summary entries |
| Contexts tested | up to 256K | AL at 32K, 100K | 32K, 64K, 128K |
| Targets | dense and hybrid | incl. hybrid Qwen3.5, Nemotron | dense Qwen3 4B-14B |
| Overhead | near window step time (H100) | up to 6% of draft decode | draft ~3.5 ms flat |

## Claim verification

| id | claim | status |
|---|---|---|
| intake-3860 | RIFT covers external autoregressive drafters and KV self-speculation, and explicitly leaves tail-augmented drafters such as MTP and DFlash out of scope. | narrowed: Exclusion evidence is a single Nemotron3-Super MTP probe. |
| intake-3860 | The training-free variant RIFT-stat splits a fixed drafter KV budget between a recent sliding window and prefill-importance-selected positions. | unaffected: Method s.4.1. |
| intake-3860 | RIFT-dyn rescores the full drafter KV every few decode steps, which requires the whole history to stay in GPU memory or offloaded memory. | unaffected: s.4.2; the active budget does not bound total stored KV. |
| intake-3860 | The authors report up to 6.0% rescoring cost relative to total draft decode latency on GPU, from naive measurements. | narrowed: GPU only; SRAM-accelerator overhead unmeasured. |
| intake-3861 | LongSpark is a newly trained block drafter: draft network, boundary fusion, summary queries and sequential correction are trained jointly with the target frozen. | unaffected: s.2.4. |
| intake-3861 | The drafter reads three fixed-size views of target state (boundary hidden state, 256-token recent KV window, 16-entry global summary per layer and head), so per-round draft cost does not grow with the prefix. | unaffected: App. B.1; the global summary is built over the full prefix at prefill. |
| intake-3861 | On CodeSpan at 64K with Qwen3-8B the authors report 29.1% higher TPS and 23.1% lower time per output token than DSpark. | narrowed: One benchmark; 32K and 128K gains are about 10-11%. |
| intake-3861 | A released DSpark checkpoint restricted to a 256-token window at inference trails LongSpark in the authors' comparison. | narrowed: Comparison is Qwen3-8B only; the SWA arm itself beats full DSpark in TPS at 64K and 128K. |
| intake-3862 | The checkpoint is a DFlash2 continuation fine-tune from the public Qwen3.8-Flash-Next-DFlash2 drafter, so using it needs no retraining. | narrowed: No retraining for this one target only; other targets need their own fine-tune. |
| intake-3862 | The draft input is [A, T1, MASK x6] with a residual built from the T1 embedding and the MTP hidden state added to the T1 embedding only. | unaffected: Matches T1Conditioner in dmtp_qsa_contract.py. |
| intake-3862 | The weights need a DMTP-aware runtime and cannot be loaded by a standard Transformers loader or an unmodified DFlash worker. | unaffected: Card statement. |
| intake-3862 | The draft weights are Apache-2.0, while the Qwen3.8-Flash-Next target and native MTP remain under the Qwen Community License. | unaffected: Card license section. |
| intake-3863 | The repository is an SGLang fork with a dense FA3 DMTP path for Qwen 27B targets and an HC/QSA path for Qwen3.8 Flash Next and Qwen4-35B-A3B. | unaffected: README and clone agree. |
| intake-3863 | The Qwen3.8 Flash Next recipe downloads the unquantized target with native MTP and excludes FP8 targets. | unaffected: README s.Qwen3.8 Flash Next. |
| intake-3863 | The upstream SGLang PR does not include the architecture-specific QSA path needed for the 120B target. | unaffected: README statement; PR not read. |
| intake-3863 | The runtime lays out eight verification slots for seven proposals, one from MTP and six from DFlash. | unaffected: README configuration notes. |

## intake-3860: RIFT: KV Cache Compression for Draft Models with Complementary Compressibility Training

https://arxiv.org/abs/2610.31098 · verdict: not_applicable · read: PARTIAL: abstract, s.1-5, s.7 and limitations, App. B and J.2; other appendices excerpted

- Acceptance length only; no end-to-end throughput was found. Overhead is projected from forced-AL vLLM runs.
- AL is measured at 32K and 100K; 128K-256K appear only in the memory-footprint figure.
- The tail-augmented exclusion rests on one MTP drafter; no DFlash result was found, so it does not refute HiDraft's DFlash2 gains.
- >98% needs the trained drafter; the training-free intro figure is up to 96%.
- Reported: Abstract: >98% of full-cache acceptance length (AL) with compressibility training, 32K input, 4K output, 8K budget, Qwen3.5-4B to 122B.
- Reported: 100K input, T=0: RIFT-stat/dyn/ada retain 85.6/95.5/96.0% of full AL vs SnapKV 59.7%.
- Reported: MTP probe (Nemotron3-Super, 1K sliding window): 94% of full AL at 32K, 95% at 100K.
- Does not transfer to the DFlash2/DSpark lane. Useful only as background on decode staleness in prefill-only selection.

## intake-3861: LongSpark: Efficient speculative decoding with a fixed-cost parallel drafter

https://arxiv.org/abs/2609.37029 · verdict: worth_investigating · read: PARTIAL: main text s.1-5, App. A.2, B, D.3-D.6; other appendices not read

- Not training-free: 1.42M Open-PerfectBlend sessions regenerated per target, 10 epochs, batch 512, DP8; GPU-hours not found.
- Training sequences are capped at 4096 tokens; long-context runs use NTK scaling alpha=4.
- Acceptance is slightly below DSpark on short-context benchmarks and at 32K (3.23 vs 3.36); it is higher at 64K and 128K.
- Hardware is disaggregated target/drafter GPUs under high concurrency; the authors say LongSpark is marginally behind DSpark at low concurrency, which is our regime.
- Reported: TPS LongSpark vs DSpark (Qwen3-8B, target TP4, concurrency 16): 32K 1917.6 vs 1736.6; 64K 1571.8 vs 1217.3; 128K 212.7 vs 190.9.
- Reported: Table 6 AL DSpark / DSpark-SWA / LongSpark: 32K 3.36/2.93/3.23; 64K 2.81/2.80/3.47; 128K 1.87/2.33/2.49.
- Reported: Table 6 TPS at 128K: DSpark-SWA 196.3 vs full DSpark 190.9; at 64K 1373.6 vs 1217.3; at 32K 1714.6 vs 1736.6.
- Reported: Drafter context state 6.3 MiB vs 2560 MiB for DSpark at 128K; drafting time about 3.5 ms vs 13.8 ms.
- Needs a new drafter per target. Evaluated on dense Qwen3 4B/8B/14B only; no hybrid target. Code and HF collection links exist in the HTML, not inspected.

## intake-3862: Piggy12/Qwen3.8-next-120b-dmtp (released DMTP draft weights)

https://huggingface.co/Piggy12/Qwen3.8-next-120b-dmtp · verdict: worth_investigating · read: FULL: model-card HTML; weights and config not downloaded in this dive

- The table compares against DFlash2 only, not native MTP. Prior dive d05 records the paper showing adapted DMTP behind native MTP on General and Search.
- No throughput figure on the card; it says inference performance is still being optimized.
- Measured against the unquantized target; transfer to our IQ4 target is untested.
- Reported: 5 layers, hidden 2560, target layers 5/15/25/35/45, rank-256 selector, 616,177,920 params, BF16, step 7000.
- Reported: Accepted length DFlash2 to DMTP (T=1, batch 32): General 2.53 to 2.79, Reason 2.79 to 3.26, Agent 3.90 to 4.28, Long-horizon 3.53 to 4.02, SWE 4.10 to 4.46, Search 2.92 to 3.15.
- No training or Colab spend to evaluate. Running it on our stack needs a runtime port; no DMTP reference was found in local llama.cpp src/ or common/.

## intake-3863: sglang-dmtp: DMTP-enabled SGLang fork

https://github.com/Sylvan820/sglang-dmtp · verdict: adopt_patterns · read: PARTIAL: README snapshot; clone @b67bb9c: contract/conditioner, config, model alias, runtime recipe, launcher, test README; nothing executed

- Corrects d05: a Qwen4-35B-A3B DMTP checkpoint (Piggy12/Qwen4-35B-A3B-dmtp) is now released per the README, and a Qwen3.8-27B one too. Neither card was read.
- d05 was based on the 120B card's 'smaller Qwen4 releases are coming', which is stale relative to the README.
- The 120B contract (dmtp_qsa_contract.py) requires post-HC mean features from layers 5/15/25/35/45 and a 2H to H linear plus two RMSNorms.
- The 120B launcher is shipped with the HF weights (serve_dmtp.sh) and was not inspected.
- Reported: 120B launcher: BF16, TP4, concurrency up to 32, 64K context.
- Reported: README reports Dec 4 Qwen4-35B-A3B-DMTP and Qwen3.8-27B-DMTP releases.
- Port reference for the conditioner and layout contract; the runtime itself is CUDA/FlashInfer and does not run on MI210 or CPU as shipped.

## Derived-actionables ledger

| id | sources | owner | action |
|---|---|---|---|
| DA-W2C-1 | intake-3862, intake-3863 | INF-50 | Amend DA-D05-4: offline acceptance replay of the released Q38FN DMTP weights against incoai DFlash2 and native MTP on shared prefixes (CPU torch or a minimal llama.cpp patch: [A,T1,MASK*6] plus the concat-FC adapter fed by MTP's head-input hidden). No Colab spend. Port serving only if accepted length beats the better of MTP/DFlash2 by enough to pay the extra MTP step. |
| DA-W2C-2 | intake-3863 | INF-50 | Revise DA-D05-5/6/7: read the Piggy12/Qwen4-35B-A3B-dmtp and Qwen3.8-27B-DMTP cards (weights reported released); if confirmed, evaluate those released drafters before any DMTP training arm, and drop the 'watch for Qwen4 checkpoint' item. |
| DA-W2C-3 | intake-3861 | INF-50 | Add a window-only arm to the DA-D05-1 long-context acceptance probe: restrict the existing DSpark drafter KV to a short window (256 and 2048) at 32K/128K and report acceptance and draft ms vs full KV. Training-free; LongSpark Table 6 shows it can beat full DSpark in TPS at 64K-128K. |
| DA-W2C-4 | intake-3861 | INF-89 | Do not open a LongSpark training arm now. Reopen only if a measured long-context draft-cost share on our serving shape is large and DA-D05-1 (HiDraft) fails; inspect github.com/Hao-Yuan-He/LongSpark for hybrid-target support first. |

## Surfaced sources

- https://github.com/Hao-Yuan-He/LongSpark (LongSpark code link in intake-3861 HTML; not read)
- https://huggingface.co/collections/Hehy/longspark (LongSpark model collection linked in intake-3861 HTML; not read)
- https://huggingface.co/Piggy12/Qwen4-35B-A3B-dmtp (released DMTP drafter named in intake-3863 README; not read)
- https://huggingface.co/Piggy12/Qwen3.8-27B-DMTP (released DMTP drafter named in intake-3863 README; not read)

## Artifact audit: clean

All claim anchors passed an exact-substring check against the extracted text. Downloaded artifacts and the clone were only read, never executed.
