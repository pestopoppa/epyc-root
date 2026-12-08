# Dec 8, 2026 Morning Brief (Addendum-Amended) — Operator Decision & Highlight Summary

## Addendum Amendments Applied (Wave 4 `w4a` + `w4b`)
1. **Colab Ultra 20x Training Deferral Lifted (`P9` + `P4`):** Seeded ranked Month-1 Colab training backlog (~200 G4 GPU-h / ~110 H100 GPU-h + $100/mo Cloud credit, 24h checkpoint/resume): #1 `DF2-FT-1` (est. 8-16/21-30 G4-h), #2 `FlashHead` Qwen4 cluster fit (est. 2-6 G4-h), #3 `DF2-BLOCK16` sweep (~1 h / 16-32 h), #4 `PHOTON` Qwen3.8-27B 16-layer KV compressor (est. 12-32 G4-h, gated on offline Lux pooling screen), #5 conditional `DWC` vs `CD-OPD` pilot. Local MI210/EPYC training stays deferred until kernel parity; Qwen4 own-harness RL stays **BLOCKED** by `HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO` (`-8.00 pp`).
2. **PHOTON Family Non-Commercial Code Reuse (`w4a` `opus`):** Cloned `Lux@797e992c2` (`adopt_component`: reuse KV pooling math + trainer; caught ~32 GiB host RAM overhead, 512-token retrieval re-injection with no retrieval-only control, and hybrid GDN state drop) and `PHOTON-Rebuilt@efd1df053` (`adopt_patterns`: standalone binary linking stock `527b671`, embedding pooling + text copy-back). Removed all license-based declines from `K3` and added `INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1` + `COLAB-PHOTON-KV-COMPRESSOR-27B-1` to `P4`.
3. **Balanced `research-depth` Refinements (`P8`):** Replaced `OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1` with ONLY the 4 balanced refinements preserving full Literature Expansion breadth and 4-wave auto-expansion (non-expanded 'parked tangents' withdrawn).

## Stage-3 Plan Pending Approval
See [`stage3-plan.md`](stage3-plan.md): **9 packets, 24 boxes** (7 `[inference]`, 15 `[non-inference]` incl. 5 off-host Colab GPU tasks, 2 `[operator-decision]`), **4 monitors**, **6 closures**.
