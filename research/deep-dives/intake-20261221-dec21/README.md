# Research Intake Deep-Dive Archive — Dec 21, 2026 (`intake-20261221-dec21`)

- **KB Entries:** `intake-4389..intake-4431` (`43` new entries) + in-place re-encounter update to `intake-4304` (`d02` `02-pte-tuning`)
- **Coverage:** `17` Wave-0 entries (`d01..d17`) + `27` Wave-1 entries (`d18..d44`), clean Wave-1 saturation (`0` remaining expand rows; `51` typed skips in `expansion_decisions.json`), `16/16` frontier workers (`gpt-6.1-sol` + `claude/opus --max-turns 70`)
- **Quality Gate (`stage2-quality/v1`):** `PASS exit=0`, `0` findings, `0` waivers (`report_sha256=a3d99be88667ce47`)
- **SC76 Entailment Audit:** `344/344` anchored claim groups, `0 not_entailed` (`exit=0`, `14` verified wording overrides in `sc76_overrides.json`)
- **Action Packets Filed:** `SPEC-ZE-TREE-PROTO-1` (`P1`), `SPEC-TRIDENT-FREE-RUNNING-GATES-1` (`P2`), `QSA-GLOBAL-LRU-WARMUP-REPLAY-1` (`P3`), `F1` AutoKernel formal-verification governance fold, `M1`–`M4` monitors, `0.0 G4-h` Colab spend.

## ID Mapping (`d01..d44` -> KB ID)

| Run ID | KB ID | Worker | Wave | URL |
|---|---|---|---:|---|
| `d01` | `intake-4389` | `w1` | 0 | https://github.com/alesha-pro/weird-silicon/tree/main/04-lazarus-crc |
| `d02` | `intake-4304` | `w1` | 0 | https://github.com/alesha-pro/weird-silicon/tree/main/02-pte-tuning |
| `d03` | `intake-4390` | `w1` | 0 | https://github.com/alesha-pro/weird-silicon/pull/8 |
| `d04` | `intake-4391` | `w2` | 0 | https://github.com/lanyonai/IdealMHD |
| `d05` | `intake-4392` | `w2` | 0 | https://github.com/lanyonai/ElectrostaticVlasov |
| `d06` | `intake-4393` | `w2` | 0 | https://github.com/lanyonai/GeneralRelativisticMaxwell |
| `d07` | `intake-4394` | `w3` | 0 | https://github.com/lanyonai/MaxwellEquations |
| `d08` | `intake-4395` | `w3` | 0 | https://github.com/lanyonai/CompressibleEuler |
| `d09` | `intake-4396` | `w3` | 0 | https://github.com/lanyonai/BurgersEquation |
| `d10` | `intake-4397` | `w4` | 0 | https://github.com/lanyonai/AdvectionDiffusion |
| `d11` | `intake-4398` | `w5` | 0 | https://arxiv.org/abs/2612.09588 |
| `d12` | `intake-4399` | `w4` | 0 | https://local-ai.stanford.edu |
| `d13` | `intake-4400` | `w7` | 0 | https://arxiv.org/abs/2612.12003 |
| `d14` | `intake-4401` | `w7` | 0 | https://github.com/gerstung-lab/laminar |
| `d15` | `intake-4402` | `w7` | 0 | https://huggingface.co/Elihei/laminar-b |
| `d16` | `intake-4403` | `w6` | 0 | https://arxiv.org/abs/2612.25280 |
| `d17` | `intake-4404` | `w6` | 0 | https://arxiv.org/abs/2612.19754 |
| `d18` | `intake-4405` | `w8` | 1 | https://raw.githubusercontent.com/alesha-pro/weird-silicon/main/02-pte-tuning/pte_module.py |
| `d19` | `intake-4406` | `w8` | 1 | https://raw.githubusercontent.com/alesha-pro/weird-silicon/main/02-pte-tuning/metrics.json |
| `d20` | `intake-4407` | `w8` | 1 | https://raw.githubusercontent.com/ubiubi18/thales-atlas-compiler/e03840caeecd91d16d0207cde10766d2e5ed5210/reproduce/pte-switch/live/bench_live.py |
| `d21` | `intake-4408` | `w9` | 1 | https://raw.githubusercontent.com/ubiubi18/thales-atlas-compiler/e03840caeecd91d16d0207cde10766d2e5ed5210/reproduce/pte-switch/live/results/summary.csv |
| `d22` | `intake-4409` | `w9` | 1 | https://raw.githubusercontent.com/ubiubi18/thales-atlas-compiler/e03840caeecd91d16d0207cde10766d2e5ed5210/reproduce/pte-switch/live/results/checks.txt |
| `d23` | `intake-4410` | `w10` | 1 | https://github.com/lanyonai/IdealMHD/blob/894591c153dc506f7e852836cac6acc8af13c9c7/specifications/ideal_mhd_1d.rkt |
| `d24` | `intake-4411` | `w10` | 1 | https://github.com/lanyonai/IdealMHD/blob/894591c153dc506f7e852836cac6acc8af13c9c7/implementations/ideal_mhd_1d.c |
| `d25` | `intake-4412` | `w10` | 1 | https://github.com/lanyonai/IdealMHD/blob/894591c153dc506f7e852836cac6acc8af13c9c7/proofs/ideal_mhd_1d.lean |
| `d26` | `intake-4413` | `w11` | 1 | https://github.com/lanyonai/IdealMHD/blob/894591c153dc506f7e852836cac6acc8af13c9c7/proofs/ideal_mhd_1d.v |
| `d27` | `intake-4414` | `w11` | 1 | https://github.com/lanyonai/IdealMHD/blob/894591c153dc506f7e852836cac6acc8af13c9c7/implementations/ideal_mhd_2d_dg_p2.c |
| `d28` | `intake-4415` | `w12` | 1 | https://github.com/lanyonai/CompressibleEuler/blob/baea23e8c0e076bf40f709b1842ee8a7b9819177/implementations/compressible_euler_2d_dg_p2.c |
| `d29` | `intake-4416` | `w12` | 1 | https://github.com/lanyonai/CompressibleEuler/blob/baea23e8c0e076bf40f709b1842ee8a7b9819177/proofs/compressible_euler_2d_dg_p2.lean |
| `d30` | `intake-4417` | `w12` | 1 | https://github.com/lanyonai/CompressibleEuler/blob/baea23e8c0e076bf40f709b1842ee8a7b9819177/proofs/compressible_euler_2d_dg_p2.v |
| `d31` | `intake-4418` | `w11` | 1 | https://github.com/lanyonai/CompressibleEuler/blob/baea23e8c0e076bf40f709b1842ee8a7b9819177/LICENSE |
| `d32` | `intake-4419` | `w13` | 1 | https://github.com/lanyonai/AdvectionDiffusion/blob/2937d566129f45999b9faeec6b37675be81cab19/specifications/linear_advection_1d.rkt |
| `d33` | `intake-4420` | `w13` | 1 | https://github.com/lanyonai/AdvectionDiffusion/blob/2937d566129f45999b9faeec6b37675be81cab19/implementations/linear_advection_1d.c |
| `d34` | `intake-4421` | `w13` | 1 | https://github.com/lanyonai/AdvectionDiffusion/blob/2937d566129f45999b9faeec6b37675be81cab19/proofs/linear_advection_1d.lean |
| `d35` | `intake-4422` | `w14` | 1 | https://github.com/lanyonai/AdvectionDiffusion/blob/2937d566129f45999b9faeec6b37675be81cab19/proofs/linear_advection_1d.v |
| `d36` | `intake-4423` | `w14` | 1 | https://lanyon.ai/research/advection-diffusion/ |
| `d37` | `intake-4424` | `w15` | 1 | https://github.com/lanyonai/ElectrostaticVlasov/blob/e19cbec65ea8ff4545a80bd27687323fc5ca3449/proofs/es_vlasov_1x1v.lean |
| `d38` | `intake-4425` | `w15` | 1 | https://github.com/lanyonai/ElectrostaticVlasov/blob/e19cbec65ea8ff4545a80bd27687323fc5ca3449/implementations/es_vlasov_1x1v.c |
| `d39` | `intake-4426` | `w15` | 1 | https://github.com/lanyonai/GeneralRelativisticMaxwell/blob/10b264433d1c34bd6947af270109a79491fb772c/proofs/gr_maxwell_1d.lean |
| `d40` | `intake-4427` | `w16` | 1 | https://github.com/lanyonai/MaxwellEquations/blob/37061ddff1b29c86d9d87bd2c04fb6f7697c1091/proofs/maxwell_1d.lean |
| `d41` | `intake-4428` | `w16` | 1 | https://github.com/lanyonai/BurgersEquation/blob/29e92197581c02b27ba64d822cf69cf1be8d0062/implementations/inviscid_burgers_1d.c |
| `d42` | `intake-4429` | `w16` | 1 | https://github.com/lanyonai/BurgersEquation/blob/29e92197581c02b27ba64d822cf69cf1be8d0062/proofs/inviscid_burgers_1d.lean |
| `d43` | `intake-4430` | `w9` | 1 | https://github.com/shivamkalakaar/local-ai-lab-agents/blob/main/README.md |
| `d44` | `intake-4431` | `w14` | 1 | https://shivamkalakaar.github.io/local-ai-lab-agents/school/ |
