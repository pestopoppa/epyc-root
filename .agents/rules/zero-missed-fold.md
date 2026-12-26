# Zero-Missed-Fold Mandatory Rules (Cross-Harness SSOT)

Authoritative, non-optional guardrails preventing "measured/implemented on a branch or `/tmp/`, never wired into live serving" defects across **every harness** (Antigravity, Claude Code, Codex, opencode). Enforced by automated CI/index gates and cross-linked from `CLAUDE.md` (`AGENTS.md`) and `agents/shared/SESSION_LIFECYCLE.md`.

1. **Atomic `GO`-Fold Rule (`epyc-root`):**
   - NEVER close a `[x]` handoff checkbox carrying a `GO` / `ADOPT` / `KEEP` / `PROMOTED` verdict without explicit fold provenance in the **same commit**:
     - `FOLD: wired@<sha>` (landed wiring commit),
     - `FOLD: box=<OPEN-ID>` (points to an actively OPEN `[ ]` integration checkbox in `handoffs/active/`), or
     - `FOLD: superseded` / `FOLD: no-code` (for policy/doc/superseded items).
   - Gate: `python3 scripts/handoffs/index_state.py --check --strict-go-fold --check-staged` (must exit `0` before every commit/push).

2. **Zero `/tmp/` Serving Paths (`epyc-orchestrator` & `epyc-inference-research`):**
   - NEVER serve a promoted model, LoRA adapter, drafter, or template from `/tmp/` or `/mnt/raid0/llm/tmp/`.
   - Copy bit-exact with SHA-256 verification into `/mnt/raid0/llm/models/` (or permanent versioned store) BEFORE flipping any live config or closing a promotion box.
   - Gate: `python3 /mnt/raid0/llm/epyc-orchestrator/scripts/ci/check_runtime_wiring.py`.

3. **Zero Live-vs-`origin/main` Drift (`epyc-orchestrator`):**
   - NEVER mark a kernel/stack promotion complete or launch a new AutoPilot wave while running `llama-server` command lines or `GET /config` (`runtime_flags.json`) diverge from a clean `origin/main` launch.
   - Gate: `python3 /mnt/raid0/llm/epyc-orchestrator/scripts/server/stack_drift_check.py`.

4. **Master-vs-Lean Registry Parity (`epyc-inference-research` ↔ `epyc-orchestrator`):**
   - Keep canonical `epyc-inference-research:orchestration/model_registry.yaml` and lean `epyc-orchestrator:orchestration/{model_registry,launch_manifest}.yaml` synchronized on every model, port, quant, drafter, or LoRA change.
   - Gate: `python3 /mnt/raid0/llm/epyc-orchestrator/scripts/ci/check_runtime_wiring.py`.

5. **No Unit-Test-Only Wiring Illusion & `origin/main` Ground Truth (All Repos):**
   - Passing unit tests on a standalone module is NOT production wiring. Verify live production call sites (or explicitly classify intentional offline/CLI tools in `epyc-orchestrator:orchestration/offline_only_modules.yaml`, checked by `scripts/ci/check_runtime_wiring.py`).
   - Always verify repo state, SHAs, registries, and open checkboxes against **`origin/main`** (`git fetch origin main`), never against stale local working trees or unpushed branches.
