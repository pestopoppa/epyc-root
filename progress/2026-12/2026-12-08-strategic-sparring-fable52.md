# 2026-12-08 — Strategic Sparring Review, Operator Rulings, Upstream CPU Baseline & Flag Triage

Conducted a 4-turn evidence-grounded adversarial sparring session between Gemini 4 Neon and an isolated Fable 5.2 (`xhigh`) agent instantiated outside `epyc-root` under the `research-depth` methodology (`intake-3718`), followed by immediate execution of the operator's post-review rulings.

## Deliverables Landed
- **Strategic sparring report (1 law, 2 actions, 1 freeze, 2 decisions + operator rulings addendum):** [`docs/reviews/2026-12-08-strategic-sparring-fable52.md`](../../docs/reviews/2026-12-08-strategic-sparring-fable52.md)
- **Isolated Fable 5.2 agent specification record:** [`docs/reviews/2026-12-08-strategic-sparring-fable52-agent.md`](../../docs/reviews/2026-12-08-strategic-sparring-fable52-agent.md)
- **Exhaustive `epyc-orchestrator@origin/main` (`135927be`) 250-flag / 195-default-OFF triage:** [`docs/reviews/2026-12-08-orchestrator-flag-triage.md`](../../docs/reviews/2026-12-08-orchestrator-flag-triage.md) (`55` effective ON; `195` effective OFF -> `A1=23` wired deterministic fixes, `A2=10` guarded fixes, `B=13` AutoPilot policy knobs, `C1=97` keep-off pool, `C2=36` fold/merge candidates, `C3a=9` dead/retired, `C3b=7` recent unwired shelf)
- **Filesystem-agent handoff (2nd MI210 install + ROCm ≥ 6.3 / 6.4 enablement):** [`docs/runbooks/2026-12-08-filesystem-agent-gpu2-rocm63-handoff.md`](../../docs/runbooks/2026-12-08-filesystem-agent-gpu2-rocm63-handoff.md)
- **Unmodified-upstream CPU baseline (`AMD-UP-CPU-BASE-1` / `P-UPSTREAM-CPU-1`):** Pre-built `origin/master@0a59041a3` (build `13112`, `ZERO_GPU_LINKS_OK`) at `/mnt/raid0/llm/llama-worktrees/upstream-cpu-0a59041a3-20261208/build-cpu/bin/llama-bench` + turnkey paired runner `/mnt/raid0/llm/tmp/upstream-cpu-baseline-20261208/run_upstream_cpu_baseline.py` + `COORDINATION_S2.md` queued in `handoffs/active/amd-upstream-contribution.md` for S2's next clean `48-95` slot.
- **Scratch cleanup:** `/mnt/raid0/llm/tmp/sparring-fable52-20261208/` deleted after synthesis.
