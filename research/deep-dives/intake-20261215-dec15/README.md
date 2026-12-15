# Research Intake Deep Dives — Dec 15, 2026 (Tuesday Morning Brief)

- **Lane head:** `258f084d0e03589afe2afb3d9cb1c6e04bbcbeb2` (live champion `production-consolidated-v13.1@b50185a54`; Kernel Runbook v1.1 `b319b3e18`; E23 AutoPilot Waves 6–15 peak `523.23 qph`, SkillBank `173`, Venn 580-Q calibration active)
- **Coverage:** `40` submitted sources (`4` dated re-encounters `intake-2772` FlashStates, `intake-014` ReAct, `intake-018` Toolformer, `intake-030` Lost in the Middle + `36` brand-new entries `intake-4042..intake-4077`) + `8` Stage-2b Wave-1 expansions (`intake-4078..intake-4085`: `ut-infraai/kcert`, `2611.31174v1`, `Prism-1` `2610.22066v2`, `2609.29769v3`, `qwen-rlcd`, `DFlow` `2609.06498v1`, `Model-Optimizer#3712`, `Model-Optimizer#3714`) = **`48` total sources** (`44` brand-new entries).
- **Verification:** `41/44` brand-new entries `dive-verified` with **`129/129` (`100%`)** cryptographically verified raw anchors (`anchor_mark: found=true`); `3` entries kept honestly `stage1-unverified` (`PARTIAL`, `claim_anchors: []`) — `intake-4054` (`SoloSpec.pdf`, PDF media type unsupported in raw anchor store; companion `intake-4052`/`4053` natively anchored), `intake-4063` (`Semantic Gravity Fields` `2612.17084v1`, native HTML 404 / PDF read from disk), and `intake-4077` (`inline:agent-runtime-checklist`, operator paste).
- **SC76 Second-Reader Audit (`129/129` pairs across 4 independent batches):** `65` entailed, `63` partial, `1` swapped_index, `0` contradicted.

## Dive Reports

| Report | Provider | Scope | Entries |
|---|---|---|---|
| [d01.md](d01.md) | Codex Sol (`gpt-6.1-sol`) | Low-Level AMD/HIP Kernel & Graph-Capture PRs (`#34732`, `llm.asm#324`, `Plasm#3`, `#34702`) | `intake-4042..4044`, `intake-4050` |
| [d02.md](d02.md) | Codex Terra (`gpt-6.1-terra`) | GPU Verification, Verified Compilation & Profiler Skills (`MegaVerify`, `TIRx-harness`, `KCert`, `cuda-xray`, `metal-xray`) | `intake-4045..4049` |
| [d03.md](d03.md) | Antigravity (`inherit`) | `SoloSpec` (HF + repo + PDF) & `llama.cpp` LiteTree Series (`#33583`, `#34665`, `#34666`) | `intake-4052..4057` |
| [d04.md](d04.md) | Codex Terra (`gpt-6.1-terra`) | `Demystifying NVSHMEM` & `llama.cpp` Runtime/SSM/SpecDec PRs (`#34734`, `#34708`, `#34709`, `#34757`, `#34774`) | `intake-4051`, `intake-4058..4062` |
| [d05.md](d05.md) | Codex Terra (`gpt-6.1-terra`) | `Semantic Gravity Fields`, `CoRE+APP`, `Evolving Infra` (paper + repo), `FlashStates` re-encounter | `intake-4063`, `intake-4065..4067`, `intake-2772*` |
| [d06.md](d06.md) | Antigravity (`inherit`) | `Rev` Position Bias in Decision Models & `traj-analyser` Space | `intake-4064`, `intake-4072` |
| [d07.md](d07.md) | Codex Terra (`gpt-6.1-terra`) | `SelfForge-35B` (blogs + HF) & `Adaptive-Harmonic-Inkling-2-Mini` | `intake-4068..4071` |
| [d08.md](d08.md) | Antigravity (`flash`) | Agent-Runtime Baselines (`AgentBench`, `SWE-agent`, `AutoGen`, `Generative Agents`), 11-step checklist + 3 re-encounters | `intake-4073..4077`, `intake-014*`, `intake-018*`, `intake-030*` |
| [w1a.md](w1a.md) | Codex Terra (`gpt-6.1-terra`) | Wave-1 Expansion: `ut-infraai/kcert` repo & `shamazharikh/qwen-rlcd` GDN state-forking | `intake-4078`, `intake-4082` |
| [w1b.md](w1b.md) | Antigravity (`flash`) | Wave-1 Expansion: Decision-Model Order Sensitivity (`2611.31174`), `Prism-1` (`2610.22066`), Rubric Judge Correlation (`2609.29769`) | `intake-4079..4081` |
| [w1c.md](w1c.md) | Antigravity (`flash`) | Wave-1 Expansion: `DFlow` (`2609.06498`), `NVIDIA/Model-Optimizer#3712` & `#3714` | `intake-4083..4085` |
