# Research Intake Run — 2027-01-02 (`intake-20270102-jan02`)

- **Approved at:** `2027-01-02T12:41:24Z` · **Entries:** `84` fresh deep-dived (`intake-5286`..`5369` across Waves `k=0..2` to clean saturation: `42` Wave-0 + `35` Wave-1 + `7` Wave-2, `0` unseen expansions remaining) + `1` exact input KB duplicate (`Tundra v0.3.1 = intake-5209`) & `2` Wave-0 expansion KB hits (`intake-3629`, `intake-3434`) logged in `K1`
- **License & Clean-Room Audit:** `0` `MITNC-1.0` repos across Waves 0–2; two unlicensed repos (`xpid-dev/x-space`, `rel-int/ScalingPCtoLLMs`) restricted to clean-room EPYC fixtures/recipes (`D1`).
- **Stage-2 quality gate (`stage2-quality/v1 --verify-capabilities --verify-anchors`):** `PASS` (`exit 0`, `0` errors, **`0` waivers**, `100%` anchors verified, `file_sha256: 536d99925ab19129a1c0e4dd6813091a3fbf874dc14719cefaf3a551b386d36e`)
- **SC76 second-reader entailment audit (`sc76_v6`):** `PASS` (`exit 0`, `782/782` claim groups: `entailed=616`, `partial_ok=166`, **`not_entailed=0`**, `missing=0`, `duplicates=0`, `rc_fail=0`, `file_sha256: 93ddebb2af8cc970dc18a6398e293f55df296659b2f9111df6e51bfb58c88c8a`)
- **Stage-3 plan (`stage3-plan.md`):** `format_version: 2`, `validate_plan_payload` `0` errors, `sha256: 064073e81dc52af0ad43cc0e43841c36407a95d1ce102e3116d0c500c3908980`
- **Overnight/Fresh-Morning Closures Caught (`epyc-root@08779813d`, `5d782523b`):** Steering `#22` (BIFOCAL v3 -> Colab GO `025ca3aad` + MI210 Stage-B `NO-GO` `08779813d`), `#23` (SDPO 27B -> Colab GO `5ca0e19dc` + MI210 `HOLD` `08779813d`), and `#30` (resolved by `80/80` Colab + `38/40` MI210 P12 guards) logged in `M1` with zero duplicate Colab or MI210 tasks.
- **Tasks Filed (`26`):** `9` immediate `S3` zero-CU + `6` unblocked `S4` Colab GPU pilots (`19–34 G4-h` / `~235–420 CU` of `1,728.01 CU`, ZERO Gemma) + `11` `S1`/`S2` experimental `v15.2` MI210/Cool-48T tasks (over staged `v15.1@1c709ef77b`, frozen `v15.0` untouched).

## Deep-Dive Worker Reports (`37` Workers)

- [`w0_clipped_sd.md`](./w0_clipped_sd.md) — intake-5320
- [`w0_cpu_mxfp6_affinity.md`](./w0_cpu_mxfp6_affinity.md) — intake-5293, intake-5294, intake-5295
- [`w0_hip_fdot2.md`](./w0_hip_fdot2.md) — intake-5286, intake-5287
- [`w0_llama_d2t_telemetry.md`](./w0_llama_d2t_telemetry.md) — intake-5319, intake-5322
- [`w0_llama_grammar_batch.md`](./w0_llama_grammar_batch.md) — intake-5316, intake-5317, intake-5318
- [`w0_mmq_vllm_moe.md`](./w0_mmq_vllm_moe.md) — intake-5290, intake-5292
- [`w0_qwen_audio_docs.md`](./w0_qwen_audio_docs.md) — intake-5305, intake-5306, intake-5307
- [`w0_qwen_audio_tts_press.md`](./w0_qwen_audio_tts_press.md) — intake-5308, intake-5309, intake-5310
- [`w0_rii.md`](./w0_rii.md) — intake-5321
- [`w0_scaling_pc.md`](./w0_scaling_pc.md) — intake-5311, intake-5312, intake-5313
- [`w0_sglang_amd_qwen.md`](./w0_sglang_amd_qwen.md) — intake-5291, intake-5296, intake-5297
- [`w0_skycua.md`](./w0_skycua.md) — intake-5298, intake-5299, intake-5300
- [`w0_tinyasr_commits.md`](./w0_tinyasr_commits.md) — intake-5323, intake-5324
- [`w0_tundra_paged_kv.md`](./w0_tundra_paged_kv.md) — intake-5314, intake-5315, intake-5326
- [`w0_tundra_v032.md`](./w0_tundra_v032.md) — intake-5288, intake-5289, intake-5325
- [`w0_xspace_main.md`](./w0_xspace_main.md) — intake-5301, intake-5302, intake-5327
- [`w0_xspace_runs.md`](./w0_xspace_runs.md) — intake-5303, intake-5304
- [`w1_cpu_sglang_prs.md`](./w1_cpu_sglang_prs.md) — intake-5331, intake-5332, intake-5333
- [`w1_hip_mmq_a.md`](./w1_hip_mmq_a.md) — intake-5328, intake-5329
- [`w1_llama_31031.md`](./w1_llama_31031.md) — intake-5341
- [`w1_llama_runtime.md`](./w1_llama_runtime.md) — intake-5342, intake-5343, intake-5344
- [`w1_mmq_35995.md`](./w1_mmq_35995.md) — intake-5330
- [`w1_opsd_2609.md`](./w1_opsd_2609.md) — intake-5358
- [`w1_opsd_2611.md`](./w1_opsd_2611.md) — intake-5359
- [`w1_pc_telemetry.md`](./w1_pc_telemetry.md) — intake-5360, intake-5361, intake-5362
- [`w1_rii_2609.md`](./w1_rii_2609.md) — intake-5357
- [`w1_rii_code.md`](./w1_rii_code.md) — intake-5356
- [`w1_sglang_vllm_prs.md`](./w1_sglang_vllm_prs.md) — intake-5334, intake-5335, intake-5336
- [`w1_skycua_cards.md`](./w1_skycua_cards.md) — intake-5345, intake-5346, intake-5347
- [`w1_skycua_code.md`](./w1_skycua_code.md) — intake-5348, intake-5349, intake-5350
- [`w1_tundra_v032_docs.md`](./w1_tundra_v032_docs.md) — intake-5337, intake-5338
- [`w1_tundra_v032_prs.md`](./w1_tundra_v032_prs.md) — intake-5339, intake-5340
- [`w1_xspace_q3.md`](./w1_xspace_q3.md) — intake-5354, intake-5355
- [`w1_xspace_q4.md`](./w1_xspace_q4.md) — intake-5351, intake-5352, intake-5353
- [`w2_kernels_prs.md`](./w2_kernels_prs.md) — intake-5365, intake-5366, intake-5367
- [`w2_runtime_audit.md`](./w2_runtime_audit.md) — intake-5368, intake-5369
- [`w2_skycua_fast.md`](./w2_skycua_fast.md) — intake-5363, intake-5364

## Actionable Tasks Filed (`26`)

- **`KRN-HIP-FDOT2-GFX90A-SAFETY-AND-SPILL-1`** (`P1`, `S1`, `[inference]`) -> `handoffs/active/kernel-champion-and-promotion.md`
- **`DOCS-SINGLE-HW-IDENTITY-BUDGET-TABLES-1`** (`P2`, `S3`, `[non-inference]`) -> `handoffs/active/engineering-hygiene-backlog.md`
- **`KRN-HIP-Q4K-MMQ-REGDIRECT-SKIPCOLS-1`** (`P3`, `S1`, `[inference]`) -> `handoffs/active/kernel-champion-and-promotion.md`
- **`KRN-HIP-FACT4-PACKK-AND-ADAPTIVE-TILE-1`** (`P3`, `S1`, `[inference]`) -> `handoffs/active/autokernel-akx-program.md`
- **`KRN-HIP-DFLASH-SPLITKV128-AND-STAGE2-1`** (`P4`, `S1`, `[inference]`) -> `handoffs/active/speculative-decoding.md`
- **`KRN-HIP-HC-EXPERT-PRECOPY-GATE-1`** (`P4`, `S1`, `[inference]`) -> `handoffs/active/cpu-decode-roofline-program.md`
- **`CPU-MXFP6-REPACK-AND-MMVQ-SCREEN-1`** (`P5`, `S2+S1`, `[inference]`) -> `handoffs/active/quantization-and-low-bit.md`
- **`CPU-MOECACHE-AFFINITY-AND-AVGROWS-MMID-1`** (`P5`, `S2+S1`, `[inference]`) -> `handoffs/active/numa-placement-and-contention.md`
- **`KV-STREAMHEAD-ROLLBACK-AND-ROWLIST-1`** (`P6`, `S1+S2`, `[inference]`) -> `handoffs/active/kv-cache-program.md`
- **`KV-SHARED-BUDGET-FLOOR-AND-ACT-TAG-1`** (`P6`, `S1+S2`, `[inference]`) -> `handoffs/active/kv-cache-program.md`
- **`SPEC-D2T-DRAFTVOCAB-AND-PHILOX-TREE-1`** (`P7`, `S1+S2`, `[inference]`) -> `handoffs/active/speculative-decoding.md`
- **`QUANT-LDD-CERT-AND-MULTITURN-TOOLGATE-1`** (`P8`, `S3`, `[non-inference]`) -> `handoffs/active/quantization-and-low-bit.md`
- **`ORCH-TOOL-LEAK-SALVAGE-AND-EFFORT-ROUTE-1`** (`P8`, `S3`, `[non-inference]`) -> `handoffs/active/routing-program.md`
- **`ORCH-LLGUIDANCE-FAILCLOSED-AND-THINKNONE-1`** (`P8`, `S3`, `[non-inference]`) -> `handoffs/active/harness-program.md`
- **`UFH-SKYCUA-ASYM-SUPERVISOR-AND-VCACHE-1`** (`P9`, `S3`, `[non-inference]`) -> `handoffs/active/harness-program.md`
- **`KRN-SKYCUA-RESIDENT-TAP-AND-BIDIR-1`** (`P9`, `S1+S2`, `[inference]`) -> `handoffs/active/speech-and-multimodal.md`
- **`SPEECH-QWENAUDIO-SPEC-AND-TINYASR-LID-1`** (`P10`, `S3`, `[non-inference]`) -> `handoffs/active/speech-and-multimodal.md`
- **`MEM-RESOLVED-SNAPSHOT-AND-RII-PRESCREEN-1`** (`P11`, `S3`, `[non-inference]`) -> `handoffs/active/memory-program.md`
- **`SEC-ORCH-CLI-CANARY-TELEMETRY-AUDIT-1`** (`P11`, `S3`, `[non-inference]`) -> `handoffs/active/engineering-hygiene-backlog.md`
- **`COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1`** (`P15`, `S3`, `[non-inference]`) -> `handoffs/active/colab-training-program.md`
- **`COLAB-FROST4-V032-FP32-RECALIB-1`** (`P12`, `S4`, `[inference]`) -> `handoffs/active/colab-training-program.md`
- **`COLAB-STOPHARM-QWEN4-HARD-TRACES-1`** (`P12`, `S4`, `[inference]`) -> `handoffs/active/colab-training-program.md`
- **`COLAB-SKYCUA-FAST-ACTION-HEAD-1`** (`P13`, `S4`, `[inference]`) -> `handoffs/active/colab-training-program.md`
- **`COLAB-VOICE-SEMANTIC-TURN-HEAD-1`** (`P14`, `S4`, `[inference]`) -> `handoffs/active/colab-training-program.md`
- **`COLAB-CLIPSD-VS-SDPO-ABLATION-1`** (`P15`, `S4`, `[inference]`) -> `handoffs/active/colab-training-program.md`
- **`COLAB-TANPC-WARMSTART-QWEN06B-1`** (`P15`, `S4`, `[inference]`) -> `handoffs/active/colab-training-program.md`
