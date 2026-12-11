# Deep Dive d08: Qwen-SVG (intake-3889 paper, intake-3890 repo)

- lane_head: c887004f4e4e6382a29effad82190f434dd7ee1f
- date: 2026-12-11
- sources covered:
  - intake-3889: arXiv 2612.15631v1 (https://arxiv.org/abs/2612.15631v1), read from `/mnt/raid0/llm/tmp/dive-20261211/fetched/intake-3889.txt` (read_depth FULL for text; figures not visually inspected)
  - intake-3890: https://github.com/QwenLM/Qwen-SVG, read from `/mnt/raid0/llm/tmp/dive-20261211/fetched/intake-3890.txt` and shallow clone `/mnt/raid0/llm/tmp/dive-20261211/repos/Qwen-SVG` at HEAD `bb976b0` (read_depth FULL)
- Artifact audit basis: no WebFetch used; all content read from disk.

## Bottom line

Qwen-SVG is a formulation paper plus a README showcase. The idea is to express images, video, text and audio as one code document, with a fixed JavaScript decoder turning the audio code into a waveform. Nothing is serveable for us:

- No generator model is named, and no parameter count or training recipe is given.
- No quantitative benchmark exists in the paper, only figure examples.
- The repo has no source code, no decoder, no weights and no LICENSE file.

Verdict for both entries: `not_applicable`. Novelty is medium (the MDCT-as-parametric-code idea is old; the framing is new). Relevance is low.

## Claim Verification Table: intake-3889 (paper)

| Claim # | Claim | Verdict | Evidence & Locator |
|---|---|---|---|
| 1 | Qwen-SVG unifies vision, language and audio generation as one code-generation problem | PARTIAL | Abstract: "we introduce Qwen-SVG , which unifies vision, language, and audio generation in a single code generation problem." Formulation is shown; a unified trained model is not. The generator is never described. |
| 2 | CodeAudio: JS renderer rebuilds waveform from quantized cosines, gains and band energies | CONFIRMED | Abstract: "A JavaScript renderer synthesizes the waveform from quantized cosine coefficients, adjustable gains, and band energies stored in the code." Sec. 3.3 gives the decoder steps. |
| 3 | Nine generation tasks supported | CONFIRMED | Sec. 1 lists nine task names; Sec. 4.1–4.9 has one subsection per task. |
| 4 | C-DCT (MDCT, 2N window, hop N); at 16 kHz, N=512 gives 32 ms hop and 64 ms window | CONFIRMED | Sec. 3.3 "Encoding the coefficients": "the hop is 32 ms and the window spans 64 ms around that address". Eq. 2 gives the sine-windowed basis. |
| 5 | 11 fixed frequency bands store envelope knots for the background | CONFIRMED | Sec. 3.3: "11 fixed frequency bands store envelope knots as time–dB pairs." |
| 6 | The paper shows results that establish quality of the system | OVERTURNED-AS-EVIDENCE (NOT-FOUND-IN-SOURCE as numbers) | Results are example figures only (Figs. 8–16). Fig. 14 caption: "Nine prompts cover English and Mandarin speech, cartoon scenes with voices and sound effects, and solo flute and clarinet." No FID, WER, MOS, CLIP score, baseline or ablation appears in the text. |
| 7 | Code and weights are released via the homepage | PARTIAL | Sec. 1: "The homepage link is https://github.com/QwenLM/Qwen-SVG ." The repo contains README and PDF only (see intake-3890). |
| 8 | Paper is under a permissive license | CONFIRMED (narrow) | "License: CC BY 4.0" is the arXiv paper license. It says nothing about code or weights. |

## Claim Verification Table: intake-3890 (repo)

| Claim # | Claim | Verdict | Evidence & Locator |
|---|---|---|---|
| 1 | Repo is the Qwen-SVG homepage with README (EN and zh-CN) and tech-report PDF | CONFIRMED | `git ls-files` at bb976b0 gives 3 files: `README.md`, `README.zh-CN.md`, `Qwen-SVG-tech-report.pdf`. Fetched page: "README.zh-CN.md README.zh-CN.md View all files". |
| 2 | Repo releases the code (decoder, generator) and weights | OVERTURNED | No source files, no weights, no LICENSE at bb976b0. The README describes the decoder but does not ship it. The About panel reads "No description, website, or topics provided." |
| 3 | Demo media (MP3/SVG/MP4) are available | CONFIRMED (external) | README links point to an external OSS bucket ("Click to download the decoded MP3"). They are not in the repo and were not downloaded. |
| 4 | Popularity: 2.1k stars, 68 forks, 20 commits | PARTIAL | Fetched page: "Star 2.1k ( 2.1k )" and "20 Commits 20 Commits". Local shallow clone has 1 commit; treated as a clone-depth artifact, not reconciled. |
| 5 | README example: 107 lines of code reconstruct 73,168 audio samples | CONFIRMED (single demo) | README: "In this example, 107 lines of code reconstruct 73,168 audio samples." One scene; this is a size illustration, not a benchmark. |

## Hardware Principles Extraction

- **Data layout:** The CodeAudio stream is sparse per-window integer coefficients (signed, |q| ≤ 9) with per-16-frame gain groups. That is a small, cheap-to-store format. It is not a GPU-tensor format.
- **Compute:** Inverse MDCT with N=512 at 16 kHz is about 32 ms of audio per hop. Synthesis cost is trivial on a single EPYC 9655 core, and cheap on any device. It does not need MI210 at all.
- **Tiling, wavefront, LDS, fusion, dispatch:** Not applicable. The decoder is a browser JavaScript overlap-add, with no GPU kernel and no published kernel.
- **MI210 (gfx90a):** No model to run. The generator that emits the code is unnamed, so there is no FP8/FP4 or HBM question to answer. A code-emitting LLM would be an ordinary decoder-only model, with nothing SVG-specific that changes its serving profile.
- **Zen 5 / NPS4:** Same conclusion. Decoding is cheap; generation is whatever LLM is used, and none is named.
- **Port cost estimate:** Not worth pursuing. The blocker is missing artifacts, not hardware.

## Local EPYC Grounding

- `handoffs/archived/qwen3-tts-voice-synthesis.md:117` @ c887004: voice lane converts OuteTTS-0.2-500M and WavTokenizer via `convert_hf_to_gguf.py`. Our voice path is neural-codec based.
- `handoffs/archived/qwen3-tts-voice-synthesis.md:465` @ c887004: codec resolved as MimiModel class, "Neither is WavTokenizer." This is the archived blocker note. Do not resurrect it.
- `/mnt/raid0/llm/tmp/dive-20261211/repos/Qwen-SVG` @ bb976b0 (`git ls-files`): 3 files, no source, no weights, no LICENSE.

These reads show that the voice lane already has a codec path, and CodeAudio would be a parametric alternative with no published quality numbers to compare against.

## Derived-Actionables Ledger

| local_id | Bearing | Posture | Action / reason |
|---|---|---|---|
| D08-A1 | intake-3889 | decline | Do not add CodeAudio/C-DCT as a voice candidate. The paper reports no quality metric or baseline, and the voice lane is neural-codec based (handoffs/archived/qwen3-tts-voice-synthesis.md:117,465 @ c887004). The archived handoff must not be resurrected. |
| D08-A2 | intake-3890 | monitor | Re-check github.com/QwenLM/Qwen-SVG for a LICENSE, code or weights release. Ingest only if code or weights appear with quantitative evaluation. No active handoff owns this. |
| D08-A3 | intake-3889 | decline | Do not pursue SVG-as-image or video-as-code generation for MI210 serving. The generator is unnamed, and browser SVG/JS decode is not a GPU workload with a measured gain. |

The paper's sentence "could form the basis of a new paradigm" is a speculative claim, so it is declined rather than actioned.

## Dive-Surfaced Sources List

Each identifier below was read directly in `fetched/intake-3889.txt` reference list.

| URL / ID | Settles | Bearing | Recommendation | Reason |
|---|---|---|---|---|
| https://arxiv.org/abs/2601.03233 (arXiv 2601.03233, LTX-2) | Joint audio-video generator (cited as related work) | intake-3889 | decline | Joint AV video generator; outside our serving lane. |
| https://arxiv.org/abs/2609.33757 (arXiv 2609.33757, YuE2) | Symbolic plus audio music generation | intake-3889 | decline | Music generation; no current lane needs it. |
| https://arxiv.org/abs/2606.18788 (arXiv 2606.18788, HandwritingAgent) | Vector-stroke handwriting synthesis | intake-3889 | decline | No lane need. |

No new ingest-and-dive candidates were surfaced.

## Claim anchors

All 13 `claim_anchors` quotes in `/mnt/raid0/llm/tmp/dive-20261211/out/d08.json` were checked with a Python exact-substring test against their anchor files. Result: 13 anchors, 0 missing.

Artifact audit: clean
