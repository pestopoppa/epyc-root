# Stage-2 dive w0l — FlashCUA (blog + repo) and cua-driver 0.85.0

Run `intake-20261225-dec25`, policy `stage2-quality/v1`. Grounding views: epyc-root-main@1cccfaf3c, epyc-orchestrator-main@64cabac49, epyc-inference-research-main@478a77892.

<!-- ENTRY: intake-4587 -->
## intake-4587 — FlashCUA: Turning Open-Source VLMs into Real-Time Computer-Use (CMU L3 blog)

**Verdict:** adopt_patterns · **Relevance:** high · **Read:** FULL, dive-verified (body, all 12 figures, table-1, limitations, 28 references)

### What the stack does
FlashCUA takes an unmodified VLM (Qwen4-35B-A3B on one B300) and reaches ~100 ms per turn from screen capture to executed click. The authors present seven engineering layers. They say all but one of the ideas were already published; the contribution is getting them to work together.

1. **Weight bytes (NVFP4).** Routed experts are stored in 4 bits, attention runs in FP8, and the LM head stays BF16. Weight reads fall from ~6 GB to ~3.7 GB per token, which lifts the theoretical decode ceiling on 8 TB/s from ~1,330 to past 2,000 tok/s. FP4 tensor cores also speed up screenshot prefill (13.5 vs 2.25 PFLOPS).
2. **Persistent fused decode megakernel.** A standard engine splits the forward pass into hundreds of kernels and round-trips activations through HBM, so single-token decode reaches only 200–250 tok/s. The megakernel (after Hazy Research's "No Bubbles" design) keeps activations on-chip across fused layers.
3. **MTP speculative verify.** The built-in MTP drafts up to five tokens and one pass verifies six. About 4 of 6 are accepted on short action outputs. On the MoE, verifying 6–8 tokens reads under 2x the bytes of one token. Together with the megakernel, decoding 8 tokens drops from 35.6 ms (~225 tok/s) to 7.6 ms (1,019 tok/s). The blog never ablates the two contributions separately.
4. **RIL output grammar.** A click is `«click!x,y»` instead of a ~50-token JSON/XML tool call, so actions take under 10 tokens. At 1,000 tok/s that saves ~40 ms per action.
5. **Networking.** The client sends only changed regions (image deltas plus H.265/HEVC) over one persistent QUIC connection to a nearby server. Over 98% of pixels are static between 100 ms frames (0.49% changed on Click Grid, 1.83% on Google Flights).
6. **Pipelining and streaming actions.** Capture/upload, GPU work and return/execute run on different resources, so consecutive turns overlap and the action interval is set by the slowest stage. A streaming RIL parser types characters as tokens arrive; a 2,000-word story finishes in 15.2 s.
7. **Ahead-of-time compaction and behavior prompting.** At 10 FPS the context fills in ~15 s. Older screenshots are downscaled (saving over 10x tokens), re-encoded and prefilled into a new KV in ~21 ms slices during GPU idle gaps, then swapped in. This avoids a ~170 ms stall (slowest turn 52 ms instead of 222 ms in the illustrative timeline). Behavior prompting adds the time elapsed since the last action to each screenshot, so the model waits for slow OS transitions (Spotlight takes ~1 s) instead of retrying.

### Quantitative results and how far to trust them
- **Turn budget (Fig. 2, 1080p):** capture+upload ~25, ViT 16, prefill 20, decode ~19, return+exec ~20 ms. About 45% of the turn is off the GPU, which matches the "networking 40–50%" statement.
- **Table-1 / Fig. 10:** Qwen4 1,019 tok/s decode, ~100K tok/s prefill, 44.7 ms server TTFT, ~100 ms E2E (1x B300, megakernel). Muse-Glimmer-30B dense: 651 tok/s, ~200 ms. Inkling-Small-2-594B: 450 tok/s, 169.8 ms on 2x B300. DeepSeek-V4.1-Flash-1214: 1,340 tok/s, 113.9 ms on 4x B300. Only the Qwen4 row uses the megakernel, so the 4.5x decode gain is single-model evidence.
- **CUA-Speedrun OSWorld-50 (Fig. 9):** Qwen4 75.8% (37/50) at 6.36 s median / 16.1 s mean. DeepSeek (low) 87.6% at 7.83 s / 18.2 s, matching Skydive default's 87.6% but with 45.3 mean steps. Frontier reasoning models score 91–96% but take 48–88 s. The benchmark and leaderboard come from the same authors.
- **Aim Trainer (Fig. 11, 30 targets):** Qwen4 219 ms, DeepSeek 225, Inkling 235, Muse-Glimmer 383, Skydive 504 ms. There is no variance or CI. The README lists DeepSeek at **352 ms**, which conflicts with the blog, so only the Qwen4 number is consistent across both sources.
- **Accuracy caveat:** "over 12% lower" for Qwen4 is 11.8 points absolute (13.5% relative). The authors advise against production use without training.

### Transfer to our hardware
- **MI210 gfx90a:** The orchestrator registry pins `:8070` to Qwen4-35B-A3B **Q4_K_M** with `draft-mtp` (`mtp-Qwen4-35B-A3B-Q8_0-20261207.gguf`, `draft_max 4`) on ROCm0. Its recorded np1 MTP is **215.84 t/s**, which is the blog's "standard engine" level (~225 tok/s on B300 without MTP).
  - **Rough roofline estimate:** ~3B active params at ~4.8 bpw is ~1.8–2 GB/token. Over ~1.6 TB/s HBM2e that gives a ceiling of roughly 800 tok/s without speculation. So a large share of our step time is probably not weight streaming, and launch gaps or activation round-trips may account for it. That is the same pathology the megakernel removes.
  - **Hardware-bound piece:** NVFP4's prefill gain comes from Blackwell FP4 tensor cores; gfx90a prefill runs on BF16/FP16/INT8 MFMA. The bandwidth half of NVFP4 is already covered by Q4_K_M.
  - **What a megakernel port would require:** fusing Qwen4's hybrid GDN + QSA + MoE layers into a persistent HIP kernel. On gfx90a that means wave64 and 64 KB LDS per CU across 104 CUs. This is a real engineering project, so we gate it on measuring overhead first (A3), not on build cost.
  - A 35B-A3B fits on one MI210. The 2x MI210 + CPU layer-split path is unnecessary for this model, but would matter for an Inkling-class (594B) agent.
- **EPYC 9655 Zen 5:** These parts are CPU-native and transfer directly:
  - delta-tile diffing and software HEVC encode for Linux Xvfb tests (AVX-512 helps both);
  - RIL tokenization and parsing;
  - the whole no-GPU FlashCUA harness.

  CPU MoE decode at ~460 GB/s cannot sustain 10 FPS turns. It is adequate for low-rate agent steps and for Qwen3-VL screenshot prefill fallback experiments.
- **Prefill side:** a 1080p screenshot through Qwen3-VL/Qwen4 vision on MI210 BF16 MFMA is the dominant per-turn term at our decode rates. That makes the blog's delta-tile upload and RLT/codec-aligned patch skipping (refs 9–11) more valuable for us than for B300.

### Concrete EPYC actionables
- **A1 (immediate):** count tokens in our JSON tool-call format vs RIL for 20 canonical actions using the Qwen4 tokenizer, and time each on `:8070`. At ~216 tok/s, 50 wrapper tokens cost ~230 ms vs ~37 ms for 8 RIL tokens. This saving is proportionally larger than on B300.
- **Elapsed-time prompting:** add elapsed time to the desktop-agent observation template. The stage clocks from SPEECH-AX-CASCADE-CLOCKS-AND-TAXONOMY-1 already provide the timestamps.
- **A3 (queued):** measure the overhead fraction from retained rocprofv3 `:8070` traces before any persistent-kernel design.
- **Idle-gap compaction on llama.cpp:** prefill a downscaled-screenshot prefix into a second slot while idle (`--no-kv-unified` is already mandatory), then switch slots. Held until a multi-turn screen loop exists.

<!-- ENTRY: intake-4588 -->
## intake-4588 — Pranjal2041/FlashCUA repository (Apache-2.0)

**Verdict:** worth_investigating · **Relevance:** high · **Read:** FULL, dive-verified (README, GitHub page, LICENSE extra)

### What the code contains
The GitHub page shows 17 commits and these top-level directories: `asr`, `deepseek`, `glimmer`, `inkling`, `kit`, `live`, `megakernel`, `modal_run`, `pear_run`, `q4`, `ril`, `tests`, `tools`, `v0`, `v1`. The license is Apache-2.0, with a NOTICE file for third-party code. The README maps each blog stage to code:
- **Capture and upload:** `live/net/` (QUIC transport); the Linux client in `live/cli.py` sends changed tiles; the macOS client in `live/mac/Sources/Live/Video.swift` streams HEVC.
- **Read the screen:** a patched vLLM (`live/vllm.patch`) can process a frame *before* the instruction arrives, i.e. speculative image prefill. Idle-gap compaction of older screenshots is described in the live README.
- **Decode:** `q4/kern/` holds a custom CUDA kernel that verifies up to five MTP-drafted tokens alongside the current token in one pass. Together that is the blog's 6-token verify.
- **Execute:** streaming RIL parsers in Python (`live/ril.py`) and Swift (`Ril.swift`) emit typed text as it arrives and dispatch each complete action. For example, `«type!"Hello">key!return»` starts typing before generation finishes.

### What matters most for us: the no-GPU harness
`tools/check_desktop.py` runs the real client, transport and session loop against a private Xvfb display with **scripted model replies**. It runs CPU-only with scripted replies standing in for the model; requirements are Linux x86-64, Python 3.12, Rust and Xvfb. All four model profiles must click the green stripe at `(511, 413)`.

The README is explicit that this tests coordinate mapping, not grounding accuracy. That fits our constraint exactly: SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1 is blocked waiting for a Mac operator and requires zero unintended actions. A Linux Xvfb loop on EPYC (`taskset 20-23`, CPU torch) lets us test RIL dispatch, screen-coordinate rescaling and streaming typing with no risk. Its model endpoint can later point at our OpenAI-compatible `:8000/v1`.

### Serving side and gaps
- **Live serving:** `live/serve.sh` runs on Modal B300 (or B200 for Qwen4) and needs user-supplied NVFP4 weights. It saves screenshots and prompts by default, a privacy point for any desktop we connect.
- **Reaction times:** the model table gives 219 ms (Qwen4), 235 ms (Inkling 2 Small, 2x B300), **352 ms (DeepSeek, 4x B300)** and 383 ms (Muse Glimmer 1.5 30B). The DeepSeek figure contradicts the blog's 225 ms, and the README still warns of ~40-pixel click offsets for Inkling and DeepSeek.
- **Porting the kernels:** the CUDA `megakernel/` and `q4/kern/` are the reference for any HIP port. They target Blackwell (FP4/FP8 tensor cores, larger shared memory), so a gfx90a version would need reworked tiling for 64 KB LDS and wave64. It would also need to drop FP4 in favour of our Q4_K_M/IQ4_XS dequant paths. IQ4_XS would cut bytes further (~4.25 bpw) but uses a non-linear codebook lookup that costs VALU work inside a fused kernel.

### Actionables
- **A2 (immediate):** run `check_desktop.py` on EPYC with CPU torch under taskset 20-23, then do one scripted-to-live swap against `:8000/v1` on Xvfb 1280x736. Zero real desktop actions.
- **Reuse the RIL parsers directly:** they are Apache-2.0 and backend-independent, so they can serve as the action layer for the Freefall/OpenSkydive comparison.
- **Keep `q4/kern` as monitor:** revisit it only if A3 shows that kernel gaps or activation round-trips make up at least 30% of MI210 np1 decode time.

<!-- ENTRY: intake-4589 -->
## intake-4589 — trycua/cua release cua-driver-rs v0.85.0

**Verdict:** worth_investigating · **Relevance:** medium · **Read:** FULL, dive-verified (monorepo README, release-notes page extra, LICENSE.md)

### What Cua Driver is
Cua Driver is an MIT-licensed, standalone GUI and browser automation layer for macOS, Windows and Linux, exposed over CLI, MCP and typed SDKs (Python/TypeScript/Rust).
- **Background delivery:** agents act without stealing the pointer or focus, where the platform supports it.
- **Cua Cloud:** remote macOS desktops expose the **identical MCP tool schema**, so a harness built locally replays unchanged.
- **Other parts of the monorepo:** Lume (Apple Virtualization VMs), the `cua` SDK with gVisor sandboxes, Cua Bench, and CUA-S1. CUA-S1 is a family of small "System 1" scoring models; its forms profile has weights on HF `cua-ai/cua-s1-forms`.
- **Licensing is mixed:**
  - Cua Spaces and Cua Driver Bench are FSL-1.1-MIT. Driver Bench was MIT before 11 Oct 2026.
  - The optional `cua-perception` extension bundles an AGPL-3.0-only OmniParser artifact, with network-use source obligations.
  - The deprecated `cuabot` npm package carries a "do not run" security warning.

### What 0.85.0 changes
The release-notes page lists 2 features, 44 fixes and 1 performance change.
- **Main feature:** "event-driven BrowserState + raw CDP browser tool, remove legacy browser engine" (#9974).
- **Fixes:** most target input reliability on Linux X11/Wayland/AT-SPI, for example:
  - refuse input while the screen is locked;
  - wait for X11 focus readiness before typing;
  - verify AT-SPI `type_text` by reading it back;
  - support Hyprland rotated outputs;
  - publish the window `coordinate_space` and rescale host-resized coordinates;
  - harden isolated-browser teardown and CDP eviction.
- **Performance:** a faster Lanczos3 downscale for Windows frames.
- **Provenance:** release assets are sigstore-signed with SHA256SUMS.

The operator steering cites an Online-Mind2Web lift (7/20 to 14/20) with lower wall time and tokens. **Neither fetched text states that figure.** It most likely sits in PR #9974, which was not fetched. Until A4 confirms it, treat it as unverified.

### Why it matters: separating harness from model
FlashCUA's gains mix model, serving and harness effects: RIL, QUIC transport and compaction all live in the harness. Cua Driver gives us a third executor arm next to Freefall (MIT) and OpenSkydive (Apache 2.0) for the macOS desktop-agent lane. Its read-only tools (`list_windows`, `get_window_state`, screenshots) fit the zero-action dry-run.
- **Proposed benchmark:** hold the model fixed (Qwen4 on `:8000/v1`, or Qwen3-VL through the live vision routes) and vary the harness. That isolates the browser-state representation effect the release claims.
- **Coordinate handling:** the `coordinate_space` publication in 0.85.0 targets the same class of bug FlashCUA hit (40-pixel y-offsets).
- **Hardware:** none of this touches the GPU. Cua Driver runs on the Mac (or on a Linux desktop on EPYC), and the MI210s only serve the model. Its Linux X11 fixes matter if we drive Xvfb/Hyprland desktops from EPYC in the A2 harness.

### Decline
We decline `cua-perception` for redistribution or network serving because of its AGPL-3.0-only OmniParser artifact. Screen grounding is already covered by the live Qwen3-VL vision routes and the AX-tree fast path.

### Actionables
- **A4 (queued):** fetch PR #9974 and record the benchmark subset, model, success, wall time and tokens before and after. If confirmed, add a cua-driver MCP arm to the dry-run comparison with the model held fixed.
- **Monitor CUA-S1-FORMS:** reopen only if the task manifest gains form-filling tasks or a CPU System-1 pre-router arm is scheduled. The command-prerouter consumer is experimental and has no CPU classifier deployed.
