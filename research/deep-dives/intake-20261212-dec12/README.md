# Dec 12, 2026 Research Intake Deep Dives (`intake-3908..intake-3976`)

- **Lane HEAD:** `d740a2bd71b0f0e77efb0e1ce46eca987903d065` | **Orchestrator Ref:** `15f627f1` | **Live Champion:** `production-consolidated-v12` (`fdfabc802`) | **v13 Candidate:** `s1-v13-candidate` (`3443d45ce`)
- **Submitted Corpus:** `55` sources (`53` external URLs + `2` inline X threads) -> `53` new (`intake-3908..3960`) + `2` KB re-encounters (`intake-563` v3 re-dived, `intake-3877`).
- **Stage-2b Literature Expansion:** Wave 2 (`12` entries, `intake-3961..3972`) + Wave 3 (`4` entries, `intake-3973..3976`, natural saturation) = **`69` new KB entries** (`66` `dive-verified`, `3` `stage1-unverified`: `intake-3944` PDF-only, `intake-3959` & `intake-3960` inline threads).
- **Anchor & Second-Reader Verification:** `250/250` new anchors verified & stamped (`validate_intake.sh --check-anchors --write-marks` exit `0`, `quote_not_found: 0`); independent `haiku` per-claim entailment audit: **`185 yes` / `64 partial` / `1 no`** (`intake-3936[1]` excluded from Stage-3 proof).

## Deep-Dive Index (19 Reports across 3 Waves)

| Wave | File | Worker Model | Entries Covered |
|---|---|---|---|
| W1 | `d01-basinkv-strata-nanoattention.md` | `claude opus` + `sonnet` JSON | `intake-3908, 3909, 3921, 3922` (+ quarantined `3959`) |
| W1 | `d02-strix-halo-rot-lut.md` | `codex gpt-6.1-sol` | `intake-3910..3914` (+ quarantined `3960`) |
| W1 | `d03-uma-moe-capacity-alcor.md` | `codex gpt-6.1-sol` | `intake-3915..3918` |
| W1 | `d04-lookatmyquant-nanoquant-gptqmodel.md` | `codex gpt-6.1-sol` | `intake-3919, 3920, 3923..3926` |
| W1 | `d05-llamacpp-prs-and-flash-gdn2.md` | `codex gpt-6.1-sol` | `intake-3927..3930` |
| W1 | `d06-edro-nccl-cta-k31p-prefill.md` | `codex gpt-6.1-sol` | `intake-3931..3933` |
| W1 | `d07-blackwellsmatter-and-alloy.md` | `codex gpt-6.1-terra` | `intake-3934..3936` |
| W1 | `d08-tsuki-opsd-es-colab.md` | `claude opus` | `intake-3937, 3949`, re-encounter `intake-563` v3 |
| W1 | `d09-hc-cascade-mixloop-loopbit-loopexit.md` | `claude sonnet` | `intake-3938..3941` |
| W1 | `d10-cover-and-opqspec.md` | `claude sonnet` | `intake-3942, 3948` |
| W1 | `d11-loop-harness-and-neudecide.md` | `claude sonnet` | `intake-3943..3945` (`3944` PDF-only `stage1-unverified`) |
| W1 | `d12-stepjepa-and-translatent.md` | `claude sonnet` | `intake-3946, 3947, 3950, 3951` |
| W1 | `d13-code-as-pixels-and-mpeg-diffusion.md` | `claude haiku` | `intake-3952..3958` |
| W2 | `w2a-mi210-overlap-sdma-uccl.md` | `codex gpt-6.1-sol` | `intake-3961..3964` |
| W2 | `w2b-lookatmyquant-strix-trellis-trsm.md` | `codex gpt-6.1-sol` | `intake-3965..3967` |
| W2 | `w2c-caplaw-issue34388-flashqla.md` | `claude opus` | `intake-3968..3970` |
| W2 | `w2d-kernel-contracts-and-opqspec-code.md` | `claude sonnet` | `intake-3971, 3972` |
| W3 | `w3a-amd-data-movement-and-mscclpp.md` | `codex gpt-6.1-sol` | `intake-3973, 3974` |
| W3 | `w3b-llamacpp-31004-and-ashiba-verify.md` | `claude sonnet` | `intake-3975, 3976` |

See `stage3-plan.md` for the validated `format_version: 2` synthesis, hardware principles extraction, Colab INF-89 accounting, and paste-ready `handoff_box.py` specs.
