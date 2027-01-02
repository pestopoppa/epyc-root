<!-- ENTRY: intake-5337 -->
## Qwen4 FROST fit on RTX 3090

The hardware guide groups fit recommendations by VRAM budget, profile and context length. Its setup paragraph supplies the shared conditions. It uses INT8 chat memory, a CPU image encoder, a host-resident n-gram table and automatic expert caching for the usual launch. The two lower budget rows reflect deliberate expert caps on a physical 24 GB RTX 3090. Name the actual board beside the imposed cap in the presentation. The guide identifies GPU bandwidth and PCIe as factors in throughput, so the capacity trials help define fit points for a local experiment.

| VRAM budget | Starting point | Context |
| --- | --- | --- |
| 12 GB | FROST3 or FROST3.5, frequently used experts on GPU | 32,768 |
| 16 GB | FROST3 or FROST3.5, fewer GPU-resident experts to make room for longer chats | 32,768 or 131,072 |
| 24 GB | FROST3 or FROST3.5, all 10,240 experts on GPU | 262,144 |
| 24 GB | FROST4, all experts on GPU | 131,072, or 262,144 with part of INT8 KV in RAM |

The last row shows why expert residency and KV residency need their own columns. FROST4 can keep every expert on the card while spilling part of the KV cache for the larger window. The guide enumerates 10,240 in the FROST3/FROST3.5 row, calls FROST4 fully resident and describes the capped expert populations qualitatively. The model page’s 12 GiB UD-IQ2_XS result uses different weights and explicit host offload. Preserve the upstream budget units as written and record local physical capacity and caps in bytes or MiB so readers can see which combination of weights, context and placement produced each result.

For MI210 and Zen 5, test an all-resident launch and a deliberately partial launch on the same board at one quant and KV dtype. Record actual resident and total expert counts from the launch, then fill the configured context with a representative prompt and check allocation through decode. In the partial run, measure weights fetched from system RAM by the GPU and any expert computation performed by the CPU as distinct quantities. Compare q8 and q4 in matched configurations if the candidate offers both. Put per-device occupancy and topology beside any dual-MI210 result. The driver references address optional NVIDIA projects, with the peer-to-peer module relevant to compatible multi-card setups. [Tagged hardware guide](https://raw.githubusercontent.com/alesha-pro/Tundra/v0.3.2/docs/HARDWARE.md)

<!-- ENTRY: intake-5338 -->
## Qwen4-35B-A3B fit and measured performance on RTX 3090

The model page’s quick-start table lists the profile, main shard, and result on one RTX 3090 using INT8 chat memory. The FROST3.5, FROST3 and FROST4 main shards are 18.28, 17.18 and 20.46 GiB. These are storage sizes for the main shard. The quoted speeds in that table come from v0.3.1 at 300 W and cover a 128-token drafted writing task, prefill of 8,192 tokens with drafting off, and drafted generation after 261,888 prompt tokens with RAM-backed INT8 KV. Use the profile table to identify what was loaded and the measured peak column below to discuss GPU usage. A profile can carry a drafter, vision projector, n-gram table and KV buffers, each with its own placement.

The alternative GSQ-RCO IQ3_XXS and UD-IQ2_XS profiles request a 262,144-token window and 8-bit KV. The page recommends all-resident IQ3_XXS at 24 GB and RAM-offloaded UD-IQ2_XS at 12 GB. The latter places a 10.7 GiB second weight file plus some chat memory in system RAM. Its 248,000-token example names an 8-bit KV cache and a strict 12,288 MiB cap. The setup command locates Unsloth’s drafter, while the capped benchmark footnote identifies the pack drafter. Preserve that distinction by naming the measured artifact and retaining the launch recipe separately. The q4 option belongs in the local comparison matrix, with fit and draft acceptance measured for that format.

The performance table uses one GPU on Linux with CUDA 12.8. A dash marks an unreported source cell. The prompt column’s slash separates prefill input length from decode input length.

| Hardware | Weights and drafter | Prompt | Prefill tok/s | Decode tok/s | Peak VRAM |
| --- | --- | ---: | ---: | --- | ---: |
| RTX 3090 24 GB | GSQ-RCO IQ3_XXS + DFlash-2 | 2,048 / 36 | 3,098 | 239.7 prose, 358.8 code | — |
| RTX 3090 24 GB | GSQ-RCO IQ3_XXS, draft off | 2,048 / 36 | 3,713 | 187.5 prose, 189.0 code | — |
| RTX 3090 24 GB | GSQ-RCO IQ3_XXS + DFlash-2 | 38,800 | 6,436 | 223.1 | — |
| RTX 3090 24 GB | GSQ-RCO IQ3_XXS + DFlash-2 | 200,000 | — | 184.9 | — |
| RTX 3090 24 GB | UD-IQ2_XS + DFlash-2 | 248,000 | — | 189.9 | 21,917 MiB |
| RTX 3090, 12 GiB cap | UD-IQ2_XS + DFlash-2 | 131,072 | 5,812 | 162.4 | 11,846 MiB |
| RTX 3090, 12 GiB cap | UD-IQ2_XS + DFlash-2 | 248,000 | 5,092 | 164.8 | 11,846 MiB |

The short IQ3_XXS pair uses medians of four runs at 300 W, with 36 input and 256 output tokens for decode. Drafting raises the reported decode rate for both workload types and lowers the reported prefill rate for that pair. The longer IQ3_XXS rows use greedy v0.2.0 runs with 256 output tokens inside a 262,144-token window. The full-budget UD-IQ2_XS row uses the median of two runs sampled at temperature 1.0 with 192 output tokens and GPU vision. The capped rows are described as one run with 128 output tokens and a pack drafter, with the peak taken from the highest sampled nvidia-smi value across the run. Those distinct conditions belong alongside any performance comparison. [Tagged Qwen4-35B-A3B guide](https://raw.githubusercontent.com/alesha-pro/Tundra/v0.3.2/docs/models/qwen4-35b-a3b.md)

### MI210/Zen 5 table schema

Daniele’s presentation can lead with the actual deployment identity and then show a fit table and performance table joined by configuration ID. Give each quant and KV dtype its own fit row for each tested placement and filled window. If two boards are active, report memory and expert placement per device. The result cell should state the filled context the run passed and whether the fit included RAM spill. Keep measured host memory distinct from a disk file’s size or an amount allocated for an optional auxiliary model.

| Configuration ID | Host and active GPUs | Physical capacity and enforced cap per GPU | Weight quant and artifact | KV dtype | Configured and filled context tokens | Residency mode | GPU-resident experts per device / total | Host-resident experts | KV placement and GiB by tier | Drafter and vision placement | Peak VRAM per GPU / peak host RAM | Fit result and receipt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Use the same workload in each plain and DFlash2 arm and tie that result pair to the fit configuration. Record the prefill and generation lengths separately. Fix the prompt corpus, sampling settings, cache state, slot count, CPU threads, affinity, software build and memory era. Report prose and code on separate rows and sample memory during both arms. If a changed drafter or vision location changes the budget, record the configuration and peak for each arm. The local cells are pending owner-run measurements.

| Configuration ID | Build, backend and memory era | Workload and cache state | Threads, affinity and slots | Prefill prompt / decode input / output tokens | Repetitions and sampling | Plain prefill tok/s | DFlash2 prefill tok/s | Plain decode tok/s | DFlash2 decode tok/s | Draft acceptance | Per-arm peak VRAM and host RAM | Receipt |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |

### License for source excerpts

MIT License Copyright (c) 2026 Niko1221 and the Strata contributors Copyright (c) 2026 Alexey Fateev (alesha-pro) Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
