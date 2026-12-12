# d13 — Out-of-Scope Diffusion Verification: Code as Pixels + MPEG-Diffusion

Worker: d13 · Date: 2026-12-12 · Entries: intake-3952 … intake-3958 (7)
Verdict for the slice: all **relevance: none**. Image and video diffusion have no EPYC 9655 / 2× MI210 LLM-inference value. The ERNIE-Image-Turbo slot is frozen and separate; this dive did not touch it.

## Summary

| ID | Item | Type | Verified | Relevance | Verdict |
|---|---|---|---|---|---|
| intake-3952 | Code as Pixels (arXiv 2612.17346) | paper | dive-verified | none | reject |
| intake-3953 | Code as Pixels project page | blog | dive-verified | none | reject |
| intake-3954 | Hongyang-Du/code_as_pixels (MIT) | repo | dive-verified | none | reject |
| intake-3955 | Roblox/MPEG-Diffusion (Apache-2.0) | repo | dive-verified | none | reject |
| intake-3956 | Roblox/mpeg-diffusion HF weights card | model card | dive-verified | none | reject |
| intake-3957 | MPEG-Diffusion project page | blog | dive-verified | none | reject |
| intake-3958 | MPEG-Diffusion paper (arXiv 2611.12069) | paper | dive-verified | none | reject |

## Primary-text findings

**Code as Pixels (intake-3952, 3953, 3954).** A coding agent writes Python that edits the image in pixel space. A frozen open-weight flow model (FLUX.1-dev, Qwen-Image, LongCat-Image, MiniMax-H3-Image) then re-denoises the edited region. It is training-free. The paper claims: "Within three refinement rounds, it enables frozen text-to-image models to perform single-turn and drift-free multi-turn editing without fine-tuning, surpassing Nano-Banana-2 and GPT-Image-2." Its own table gives GEdit-Bench v1 scores of 7.006 for Code as Pixels against 6.853 for Nano-Banana-3, a difference of 0.15 on a 0–10 scale. The paper states that all 20 models were scored under identical official judges. The result is still paper-reported, not independently reproduced.

Two corrections to the brief/thread framing:
- The paper title is "Language Model **Programs** for Better Image Diffusion". The repo README says "Language Model **Code**". The arXiv title is "Code as Pixels: Language Model Programs for Better Image Diffusion". The project page says "Language Model Programs" too.
- The repo README calls the method "zero-training". The paper and project page both say "training-free". Both mean no weight update. The paper describes up to three closed-loop rounds plus test-time scaling, so inference cost is not single-pass. The repo's OpenAI backend has a USD budget guard (`--budget`, README).

**MPEG-Diffusion (intake-3955, 3956, 3957, 3958).** Mixed-resolution video DiT. It runs high-resolution tokens on the subject and low-resolution tokens elsewhere, with per-resolution K/V maps, a learned HR-region head, and a latent mixer before VAE decode. Base models are Wan2.1-T2V-14B (704x1280) and 1.3B (480x832). The paper abstract reports a denoising speed-up of 4.8× on 14B. The project page says "up to 4.8× faster at near full-resolution quality". The 4.8× figure is for denoising on Wan2.1-14B at 30% of full-resolution tokens. It is not an end-to-end wall-clock figure, and it is compared against a 720p Wan2.1 full-resolution baseline.

Verified artifact facts:
- The HF card and repo are both Apache-2.0, copyright Roblox Corporation 2026. The Wan2.1 base weights are not redistributed. The repo pins DiffSynth-Studio to a git commit (`7686e54d…`) in `pyproject.toml`.
- Training needs ≥4× 183 GB GPUs for full DiT tuning. LoRA needs 2 GPUs. Irrelevant to our hardware, but noted for completeness.

## Hardware principles (required by spec; extracted and evaluated)

These are image/video diffusion principles. None maps to our LLM decode/prefill serving path.

1. **Mixed-resolution token packing (MPEG).** Fewer tokens at high resolution. MI210: no LLM-side equivalent; our bottleneck is decode bandwidth on 1.6 TB/s HBM2e, not DiT token count. Zen 5: nothing to take. **Not applicable.**
2. **Split K/V caches per resolution with linear cross-map.** On MI210 this would add a second KV layout. Our KV work (kv-cache-program) is for LLM decode and has no image-token analogue. Zen 5: 384 MiB L3 is irrelevant at these sizes. **Not applicable.**
3. **Latent merge before VAE decode.** Pure image pipeline; no overlap with our serving stack. **Not applicable.**
4. **Frozen backbone plus sandboxed code loop (Code as Pixels).** Relevant only as a pattern (AST-filtered `exec` in a `-I` subprocess). Our orchestrator already has its own tool sandbox. **Not applicable** to kernels.

## Local overlap check

- `/mnt/raid0/llm/llama.cpp` (`fdfabc802`, `3443d45ce`) has no image-diffusion path relevant to this slice. Not searched exhaustively; the claim rests on the mechanisms above not being LLM kernels.
- `handoffs/active/*.md`: a keyword grep hit `ernie`/`mpeg`/`code as pixels` only in unrelated files (context-and-token-economy, model-evaluation-queue). No active handoff tracks Code as Pixels or MPEG-Diffusion. The ERNIE-Image-Turbo slot is frozen and separate per the brief; I did not re-verify that status.

## Quarantine audit

- `repos/code_as_pixels`: MIT. `sandbox/runner.py` executes VLM-authored `edit_image(img)` code. It uses an AST blocklist (`open`, `eval`, `exec`, `__import__`, dunder attrs) and a `-I` subprocess with a timeout. It is **not** a security boundary: an AST blocklist plus a bare subprocess can be bypassed, and there is no container or seccomp. Do not run it on a host with credentials. `vlm/client.py` calls the OpenAI API and also shells out via `subprocess.run`.
- `requirements.txt` in code_as_pixels uses lower bounds only (`torch>=2.4`, `openai>=1.60`, …) — unpinned.
- `repos/MPEG-Diffusion`: Apache-2.0. Pinned deps (`torch==2.12.1`, `diffusers==0.39.0`, `transformers==4.57.6`) and a pinned DiffSynth git commit. `scripts/` and `inference.py` contain no `curl`/`wget` fetch-and-execute; `subprocess` appears only in the library's own modules, with no network payloads found.
- No obfuscated payloads, base64 blobs, or install-time hooks were found in either repo in the patterns checked (`curl`, `wget`, `eval(`, `base64`, `os.system`).
- Prompt-injection check: the fetched pages contain no instructions aimed at an agent.

## Dive corrections (see above)

Corrections are listed in the "Dive corrections" section.

Artifact audit: clean — with one explicit finding: code_as_pixels `sandbox/runner.py` is an AST-filtered `exec` in a subprocess, which is not a security boundary (do not run untrusted VLM-authored code on a credentialed host).

## Dive corrections

- Title: "Language Model Programs" (paper, project page) vs. "Language Model Code" (repo README). Paper title is authoritative.
- "Zero-training" (repo) vs. "training-free" (paper): same meaning, no fine-tuning. Not a claim change.
- MPEG-Diffusion's 4.8× is a denoising-only speed-up at 30% tokens on 14B, not an end-to-end speed-up.

## dive_surfaced_sources

None of relevance. The Code as Pixels and MPEG papers cite Phase-Aligned RoPE (arXiv 2511.19778), which is mixed-resolution DiT background. Not LLM-relevant; not surfaced.

## Proposed tasks

None. Nothing here maps to an epyc-* lane or to the S1/S2/S3/Colab tracks.
