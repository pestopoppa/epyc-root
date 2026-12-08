# W3a: DFlash2 tap benchmark gist, FastConformer, TDT

Intake: intake-3750 (from intake-3734), intake-3751 and intake-3752 (from intake-3737); all `discovered_via: expansion`.
Sources: https://gist.github.com/mercant1982/7c30f0463acb8d1f8ee95e95a76814a7 · https://arxiv.org/abs/2305.05084v6 · https://arxiv.org/abs/2304.06795v2
lane_head: 204d5bb540ca46a5484b8304b159790418ef9de5 · date 2026-12-08

## Framing questions
1. Decision: should the feature-tap selector gate any RadixArk Qwen4 trial, and what must tstt/Parakeet parity check?
2. Transfer: what carries to MI210 and Zen 5 (tap contract, subsampling layout, duration-driven frame skipping)?
3. Overturn: a plain/MTP baseline beating mix; task variance erasing the gain; decoder mismatch on duration-0 paths.

## Verification

### intake-3750: B432-L1: paired mean vs attn_mix DFlash2 capture on Qwen4-35B-A3B GGUF
| Claim | Verdict | Exact Locator & Evidence |
|---|---|---|
| On five paired code seeds, mix raises acceptance length (including bonus token) from 3.350 to 4.955 and median API output rate from 109.6 to 144.3 t/s. | CONFIRMED | README Results: “Acceptance length (AL) rises from 3.349689 to 4.955332, or 47.9341%. Median API output rate rises from 109.6182 to 144.3058 tokens/s” |
| On five paired prose seeds, mix raises AL from 1.449 to 1.669 and API rate from 53.8 to 60.8 t/s. | CONFIRMED | comparison.json / source-composition.json / README Setup |
| Greedy quality cases give identical native token sequences across the mean, mix and mean arms (20 of 20). | CONFIRMED | README Quality: “All 20 greedy coding/tool/JSON cases have identical native token sequences across the three arms.” |
| The only inference delta is the QWEN4_DFLASH_TAP env selector; target, drafter, binary, libraries and capture-layer indices are unchanged. | CONFIRMED | README intro: “The inference variable was QWEN4_DFLASH_TAP=streams_mean versus mix ; capture-layer indices did not change.” |
| The run is one CMP 170HX (SM80, CUDA) at 150 W with a Q4 target and Q8_0 drafter; it is not DFlash versus MTP or plain decoding. | CONFIRMED | README Source and reproduction: “This experiment provides no overnight agent-speed claim, actual occupied 1M-context result, isolated quantization comparison or provider change.” |
| Mix is shown to be faster than plain or MTP decoding | NOT-FOUND-IN-SOURCE | README Quality: that comparison is stated as separate. |

Caveats: Single machine, single drafter, one code prompt and one prose prompt repeated over seeds: n=5 is seed variance, not task variance. Sampled (T=0.7) arms generate different text, so t/s is not same-work. First mean arm had one client-cancelled request; it is only a 4-pair order control for code. No plain or MTP baseline; prose acceptance stays very low under both taps.

Results: Code AL +47.9%, API t/s +31.6% (n=5; 1 generation thread, 8 batch, 4 slots, 12,288 shared KV, K7, 700 output tokens); Prose AL +15.2%, API t/s +12.9% (n=5); Edit controls AL +69.0%, API t/s +41.0% (n=2); Proposal acceptance fraction (recomputed): code 0.337 mean vs 0.567 mix; prose 0.064 vs 0.096.

### intake-3751: Fast Conformer with Linearly Scalable Attention for Efficient Speech Recognition
| Claim | Verdict | Exact Locator & Evidence |
|---|---|---|
| Fast Conformer uses 8x subsampling with depthwise-separable convolutions, 256 subsampling channels and conformer conv kernel 9. | CONFIRMED | Sec 2.1: “2. Replacement of the original convolution sub-sampling layers with depthwise separable convolutions [ 15 ] 3. Reduction of the number of convolutional filters in the downsampling block to 256” |
| In the incremental ablation encoder GMACs fall 143.2 to 48.7 and A100 batch-128 throughput rises 169 to 467 samples/s at no worse WER. | CONFIRMED | Sec 2.1: “Encoder inference speed was measured with a batch size of 128 on A100/80G GPU using 20s speech samples.” |
| Limited-context attention (128 frames each side) plus one global token extends single-pass audio length and needs 10k steps of fine-tuning. | CONFIRMED | Sec 3.4: “The size of the limited context was set to 128 steps on each side of a token, which corresponds to around 10 seconds.” |
| The Large configuration is 512 hidden, 17 encoder layers, 1 RNNT layer, about 120M parameters. | CONFIRMED | Table 9 and Sec 4 |
| The 2.8x speed-up applies to CPU or single-stream STT | NOT-FOUND-IN-SOURCE | Only A100 measurements. |

Caveats: Speed is batched A100 throughput, not single-stream latency; no CPU or AMD numbers. No causal or streaming variant is evaluated. Sec 2.2 says the global token has separate QKV projections; Sec 3.4 says projections are shared. On the 25k-hour set RNNT WER is not uniformly better (LS 3.79 vs 3.74, MCV 8.18 vs 7.87). The paper does not mention Parakeet.

Results: LS test-other RNNT WER 5.19 to 4.99; 2.8x encoder inference speed-up (A100, batch 128); Max single-pass audio 15 to 675 min (A100, batch 1).

### intake-3752: Efficient Sequence Transduction by Jointly Predicting Tokens and Durations (TDT)
| Claim | Verdict | Exact Locator & Evidence |
|---|---|---|
| The TDT joint emits token and duration logits that are normalized independently. | CONFIRMED | Sec 3 footnote 3: “Then joiner_out[:1024] and joiner_out[1024:] are independently normalized to generate the two sets of distributions.” |
| Greedy inference advances the frame index by the argmax duration for blank and non-blank emissions alike. | CONFIRMED | Sec 3.4 Algorithm 2 |
| Training disallows blank with duration 0. | CONFIRMED | Sec 3 footnote 4: “We disallow blank emission with duration 0, thus the sum is over” |
| Batched inference that advances by the batch minimum duration causes repeated-token insertions unless the model was trained with sampled Transducer/TDT loss. | CONFIRMED | Sec 5.2: “However, we found this method results in significantly increased insertion errors with the same tokens repeated multiple times.” |
| The headline 2.82X speed-up is the German MLS 0-8 configuration with non-batched greedy search. | CONFIRMED | Sec 4.1.3: “We also observe 2.82X speed up on German MLS test for TDT 0-8 configuration, which is higher than on other datasets.” |
| TDT is validated for streaming | NOT-FOUND-IN-SOURCE | "Streaming" appears only in reference titles; evaluation is offline greedy. |

Caveats: Short duration set 0-2 worsens LS WER. No streaming or latency evaluation. Beam search left as future work. Algorithm 2 as printed has no guard for predicted duration 0 (blank can stall; non-blank can repeat without bound). Experiments use a 4x Conformer-L with stateless decoder, not an 8x FastConformer.

Results: LS test-clean 0-8: WER 2.11 vs RNNT 2.14, 2.19X; LS test-other 0-8: WER 5.16 vs 5.11, 2.12X; Batch 4 with omega=0.1: 1.51X to 1.88X.

AL and median API rates for intake-3750 were recomputed from the per-request counters and match. The two mean arms give equal AL on shared code, prose and edit cases.

## Hardware and local grounding
| Topic | MI210 (gfx90a) | Zen 5 EPYC 9655 |
|---|---|---|
| DFlash2 tap | Export the mixed [n_embd, T] tensor instead of the HC stream mean; verify HC fusion and copies are unaffected. SM80 rates do not transfer. | Same tap contract; acceptance gain should carry if numerics match (inference), speed must be measured under bandwidth-bound decode. |
| FastConformer front end | Depthwise 3x3 plus 1x1: small channel count (256), conv not matmul-heavy; no LDS-tiled kernel work justified by this paper. | Pointwise 1x1 is the VNNI/BF16-friendly part; depthwise is bandwidth/latency work. Unmeasured. |
| TDT loop | Sequential predictor/joint steps with host-side argmax favour few dispatches; min-duration batching needs special training. | Natural CPU fit: single-stream greedy, fewer joint calls. |

- llama.cpp@32a68f07a `src/models/qwen4exp.cpp:362` and `:419` capture only `qwen4exp_hc_mean`; no attn_mix selector.
- whisper.cpp@b3073792 `src/parakeet.cpp:287-288` and `:1283-1305`: 8x factor, 256 channels, depthwise-separable subsampling.
- whisper.cpp@b3073792 `src/parakeet.cpp:2562-2646`: argmax duration lookup; blank duration 0 becomes 1; non-blank duration 0 stays on the frame up to `max_tokens_per_timestep`. tstt source was not inspected.

## Derived Actionables Ledger
| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-W3A-1 | intake-3750 | INF-50 | probe: Fold into A-D01-1/A-W2A-1: paired mean/attn_mix/mean on MI210 with plain and MTP baselines, several code and prose prompts, greedy token-identity check. | MI210 |
| A-W3A-2 | intake-3752 | speech-and-multimodal | probe: tstt vs parakeet.cpp decoder parity on token ids and frame indices, exercising duration-0 and symbol-cap paths. | Zen 5 |
| A-W3A-3 | intake-3751 | speech-and-multimodal | decline: No encoder port: 8x depthwise subsampling already present; limited-context attention needs fine-tuned weights. | MI210 + Zen 5 |

## Dive-Surfaced Sources
| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://github.com/NVIDIA/NeMo/pull/6536 | intake-3752 | Reference TDT greedy loop guards and max-symbols semantics. | decline |
| https://arxiv.org/abs/2004.05150 | intake-3751 | Longformer overlapping-chunk attention layout. | decline |

Artifact audit: clean
