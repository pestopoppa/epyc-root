# Progress Log — 2026-12-06 S3 Orchestration & Harnessing (Dec 6 Filing `6560cd464`)

All **6** immediate non-inference boxes (all 3 `DO FIRST` + all 3 `READY NOW, NO MODEL RUN`) verified, pushed to `origin/main`, and ticked `[x]`.

| Box | Repo & Commit | Verification | Outcome |
|---|---|---|---|
| `AMD-AI-LAB-TRACE-RECEIPTS-1` | `epyc-inference-research@8a8123ec3` | `5/5` pytest, `0` ruff | All 107 `kernel_trace: true` entries from `MANIFEST.json` mapped (`15` commit-resolved, `92` honestly `null`, `72` lever-mapped); 6 complete before/after pairs incl. Wave 5 Ink2 (`cc512e8cd`: `122,555 -> 114,280` dispatches `-6.75%`, `3,581.8 -> 3,346.2 ms` `-6.58%`). |
| `AMD-AI-LAB-EXPORTER-LEVER-DRIFT-1` | `epyc-root@3fe02f71e` | `5/5` pytest, `0` ruff | Lossless union **`36` levers / `13` eras** in `data/serving_scoreboard.json` (8 newer `v11`/`C27-r19..20` + all 28 historical catalog levers incl. Wave 5 Ink2; `era-c27` + 7 catalog C27 sub-eras); `--snapshot-only` round-trip + count-drift guard. |
| `AMD-AI-LAB-CHAIN-TIMELINE-1` | `epyc-root@f181d0537` | `10/10` pytest, `0` ruff, `node --check` OK | Static two-lane SVG strip for Wave 5 Ink2 (`saved_us=235620.304`, `window: capture_total`, `n_windows: 1`, top-10 + other, zero gap/prologue segments, `internal` stripped on export). |
| `HARNESS-ADAPTER-ADOPT-ARTIFACT-AUDIT-1` | `epyc-inference-research@5bbc4f268` | `2/2` pytest, `0` ruff | Metadata-only HF audit of 12 Inkling artifacts across 6 repos (zero weights downloaded); resolved Codex Q8_0 = `27,820,099,264` B (`25.91 GiB`, consistent with `26.4B` base card); Qwen4 checkpoint bucket returned HTTP `401` (recorded honestly). |
| `EV-TTC-ADOPTION-RECEIPT-1` | `epyc-inference-research@377a574b9` | `7/7` pytest, `0` ruff | 4-field fail-closed TTC adoption gate (`n >= 400`, McNemar + CI, rerun/identity arm, both-stopped subset, wall-clock/correct); exact power calc (`312` at `44/475`, `380` at `20/175`); reproduced `368 vs 368 / 475, +22/-22, p=1.0` from SHA-256-verified traces. |
| `EXL3-SAGE-KHIST-FIXTURE-1` | `epyc-inference-research@b88031afb` | `10/10` pytest, `0` ruff | Range-only safetensors header reads on `SAGE-REXL3` `4.65` & `3.27 bpw` (41 GB n-gram sidecar skipped; zero shard bodies downloaded); `31,759` trellis tensors/pack, 0 unsupported K; routed experts vary in K within & across layers (`256/256` layer-0 experts differ across gate/up/down in `4.65 bpw`). |

## Model-Gated / Owner-Needed Boxes (Remaining Open)
- `HARNESS-ADAPTER-PILOT-PREFLIGHT-1`, `HARNESS-ADAPTER-LOCAL-PILOT-1`, `HARNESS-QWEN4-SAMPLER-AB-1`, `HARNESS-QWEN4-PROPERTY-ARMS-1`, `HARNESS-ADAPTER-QWEN4-OWN-RL-EXPLORE-1`: remain `[ ]` awaiting S1/S2 model slots (behind S1 `-b 4` KLD bisect, `QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1`, `UFH-CLIENT-SPIKE-1`, and pilot task-suite selection).

## Offline Runner Prep Landed (Boxes Remain `[ ]` Open Pending S1/S2 Live Model Runs)
- `HARNESS-ADAPTER-PILOT-PREFLIGHT-1` runner (`epyc-inference-research@0467b8342`, `12/12` pytest, `0` ruff): `scripts/benchmark/harness_adapter_pilot_preflight.py` (`cpu-rollout`, `time-swap`, `gpu-rescore`, `score-receipt`; 23 built-in prompts, `/tokenize` exact IDs, frozen-v11 guard, lazy ROCm PyTorch/PEFT no-FP8 rescore, fail-closed `STOP_ON_FUTILITY`).
- `HARNESS-QWEN4-SAMPLER-AB-1` runner (`epyc-inference-research@4440a85f5`, `7/7` pytest, `0` ruff): `scripts/benchmark/harness_qwen4_sampler_ab.py` (`tap-check`, `reasoning-off-probe`, `hang-screen`, `full-ab`, `score`; 6 factorial arms `T∈{1.0,0.6,0.2}×min_p∈{0.0,0.1}` + `0.3` lane ref, timeout-as-hang capture, `>10%` hang drop at 48 calls, `<3 pp` `min_p` futility rule at 100 tasks, paired bootstrap 95% CI).
