# QUANT-LOOPCHK-QWER-ACC-1 — Guard Upgrade, GGUF Tensor Audit & INT3 W3G128 Feasibility Memo (2026-12-02)

- **Code & Tests:** `epyc-inference-research@90cf4cd17` (`scripts/benchmark/quant_loopchk.py`, `tests/test_quant_loopchk.py` — `28/28` pytest PASS, `ruff` clean).
- **Receipt JSON:** `repos/epyc-inference-research/data/c26-campaign-20261130/QUANT-LOOPCHK-QWER-ACC-1.json`.

## 1. `quant_loopchk.py` 3-Bit Reasoning-Accuracy Collapse Guard (QWER `2612.01177`)
- Added `GateThresholds` fields `low_bit_bpw_threshold=3.5`, `accuracy_drop_flag_pp=5.0`, `accuracy_drop_fail_pp=10.0`, plus `evaluate_reasoning_accuracy_guard()` and `make_qwer_flat_length_collapse_fixture()`.
- For any arm with `candidate_bpw <= 3.5`, `evaluate_arm_pair()` now fails closed unless BOTH KLD (`external_kld` or teacher-forced KLD) AND paired reasoning-accuracy labels (`correct`/`passed`/`is_correct`/`score`) are supplied.
- Even when generation length (`+3.1%`), cut-off rate (`0%`), and hard-loop rate (`0%`) stay flat, a `-22.5 pp` QWER-style collapse is detected `100%` (`FAIL`), and a `-6.0 pp` drop triggers `FLAG` (`WARN` at aggregate level).

## 2. Read-Only GGUF Tensor Audit on `Qwen3.6-35B-A3B` (Unblocks `P9` `QUANT-SHEXP-MTP-AB-1`)

Verified `llama.cpp/src/llama-quant.cpp:307` (`quantize &= name.find("ffn_gate_inp.weight") == std::string::npos`) protects **only** `ffn_gate_inp.weight` by default — neither `ffn_*_shexp` nor `nextn`/`mtp` weights are protected.

| Model GGUF (753 tensors) | Total MiB | `ffn_gate_inp` types | `shexp` types (MiB / %) | `nextn`/MTP types (MiB / %) | Cost to promote `shexp + nextn` -> `Q8_0` | Cost to promote `shexp + nextn` -> `F16` |
|---|---:|---|---|---|---:|---:|
| `Qwen3.6-35B-A3B-MTP-Q8_0.gguf` | 36,039.45 | `80 F32`, `2 BF16` | `123 Q8_0`, `40 F32`, `1 BF16` (`123.34 MiB`, `0.342%`) | `1 Q8_0`, `3 F32` (`8.52 MiB`, `0.024%`) | `~0 MiB` (already `Q8_0`) | `+122.65 MiB` (`+0.34%`) |
| `KnowLine-35B-A3B-Gen1.Q4_K_M.gguf` (stock `Q4_K_M`) | 20,697.09 | `82 F32` (**protected**) | **`102 Q4_K`, `21 Q6_K`**, `41 F32` (`67.26 MiB`, `0.325%`) | **`1 Q4_K`**, `3 F32` (`4.52 MiB`, `0.022%`) | **`+59.83 MiB` (`+0.29%`)** | **`+182.73 MiB` (`+0.88%`)** |

- **Actionable `P9` input:** Stock `llama-quantize` quantizes all `123` `ffn_*_shexp` weight matrices and `nextn.eh_proj.weight` down to `Q4_K`/`Q6_K`. Forcing them back to `Q8_0` via `--tensor-type ffn_.*_shexp\.weight=q8_0 --tensor-type nextn\..*\.weight=q8_0` costs only **`+59.83 MiB` (`+0.29%`)** on a `20.7 GiB` `Q4_K_M` file. Tenet's de-refusal SCR layers (`22–29`) remain explicitly excluded.

## 3. ROCm `gfx90a` + Zen 5 AVX-512 `INT3 W3G128` GEMV (`GPTQ-HIP` / `LAQuant`) Feasibility
- **MI210 (`gfx90a`, CDNA2):** No native INT3 tensor-core instruction; `W3G128` requires a custom 3-bit unpack + group-128 affine scale/zero dequant into `fp16`/`q8_1` inside `ggml-cuda/mmvq.cu`. Stock `llama.cpp` already ships mature `gfx90a` MMVQ kernels for `Q3_K` (`3.4375 bpw`) and `IQ3_S` (`3.4375 bpw`) with zero GGUF format churn.
- **EPYC 9655 (Zen 5 AVX-512 VNNI):** `C27-r7-CPU` Wave 14 (`1818711cf`) already ships default-ON `GGML_IQK_IQ3S_ZMM=1`. Unpacking unaligned 3-bit GPTQ `W3G128` across 32-bit AVX-512 lanes adds shift/shuffle overhead unless repacked into 128-element interleaved tiles.
- **Verdict:** **`HOLD_W3G128_UNTIL_LAQUANT_CODE_RELEASE_AND_P9_SHEXP_RESULTS`**. Evaluate `IQ4_XS`/`Q4_K_M` + `shexp`/`nextn` `Q8_0` override (`P9`) and `IQ3_S` behind `quant_loopchk.py`'s new accuracy-collapse guard first before authoring any custom `W3G128` `GPTQ-HIP` kernel.
