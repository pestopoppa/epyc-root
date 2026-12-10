# 2026-12-10 — Strategic Coordinator Wrap-Up (`production-consolidated-v12` + 2× MI210 + `epyc-web` Refresh)

- **Session:** `s0-strategic` (`e1122313`) coordinating S1 (MI210 GPU), S2 (EPYC 9655 CPU), S3 (Orchestrator / SSOT), and `filesystem-agent`.

## Completed Milestones
1. **Isolated Strategic Sparring Review & Orchestrator Flag Triage (`epyc-root@c4241c76d`):**
   - Filed `docs/reviews/2026-12-08-strategic-sparring-fable52.md` (+ agent record) and `docs/reviews/2026-12-08-orchestrator-flag-triage.md` (`250` `FeatureSpec` flags: `55` ON, `195` OFF -> `A1=23`, `A2=10`, `B=13`, `C1=97`, `C2=36`, `C3a=9`, `C3b=7`); deleted sparring scratch cleanly.
2. **External Upstream Baselines (`origin/master@0a59041a3`) & 2nd MI210 / ROCm 6.4.1 Window:**
   - Closed `AMD-UP-CPU-BASE-1` (`EIR@8a760c730`, `epyc-root@87b58c803`: `2.74–3.43×` prefill, `1.28–1.53×` decode) and `AMD-UP-GPU-BASE-1` (`EIR@651d3eb9d`, `epyc-root@0b4d561da`: `G5/G6` ROCm 6.4.1 container `0` spills, `Qwen4 Q8_0 pp512 3.74×`, `np4 2.85–3.20×`).
   - Physical 2nd MI210 installed cleanly (`Linux 6.14.0-37-generic`, G1–G7 PASS, `preflight_membw.sh` `125.1 / 538.3 GB/s`, `ROCm0 = 43:00.0 NUMA 1`, `ROCm1 = 23:00.0 NUMA 2`, host `/opt/rocm-6.2.0` untouched; `HANDOFF_COMPLETE.md` closed).
3. **`production-consolidated-v12` Promotion & Dual-MI210 Stack Bring-Up (`epyc-root@dc9d8d2d7`):**
   - Promoted Wave 40 Final Unified Super-Champion (`fdfabc802ac26c13b1b1bd9dfd6de53508b80972`, `b11498`, `-DLLAMA_LLGUIDANCE=ON`) across sealed CPU & GPU stores (`v11` `32a68f07a` archived as rollback anchor); all 4 verifiers PASS.
   - Deployed `22/23` Bucket A1 deterministic fixes (`epyc-orchestrator@591c8fd3`), dual-MI210 topology (`c0c59d1a`, `b8f810c3`), `--no-kv-unified` on `:8070` (`f1532ca2`), and `CPU_80T_GPU_DISJOINT` + MXFP4 env on `:8074` (`a47a0e20`); Step 8 `203/203` & Step 9 `3/3` `SERVING VERIFIED` (later paused cleanly for full-box showcase sweeps).
4. **Post-`v12` `epyc-web` + `/amd-ai-lab/` Incremental Rollout (`epyc-web@b4a2ea6`, `epyc-root@fedc74c5a`):**
   - Removed retired `Inkling-2-Mini`, `Qwen3.6-35B-A3B`, and `v10-mi210-qwen36-matrix`; `13` active cards live, `20 passed / 1 skipped` (including new fail-closed `test_no_v11_refs_on_active_surfaces`), `0` `v11`/`32a68f07a`/`b10944` hits on active surfaces (`kernel_policy`, `hardware_envelope`, `scoreboard`, `index.html`, `README.md`), `styles.css` & `index.html` layout preserved.
   - Published `gpu-qwen4-35b-a3b` with native `.segments` **`Q8_0` (default) | `Q4_K_M` toggle** (`28/28` `Short..d1M` each: `EIR@038af60ed`, `EIR@2fcad067f`), `gpu-qwen3-vl-30b` (`15/15`, `EIR@2e8537069`), `cpu-qwen3-vl-30b` `96T` (`12/12`, `199.23 sum`, `EIR@0676c5da1`), `cpu-qwen38-flash-next` `96T-MI MTP d=5` (`12/12`, `EIR@e79e55e0e`), `cpu-deepseek-v41-flash` `96T` (`22.76 / 48.20 sum`, `pp32k 401.6 = 3.51×`, `EIR@716c6fd1d`), and new `cpu-qwen4-35b-a3b` `Q8_0 MTP d=4` (`96T` `Short..d256k` + `48T` `Short..d1M` `14.46 t/s`, `EIR@d90119b5b`).
5. **Post-`v12` / `v13` Handoff Filed (`epyc-root@a0f366c40`):**
   - Filed `MI210-QSA-Q4V-KV-1` in `handoffs/active/kv-cache-program.md` + `handoffs/active/briefs/MI210-QSA-Q4V-KV-1.md` (`q8_0 K / q4_0 V` inside fused `ggml_cuda_qsa_sparse`, exact `llama.cpp@fdfabc802` anchors & `23.5%` KV byte savings, quality-first KLD gate).

## Open Operational Follow-Ups (Cleanly Parked at `0%` GPU / `0%` CPU Load)
- **Hardware cooling (`DIMMA–F`):** `96T` all-channel DDR5 load triggered a `-40%..-44%` thermal throttle on `DIMMB1/C1` (`Nodes 0+1`, `9–22°C` hotter than `DIMMG–L` in IPMI) during `Q38FN np=4` and `DS41F d64k–d128k`; `cpu-qwen4` `96T` was stopped at `d256k` per operator order. Tune chassis/DIMM fans before resuming `96T` sweeps.
- **`gpu-qwen38-27b` (`np=1 d>=64k` anomaly):** Held on prior-release baseline on `epyc-web`; S1 isolated a `+45 ms/step` + `+3.84 GiB` jump strictly on `np=1 d64k->d128k` (with `np=2/4` & prefill unregressed) and has a 15-second paired `v11` vs `v12` diagnostic ready when GPUs resume.
- **Website release automation:** Operator requested a standardized receipt-driven compiler & fail-closed gate (`web_release_manifest.yaml` + `compile_web_catalog.py` + `verify_web_release.py` respecting per-model optimal serving nuances) for `v13+` and remaining `v12` cards (`27B`, Hybrid `12/12`, unthrottled `96T` re-runs).
- **Live 2× MI210 stack & user-facing harness:** Restart `:8070` (`ROCm0`), live-smoke `swap-gpu1` (`ROCm1`), restart `:8074` (`DS41F` `CPU_80T_GPU_DISJOINT`), and proceed with `Bucket A2`, `UFH-CLIENT-SPIKE-1` Part 2, AutoPilot, and optional `orch.pestopoppa.com` (Cloudflare Tunnel/Access or Tailscale + Open WebUI) when ready.
