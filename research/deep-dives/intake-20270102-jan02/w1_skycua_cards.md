<!-- ENTRY: intake-5345 -->

## SkyCUA-27B model card

The model card declares Apache-2.0, identifies Qwen/Qwen3.8-27B as its base and points separately to the backbone license. The recipe downloads Accio-Lab/SkyCUA into a directory named SkyCUA-27B, consistent with the release announcement already captured in intake-5299. An eventual loader receipt should retain the resolved repository revision as well as the bundle manifest. That will let a failed or repeated run distinguish a changed upstream snapshot from a local dependency or placement change.

The retained root config lists 18 backbone weight shards totaling 55,563,006,776 bytes and a policy weight file of 1,403,335,188 bytes. Summing all file sizes listed in that config gives 56,989,404,492 bytes of bundle payload. These are storage calculations from the config extra. The config gives identifiers, sizes and checksums for the policy files. Hyperparameters such as LoRA rank, injection layers and refusal thresholds require the actual policy configuration referenced by that manifest. Preserve the whole directory through verification so the processing files and policy weights stay paired with the backbone.

The documented local recipe uses Python 3.12 and a CUDA build toolchain with the project's vLLM dependencies. It verifies the bundle before serving. Readiness is followed by screenshot prediction, with the caller responsible for executing the proposal and obtaining the next screenshot. For the existing MI210/EPYC smoke, use fixed screenshot inputs and record backend load success, peak device and host residency and elapsed decision time through the proposed-action response. The bundle size does not account for runtime allocations, so leave placement and context capacity to that measured probe.

<!-- ENTRY: intake-5346 -->

## SkyCUA-Data dataset card

The dataset card declares Apache-2.0 and reports 147,134 distinct screenshots. It gives training and validation rows for each phase. Spatial grounding has 88,955 and 1,045, fast action modeling has 96,000 and 3,001, reasoning internalization has 71,827 and 3,001, plan handoff has 28,712 and 3,001, and collaboration has 9,600 and 3,201. Each phase has its own schema and train.jsonl and validation.jsonl files. Phases can reuse examples. The collaboration compile index separately contains 9,600 entries and is excluded from training row counts.

The 39,612 teacher-annotated Stage 3 training rows provide the relevant sampling population for a teacher-supervision pilot. Pin the snapshot before counting or sampling because the card figures describe the advertised release. A useful preflight keeps the validation split intact, records collection provenance from the source field, and checks whether task or media identities recur between the selected training examples and validation. That separates prompt compilation success from the question of whether the validation set can detect generalization beyond the sampled material.

The card keeps media in intact ZIP shards. A media reference supplies the digest, its first two characters select the shard, and the digest itself selects the member. The screenshot example reads an action training row and retrieves the last referenced image directly from its archive. For a smaller Colab trial, select rows first and preserve the referenced archive layout. Run the card's data verification and CPU prompt preflight before GPU allocation. Log missing shards, unresolved members and prompt compilation errors with the train or validation denominators so later timing represents the intended workload.

<!-- ENTRY: intake-5347 -->

## SkyCUA training runbook

The full recipe verifies data manifests and media, then launches four stages with eight workers. Grounding starts from the base, writes stage1 and uses 2,780 updates at batch 32. Action loads stage1/best, writes stage2 and uses 3,000 at 32. Reasoning loads stage2/best, writes stage3 and uses 2,300 at 32. Stage 4 begins with handoff from stage3/best, writes handoff and uses 800 at 32. Collaboration then starts from handoff/step-800, writes collaboration and uses 150 at 64. Export packages the trained policy with the backbone and processors using collaboration/step-150. A Stage 3 trial therefore needs a compatible Stage 2 checkpoint or a separately scoped prerequisite to produce one.

The runbook supports a preview, a CPU preflight and a two-update-per-phase smoke that chains each preceding phase's second checkpoint. These are different checks. The preview identifies the concrete launch commands and the CPU preflight checks media and prompt compilation. The short smoke is suited to exercising checkpoint links and verifying that phase metrics are emitted. Representative timing should take place after initialization and sample a fixed range of prompt and screenshot sizes.

The phase schedule provides update counts and batch settings. Exact GPU-hours remain unverified. Eight workers describe the recipe, while the actual accelerator count and rank mapping need to be established from the launcher and target runtime. Measure per-phase elapsed time, including load, steady-state updates and checkpointing, on the selected Colab configuration. Allocated GPU-hours are the sum of each phase's elapsed hours multiplied by the number of accelerators allocated during that phase. Record peak residency and failed updates alongside timing so an estimate can distinguish a feasible Stage 3 subset from an extrapolation across different hardware or topology. The 8–16 G4-hour figure in Wave 0 is the proposed pilot budget and has no status as a reported training duration.

The repository license extra carries Apache License 2.0 terms. The model and dataset cards independently declare their licenses, and the model card references a separate backbone license file. Preserve those evidence paths when pinning a bundle or dataset for a trial.
