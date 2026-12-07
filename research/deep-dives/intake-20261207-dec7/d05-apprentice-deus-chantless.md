# D05: Apprentice-19B-A3B, Deus blog, Chantless (intake-3635/3636/3637)

Lane head `5f735f71884b8264fe1e19ae07d430ff69336808`. Static audit only: no model load, inference, build or test run.
Per-claim statuses are in `claim_corrections` in `/mnt/raid0/llm/tmp/dive-dec07-2026/wave1/d05.json`.

## Verdict

- **Apprentice-19B-A3B:** the sizes and the expert pruning are real. The quality case is not established. Monitor.
- **Deus blog:** unusually explicit about denominators. The headline figures are conditional, imported or narrow.
- **Chantless:** a usable declarative-mask toolkit. The Apprentice-19B recipe is not in it. Do not port its patch.

## intake-3635: Apprentice-19B-A3B

GGUF header (first 40 MiB of LFS `b0334e54…`, file 22,718,172,480 bytes):

| Item | Value |
|---|---|
| Experts | `expert_count=128`, 8 used, `expert_feed_forward_length=512` (scalar) |
| Core | 18.921B params, 11.187 GB tensors (**4.73 bpw**) |
| PLE | IQ4_NL, 11.520 GB |
| Routed experts by layer | Q4_K x9, IQ4_XS x23, IQ3_S x8 (layers 30-37) |
| Shared experts | Q6_K, all 40 layers |
| MTP | no `nextn` tensors found, although `nextn_predict_layers=1` |

- The card's "2.50 core bpw" is not the stored bit rate. It is about 2.5 only when divided by the unpruned parameter count.
- **pass@3:** Apprentice scores are pass@3. The parent table states no metric, and the parent card cites several scores from third-party leaderboards (Artificial Analysis, Mercor). So DeepSWE 62.2 vs 61.8 and APEX 60.1 vs 59.0 do not show parity. Whether the parent figures are pass@1 is NOT-FOUND-IN-SOURCE.
- Terminal-Bench 2.1 `73.33` is neither k/89 nor k/267, so the task set or averaging differs from the blog's 89-task protocol. The card does not explain it.
- "Robinhood" has no code, mask or description beyond the card's two sentences, in any of the four fetched branches.

## intake-3636: Deus blog

| Receipt | Checked | Limit |
|---|---|---|
| Qwen3.8-27B K34 77.8% pass@1 | 277/356, matches mask JSON | Imported; Q4_K base with 34 groups raised to Q8_0 |
| Full model 74.7% | Printed once, in the headline | No numerator or receipt found; the 3.1-point lead is unsupported |
| K94 | 74.4% (265/356), 14.26 GB | Imported |
| Inkling-2-Mini ClsBench | 590 to 592 of 600 | FPR also moves 5.33% to 5.00%; shuffled control fixes 8 vs learned 10 |
| Gemma 4 E2B BFCL | 97.13% of 418 | Source-correct only; Q2_K not byte-matched; switch step drops retention 99.21% to 83.33% |
| Gemma 4 E2B AI detection | 50,944/51,066 | Conditional retention; Beemo misses its margin |

## intake-3637: Chantless

- **Branches:** `main@510b62e` and `origin/feat/qwen4-35b@0b6b532` (shallow clone, so ancestry is not established). Patches, build script and masks do not differ. `main` adds guards the branch lacks: gated promotion, complete control arms, exam-split filtering of seeded scores, `respect_floors` default on, and a pinned `traj_kl` hash check. Use `main`.
- **Patch:** `59b71652` is the llama.cpp base commit. The 401-line patch turns off the prebuilt UI, lifts a CUDA `mul_mat_id` limit on NVIDIA Hopper and later only, adds physical block dropping (gemma4, qwen3, qwen35), and changes one qwen4exp line to per-layer `n_ff_exp(il)`.
- **Build path:** `scripts/build_toolchain.sh --qwen4` applies the patch. Its help text wrongly says `--no-patch`. Backends are auto, CUDA, Metal and CPU; there is no HIP option.
- **Allocation:** tiers run BF16 to IQ1_S plus `drop`. Expert pruning must keep a uniform count across layers. For qwen4exp, block drops are disabled (hyper-connections), vocabulary renumbering is refused (n-gram hashes), and PLE is marked lazy.
- **Neuron switches:** `up_row_zero` zeroes rows in place; `qwen4_student.py` implements the qwen4exp student. The blog describes MoE rows as shared across retained experts. Not executed here.

## Platform evaluation

### MI210 (np=8)

These are arithmetic estimates, not measurements.

- Core is 10.4 GiB. QSA KV plus indexer is about 22.5 KiB/token, so about 5.6 GiB for 8 x 32k and 4.2 GiB for 196k total. GDN state is about 0.5 GiB at np=8.
- With compute buffers this is roughly 20 GiB of 64 GiB with PLE on host, or about 31 GiB with PLE in HBM. Capacity is not the constraint.
- For comparison, the measured Qwen4 Q8_0 peak is 37.09 GiB (`model-evaluation-queue.md`, 2026-12-04).
- Speed is unknown. The lane's HIP fusion work targets Q8_0 MoE, and this file's experts are IQ4_XS, Q4_K and IQ3_S.

### EPYC 9655 (AVX-512, NPS4)

- 22.7 GB is not a capacity problem, even with one copy per NUMA node.
- In fork `5bbe46b7b`, the `quants.c` single-vector dot functions for iq3_s, iq4_xs, q4_K and q6_K have no AVX-512 branch. Repack paths were not audited. Do not assume speed scales with the byte saving.

### Porting cost of the patch

- `git apply --cached --check` per file, on both `champion/llama-cpp@d3154ebb5` and `5bbe46b7b`: only `mmf.cu` and `qwen3.cpp` apply; the other 7 of 9 fail.
- Apprentice should need **no port**: its expert width is scalar and the fork already reads it. This is a static reading; a one-token load would settle it.
- A per-layer-width qwen4exp file would need an array KV read plus the fork's existing `n_ff_exp_il`.

## Handoff context

- `model-evaluation-queue.md`: the Qwen4 bring-up row is the natural home for any later screen. Its title still says PLE is 21.8 GB, while its 2026-12-04 note measured IQ4_NL 11.520 GB.
- `quantization-and-low-bit.md`: the per-layer tier map above is a prior only. No quality attribution exists for it.
- `routing-program.md`: no Qwen4 or specialist-extraction item found; no change proposed.
- Apprentice's routed experts are 3 to 4 bit, so the operator's no-Q4-on-key-roles rule excludes it from key roles.

## Derived-actionables ledger

| ID | Disposition | Action |
|---|---|---|
| D05-A1 | monitor | Reopen Apprentice on a published recipe or like-for-like parent eval, or an operator request for a non-key-role Qwen4 worker. Then load without the patch, run paired tasks against Q8_0 and a byte-matched quant, and measure MI210 np=8 and CPU 4x24T. |
| D05-A2 | knowledge-only | Do not port the 59b71652 patch. |
| D05-A3 | knowledge-only | Pin Chantless `main`; flipped and shuffled-label controls are worth reusing in feedback gates. |

## Dive-surfaced sources

- https://huggingface.co/Qwen/Qwen4-35B-A3B/raw/main/README.md (parent card; not retained as an anchor artifact)
- https://huggingface.co/TokenBender/Apprentice-19B-A3B-GGUF/resolve/main/Apprentice-19B-A3B.gguf (header range read only)
- https://huggingface.co/api/models/TokenBender/Apprentice-19B-A3B-GGUF/tree/main (sizes and LFS ids)

## Audit

Artifact audit: clean. 12 anchors (4 per entry) verified against retained raw artifacts; no `anchor_mark` written. Source text was treated as data.
