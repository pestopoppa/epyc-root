# OCTA-LICENSE-PROVENANCE-GATE-1 · 2026-12-27

**HOLD — OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1.** The release-pinned MIT notice is cleared for documentary use. Every runtime, generated table, and published model input remains held. No reporter established inherited restrictions for a specific downstream byte sequence or affirmatively cleared its origin. The Apache-2.0 model declarations and the MIT runtime notices establish the publisher's stated licenses. They leave the chain of rights for exporter output and generated or copied inputs unresolved.

| Stage | CLEARED | HELD |
|---|---:|---:|
| S0 (audit and scalar oracle input admission) | 1 | 50 |
| S1 (gfx90a and hybrid) | 0 | 48 |
| S2 (Zen 5) | 0 | 48 |

GGML types 47–50 map to E8P12, QTIP-2.5, QTIP-3.0 and S4_K, respectively. All four format implementations are held. Native Strata has its own IDs, including 11, 12, 13 and 4 for those formats. The PLE GGUF companion is Q4_0.

The reports enumerate all 22 split GGUF shards and the nine Strata repository model files, including its shared PLE GGUF and MTP pack. They lack recursive manifests and most individual source paths, headers, and file hashes for both runtimes. Wildcard rows hold the full runtime scopes, including unenumerated files. Unknown IDs fail closed. Upstream commit pins identify repository snapshots. The CUDA file has a Git blob pin. License and comparison SHA-256 values identify the retained license or comparison bytes only.

## Admission matrix

Each row refers to its evidence and full provenance fields in the [ledger](../../data/license_provenance/octa_admission_ledger.yaml). An em dash indicates an unavailable upstream revision.

| Artifact ID | File or scope | Revision | Declared license | Admission |
|---|---|---|---|---|
| `llama-license-branch` | `LICENSE` | — | MIT | HELD |
| `llama-tree-branch` | `**` | R1 | MIT | HELD |
| `llama-license-release` | `LICENSE` | R2 | MIT | CLEARED |
| `llama-tree-release` | `**` | R2 | MIT | HELD |
| `llama-odce8-cu` | `ggml/src/ggml-cuda/odce8.cu` | R1 | MIT | HELD |
| `llama-qtip25-pair-lut` | `QTIP-2.5 8192-entry uint16 pair table` | — | MIT | HELD |
| `llama-qtip-gaussian-lut` | `256-byte Gaussian table used by QTIP` | — | MIT | HELD |
| `llama-e8p12-lut` | `E8P12 decode lookup table` | — | MIT | HELD |
| `llama-lut-headers` | `Unenumerated table headers and generated codec tables` | — | MIT | HELD |
| `llama-comparison-source` | `Enum, block layouts, CPU operations, CUDA/HIP, GGML traits, graph/model and launchers` | — | MIT | HELD |
| `strata-license` | `LICENSE` | — | MIT | HELD |
| `strata-tree` | `**` | — | MIT | HELD |
| `strata-serve-wrapper` | `terminal/serve/server.py` | — | MIT | HELD |
| `strata-qtip25-pair-lut` | `QTIP-2.5 pair LUT` | — | MIT | HELD |
| `strata-qtip-gaussian-lut` | `256-byte QTIP table` | — | MIT | HELD |
| `strata-e8p12-lut` | `E8P12 codebook and lookup` | — | MIT | HELD |
| `strata-lut-headers` | `Unenumerated LUT headers and generated tables` | — | MIT | HELD |
| `intake-4838` | `**` | — | LicenseRef-MITNC-1.0 | HELD |
| `intake-4864` | `**` | — | LicenseRef-MITNC-1.0 | HELD |
| `intake-4881` | `**` | — | LicenseRef-MITNC-1.0 | HELD |
| `gguf-e8p12-1` | `qwen4_v5_e8p12/qwen4_v5_e8p12-00001-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-e8p12-2` | `qwen4_v5_e8p12/qwen4_v5_e8p12-00002-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-e8p12_mtp25-1` | `qwen4_v5_e8p12_mtp25/qwen4_v5_e8p12_mtp25-00001-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-e8p12_mtp25-2` | `qwen4_v5_e8p12_mtp25/qwen4_v5_e8p12_mtp25-00002-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-fast_mix-1` | `qwen4_v5_fast_mix/qwen4_v5_fast_mix-00001-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-fast_mix-2` | `qwen4_v5_fast_mix/qwen4_v5_fast_mix-00002-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-mix_e8p12_qtip30-1` | `qwen4_v5_mix_e8p12_qtip30/qwen4_v5_mix_e8p12_qtip30-00001-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-mix_e8p12_qtip30-2` | `qwen4_v5_mix_e8p12_qtip30/qwen4_v5_mix_e8p12_qtip30-00002-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-mix_e8p12_qtip30_mtp25-1` | `qwen4_v5_mix_e8p12_qtip30_mtp25/qwen4_v5_mix_e8p12_qtip30_mtp25-00001-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-mix_e8p12_qtip30_mtp25-2` | `qwen4_v5_mix_e8p12_qtip30_mtp25/qwen4_v5_mix_e8p12_qtip30_mtp25-00002-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-qtip25-1` | `qwen4_v5_qtip25/qwen4_v5_qtip25-00001-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-qtip25-2` | `qwen4_v5_qtip25/qwen4_v5_qtip25-00002-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-qtip25_mtp25-1` | `qwen4_v5_qtip25_mtp25/qwen4_v5_qtip25_mtp25-00001-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-qtip25_mtp25-2` | `qwen4_v5_qtip25_mtp25/qwen4_v5_qtip25_mtp25-00002-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-qtip30-1` | `qwen4_v5_qtip30/qwen4_v5_qtip30-00001-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-qtip30-2` | `qwen4_v5_qtip30/qwen4_v5_qtip30-00002-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-qtip30_mtp25-1` | `qwen4_v5_qtip30_mtp25/qwen4_v5_qtip30_mtp25-00001-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-qtip30_mtp25-2` | `qwen4_v5_qtip30_mtp25/qwen4_v5_qtip30_mtp25-00002-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-ultra-1` | `qwen4_v5_ultra/qwen4_v5_ultra-00001-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-ultra-2` | `qwen4_v5_ultra/qwen4_v5_ultra-00002-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-ultra_lite-1` | `qwen4_v5_ultra_lite/qwen4_v5_ultra_lite-00001-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `gguf-ultra_lite-2` | `qwen4_v5_ultra_lite/qwen4_v5_ultra_lite-00002-of-00002.gguf` | R3 | Apache-2.0 | HELD |
| `strata-e8p12` | `qwen4_v5_e8p12.strata` | R4 | Apache-2.0 | HELD |
| `strata-fast_mix` | `qwen4_v5_fast_mix.strata` | R4 | Apache-2.0 | HELD |
| `strata-mix_e8p12_qtip30` | `qwen4_v5_mix_e8p12_qtip30.strata` | R4 | Apache-2.0 | HELD |
| `strata-qtip25` | `qwen4_v5_qtip25.strata` | R4 | Apache-2.0 | HELD |
| `strata-qtip30` | `qwen4_v5_qtip30.strata` | R4 | Apache-2.0 | HELD |
| `strata-ultra` | `qwen4_v5_ultra.strata` | R4 | Apache-2.0 | HELD |
| `strata-ultra_lite` | `qwen4_v5_ultra_lite.strata` | R4 | Apache-2.0 | HELD |
| `strata-ple` | `Qwen4-35B-A3B-PLE-Q4_0.gguf` | R4 | Apache-2.0 | HELD |
| `strata-mtp` | `Qwen4-35B-A3B-MTP.strata` | R4 | Apache-2.0 | HELD |

- R1 `19eb3c2e52ee1a4e622063ea7f1eaddf3b61a967`
- R2 `30f4cde90a03285ce2531f05b536d6fafee5fbe7`
- R3 `735b887bae87ea454e2154a49046dc3d4f1a422e`
- R4 `9ee6750447327ede1a32b2c5d58acbb1ca3a7b3c`

The llama.cpp notice names the ggml authors and the Strata notice names Niko1221 and Strata contributors. The retained custom license names Mohannad Ayesh. Sections 1–2 carry notice and party-exclusion flow-down for derivatives, including weights, datasets and benchmarks. The toolkit, AtomODM and AtomODC stay behind the firewall. The other model families in the Strata companion report are outside the Qwen4 collection under review.

A successful validator invocation without an artifact selector confirms ledger validity. The printed verdict governs the screen. With a selector, a held or unknown ID returns nonzero. S0 documentary clearance applies only to the scoped notice and grants no executable admission.

Next: Provenance owner obtains complete pinned runtime manifests and file headers, generator and table lineage, and per-shard content hashes, producer revisions and base-weight rights or an artifact-specific compatible grant.
