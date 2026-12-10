# w3a: released DMTP drafters (3868, 3869) and the LongSpark repo (3870)

lane_head: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969` · champion read at `fdfabc802`

## Bottom line

- **No Colab or training spend is needed to evaluate either DMTP drafter. Neither is a zero-engineering test: the champion cannot load or schedule either one.**
- **Qwen3.8-27B-DMTP is the cheap one**: stock DFlash2 layout (81 tensors) plus 2 residual tensors, same taps as our drafter. Needs converter arch, one graph add and an MTP-first driver.
- **Qwen4-35B-A3B-dmtp is a new graph**: gated-residual hyper-connections, attention output gate, MRoPE, FFN 512 / head_dim 256. Unlike our gufo Qwen4 DFlash2.
- **LongSpark: nothing ports without retraining.** The training-free 256 window can be tried by editing SWA metadata on our own drafters.

## Loader / converter compatibility (fdfabc802)

| Item | Champion | 27B-DMTP | Qwen4-dmtp |
|---|---|---|---|
| Arch registration (`conversion/qwen.py:633`) | DFlashDraftModel, DFlash2DraftModel | not registered | registered |
| `mtp_prefix_conditioner.*` | no mapping, so `Can not map tensor` | down, up | down, norm, proj |
| Hyper-connections (`src/models/dflash.cpp`) | DeepSeek-V4 mHC only | none | gated_residual_simple |
| MTP-first T1, `[A,T1,MASK×6]` | no DMTP reference in tree | required | required |
| SWA | from GGUF metadata | config says no SWA flag but window 2048 | 2048 on 4 of 5 layers |

## LongSpark: window vs trained design

- **Trained:** Global16 summary + Raw256 borrowed target KV + Local7, plus boundary state. `global16_raw256.py` marks it `retrain_required`.
- **Training-free baseline:** the paper (intake-3861) restricts the released Qwen3-8B DSpark to 256 tokens. Its TPS vs full DSpark: 32K 1714.6 vs 1736.6, 64K 1373.6 vs 1217.3, 128K 196.3 vs 190.9. The repo does not ship this arm.
- **License:** MIT for project code and weights; vendored SGLang is Apache-2.0; datasets keep mixed terms.

## Claim verification

### intake-3868: Piggy12/Qwen4-35B-A3B-dmtp (released DMTP draft weights)
https://huggingface.co/Piggy12/Qwen4-35B-A3B-dmtp · verdict: worth_investigating · read: FULL: model-card HTML, config.json, safetensors header (121 tensors); weights not downloaded; nothing executed

| # | Claim | Effect | Note |
|---|---|---|---|
| 0 | The repository releases draft weights only for Qwen4-35B-A3B; target, native MTP, tokenizer, embeddings and LM head come separately. | unaffected | Header lists no target tensors. |
| 1 | The draft has five layers, hidden size 2048 and FFN size 512, with 16 query heads and 2 KV heads of head dimension 256. | unaffected | config.json agrees. |
| 2 | The draft uses hyper-connections and MRoPE, which the inference implementation must preserve. | unaffected | Header carries per-layer attn_hc/mlp_hc and a final hc_mixer. |
| 3 | The draft weights are Apache-2.0. | unaffected | Card statement; target has its own license. |

No training spend, but NOT loadable by champion fdfabc802: arch string DFlash2DraftModel is registered, yet the HC, output-gate and mtp_prefix_conditioner tensors have no converter mapping or Qwen4 graph; dflash.cpp HC support is the DeepSeek-V4 mHC path only. Needs a new drafter graph plus the DMTP driver.
- Correction: config.json: block_size 8, target_layer_ids [0,10,20,30,39] of 40, feature post_next_hc_mix, sliding window 2048 on layers 0-3 and full attention on layer 4, 358,857,216 params.
- Correction: It differs from the local gufo Qwen4 DFlash2 GGUF (FFN 6144, head_dim 128, taps [20,24,28,32,36], no HC), so it is not a drop-in residual on a drafter we serve.

### intake-3869: Piggy12/Qwen3.8-27B-DMTP (released DMTP draft weights)
https://huggingface.co/Piggy12/Qwen3.8-27B-DMTP · verdict: worth_investigating · read: FULL: model-card HTML, config.json, safetensors header (83 tensors); local stock DFlash2 GGUF metadata; weights not downloaded; nothing executed

| # | Claim | Effect | Note |
|---|---|---|---|
| 0 | The released draft was fine-tuned from the public Qwen3.8-27B DFlash2 draft and replaces an earlier SiLU-residual checkpoint. | unaffected | Header matches stock DFlash2 plus two residual tensors. |
| 1 | The draft takes target features from layers 5, 19, 33, 47 and 61 with hidden size 5120. | unaffected | Local GGUF taps are these ids plus one. |
| 2 | Serving needs a DMTP-aware runtime with low-rank linear T1 residual support, native-MTP-first scheduling and the dual-anchor layout. | unaffected | Champion has none of the three. |
| 3 | Against the public DFlash2 draft, per-verification acceptance length rises 14.44% on long-horizon and 1.55% on code in selected categories. | narrowed | Selected positive categories only, accepted length only, no native-MTP baseline; evaluation extrapolated context beyond the exported 32,768. |

Closest to our stack: 81 of 83 tensors match the stock DFlash2 layout (our GGUF has 81 tensors, taps [6,20,34,48,62] = HF+1). The 2 extra residual tensors, the arch string DFlash2T1LowRankResidualDraftModel and MTP-first scheduling are unsupported in fdfabc802. No license tag or section on the card.
- Correction: config.json has use_sliding_window=false and sliding_window=null, so the stock converter would emit no SWA, while dflash_config says swa_window_size 2048 / attn_type hybrid and our stock GGUF carries SWA 2048. Parity must settle this.
- Correction: License is unstated on the captured card.

### intake-3870: Hao-Yuan-He/LongSpark (code repository)
https://github.com/Hao-Yuan-He/LongSpark · verdict: not_applicable · read: PARTIAL: repo page snapshot; clone @9ab6526: README, NOTICE, LICENSE, WEIGHTS, checkpoint manifest, Global16Raw256 contract head, file greps; nothing executed

| # | Claim | Effect | Note |
|---|---|---|---|
| 0 | LongSpark reads the prefix through fixed-size views from the target verification pass so drafting time and state stay flat from 1K to 128K tokens. | unaffected | Authors' measurement, not reproduced. |
| 1 | The drafter uses a boundary state, a recent window read from the target KV cache, and an incrementally updated fixed-size global summary. | narrowed | Trained component; a DSpark or DFlash2 checkpoint cannot use it without retraining. |
| 2 | Released drafters pair only with Qwen3-4B, 8B and 14B and need the LongSpark launcher. | unaffected | Matches checkpoint manifest. |
| 3 | Project code and LongSpark weights are MIT licensed. | narrowed | Vendored code and data keep their own terms. |

The 256 window in the trained design is Raw256 over target KV and requires retraining (Global16Raw256Config checkpoint_compatibility=retrain_required). The training-free DSpark-SWA 256 arm is in the paper (intake-3861), not in this repo: baseline adapters are not released. Reopen only if long-context draft cost is shown to matter on our serving shape.
- Correction: NOTICE: speculative baseline adapters are not part of this release; vendored SGLang is Apache-2.0, SpecForge MIT; CodeSpan sources keep mixed terms including GPL/AGPL.
- Correction: Requirements are CUDA 12.8 and two NVIDIA GPUs with peer-to-peer access.

## Derived-actionables ledger

| ID | Sources | Owner | Action |
|---|---|---|---|
| w3a-a1 | intake-3869 | INF-50 | Offline Qwen3.8-27B DMTP premise replay (CPU torch or minimal llama.cpp patch): incumbent native MTP vs stock DFlash2 vs DMTP on shared prefixes, feeding h_MTP into the rank-256 residual on T1; report per-position acceptance. No training. Port only if DMTP beats the better incumbent by enough to pay the extra MTP step. 27B is a retiring base, so keep it bounded. Fold into DA-W2C-1/-2. |
| w3a-a2 | intake-3869 | INF-50 | If porting: converter registers DFlash2T1LowRankResidualDraftModel and maps mtp_prefix_conditioner.{down,up}; graph adds up(down(RMS(h_MTP))) to the T1 row; driver runs MTP first with [A,T1,MASK*6] and shifts selector slots. Check SWA-2048 vs full attention against the sglang-dmtp reference before measuring. |
| w3a-a3 | intake-3868 | INF-50 | Do not treat Qwen4 DMTP as zero-port: gate the Qwen4 graph port (gated-residual HC, output gate, MRoPE, post_next_hc_mix taps) on a CPU/torch acceptance replay against gufo DFlash2 and native MTP, or on w3a-a1 passing. |
| w3a-a4 | intake-3870 | INF-50 | Training-free window arm (amends DA-W2C-3): override dflash.attention.sliding_window from 2048 to 256 in a copy of the existing DFlash2 GGUF and compare acceptance and draft ms at 32K/128K. Our stock drafters are already SWA-2048. |

## Surfaced sources

- https://huggingface.co/collections/Hehy/longspark (LongSpark weights and CodeSpan dataset collection; not read)
- https://huggingface.co/z-lab/Qwen3.8-27B-DFlash2 (base draft of intake-3869 per its card; not read)
- https://github.com/Sylvan820/sglang-dmtp (reference runtime (intake-3863); file list only in this dive)

Artifact audit: clean
