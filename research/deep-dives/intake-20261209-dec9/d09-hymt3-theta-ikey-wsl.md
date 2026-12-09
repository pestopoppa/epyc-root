# D09: Hy-MT3, Theta, iKey and weight-space learning

Lane HEAD: `88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262`. Stage 2 source verification, 2026-12-09; results below are authors' reports, not locally reproduced. Extracted source text and repo snapshots are quarantined as data. The accompanying JSON records exact source anchors and text hashes.

## Per-claim table

| Source / claim | Finding and boundary |
|---|---|
| 3776–3777: Hy-MT3 sizes and coverage | Confirmed 1.8B, 7B and 30B-A3B MoE (3B active), 102 languages vs 38 in Hy-MT2. Paper reports relative 43% fewer mistranslation-affected samples for **30B-A3B vs Hy-MT2-30B-A3B**, 56.0% to 31.8%, on 5,000 WildMTBench samples using TransRubric annotations; not a universal error rate or a 1.8B result. |
| 3776: TransRubric | Source, translation, instruction and optional reference yield typed/severity-tagged issues and 0–100 score, reference-based or reference-free. Main results average DeepSeek-V4.1-Flash and Qwen3.5-397B-A17B; missing/unscored outputs count zero. WMT26 meta-evaluation instead uses Gemini 3.6 Flash reference-free (PDP .744, SPA .920). Repeatability is not accuracy; validate against human judgments on target languages. |
| 3778: 1.8B GGUF | Card lists `hunyuan-dense`, Q4_K_M 1.35 GB and Q8_0 1.91 GB (file sizes, not peak memory), and a llama.cpp usage example. Frozen llama.cpp source contains architecture support, but neither a binary identity check nor model load/inference was performed; version, tokenizer/chat template, phone backend, RAM, performance and quality compatibility remain unverified. Paper's near-lossless 4-bit statement applies to 7B/30B, not automatically 1.8B. |
| 3779–3780: Theta | 200M/1B/3B weight autoencoders trained on a curated 50,000-model pool drawn from 3.2M+ Hugging Face models; each training run uses one 8×H100 node. Theta-3B reconstruction averages 55.0% top-1 across six networks, 65.3% after 10 latent refinement steps versus 77.7% original. It is an offline weight representation/reconstruction/optimization experiment, not evidence of lower serving latency, memory, or quality preservation for production LLM inference. |
| 3781–3782: iKey | Unpaired hidden states → ICA concept axes → match concept co-activation graphs → orthogonal Procrustes rotation; reported about 7 minutes on one GPU. 88/90 directional combinations meet a predeclared ≥70% paired-baseline fact-transfer threshold, not 88/90 perfect transfers. Qwen lower layers + mapped Mistral upper layers raise Thai capitals quiz accuracy from 17% to 84%; this is a narrow hybrid experiment, not end-to-end translation or a speculative decoding result. |
| 3782: five vs six | Steering table contains five cross-model recipients (two Qwens, OLMo, Granite, Yi) plus Mistral's own-feature baseline: six rows, five recipient models. Separate disjoint-name experiment has six model combinations; it is a different count. |
| 3783–3784: WSL survey and bibliography | Survey taxonomy: weight-space understanding (geometry/symmetry), representation (embeddings/descriptors), generation (new weights). Awesome-WSL is a curated bibliography; its introductory prose calls the middle dimension “discrimination,” while its contents call it “representation.” No direct deployable inference-serving improvement is established. |

## Derived-Actionables Ledger

| ID | Disposition | Concrete follow-through / trigger |
|---|---|---|
| D09-A1 | Optional candidate; low server priority | Graphene-root owner may evaluate 1.8B Q4_K_M on a supported phone: first verify artifact hash/license, architecture and tokenizer/template in the actual runtime; then bounded load and translation smoke against a fixed multilingual set and existing phone baseline, record quality, peak RAM, latency and thermal/battery behavior. Stop on load failure or unacceptable quality/resources. No server deployment or production kernel change implied. |
| D09-A2 | Knowledge-only | TransRubric's typed error rubric is a possible translation-evaluation design; use only if an actual translation evaluation is commissioned, with independent human-labeled holdout and full missing-output denominator. |
| D09-A3 | Knowledge-only | Theta is an offline research lead; revisit only with a specific inference objective and measured end-to-end benefit over the current baseline. |
| D09-A4 | Knowledge-only | iKey alignment may motivate a bounded cross-model interface study if a concrete drafter/routing consumer appears. Its facts/hybrid results do not establish token distribution agreement, speculative acceptance, routing accuracy, or net speedup; these require matched controls and end-to-end measurements. |
| D09-A5 | Knowledge-only / not_applicable | Survey and Awesome-WSL serve as references; no immediate serving task derived. |

## Dive-Surfaced Sources List

- intake-3776: https://arxiv.org/abs/2611.27673v2 (`20_hymt3_paper.txt`).
- intake-3777: https://github.com/Tencent-Hunyuan/Hy-MT3 (`21_hymt3_repo.txt`).
- intake-3778: https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF (`22_hymt3_hf.txt`).
- intake-3779: https://weightspacelabs.ai/theta/ (`23_theta_blog.txt`).
- intake-3780: https://github.com/weightspacelabs/theta (`24_theta_repo.txt`).
- intake-3781: https://yjzheng.com/ikey/ (`25_ikey_blog.txt`).
- intake-3782: https://github.com/kunwuz/ikey (`26_ikey_repo.txt`).
- intake-3783: https://arxiv.org/abs/2603.10090v1 (`27_wsl_survey.txt`).
- intake-3784: https://github.com/Zehong-Wang/Awesome-Weight-Space-Learning (`28_wsl_repo.txt`).

Repo snapshots checked: Hy-MT3 `b163a1fc94a53895259ade29bf06b92d471c65e8`, Theta `4c77ccff3332889664bd60f9fd81ff9ac7562998`, iKey `65dc73683fa1624896ae1c03b03cb54b71b6598c`, Awesome-WSL `929ecc819301d2ad0b3ccea99e976529998abb81`. iKey steering details: `experiments/steering/README.md`; results: `results/README.md`. No additional sources promoted to intake.

Artifact audit: clean — nine entries, 20 verbatim anchors checked with Python membership against their own extracted files; repo HEADs match supplied pins. No model download, execution, or production mutation performed.
