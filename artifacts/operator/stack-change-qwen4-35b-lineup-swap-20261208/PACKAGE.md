# Stack change QWEN4-35B-LINEUP-SWAP-20261208: frontdoor :8070 Qwen3.6-35B-A3B -> Qwen4-35B-A3B

Status: **PREPARED, NOT APPLIED, NOT READY TO APPLY** (blockers in section 1). No live tree or process was touched.

## 0 Intent

Swap the frontdoor `:8070` process (halves `:8080`/`:8180`) and its aliases (`worker`, `worker_general`, `worker_explore`, `worker_math`, `worker_summarize`, `toolrunner`) to `qwen4-35b-a3b-q8_0`. `manifest.json` is the single source for the model id, GGUF paths and hashes, template pin, receipts and numbers. `build_package.py` regenerates the patches from it.

| Item | Value |
|---|---|
| Orchestrator base | `cf29a1a2b291dc33d8b1b4613e567b3dfd7aafd7` |
| Weights | `/mnt/raid0/llm/models/ggml-org/Qwen4-35B-A3B-GGUF/` (3 shards, 49.0 GB, sha256 computed from disk) |
| MTP drafter | `mtp-Qwen4-35B-A3B-Q8_0.gguf` (separate file, 2.0 GB) |
| P2 template pin | `1b41296dc7fc7dc38450cbc57af8cdc44198233884f61a6e96edeb8f6af982fb` |
| Dashboards | none: no `dashboard/` file contains the retired id, so there is no root-dashboard patch |

## 1 Blockers (clear all before applying)

1. **Master registry.** `orchestration/model_registry.yaml` is compiled from the research master registry. `stack_change_pipeline.py update` on the patched tree rewrites it from the unchanged master and undoes the swap there. A matching research-master change is needed; it is outside this package.
2. **Template and thinking mode.** The pinned P2 template always opens `<think>` at the generation prompt and ignores `enable_thinking: false`, which the frontdoor family relies on. It also renders no tool definitions. Fix and re-pin under SEC-ART-4, or decide otherwise. `template_diff_reviewed` is left `PENDING`; this package signs nothing.
3. **Kernel.** The patch leaves binary paths at v11. P3 ran on experimental builds (CPU `8e6fd5ea3`, MI210 `975387c92`/`6ede0b1fc`; gate `184b8c93f`). A champion that loads `qwen4exp` has to be promoted first.
4. **Quality.** No role quality battery exists for Qwen4. Descriptors and priors carry `quality_overall: null`, so `guard_strict` fails with known gaps. PPL is 7.5375 against 6.9233 for Qwen3.6 (different models, a sanity band only).
5. **Throughput trade-off.** On the P3 numbers Qwen4 is mostly slower than Qwen3.6 (section 3).

## 2 Surfaces

14 files, all in `patches/apply_qwen4_lineup_swap.patch`.

| Surface | Change |
|---|---|
| `stack_templates/default.yaml`, `stack_topology.yaml`, `launch_manifest.yaml` | model name, RAM, explore path, comments |
| `model_registry.yaml` | frontdoor/worker server rows, five role rows, new catalogue row `qwen4_35b_a3b_q8_local`; Qwen3.6 quality and speed stamps removed. Historical profiles keep their Qwen3.6 numbers, are relabelled `Qwen3.6-35B-A3B (MTP Q8)`, and lose `model_path` |
| `model_descriptors.yaml`, `derived/stack_priors.yaml` | recompiled by the orchestrator compilers (NUMA mode `both`); the diff also absorbs staleness already present at base |
| `routing_classifier_manifest.yaml` | label 1 renamed; **classifier not retrained** |
| `role_model_composition.py`, `lrc1_routing_policy.py` | id renamed; affinity values carried over unmeasured |
| `gpu_shadow_lane_{np_ceiling,tenancy}.yaml` | tenant `qwen4_35b_a3b_q8_bridge`, MTP off, P3 cells only |
| `gpu_concurrency_admission.py` | `frontdoor_mi210_vram` rebuilt from P3 cells |
| `autopilot_speed_ceilings.yaml` | P3 rates; the bound stays disabled |
| `public_benchmarks.yaml` | empty benchmark set; no vendor claims |

Carried over or chosen without a P3 measurement: `draft_p_min 0.75` (CPU), `draft_p_min 0.0` (MI210), `cache_ram`, slots 4, `n_ctx 262144`, VRAM/bandwidth policy budgets, sampling defaults. CPU KV moves from q8_0 to f16 because only f16 was measured; `kv_bytes_per_token 30263` is an upper bound derived from MI210 HBM deltas.

## 3 P3 ceilings (QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 only)

Receipt paths and commits are in `manifest.json.p3_receipts`. All rates are decode tok/s.

| Shape | Qwen4 | Qwen3.6 same era |
|---|---|---|
| CPU 48T np=1 d1k, server, no spec | 22.98 | 32.87 |
| CPU 48T np=4 d1k, aggregate | 46.21 | 63.33 |
| CPU 48T MTP d=3, np=1, 26-token prompt, n=1 | 32.81 | not in receipt |
| MI210 np=1 / 4 / 8 d1k, aggregate | 113.96 / 156.94 / 186.09 | see receipts |
| MI210 np=1 / 4 / 8 d32k, aggregate | 67.68 / 40.80 / 46.24 | 117.87 / 77.32 / 84.22 |
| MI210 MTP d=2, np=1 d1k | 130.25 | see receipts |

The d1k and d32k MI210 cells come from different builds, and neither is the gate build `184b8c93f`. The CPU frontdoor serves 96T full plus two halves; P3 measured 48T and 24T only. `ceiling_tps = 32.81 x 4 slots x 1.1 = 144.364`.

## 4 Pre-flight

```bash
cd /mnt/raid0/llm/epyc-orchestrator
git rev-parse HEAD            # must equal the base above; otherwise rebuild the package
git status --short
git apply --check <pkg>/patches/apply_qwen4_lineup_swap.patch
sha256sum /mnt/raid0/llm/models/ggml-org/Qwen4-35B-A3B-GGUF/*.gguf   # compare with manifest.json
```

The base is `origin/main`. On 2026-12-08 the live checkout's HEAD (`ab2f9aa3`) was behind it, so update the checkout first. It also did **not** match its own HEAD: the index is stale (many staged and untracked entries), and the working copies of `model_descriptors.yaml` and `derived/stack_priors.yaml` differ from HEAD in stamps and hashes. `git apply --check` is expected to fail on those two until the checkout is reconciled by its owner.

## 5 Swap (operator, after section 1 is clear)

```bash
T=1b41296dc7fc7dc38450cbc57af8cdc44198233884f61a6e96edeb8f6af982fb
install -m 0444 <pkg>/template/$T.jinja /mnt/raid0/llm/models/chat-templates/sha256/$T.jinja
git apply <pkg>/patches/apply_qwen4_lineup_swap.patch
python3 scripts/registry/sync_procedure_role_enums.py
python3 scripts/validate/stack_change_guard.py
# with the research-master change landed:
uv run python scripts/registry/stack_change_pipeline.py update --allow-descriptor-model-removal
uv run python scripts/registry/stack_change_pipeline.py check
```

Then reload through `orchestrator_stack`, drain first.

## 6 Rollback

```bash
git apply <pkg>/patches/rollback_qwen4_lineup_swap.patch
python3 scripts/registry/sync_procedure_role_enums.py
```

The reverse patch restores the 14 files byte-identically to the base. If `pipeline update` ran after the swap, revert the research-master change too and restore the regenerated files (`git checkout` of the base versions) before the reverse patch. The Qwen3.6 GGUF must stay on disk until the swap is accepted.

## 7 Validation and follow-ups

`tests/test_qwen4_lineup_swap_package.py` applies the patch to a scratch export of the base and checks: no retired id left, YAML and Python parse, `shared_with`, topology parity, `stack_change_guard` (passes patched; it failed at the earlier base `ab2f9aa3`, not re-run at the current one), P3-only citations, the template pin, and byte-identical rollback.

As observed at the earlier base `ab2f9aa3` (not re-run since), `stack_change_pipeline.py check` on the patched tree still fails: `lean_registry` (blocker 1), `operator_summary` (regenerated by `update`), `guard_strict` (blocker 4).

Not run: orchestrator unit tests. Several name the old id or tenant (for example `test_gpu_shadow_lane*.py`, `test_tb6_router_admission.py`, `test_lrc1_routing_policy.py`) and will need updating at apply. Scripts outside the 14 files also still name Qwen3.6 (`sync_speed_ceilings.py`, `numa_placement_validator.py`, `serving_gate.py`, among others).
