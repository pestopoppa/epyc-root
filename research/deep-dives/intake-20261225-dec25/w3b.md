# Stage-2b Wave-3 dive `w3b` — stable-pretraining restart and SIGReg retention (parent `intake-4693`)

Run `intake-20261225-dec25`, policy `stage2-quality/v1`, final sweep 3/4. All three units were assigned FULL and every byte of each retained text was read through the receipt tool, alongside the GitHub page extras and the MIT LICENSE files (Copyright 2024 rbalestr-lab) for both the `main` and the pinned `616d387` trees.

<!-- ENTRY: intake-4702 -->
## intake-4702 — `stable_pretraining/quickstart.py` (main)

**Verdict:** `adopt_patterns` · relevance high · dive-verified.

The quickstart is the smallest end-to-end executable the library ships, and it is shaped almost exactly like the fixture the Wave-2 parent asked for. `_run` validates its arguments (epochs must be positive, steps must be positive or -1), then pins the process to a single torch thread and calls `pl.seed_everything(7, workers=True)`. Data defaults to torchvision `FakeData`: 32 training rows and 16 validation rows of 3x16x16 images across two classes, with the validation split drawn from a disjoint `random_offset=1000`. The training transform is a two-view `MultiViewTransform` (random resized crop to 16x16, horizontal flip), so every batch is a list of two views per sample, and the `DataLoader` uses `batch_size=8, drop_last=True`, giving four full optimizer steps per epoch with constant tensor shapes. That constant shape is the property that makes a step-indexed restart comparison meaningful.

Two objectives can be selected. The default SimCLR path uses a three-layer conv backbone (16 channels, global average pool), a linear projector to 8 dims and `NTXEntLoss(temperature=0.5)`. The `jet-entropy` path builds a tiny `spt.backbone.Jet` normalizing flow (patch 2, two coupling layers, hidden 16, `exp_floor` scale parameterization with `scale_eps=1e-4`) and defines its own forward: the loss is the MSE between the two views' mean-pooled token embeddings minus `0.01` times the log-determinant normalized by per-image element count. A non-finite loss raises `FloatingPointError` immediately, and the forward logs token energy, semantic energy (energy of the pooled mean) and residual energy as collapse diagnostics. An `OnlineProbe` trains a separate linear classifier on the detached `embedding` key with its own AdamW optimizer, which is why resumed state must cover two optimizers.

The Trainer is pinned to `accelerator="cpu", devices=1` with logging, progress bar and sanity validation switched off, and the whole lifecycle is delegated to `spt.Manager(..., seed=7, ckpt_path=..., weights_only=False)()`. Resume is therefore a full-state pickle load of a "trusted" checkpoint. For our use this is the correct restoration semantics (optimizer moments, scheduler step and callback state all live in that pickle), but the trust boundary must be enforced by us: the ledger row `w3b-R2` gates the load on a SHA-256 match against the digest written by the producing run.

Grounding: the fixture runs comfortably on the EPYC 9655 (cores 20-23) as the deterministic reference leg, and the same script with `accelerator` switched to CUDA and BF16 autocast gives the Colab G4 leg for INF-89. Because the source sits on the moving `main` branch (retrieved raw sha256 `4d7dd065…`), the Stage-3 copy should be pinned to `616d387` or a later explicit commit.

<!-- ENTRY: intake-4703 -->
## intake-4703 — `stable_pretraining/methods/lejepa` tree at `616d387`

**Verdict:** `worth_investigating` · relevance medium · dive-verified.

The retained artifact is the GitHub tree view for the LeJEPA method package at the full commit `616d38780c6c29ea5855543a42c56e34d2acbd71`. Its substantive content is structural: the package is split into five modules — `__init__.py`, `forward.py`, `meta.py`, `method.py` and `modules.py` — and the sidecar's single table (`table-1`) is the GitHub file listing with name and last-commit columns, carrying zero numeric results. I reviewed it as a structural table and recorded that conclusion in `table_reviews`.

The numerical contract that motivated this expansion lives in two of those files, which Wave-2 inspected directly at the same commit and hashed: `modules.py` (raw `1dc1da08…`) returns `(err @ self.weights) * N * distributed.get_world_size()`, i.e. the Epps–Pulley statistic is multiplied by the per-rank row count times world size, and `forward.py` (raw `296345a3…`) flattens all views into the sample axis before calling SIGReg (`all_projected.reshape(-1, …)`). Together they mean the penalty scales with B·V·W, so changing batch size, view count or data-parallel width silently changes the effective regularization weight; and gradient accumulation computes distinct empirical moments per microbatch rather than reproducing the large-batch statistic. The pinned SIGReg test asserts local/distributed equality. Those three upstream excerpts are attached as `upstream_sources` on the adopted mechanism.

For our stack the consumer is the bounded good-view contrast and the SkillBank geometry diagnostic in `src/analysis/memrl_geometry_diag.py`, whose `sigreg_stat` is a standardized, calibrated diagnostic with a `sigreg_null` reference distribution. That is a different contract from the upstream raw-projection training penalty, and the outcome keeps them separate: any training use records B, V, W, projection count and the persisted projection counter, and verifies value and gradient parity on Gaussian and low-rank tensors before a coefficient is chosen. Eager BF16 on gfx90a or the Colab G4 is sufficient for that screen.

Expansion closure for the eight page links is a skip on every row: the favicon and parent `methods/` listing fall outside the authorized scope, the history page is provenance already fixed by the SHA, `__init__.py` re-exports the defining modules, `meta.py` and `method.py` are wiring dependencies, and `forward.py`/`modules.py` were already expanded in Wave-2 with recorded hashes and recheck on hash drift.

<!-- ENTRY: intake-4704 -->
## intake-4704 — `tests/regression/test_resume_interactions.py` at `616d387`

**Verdict:** `adopt_patterns` · relevance high · dive-verified.

This file is the upstream proof that "full-state restart agrees with uninterrupted training at an epoch boundary", and its design is the strongest reusable pattern in the cluster. The toy test builds a module with an EMA teacher, Adam, two optimizer/scheduler pairs (the module plus a probe with update frequency 3), an `OnlineQueue` of length 5 on the embedding key, a `TeacherStudentCallback` updating every two steps, and a `_Trace` callback that records batches and per-epoch snapshots. It is parametrized over `before_step` so the teacher update is exercised both before and after the optimizer step — exactly the ordering hazard that bites EMA-based restarts.

The protocol has three legs. A reference trains three epochs uninterrupted. A second leg uses `_StopAfterEpoch`, which sets `trainer.should_stop` at epoch end while leaving `max_epochs=3` intact, so the scheduler horizon is identical; it reaches global step 3 having seen 6 batches, and its epoch-0 snapshot must equal the reference. The checkpoint is then inspected directly: two optimizer states and two LR schedulers, every optimizer state non-empty, callback `batches_seen == 6`, and the ordered queue buffer present in `state_dict`. Finally a fresh model has every backbone parameter shifted by +10 before resuming, so agreement can only come from the checkpoint. The resumed run must restore 6 batches, see 12 new ones (18 total) matching the reference's tail batch-for-batch, and end at epoch 3, global step 9, with equal model snapshot, probe loss and probe accuracy.

The PolyView test repeats the oracle on a real method: 3 views, 12 samples, batch 4 (3 steps per epoch, 12 rows per step), a BatchNorm backbone so batch statistics span all views in one encoding call, SGD momentum 0.9 and a step-interval `ExponentialLR(0.9)`. It asserts resumed global step and `fit/loss_epoch` equal the uninterrupted run.

The scope limit is the interruption point. Both tests stop exactly at an epoch boundary, where the sampler restarts and per-epoch reseeding hides cursor and RNG state. INF-89 Colab sessions end at arbitrary steps under the 24 h cap, so ledger row `w3b-R1` keeps the perturb-then-compare oracle and moves the cut to step ten of twenty, persisting sampler cursor, CPU/CUDA RNG, GradScaler and the SIGReg projection counter, with two Drive generations verified by SHA-256. The CPU leg on EPYC establishes bit-level expectations before any G4 time is requested.

## Actionable ledger summary

- `w3b-R1` (intake-4704 → colab-inf89): mid-epoch perturb-then-resume oracle on a quickstart-shaped fixture; CPU leg first, G4 BF16 leg after.
- `w3b-R2` (intake-4702 → colab-inf89): SHA-256 custody gate in front of `weights_only=False` loads.
- Both extend Wave-2 rows `w2g-S1`/`w2g-S2`; activation follows approved consumer scope.
