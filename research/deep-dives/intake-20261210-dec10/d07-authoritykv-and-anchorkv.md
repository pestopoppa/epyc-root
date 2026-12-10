# Stage-2 d07: AuthorityKV and AnchorKV

Lane head: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969`. Source revisions: [AuthorityKV](https://arxiv.org/html/2612.14376v1), [AnchorKV](https://arxiv.org/html/2606.17872v1). Audit uses supplied extracted HTML; results are authors’ claims, not local reproduction.

## Claim verification

| Claim | Verification and scope |
|---|---|
| AuthorityKV 2,055/7,200 | IH-CacheBench: 400 conflict prompts and 100 benign controls, five relations: system/user, developer/user, system/tool, developer/retrieved, multi-tier. Qwen2.5-7B-Instruct, Mistral-7B-Instruct-v0.3 and Yi-1.5-9B-Chat; official H2O, Knorm, StreamingLLM; 20% and 40% KV retained. 3 × 3 × 2 × 400 = 7,200 paired conflict decisions, not unique prompts. All were correct under FullKV. Base reversals use R↑ tie rule; base R↓ is 2,041. |
| Metadata grades | R↑: roles plus provenance 176/7,200 (1,879/2,055 = 91% fewer reversals); sentence detector 52/7,200 (2,003/2,055 = 97%); annotated span boundaries 0/7,200 (100%). All three 1,800/1,800 benign controls; detector R↓ not reported. Different policies and markings, not interchangeable detection guarantees. |
| Generality and costs | System-IFEval and injected LongBench add external tasks; LongBench dormant wrapper exactly matches baseline on 600 outputs, not proof active protection is free. Matched 8k intervention at 2% KV across SnapKV, TOVA, PyramidKV (25 conflicts per scorer) reports +32–36 points correct versus wrong authority assignment. Prefill overhead 9.1–10.8 ms in their pinned harness, same retained-token and peak-memory medians. AgentDojo and RULER branches failed FullKV capability gates, so compressed results were not run. |
| AnchorKV method and setup | Difference of harmful/harmless mean keys yields a model- and layer-specific anchor; subtract thresholded harm projection from FastKV importance. Preserve recent window, exempt first four sinks and top 30% baseline importance by default; λ=0 is bit-exact FastKV. Target Llama-3.1-8B-Instruct; Mistral-NeMo-Instruct-2407 transfer attacker, Llama self-attack only motivating. AdvBench 312/104/104 train/validation/test, AdvPrompter; LongBench 16 tasks; controls FullKV and FastKV, not multiple tested compressors. |
| AnchorKV efficacy and cost | On its AdvBench test sweep, ASR falls from 0.68 at λ=0 to 0.13–0.17 at λ=1–30, then reaches 0.78 at λ=300; refusal-keyword grading, in-distribution anchor validation and one target limit inference. Online one O(BHLd) key projection, top-α and elementwise work; no measured latency or memory overhead reported. FastKV self/transfer motivation at 25% retention is separate from the sweep. |

## Mapping and derived-actionables ledger

These are Stage-2 proposals, not handoff edits or production authorization. Screens require a frozen manifest, matched budget/full-cache and incumbent controls, per-item outputs including errors/abstentions, held-out cases, and predeclared stop/promotion rules.

| ID | Owner | Action and rationale |
|---|---|---|
| d07-a1 | INF-59 | Apply protected/eligible/demoted ordering to EA/AM keep-set experiments at equal KV budget, preserving scorer ranking within each tier. Compare unmodified scorer, protected-only, provenance-only, sentence detector and marked-span oracle. Measure paired authority reversals, benign retrieval, malformed/invalid cases and overflow; protected set larger than budget must be explicit, not silently truncated. EA pooling and AM value refit need separate integration and selection semantics. |
| d07-a2 | INF-59 / INF-89 | Lux and PHOTON produce pooled/learned KV, not simple token eviction: test keeping protected spans intact and preventing pooling across authority boundaries, including mixed-origin chunks and budget cost. Compare ordinary Lux/PHOTON against boundary-aware arms with equal bytes and existing C0–C3/KLD/retrieval gates. `COLAB-PHOTON-KV-COMPRESSOR-27B-1` migrated to INF-89: 1–2 G4-h pipeline smoke allowed; full training awaits Qwen4-27B. No inference that published token-tier results validate pooling. |
| d07-a3 | RTG-08 | Extend TOC-CMP-3’s pinned-governance buffer and compaction A/B with authenticated system/developer/tool-policy provenance; preserve trusted instructions verbatim while treating retrieved/tool output as untrusted data, retaining useful evidence and recoverable pointers. Compare incumbent against labeled protection and controlled conflict demotion; test forged role labels, delegation, detector errors, provenance loss, overflow, benign accuracy and recovery. No blanket deletion of tool output or promotion of tool text into authority. |
| d07-a4 | INF-59 | AnchorKV adds a distinct model-internal harmful-content signal that may apply even absent conflicting roles; it does not establish hierarchy preservation or replace provenance. Consider a separate model-specific contrastive anchor and λ sweep only with FullKV, incumbent, λ=0, authority-only and combined arms, held-out/adaptive attacks, benign utility and measured cost; assess false positives and nonlinear safety regression. Transfer to Qwen, EA/AM or pooling is unproven. |

Authority labels must come from trusted orchestration and be mapped to actual tokenizer offsets; detect boundary shifts, explicit delegation and budget overflow. A hard tier constrains selection but does not guarantee behavioral obedience, and detector false positives can discard answer evidence. Neither paper measures our models or deployment.

## Dive-surfaced sources

- [AuthorityKV repository](https://github.com/XingjianZhang-dev/AuthorityKV) — implementation and reported evaluation artifacts, surfaced from the paper; not independently audited.
- [AuthorityKV dataset mirror](https://huggingface.co/datasets/XingjianZhangDev/AuthorityKV) — reported data and raw predictions, not independently audited.
- AnchorKV ([intake-3844](https://arxiv.org/html/2606.17872v1)) — surfaced from intake-3831; audited above.

Artifact audit: clean
