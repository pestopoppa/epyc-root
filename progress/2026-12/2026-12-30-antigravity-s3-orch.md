# 2026-12-30 antigravity S3 orch

- Option 2 cutover (operator-approved, EO@59a1278bf): consolidated 2-to-1 MOBIUS-1 Flash DM-LoRA v5 BF16 -c 4096 on :8198 retiring :8197; v6.1 NO-GO (T4 70.38% vs 82.48%); :8000 reloaded NI=0 cores 20-23, /chat smoke 323 in 1.873s. :8083 Qwen3.8-27B-Uncensored-Q8_0 (30.4 t/s), :8070 Qwen4-35B-A3B (39.4 t/s, 280 peak).
- MOBIUS v5 pin: EO@59a1278bf. Closed UFH-DET-TOOLS-8070-CUTOVER-1 (22/35 -> 26/35) and RTG-DMLORA-V6-LIVE-AB-AND-CUTOVER-1.
- E24-v14p2p3-mobius-v5-dettools-speed AutoPilot relaunched on Trial #1957, AUTOPILOT_SEARCH_EFFICIENCY=1, dm.fast_worker_threshold.
- Wave B P10a: EO@07c58ac84. AP-PARETO-ACCELERATOR-1: EO@4d4a30bbf.
- Serving scoreboard (v14.2.3 GPU / v14.2.2 CPU / speech-v2) and AMD AI Lab export refreshed.
