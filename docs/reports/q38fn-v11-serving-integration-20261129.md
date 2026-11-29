# Q38FN selected settings and serving integration

The selected 5b1 joint recipe is persisted in the experimental qualification lane. It has not been applied to the audited production launch configuration or autopilot overrides. The selected settings are recorded in the existing [v11 changes runbook](../reference/kernel-manifests/llama-v11-manifest.md#selected-q38fn-serving-configuration-for-future-v11). [Candidate recipe and audit](../../artifacts/analysis/v11-candidate-serving-20261129/SELECTED-CANDIDATE.json)

## Effective paths

The CPU production link resolves to `/mnt/raid0/llm/kernels/builds/cpu-20260921-ffc1bac82/bin`. The normal launcher resolves its default CPU binary through `src/registry/kernel_paths.py` and `scripts/server/stack_paths.py`. Per-role binary exceptions are read by `scripts/server/stack_runtime.py`. The audited Q38FN registry entry has no selected-store runtime override.

`server_mode.architect_general` in orchestrator `orchestration/model_registry.yaml` has draft depth four, f16 KV and a 262144-token context. Its recipe environment contains `GGML_FA_SPLIT_KV=0`. The selected window, sink, activation position and vocabulary entries are absent. `scripts/server/stack_env.py::build_launch_env` merges registry recipe values then per-role overrides. Its `architect_general` override is empty.

Autopilot `scripts/autopilot/config_applicator.py` applies registered role-restart knobs to the model registry through guarded reloads. Its legacy architect draft knob explicitly targets `architect_critic`, the 27B GPU role. It provides no registered Q38FN joint window/vocabulary mutation. `orchestration/review_plane_knobs.yaml` agrees. The existing canary shadow recommendation reports evidence and does not install this serving recipe.

The shared deployed orchestrator checkout is `59a1d469`. Its Q38FN chat-template configuration predates `preserve_thinking=true` on orchestrator main. Source-level preservation defaults on main therefore have a separate deployment gap in this checkout. No port8074 listener was observed in the audited network namespace. This audit establishes configured paths and source differences, with live candidate effectiveness recorded as unobserved.

## Selected candidate and scope

Binding `43fcf2f47665a408963f78ce42c143577a48465a19b4768693f1f768e28a71f2` selects complete source `5b1b1b733334e7ec703672b38d0ee085cd6f21b0`. The CPU store, build identity, manifest and external vocabulary hashes are copied into the versioned recipe. The joint environment sets window4096, sink64, minimum position40000 and the exact 32768-entry vocabulary. The selected live packet directory contains `candidate-binding.json`, `c22_matrix.json`, `staged-rows.json`, `argv_q38fn_cpu.json` and `q38fn_cpu-input-pins.json`. Its six selected specs live under `rows/`. [Canonical source and matrix scope](../../artifacts/analysis/v11-currentboot-20261128/MATRIX-43FC-SOURCE-AUDIT.md)

R5 signed accuracy passed on790 retained outcomes under its original5pp rule. This is the quality receipt used by the selected candidate handoff. The diagnostic profiler twins remain distinct build artifacts. [R5 owner verdict](../../artifacts/analysis/v11-currentboot-20261128/Q38FN-R5-OWNER-VERDICT.json)

## Existing v11 runbook

The carry-in log retains the recipe, quality evidence and serving differences for the eventual v11 configuration. Strategy owns the provisional C23-base immutable 5b1 alias and manifest. The versioned serving record points back to that existing registry authority. The external vocabulary remains a pinned input. The current promotion hold remains in force.

The existing human-only decisions are production promotion of the complete v11 kernel set and the separate signed-matrix runtime release with VL placement approval. The R5 quality result grants neither decision. This audit performed text/configuration checks and launched no model, benchmark, reload or serving process.

Next: the v11 runbook keeper retains this recipe alongside subsequent champions and serving-config results.
