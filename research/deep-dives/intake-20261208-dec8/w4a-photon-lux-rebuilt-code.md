# w4a: PHOTON Rebuilt, Lux, and a learned KV compressor (code dive)

- Intake: intake-3714 (paper), intake-3715 (Lux), intake-3716 (PHOTON Rebuilt), intake-3731 (inline @orenoa7 digest)
- Date: 2026-12-08. lane_head: `0c0f96b543f4ce509b2c26cb57637ad4d3c76ce8`
- Lux HEAD: `797e992c29d85b9091c99a7fd56deac0d1c3a99e` (https://github.com/Altena-Works/Lux)
- PHOTON Rebuilt HEAD: `efd1df053737df94b5e3160e5e486eada078c938` (https://github.com/kiyo2010/Fujitsu-Kozuchi-PHOTON-Rebuilt-Ver)
- Local llama.cpp, read-only: `32a68f07aa52a7ece99bcccd365119071bb7feea` (production-consolidated-v11)
- Method: source reading and committed result files. Neither repo was built or run, and no model was loaded.

## Framing questions

1. **What decision could change?** The Stage-3 proposal (D8-21 / K3) closes this family partly because the licences bar reuse. That reason is wrong for this project.
2. **What transfers?** Lux's KV pooling math and frozen-base trainer transfer. Rebuilt transfers as an experiment harness, not as a KV compressor.
3. **What could overturn the headlines?** An evidence-only control for Lux, and our own failed KV-compaction runs on the same hybrid 27B.

## Conclusions

1. **Licence: not a blocker.** Both LICENSE files grant use, copying, modification and redistribution for noncommercial purposes, and list personal use (sections 2-3). Redistribution must keep the notice and mark changes (section 5). No patent rights are granted (section 7).
2. **PHOTON Rebuilt has no llama.cpp diff.** It is a separate program that links stock libllama at 527b671. It does not compress KV: it replaces old text with pooled token embeddings plus a small lexical copy-back.
3. **Lux does compress KV, but its 1M answer also depends on retrieval.** The run re-prefills up to 512 retrieved tokens, resets the GDN state to just after the first 64 tokens, and damps the compressed KV. No evidence-only control was found, so the compressed KV's contribution is unknown.
4. **The learned compressor is worth one gated probe on Qwen3.8-27B.** Do not train it for Qwen4-35B-A3B first: sparse attention already caps the KV each token reads.
5. **Local results are a strong warning.** On Qwen3.8-27B Q8_0 at about 30K tokens, full KV scored 60/60 and both tested eviction methods scored 0/60 at 5x. Learned pooling is a different mechanism, but it has to beat that.

## (a) PHOTON Rebuilt, intake-3716

### Conversion pipeline

| Step | What the code does | Evidence |
|---|---|---|
| 1. Read | Opens the GGUF; split files are merged without requantizing. Requires `token_embd.weight`. | `converter.py` `source_readers`, `merge_source`, `convert` |
| 2. Match | Hashes the source and looks for a sidecar with the same `photon.source_sha256`. | `converter.py` `find_sidecar` |
| 3. Check | `check-portable` compares logits from token IDs and from embeddings on at most 8 tokens. | `Rebuilt/src/convert_unlock.cpp:2525` |
| 4. Calibrate | If no sidecar matches: PyTorch (AdamW, CE + KL) or a native search. Defaults: chunk 64, tail 16, prefix 4, rank 16, 8 steps, on 8 synthetic training rows. | `Rebuilt/converter.py:370`; `Rebuilt/converter.py:334` |
| 5. Pack | `PHOTON1\n`, uint64 JSON length, JSON, 4 KiB padding, then `base.gguf` and `hierarchy.gguf` with SHA-256 digests. | `PHOTON-FORMAT.md`, `bundle.py` |

An unsplit GGUF is stored byte for byte. For a split source, the stored file is a newly merged GGUF, so only the tensor data is preserved.

### What runs at inference

- Each archived chunk is pooled from raw token embeddings: `Rebuilt/src/hiergen_model.h:112`. The base model then runs once per chunk summary, not over the archived tokens: `Rebuilt/src/hiergen_model.h:639`.
- The answer is generated in a second, hard-bounded context: `Rebuilt/src/hiergen_model.h:584`. Original tokens return only through lexical recall: `Rebuilt/src/hiergen_model.h:620`.
- **The native calibration path yields no latent memory at inference.** It searches three scalars and writes zeros to the low-rank tensors (`Rebuilt/calibrate_native.py:42`). The runtime then skips the latent prefix (`Rebuilt/src/hiergen_model.h:594`). Such a bundle answers from recalled tokens, instructions and the recent tail.
- The calibration score does use the prefix (the `teacher != nullptr` branch), so native calibration measures a path that inference does not use.

### Architecture support

The gate is behavioural, not a list: an autoregressive decoder, matching input width, and the logit check. Models with `per_layer_token_embd.weight` get a weaker check and native calibration only. The repo reports use on Inkling-2-Mini, Qwen2.5-0.5B/1.5B and Gemma 4 E2B/E4B. The pinned tree contains `qwen35`, `qwen35moe`, `qwen4exp` and `inkling2-loop`, but I found no reported Qwen3.8-27B or Qwen4-35B-A3B run. Qwen4's n-gram PLE path depends on token identity, so `check-portable` must decide that case.

### Port into our fork

527b671 is not an ancestor of v11. The merge base is `a8dc0e326` (2026-07-16), with 2,986 upstream and 899 fork commits since. Porting the worker is much smaller than that gap suggests.

| Item | Finding | Effort (estimate) |
|---|---|---|
| API shim | 11 names are missing from our public headers: `llama_process`, `LLAMA_PROCESS_TYPE_DECODE`, `llama_embd`, `llama_batch_ext` and seven `llama_batch_ext_*` functions. Their use is confined to `Session` (`Rebuilt/src/convert_unlock.cpp:811`); map them to `llama_batch` / `llama_decode`, including 4-way M-RoPE positions. | 1-2 days |
| MI210 | No custom kernels, so no wave64 or 64 KB LDS work. `--device cuda` needs a device named `CUDA*` (`Rebuilt/src/convert_unlock.cpp:348`); `--device gpu` accepts any GPU backend (`Rebuilt/src/convert_unlock.cpp:487`). | under 1 day |
| Zen 5 | Sidecar math is scalar `std::inner_product`, and embeddings are read from disk per token (`Rebuilt/src/convert_unlock.cpp:130`). Use mmap and AVX-512 dot products. | 1 day |
| Quality checks | Needs full-context, recall-only and latent + recall arms. | 1-2 days plus run time |

**Verdict: `adopt_patterns`.** Reuse the source-hash binding, sidecar format and token/embedding check. Do not port the runtime as a KV feature.

## (b) Lux / PHOTON-R, intake-3715

### Retrofit approach

- Base weights stay frozen and only global-KV layers are wrapped: `Lux/src/photon_r/retrofit/config.py:161`. GDN layers are untouched.
- Each 32-token block becomes two slots whose weights preserve total token mass: `Lux/src/photon_r/torch_core/adapter.py:52`; `Lux/src/photon_r/torch_core/adapter.py:204`. Cold blocks then merge 16 or 32 at a time: `Lux/src/photon_r/torch_core/semigroup_compactor.py:197`.
- Keys are pooled relative to a centre position. A log-mass bias makes a slot count as several tokens.
- The published Qwen3.5-4B adapter holds 128,648 values in a 530 KB file.
- GGUF support is header parsing plus sidecar writing. Actual runs load through Transformers, not ggml: `Lux/src/photon_r/gguf/engine.py:586`. Its own error path says split GGUFs may not load that way.

### What the 1M / 9.59 GB / 57.1 tok/s run does

Shape: Qwen3.5-4B BF16, RTX 5070 Ti 16 GB, one stream, 1,045,458 prompt tokens, greedy, two synthetic needles (one English, one Japanese), one committed row.

| Claim | Verdict | What the code or data shows |
|---|---|---|
| 1M context completes | CONFIRMED in the committed JSON | The full document is prefilled; TTFT is 312.7 s. |
| 100% recall at 1M | PARTIAL | Two needles. The question is known up front, and up to 512 retrieved tokens are re-prefilled next to it: `Lux/scripts/run_qwen35_v04_scaling_5070ti.py:69`. |
| Raw KV restoration supplies the answer | OVERTURNED for this path | Promoted raw KV is demoted again before the answer: `Lux/scripts/run_qwen35_v04_scaling_5070ti.py:187`. The evidence returns as re-prefilled tokens. |
| The hybrid state carries the document | OVERTURNED for this path | GDN state is restored to the post-sink snapshot: `Lux/scripts/run_qwen35_v04_scaling_5070ti.py:190`. The mainstream script keeps document state for flat queries: `Lux/scripts/run_qwen35_v04_mainstream_5070ti.py:230`. |
| 9.59 GB | PARTIAL | Peak PyTorch GPU allocation only. Raw backing defaults to BF16 in host RAM (`Lux/scripts/run_qwen35_v04_scaling_5070ti.py:88`; `Lux/src/photon_r/retrofit/config.py:217`), about 31.9 GiB at this length (derived). k8v4 was measured only to 256K. |
| 313.2x | PARTIAL | GPU-resident slots only. |
| 57.1 tok/s | PARTIAL | The larger of two rates: `Lux/scripts/run_qwen35_v04_scaling_5070ti.py:271`. They nearly agree (57.03 and 57.07). |
| 4.60x decode at 32K | PARTIAL | Lux uses a captured graph; the baseline is eager Transformers. Lux is already 2.89x faster at 1K and 2.65x at 4K, so much of the gain is probably the runtime. |
| TTFT | PARTIAL | Lexical indexing finishes before the timer starts: `Lux/scripts/run_qwen35_v04_scaling_5070ti.py:116`; `Lux/scripts/run_qwen35_v04_scaling_5070ti.py:123`. Graph capture (0.11 s at 1M) is also excluded. |
| Graph matches eager | PARTIAL | Top-1 matches 32/32, but the largest logit difference is 12.25 (`Lux/figures/measured/qwen35_5070ti_v04_scaling_raw.json:5`). Anything above 0.25 only warns (`Lux/scripts/run_qwen35_v03_cudagraph_5070ti.py:234`). |
| Overall 62.35 vs 54.58 | PARTIAL | Full KV gets 0 on the group where it runs out of memory. Without that group: Lux 60.0, full KV 60.6 (derived). |

The damping at `Lux/scripts/run_qwen35_v04_scaling_5070ti.py:189` multiplies compressed-slot odds by about 0.0025. Those slots also carry a log-mass bias, so they are weakened, not removed. That is why an evidence-only arm is needed. Lux's own compressed-only check fails (KL 0.855 nats, top-1 77.6%): `Lux/figures/measured/qwen35_5070ti_v07_raw.json:111`.

### Hybrid GDN handling and a likely defect

- The benchmark scripts carry GDN state in a Transformers `DynamicCache`. The shipped `PhotonREngine.generate()` passes no such cache in prefill or eager decode: `Lux/src/photon_r/engine/runtime.py:193`; `Lux/src/photon_r/engine/runtime.py:285`. From reading the code, GDN state would not persist between calls on a hybrid model. This was not run.
- The co-refresh sequence exists only in the benchmark scripts. `lux gguf-run` does not reproduce the published quality path.
- Qwen3.5 and Qwen3.8 share the full-attention-every-fourth-layer layout, so the adapter idea fits. On QSA models, the proxy contains no indexer handling and substitutes its own attention; real-weight runs on those models are listed as not done.

### Zen 5 and MI210 feasibility

- **Zen 5:** CPU is the default device, but the fast decoder is GPU-only (`Lux/src/photon_r/torch_core/cuda_graph_decode.py:299`). CPU runs use eager PyTorch, which is useful for checking math, not for speed. Fix the cache defect first.
- **MI210:** `torch.cuda.CUDAGraph` and the triangular-solve GDN prefill need testing under ROCm PyTorch. The bench scripts also check for an RTX 5070 Ti. 64 GB HBM makes the 16 GB memory headline less relevant; total bytes read per token matters more.

**Verdict: `adopt_component`, limited to the pooling math and the stage-2 trainer** (`Lux/src/photon_r/retrofit/trainer.py:613`). Do not adopt the runtime or cite its 1M result as KV-compression quality.

## (c) Learned KV compressor, intake-3714 + intake-3731

### What the sources support

- The paper trains 600M-1.2B hierarchical models. It supplies the chunker, converter and recursive-loss ideas, not evidence for a frozen 27B.
- The inline digest stays **stage1-unverified**. Its settings are design inputs only: 10:1 pooling, exact 1,024-token window, 12% landmarks, compression after prefill, about 2.9 MB exported. The 12.53M trained parameters include a reconstructor, which probably explains the size gap.
- Inkling-2-Mini has no RoPE (`rope.dimension_count` 0 in our GGUF). Qwen3.8-27B rotates 64 of 256 head dimensions, so keys must be moved to a common position before pooling.

### Local model shapes (GGUF metadata)

| Model | Full-attention layers | KV per token at f16 | Attended cells per decode token | Priority |
|---|---|---|---|---|
| Qwen3.8-27B | 16 of 64 | 16 x 4 heads x 256 x 2 x 2 B = 65,536 B | all | first |
| Qwen4-35B-A3B | 10 of 40 | 10 x 2 heads x 256 x 2 x 2 B = 20,480 B | at most 2,051 per layer (top_k 2048, ratio 4) | hold |

For Qwen4, compression would mainly save capacity (20 GiB at 1M, f16) and indexer scanning. It must also keep the index cache aligned: `llama.cpp/src/models/qwen4exp.cpp:929`; `llama.cpp/src/models/qwen4exp.cpp:345`. The digest's author also expects a smaller benefit there.

### Ceiling on Qwen3.8-27B decode (derived, not measured)

Assumes one stream, decode limited by bytes read, the whole 29.05 GB Q8_0 file read per token, and no compressor or gather cost. The kept fraction is the 1,024-token window plus 12% landmarks plus one-tenth of the rest.

| Context | KV kept | f16 KV | Ceiling | q8_0 KV | Ceiling |
|---|---|---|---|---|---|
| 32K | 0.233 | 2.15 -> 0.50 GB | 1.06x | 1.14 -> 0.27 GB | 1.03x |
| 128K | 0.214 | 8.59 -> 1.84 GB | 1.22x | 4.56 -> 0.98 GB | 1.12x |
| 256K | 0.211 | 17.18 -> 3.63 GB | 1.41x | 9.13 -> 1.93 GB | 1.23x |

So a 32K result cannot justify this on speed. The case is 128K-256K, or fitting more long sessions in memory. The digest's +77% should not be expected here.

### Colab single-GPU training spec

| Item | Spec |
|---|---|
| GPU | One 96 GB card (Colab G4 / RTX PRO 6000, intake-3729). BF16 27B weights are about 54 GB (estimate). |
| Frozen | All base weights, all 48 GDN layers and their states, the MTP head. |
| Trained | 16 full-attention layers. Per KV head: 10 position logits, a salience score, and rank-22 residuals for K and V. The residuals are 1,441,792 values = 2.88 MB at f16. Initialize the residuals to zero so step 0 is plain pooling. |
| Pooling | Move K to the chunk's centre position, pool with weights summing to 1, rotate back. Add log(chunk mass), shared across heads. |
| Kept exact | First 64 tokens, last 1,024 tokens, and landmarks at 12%. |
| Landmark rule | Rare tokens **plus digits, identifiers and their neighbours**. A frequency-only rule can drop digits, which is how local eviction failed (`6910` for `6906140`). |
| Step | Prefill without gradients, compress, then run a 512-1,024-token suffix with gradients through the compressor. The teacher is the same suffix on exact KV. |
| Loss | Full-vocabulary KL + 0.1 CE + 0.1 attention-output MSE. Add the recursive loss only if slots are ever merged twice. Weights are starting points. |
| Data | 8K/32K/64K mix of code, documents, multi-turn tool logs and synthetic retrieval. Exclude LongBench, RULER seeds and the local 60 items. Lux's stage-2 calibration draws on LongBench v1 (`Lux/scripts/run_qwen35_v07_5070ti.py:617`); do not copy that. |
| Schedule | 100-step smoke, then up to 1,000 steps. AdamW, peak LR 8e-4, checkpoint every 100 steps. |
| GPU time | **Estimate:** smoke 1-2 h; main run 6-12 h; three ablations 9-18 h; total 16-32 GPU-h, about 145-350 Colab units at 9-11 units/h. Replace this with measured step time after 20 steps. |
| Returned files | Compressor safetensors, config, source checkpoint revision, data manifest, seed, loss log, SHA-256. No reconstructor. |

Stop the Colab run after the smoke if held-out KL is not at least 30% below zero-step pooling.

### Local validation, in order

1. **Parity:** compressor off gives identical logits; C++ and PyTorch compressor outputs agree on captured KV.
2. **KLD:** teacher-forced on Q8_0 against exact KV, with the A/A floor. Training uses BF16, so the Q8_0 gap must be measured.
3. **Quality:** the frozen 60-item set first, needing at least 57/60 against full KV 60/60. Then RULER and LongBench at 32K/128K. Stop at 30 items if 57/60 is unreachable.
4. **Controls:** exact KV; window + landmarks only; untrained pooling; trained pooling; evidence-only retrieval. Trained pooling must beat the second and third.
5. **Speed:** MI210 and Zen 5 decode tok/s, TTFT and compaction time at 32K/128K/256K, np 1, exact vs compressed, with threads and KV type stated. Production uses DFlash2 on the 27B, so test acceptance too.

### Prior local evidence

Source: `handoffs/archived/2026-11-pre-reset/long-context-program.md:913-921` and `handoffs/active/long-context-program.md`.

| Run | Result | Meaning here |
|---|---|---|
| AM-PORT-2, 27B Q8_0, ~30K tokens, 5x | full 60/60; strided + constant beta 0/60; Expected Attention 0/60 | 4.7x is in the range that failed. |
| AM-PORT-2B ladder | at keep 0.8: strided 45/60, Expected Attention 1/32 | Even mild eviction failed on digits. |
| AM-PORT-3 fitted beta + values | filed as fail; result file no longer at its recorded path, values not checked | Closest local relative of learned values. |
| LC-BM25-REPLAY-HARNESS-SCREEN-1, Qwen4-35B-A3B | DROP: +2.5 pp against a 3.0 pp gate | Replay was added to full context, so it does not directly test Lux's replacement design. |

`EA-POOL-SCREEN` is still open and asks whether scoring or eviction itself causes the failure. Read its answer before spending Colab time.

## KV-cache insertion seam (llama.cpp v11)

1. **Trigger:** after the last prefill ubatch and before the first decode, as a pending cache rewrite. The existing K-shift path is the model: `llama.cpp/src/llama-kv-cache.cpp:1045`; `llama.cpp/src/llama-kv-cache.cpp:2854`.
2. **Scope:** only the attention half of hybrid memory: `llama.cpp/src/llama-memory-hybrid.cpp:235`. Do not call hybrid `seq_rm`; it asks recurrent memory first and can refuse: `llama.cpp/src/llama-memory-hybrid.cpp:161`.
3. **Rewrite:** read K/V, undo rotation to the chunk centre, pool, add residuals, rotate, write. Stored K is already rotated: `llama.cpp/src/llama-graph.cpp:3594`. The read side is `llama.cpp/src/llama-kv-cache.cpp:1676`.
4. **Pack cells:** `n_kv` follows the highest used cell, so freeing cells in the middle saves nothing: `llama.cpp/src/llama-kv-cache.cpp:1534`.
5. **Mass bias:** write log-mass where the mask writes zero: `llama.cpp/src/llama-kv-cache.cpp:2158`. Do not use `kq_b`, which disables flash attention: `llama.cpp/src/llama-graph.cpp:3242`. An unmerged, default-off patch already does this per cell: `llama.cpp/src/llama-kv-cache.cpp:1762` @ `379bf8695`.
6. **Keep the bias shared across heads.** Local AM-PORT-3 notes say the HIP flash-attention selector refused per-head masks. Every fused MI210 and CPU path must also be checked for honouring finite mask values.
7. **State:** save/restore, context shift, prefix reuse and speculative rollback must refuse or carry compressed cells. The chunk-KV API already refuses hybrid memory: `llama.cpp/src/llama-context.cpp:5200`.

The model call site is `llama.cpp/src/models/qwen35.cpp:400`. The per-token attention graph needs no new op. **Estimate:** 5-8 days for a default-off experimental version on both backends, after training passes.

## Derived Actionables Ledger

| ID | Source | Owning handoff | Task | Hardware |
|---|---|---|---|---|
| A-W4A-1 | 3714, 3715, 3716, 3731 | long-context-program.md | Amend D8-21/K3 before approval: remove the licence reason and replace closure with the gated probe below. | none |
| A-W4A-2 | 3715 | long-context-program.md | Offline on captured 27B KV: Lux-style pooling vs window + landmarks, measured by attention-output error. No training. Gate: EA-POOL-SCREEN read. | Zen 5 |
| A-W4A-3 | 3714, 3731 | long-context-program.md | Colab smoke, then main run per the spec. Gate: A-W4A-2 pooling beats landmarks-only. | Colab 96 GB |
| A-W4A-4 | 3731 | long-context-program.md | Default-off compaction graph plus forward-port of `379bf8695`; validate in the order above. Gate: A-W4A-3 passes. | MI210, Zen 5 |
| A-W4A-5 | 3716 | long-context-program.md | Optional: shim the worker and compare recall-only with latent + recall. Low priority. | Zen 5, then MI210 |
| A-W4A-6 | 3731 | long-context-program.md | Hold a Qwen4-35B-A3B compressor. Reopen if 1M KV capacity or indexer scan time becomes the limit. | MI210 |

A-D10-2 (obtain and read both licences) is answered by this dive.

## Repo files worth noting

- Lux: `docs/architecture_and_internals.md`, `docs/benchmarks.md`, `figures/measured/*.json` (raw results), `artifacts/photon_r_qwen35_4b_v07.safetensors`, `tests/test_math_invariants.py`.
- Rebuilt: `PHOTON-FORMAT.md`, `CUDA.md`, `CHANGELOG.md`, `tests/reading_comparison.py`, `runtime/provenance.json`. The `runtime/` benchmark worker needs an original backend that is not bundled.

## Dive-Surfaced Sources

| URL/ID | Bearing entry | What it would settle | Recommend |
|---|---|---|---|
| https://github.com/kmizu/photon-plugin | intake-3715 | The retrofit design Lux credits | ingest-and-dive |
| https://aclanthology.org/2026.acl-long.1778/ | intake-3714 | Whether the ACL version changes the arXiv v2 results | ingest-and-dive |
| https://huggingface.co/Kiyo1130/Inkling2-mini-unlock-PHOTON | intake-3716 | The only published trained sidecar (112 steps, chunk 512) | decline unless A-W4A-5 runs |

## Not verified

- No build, model run, speed or quality test was done for either repo.
- The Lux cache defect and native-calibration behaviour come from reading code.
- All port times, GPU-hours and speed ceilings are estimates or derived figures.

Artifact audit: clean
