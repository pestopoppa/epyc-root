# Stage-2b Wave-2 dive w2d — Nested-MoE docs (run intake-20261225-dec25, wave 2/4, stage2-quality/v1)

Three Wave-2 expansions of the Nested-MoE repository (Apache-2.0, LICENSE extra inspected for all three) were read in full through the read-receipt tool, together with the rendered GitHub companion pages. They answer the Wave-1 questions raised by intake-4645 (Qwen3.6-35B-A3B card) and intake-4649 (GLM-5.3-Flash card): how the device footprint is computed, how the expert order is built and sliced, and what the validation suite actually proves.

<!-- ENTRY: intake-4682 -->
## intake-4682 — docs/MEMORY.md: How many experts fit on each GPU?

**Verdict:** worth_investigating · **Relevance:** high · FULL, dive-verified.

The `nmoe memory` planner is a pure arithmetic tool. It takes a per-GPU capacity, subtracts an operator-supplied runtime allowance, and returns the largest eligible ranked prefix by exact byte count computed from parameter dtypes, running offline and allocating zero tensors. The worked example makes the contract concrete: Qwen4-35B-A3B on a 24 GiB card with a 4 GiB allowance and host-side n-gram selects M56 at 19.19 GiB, while `--any-count` relaxes the benchmarked-size restriction to M59 at 19.89 GiB (which carries zero published scores). The reference table uses a 4 GiB reserve for devices up to 32 GiB and 8 GiB above, and the authors flag these as illustrative values to replace after profiling prompt length, batch size and image resolution.

For our stack the key point is the accounting split. Weights are byte-exact; everything else — KV caches, activations, transfer buffers, dtype conversions, allocator overhead and the longest intended request — lives in the allowance the operator chooses. `--profile` emits PyTorch allocator counters (allocated, peak allocated, peak reserved) per device, which ROCm PyTorch exposes through the same `torch.cuda` namespace on MI210, so the same profiling recipe should port directly to gfx90a. The Qwen3.6-35B-A3B row (1×16 → M16 at 9.11 GiB, 1×24 → M48 at 16.61 GiB, 1×48 → M128 at 35.37 GiB) is the nearest published point to a single 64 GB MI210; extrapolating the slope between M48 and M128 (≈0.235 GiB per retained expert at BF16 on one device) suggests roughly M192 fits under a 56 GiB weight budget, but that is our estimate and the planner must be run to confirm. The layer split places the vision model, embedding and output head on GPU 0, so the busiest-GPU figure already contains those extras.

Other details worth carrying forward: GLM loads hyper-connection projections at BF16 and routers at FP32, so stored and loaded sizes differ and `dtype_adjustment_bytes` reports the delta; DeepSeek-V4.1-Flash requires counts divisible across TP ranks, and at four ranks M192 needs ≈88.00 GiB per rank, which is why the 4×96 example falls back to M144. The measured Qwen4 TP2 BF16 load series (5.43 GiB at M16 through 12.94 GiB at M80 and 33.59 GiB at M256) shows a near-linear ≈0.12 GiB per expert per GPU, a useful sanity line for any GGUF-side estimate. The Qwen4/Qwen3.8 `--mmap-ngram` host mapping (38.15 / 95.37 GiB) would compete with co-resident GGUF roles in EPYC DDR5 and is only relevant if we pick those backbones. Next step (ledger w2d-A1): run the planner offline for 1× and 2× MI210 and add measured frontdoor KV (q4_0 K / f16 V at configured context and slots) as the allowance.

<!-- ENTRY: intake-4683 -->
## intake-4683 — docs/METHODS.md: One order per layer, one recovery run

**Verdict:** adopt_patterns · **Relevance:** high · FULL, dive-verified.

**Ranking criterion.** Stage 1 orders experts with every routed expert present. Per layer, each original top-k expert's contribution is its output scaled by its routing weight on the layer's current input; shared experts stay resident and sit outside the deletion calculation. With `G[i,j]` the summed pairwise inner product of contributions over sampled positions, adding expert e to deleted set D costs `G[e,e] + 2·Σ_{j∈D} G[e,j]` in squared reconstruction error. Cross terms keep their sign, so two experts that partially cancel can be removed together cheaply — a meaningful improvement over frequency- or norm-based pruning. Selection is constrained: a candidate is admissible only if the normalized energy it retains at reasoning/answer endings is at least the energy retained on reference response positions, and the lowest all-position cost among admissible candidates wins, with native ID as tie-break. Statistics are re-collected at each chosen boundary with the shrunken subnet, earlier deletions are replayed, and the reversed deletion sequence becomes the retention order. Qwen4 calibration used 300 Vision-SR1-47K examples on a stride-four grid of 158,026 positions with 390 endings.

**Recovery.** Stage 2 samples two distinct widths per update, distils both from offline full-teacher responses with a summed forward KL normalised by twice the scored-token count, and applies an overlap gradient mask: when the smaller subnet's independent generation passes the answer checker, only the larger branch's direct weight-gradient on shared routed experts is suppressed, keeping router and input gradients. This is relevant only if we run our own recovery on Colab; the released checkpoints already embed it (125-update Qwen4 schedule).

**Export metadata and router behaviour.** A size-b export takes the first b ranked experts per layer, re-sorts them by ascending native ID for compact storage, and slices expert tensors and router rows with that identical list, keeping every channel inside each expert. Calibration is reused for every size, including sizes between training points. Compact indices may shift when a prefix grows while native sets remain nested, so the export manifest has to carry native IDs. Layout rules cover fused stacks, per-expert tensors, router biases and quantization scales (GLM keeps three dense layers; DeepSeek keeps DSpark), and export checks exercise all eight geometries on small inputs. Router renormalization follows from the slice: top-k and softmax run over the retained router rows, which is exactly what `compare_prefix.py` validates against a live full router restricted to the same set. The precise normalization formula lives in `layout.py` and model code, so that claim is PARTIAL.

**Stack transfer.** Since an export is a plain Qwen3.5-MoE geometry with fewer experts, GGUF conversion for the llama.cpp frontdoor should follow the standard converter with a smaller expert count, and fewer experts directly shrinks `-ncmoe` offload volume on the MI210 hybrid path. Ledger w2d-A2 gates conversion on route/logit agreement with `compare_prefix.py` before quantization.

<!-- ENTRY: intake-4684 -->
## intake-4684 — docs/VALIDATION.md: Check your installation and exports

**Verdict:** adopt_patterns · **Relevance:** medium · FULL, dive-verified.

The validation story is structural and reproducible on CPU. The pinned CPU suite (Python 3.11, `tests/test_training_workflow.py` and `tests/test_workflow.py`) uses a randomly initialised small Qwen3.5: it ranks experts, trains two updates, checks restart determinism, and asserts that exporting M3 directly equals exporting via M10; the serving test asserts M77 direct equals M77 via M128 using a localhost mirror. `examples/check_export.py` recomputes the selected expert IDs for all 2,198 supported sizes across eight models, and reference manifest hashes are published for 24 exports. Both `nmoe verify` and the checker hash weight files by default. For Qwen4, chained shrinking 80 → 77 → 40 → 16 reproduced direct-export hashes byte for byte, which is strong evidence that prefixes are truly nested on disk.

The expected outputs for the real-prompt controls are explicit: the chart question returns `B` and the arithmetic question returns `5`; both prompts were checked on 24 exports across all eight models on CPU, with DeepSeek on its reference implementation. The authors scope these as smoke checks, and quality evidence is confined to the 71 benchmarked sizes (15 for Qwen4). The documented delivery path was exercised through a local HTTP mirror, so live Hub download and multi-GPU serving are open items for any Stage-3 probe.

For us this is a ready-made admission gate (ledger w2d-A3): `nmoe verify`, `check_export.py` against the release table, and the two-prompt smoke on EPYC llama.cpp after GGUF conversion, with the manifest hash recorded beside the GGUF hash in the registry. That gate costs minutes of CPU and catches wrong orders or truncated shards before any benchmark spend on MI210 or Colab.

## Actionable ledger summary

- **w2d-A1** (stage3_candidate): offline `nmoe memory` placement for Qwen3.6-35B-A3B on 1× / 2× MI210 plus measured frontdoor KV allowance.
- **w2d-A2** (stage3_candidate): prefix export → GGUF conversion with route/logit parity check before quantization; feeds `-ncmoe` hybrid sizing.
- **w2d-A3** (adopt_patterns): manifest-hash + ID-recompute + two-prompt smoke as the Nested-MoE admission gate.

Expansion decisions: zero unseen GitHub/HF links were assigned to this worker, so the decision list is empty.
