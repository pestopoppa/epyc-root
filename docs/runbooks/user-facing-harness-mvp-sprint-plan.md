# User-Facing Harness + Android Intranet APK — MVP Sprint Blueprint

Version: v1.1. Date: 2026-12-25. Status: PLAN (no code written). Start prerequisite: `v14` cutover complete. Zero disruption to live `v13.1`.
Brief of record: `handoffs/active/briefs/UFH-ANDROID-INTRANET-APK-1.md` (tier luna; non-goal: never block the S0 v14 kernel sprint).
Placement evidence: `docs/reports/speech-gpu1-placement-slo-check-2026-12-12.md`.
v1.1 changes: precedents section (new, section 1, with explicit authority precedence rule: archived blueprints are historical reference/ongoing-discussion context only, never authoritative over active handoffs or measured receipts); Pillar 2 rewritten with a factual CPU-vs-GPU TTS decision rule (v1.0 wrongly said `QT_CPU_THREADS=4` was validated on pure-CPU `qwen-tts`); EN/IT text-prep gate added to Pillars 2 and 4; Sprints 1-2 wire the existing `src/voice/` controller instead of rebuilding it.

## 0. Governance (hard rules)
- ZERO code or derivative reuse from `alesha-pro/llm.asm` (MITNC-1.0), AGPL-3.0 OmniParser, or any CC-BY-NC code. Reference-only reading is not permitted either; clean-room from our own sources.
- Every new dependency gets a license line in the PR (Apache-2.0/MIT/BSD only).
- No bare 12-to-19 digit integers in markdown (PII pre-commit). Use dates and hex SHAs only.
- Strictly local: LAN/Tailscale only. No public ingress, no cloud push, no telemetry SDKs (no Firebase, no Play Services analytics).

## 1. Precedents, Archived Handoffs & Existing Building Blocks (Do Not Reinvent)

> **Authority precedence (hard rule):** Archived voice/UI blueprints, operator drafts, and historical ledgers below are **historical reference and ongoing-discussion context only** — they are NOT authoritative over current active handoffs (`handoffs/active/`) or measured `v14` / `speech-v2` receipts. Where any archived document disagrees with current active handoffs or measured receipts, the active handoffs and measured receipts always win.

| Source | What it establishes | Reconciliation for this plan |
|---|---|---|
| `handoffs/archived/qwen3-tts-voice-synthesis.md` | Archived at Phase 4 BLOCKED `2026-07-31` ("unintelligible noise") | RESOLVED via upstream `qwentts.cpp` (`0.0%` round-trip WER). UNBLOCKED further by `SP2-FOLD-1` (`0e3be1cc`, `-99.4%` `pthread_create`), `CS-52` (`EIR@be4b3a117`, `QT_CPU_THREADS=4`) and `KVU-11c` (`--threads` / `QT_CPU_THREADS` promotion annotation). Do not reopen the noise investigation |
| `handoffs/archived/voice_recognition_setup.md` | Standalone faster-whisper baseline `2026-01-16` | Superseded by `whisper.cpp` / `transcribe.cpp` + `Parakeet v3`; history only |
| `handoffs/archived/personaplex_voice_interface.md` | Moshi/PersonaPlex-7B full-duplex BLOCKED in llama.cpp | Cascade architecture wins (STT -> LLM -> TTS); no full-duplex model in MVP |
| `docs/reference/speech/speech-native-interlocutor-operator-draft-20260924.md` | Operator's original voice-interlocutor + external-orchestrator intent | Reconciled against `handoffs/active/speech-and-multimodal.md` and `CS-8.RT1` (`EIR@9c83fad6d`, `2026-12-25`): MI210 cascade `268.4 ms` p50 / `278.6 ms` p95 beats MI210 `/v1/realtime` `LFM3-Audio-2B` `387.0 ms` p50 / `478.0 ms` p95 by `1.44x`. MVP = cascade; native-audio model stays a research lane |
| `docs/reference/speech/tts-italian-text-prep.md` | Bilingual EN/IT TTS text normalizer: numbers, years, Wi-Fi/frequency units (`2.4Ghz`, `5.0Ghz`), chemical symbols (`pH`), lexical-stress caveats (CS-8.L1..L3) | REQUIRED in Pillar 2 (server pre-TTS) AND Pillar 4 (APK client/server path); see G2.6 and G4.6. Reuse `src/voice/tts_text_normalize.py`, never a second normalizer |
| `docs/reference/speech/cpu-speech-contention-20260924.md` | Measured CPU speech vs CPU LLM contention; operator chose option D (no layout change) pending a bigger STT/TTS plan; whisper hangs on some core layouts; qwentts had no thread flag | This plan IS that bigger plan. Layout options in section 3 use its numbers; `thermal_node01` stays open (G2.4) |
| `docs/reference/kernel-manifests/speech-v2-manifest.md` | `production-speech-v1` frozen base; `SP2-005` (qwentts threadpool, non-spinning barrier, `--threads`/`QT_CPU_THREADS`) and `SP2-006` (whisper pool) folded into champions only, NOT production | Any speech kernel used here ships via a champion fold and manifest edit in the same commit; never piecemeal to production |
| `handoffs/archived/orchestrator-ui.md`, `handoffs/archived/ui-consolidated.md` | Aider/Gradio UI (`src/gradio_ui.py`, deprecated), OpenAI-compat API on `:8000`, SSE event contract, Whisper `:9000` | Pillar 1 builds on the same `:8000` SSE contract; Gradio is not revived; Screenpipe/OpenClaw items stay out of MVP |
| `handoffs/archived/user-facing-harness-index-history-through-2026-08-10.md` | Historical ledger of the Hermes-era harness index | Provenance only; the active index wins on any conflict. Do not dispatch from it |

### Existing Phase 4 Voice Controller (`CS-20..CS-26`, `progress/2026-12/2026-12-01.md` ~L808-814; Phase 4 closed 6/6)
Real modules on `epyc-orchestrator` `origin/main`, `src/voice/`: `__init__.py`, `barge_in.py`, `cascade.py`, `context_manager.py`, `contracts.py`, `controller.py`, `d5_routing.py`, `http_clients.py`, `language.py`, `routing_config.py`, `tts_text_normalize.py`, `vad.py`.
Real tests, `tests/unit/`: `test_cs17_voice_routing_config.py`, `test_cs19_voice_contract_acceptance.py`, `test_voice_cancellation_races.py`, `test_voice_controller_contract.py`, `test_voice_http_clients.py`, `test_voice_route_contract.py` (+ `test_cs22_vad_turn_detection.py` per the CS-22 closure row).
Rule: Sprints 1-2 WIRE and EXTEND these (VAD + `SemanticEndOfTurnHook` turn detection, `barge_in.py` cancellation, `cascade.py` STT->LLM->TTS turn routing, `http_clients.py` for `:9000`/`:9002`). Re-implementing a voice state machine, barge-in, or turn router is a review-blocking defect. Gaps found are filed as additive changes to these modules with their existing test files extended.

## 2. Pillar 1 — Web UI over `:8000`
Built atop `HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1` (`epyc-orchestrator@671fc04a3`): allowlisted 8-component A2UI SSE frames, single-use HMAC replay nonces, zero arbitrary HTML/script.

| Feature | Source of truth | Acceptance |
|---|---|---|
| Streaming tokens | SSE from `src/api/routes/chat.py` | first token rendered on first frame; no whole-reply buffering |
| Role/escalation badge | frame field naming role: `frontdoor` / `worker_fast` / `coder_escalation` / `architect_general` / `architect_critic` | updates live on escalation; unknown role renders neutral "unknown", never crashes |
| Thought/tool traces | A2UI collapsible component (allowlisted) | collapsed by default; text only |
| Session history | existing session store behind `:8000` | reload restores last N turns; delete removes server-side |
| Effort control | `ultra_fast` / `fast` / `balanced` / `quality` (`epyc-orchestrator@4ac426fde`) | per-turn value in request; server echo confirms applied value |
| Terseness slider | per-turn request param (new, additive, default = current behavior) | omitted param => byte-identical legacy behavior |

Gates:
- G1.1 Renderer accepts only the 8 allowlisted component types; fuzz with unlisted type, `<script>`, `javascript:` URL, oversized frame => all dropped, logged.
- G1.2 Replayed nonce rejected (second use => 4xx); expired nonce rejected.
- G1.3 CSP `default-src 'self'`; zero inline script; zero third-party origin (static grep gate).
- G1.4 Served as static assets by `:8000` (or sibling static route); no new open port.

## 3. Pillar 2 — Always-Hot Speech Loop
Isolated from the ROCm0 `:8070` frontdoor and from Nodes 2+3 (`DS41F-1214`). Voice turn orchestration is the existing `src/voice/` controller (section 1).

### 3.1 Factual basis for TTS threads (corrects v1.0)
- `CS-52` (`EIR@be4b3a117`) validated `QT_CPU_THREADS=4` on the **MI210 GPU `qwen-tts` path**: `23.7 ms` warm TTFA, `0.194` RTF, `~1.2-2.4 GiB` VRAM, idle threads `97 -> 5`, `-736.5 MiB` VmSize.
- It was NOT validated on pure-CPU `qwen-tts` (`HIP_VISIBLE_DEVICES=-1`). Any CPU-TTS number must come from a new Sprint 1 measurement (`CS-47` / `SPEECH-POKKA-10` CPU TTS latency check).
- STT candidate: `Parakeet v3 Q8`, `RTF 0.092-0.105` on 3 CPU threads (CPU-only). Frozen production STT stays `whisper-large-v3-turbo` `:9000` (CPU `-t 24`, cpuset 0-23, `HIP_VISIBLE_DEVICES=-1`) until Parakeet wins WER + latency in shadow A/B (EOU precedent: `scripts/speech/parakeet_eou/`).

### 3.2 Two viable always-hot layouts

| | Option A: Pure-CPU STT + CPU TTS (Node 0/1) | Option B (recommended default for the `<270 ms` cascade SLO): Pure-CPU STT + tiny GPU TTS |
|---|---|---|
| STT | `Parakeet v3 Q8`, 3 CPU threads, `HIP_VISIBLE_DEVICES=-1` | same |
| TTS | CPU `qwen-tts` `:9002`, `HIP_VISIBLE_DEVICES=-1` | GPU `qwen-tts` `:9002`, `QT_CPU_THREADS=4`, `~2.4 GiB` VRAM budget |
| Measured | STT RTF only; TTS CPU latency UNMEASURED | `23.7 ms` TTFA, `0.194` RTF (`CS-52`); cascade `268.4 / 278.6 ms` p50/p95 (`CS-8.RT1`, MI210) |
| GPU VRAM | zero | tiny; on ROCm1 spare VRAM, never on ROCm0 `:8070` |
| CPU contention | STT + TTS both on Node 0/1 CPU: CPU-vs-CPU hazard; `thermal_node01` burst validation required | STT only on CPU; TTS off the CPU contention domain |
| Main risk | misses `<270 ms` under shared CPU (collapse hazard measured up to 100x) | competes with the `:8083` voice-reasoning tenant and the section 4 drawer for ROCm1 VRAM |

Decision rule: default to Option B. Choose Option A only if (a) Sprint 1 CPU TTS TTFA meets G2.1 with n >= 30 AND (b) the `thermal_node01` burst check passes AND (c) ROCm1 VRAM headroom is needed by the drawer (G3.1) more than the TTS saves. Either option must keep ROCm0 `:8070` protected: explicit VRAM budget / ROCm1 placement, verified by a before/after frontdoor latency check (G3.3). Switching options is an operator call recorded in the sprint receipt.

### 3.3 Services

| Stage | Service | Notes |
|---|---|---|
| STT (frozen prod) | `whisper-large-v3-turbo` `:9000` | no change until Parakeet promotion |
| STT (candidate) | `Parakeet v3 Q8` via `transcribe.cpp` / `CrispASR` | shadow A/B; promote on WER + latency win |
| TTS | hot `qwen-tts` `:9002` (layout per 3.2) | resident; no cold start |
| Interaction | push-to-talk + barge-in | existing `barge_in.py` + cancel endpoint |

Targets and gates:
- G2.1 First TTS audio packet `< 350 ms` from text-ready AND full cascade turn `< 270 ms` p50 target (`CS-8.RT1` reference). Report median AND p95, n >= 30 per shape; state threads/np/ctx/voice/text length with every number.
- G2.2 Barge-in: audio stops `< 150 ms` after cancel; TTS slot freed (verified by next-request latency). Extend `test_voice_cancellation_races.py`, do not fork it.
- G2.3 Voice turns reason on `:8083` (GPU1) only. CPU LLM roles must not generate during a voice turn (CPU-vs-CPU collapse up to 100x).
- G2.4 Honest caveat, verbatim: open discrepancy `thermal_node01` — declared speech cpusets sit on Node 0/1, which thermal policy (DIMMA-F) wants avoided; layout pinned by a measured hang-avoidance rule. NOT resolved here; receipt states `positive_p95_slo_pass_claimed: false`; Sprint 1 must produce the first real voice-path p95 before any SLO-pass claim.
- G2.5 Speech services start/stop through stack tooling only (managed services), never ad-hoc. Speech kernels follow the manifest rule (champion fold, never piecemeal to production).
- G2.6 Server pre-TTS text-prep (EN/IT): `normalize_for_tts` (`src/voice/tts_text_normalize.py`) enabled on the live path via `CascadeBackend(tts_text_normalization=True, tts_language=...)`. Golden cases: numbers, years (e.g. 1963), `802.11n`, `2.4Ghz` / `5.0Ghz`, `pH`; English passthrough byte-identical; display text and `must_preserve` untouched. Enabling on live is an operator action after the re-listen is rated (existing TODO(operator)); lexical-stress/proper-noun errors stay a documented model-side caveat.

## 4. Pillar 3 — On-Demand Multimodal Drawer
Exclusive ROCm1 / dynamic GPU1 slot `:8083` (`policy: exclusive_on_demand`) when idle; never contends with ROCm0 `:8070`.

| Capability | Path | Budget / lifecycle |
|---|---|---|
| VLM inspection | `src/api/routes/chat_vision.py` (multipart image) | tenant `worker_vision`; warm on first use |
| Image gen | `ERNIE-Image-Turbo`, 1024x1024, 8-step DiT (`EIR@5bcee386b`) | evict after idle TTL; never co-resident with a 27B voice-turn tenant or the Option B TTS tenant unless the VRAM guard passes |

Lifecycle: `cold -> warming -> warm -> evicting -> cold`; one drawer tenant at a time.
- G3.1 VRAM guard: before load, query free ROCm1 VRAM; refuse (HTTP 503 + reason) if `free < model_need + headroom`. Headroom is measured in Sprint 2 and MUST include the Option B TTS reservation (`~2.4 GiB`).
- G3.2 Preemption by drain, never force-kill: in-flight voice/LLM turn finishes or cancels cleanly before eviction.
- G3.3 Zero allocation on ROCm0 (`:8070`): device-visibility env + before/after frontdoor latency within noise.
- G3.4 Cold-start and warm latency reported with n and shape.
- G3.5 Image output returned as bytes via the allowlisted image component only.

## 5. Pillar 4 — Android APK (`UFH-ANDROID-INTRANET-APK-1`)
Minimal, sideloadable, LAN/Tailscale only.

| Layer | Choice |
|---|---|
| Language/UI | Kotlin, Jetpack Compose |
| Transport | OkHttp SSE (chat), OkHttp multipart (attachments) |
| Audio | `MediaRecorder` (push-to-talk) / `AudioTrack` (streaming PCM or chunked TTS) |
| Config | base URL + STT/TTS endpoints editable in-app; defaults `:8000` / `:9000` / `:9002` |
| Modules | `ui/`, `repo/`, `transport/`, `audio/` — separated so new capabilities plug in |
| Text-prep | bilingual EN/IT: language tag sent per turn; TTS text normalized server-side by the same `normalize_for_tts`; client never re-normalizes |

Features: streaming text; image/file multipart to `chat_vision.py` / `documents.py`; push-to-talk STT; streaming TTS with barge-in (server-side `barge_in.py` semantics); Effort + Terseness controls; role badge.

Gates:
- G4.1 `pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ufh_android_apk_contract.py` passes: serialization against `:8000` schemas, SSE frame parsing, Effort/Terseness param names, multipart field names, language tag field.
- G4.2 Manifest audit: only `INTERNET` + `RECORD_AUDIO`; `usesCleartextTraffic` limited via network-security-config to RFC1918 + Tailscale CGNAT; no analytics/crash libs (dependency-lock grep gate).
- G4.3 Reproducible headless assembly (`./gradlew assembleDebug` in a pinned container; same inputs => same unsigned APK content hash recorded).
- G4.4 One-command sideload: `scripts/android/install.sh` wraps `adb install -r <apk>` (USB or `adb connect`).
- G4.5 Offline-safe: server unreachable => visible error state, no crash, bounded backoff.
- G4.6 Bilingual EN/IT text-prep gate: an APK-originated Italian turn containing `2.4Ghz`, a year, and `pH` yields normalized synthesizer text server-side (same golden cases as G2.6); an English turn is byte-identical with normalization on or off; the APK sends no pre-normalized text.
- Non-goals: no public exposure, no cloud push, no Play Store release in MVP.

## 6. Pillar 5 — Passive Feedback Capture
Wire `PreferenceCaptureLog` (`epyc-orchestrator@671fc04a3`) into learning loops.

| Signal | Writer | Consumer |
|---|---|---|
| `accept` / `reject` / `revise` (SHA-256 chained) | UI + APK buttons, `actor="human"` | SkillBank, episodic store, T4 |
| system outcomes | orchestrator, `actor="system"` | separate partition; never counted as human preference |

Wiring:
1. SkillBank (`epyc-orchestrator@3331933c1`): human `reject`/`revise` pairs feed failure-contrastive delta-skill distillation and stale-skill decay. `ORCHESTRATOR_SKILLBANK_FAILURE_CONTRASTIVE` stays default-OFF; flipping it is an operator decision.
2. Episodic store: each event links to turn id and role path; revise text stored as preferred continuation.
3. T4: offline drift regression via `servelearnbench_drift_gate.py`; nothing learned is promoted unless T4 passes.

Gates:
- G5.1 Chain verification: tamper any record => verifier fails at that index.
- G5.2 Partition test: a `system` event never satisfies a human-preference query (and vice versa).
- G5.3 Passive: zero extra prompts or blocking UI; one tap per event.
- G5.4 Flag OFF => SkillBank byte-identical to baseline (regression test).
- G5.5 Feedback data stays on-host; export manual and local only.

## 7. Hardware / Port Placement

| Component | Port | Device | CPU pin / env | Contention rule |
|---|---|---|---|---|
| Orchestrator API + Web UI (+ `src/voice/` controller) | `:8000` | CPU | existing | unchanged |
| Frontdoor | `:8070` | ROCm0 | existing | never shared with drawer or TTS |
| Dynamic GPU1 slot (voice reasoning, VLM, ERNIE) | `:8083` | ROCm1 | `GPU_Q2_LANE` 64-71,160-167 | exclusive on demand |
| STT (frozen) whisper-large-v3-turbo | `:9000` | CPU | 0-23, `HIP_VISIBLE_DEVICES=-1` | no CPU LLM generation during voice turn |
| STT (candidate) Parakeet v3 Q8 | shadow port TBD in Sprint 1 | CPU | 3 threads, `HIP_VISIBLE_DEVICES=-1`, Node 0/1 | same |
| TTS qwen-tts, Option B (default) | `:9002` | ROCm1 spare VRAM `~2.4 GiB` | `QT_CPU_THREADS=4` | counted in G3.1 budget; never ROCm0 |
| TTS qwen-tts, Option A | `:9002` | CPU | 24-39 declared, `HIP_VISIBLE_DEVICES=-1` | needs CPU TTS latency + `thermal_node01` check |
| Nodes 2+3 (`DS41F-1214`) | — | CPU | untouched | speech must not land here |

## 8. Security / Privacy Guardrails
- Bind services to LAN/Tailscale interfaces only; firewall deny elsewhere; no port-forward.
- UI: A2UI allowlist + HMAC single-use nonces; server never emits raw HTML/JS.
- Auth: per-device token issued locally; revocable; stored in Android Keystore.
- Uploads: size cap, MIME allowlist, local path with retention policy; no remote fetch of user-supplied URLs.
- Logs: no audio or image bytes; transcripts only if the operator enables them.
- Feedback and audio never leave the host.

## 9. Sprint Schedule (start after `v14` cutover; v13.1 untouched until then)

| Sprint | Scope | Exit gate |
|---|---|---|
| 0 — Prereqs | confirm `v14` live; freeze port/cpuset/VRAM table; stub `test_ufh_android_apk_contract.py`; baseline `:8070` latency; Effort/Terseness plumbing (additive); inventory `src/voice/` modules/tests against section 1 | baseline recorded; defaults byte-identical; contract test file exists (red OK); voice-module gap list filed |
| 1 — Web UI + Speech | Pillar 1; Pillar 2: wire existing `src/voice/` controller to `:9000`/`:9002`; measure Option A CPU TTS TTFA and Option B cascade p50/p95 (n >= 30); Parakeet shadow A/B; enable and golden-test `normalize_for_tts` (G2.6); first real voice-path p95 | G1.1-G1.4, G2.1-G2.6, layout decision recorded |
| 2 — Drawer + APK | Pillar 3 (VRAM headroom measured incl. TTS reservation); Pillar 4 incl. language tag + EN/IT text-prep gate; extend (not rewrite) `barge_in.py`/`http_clients.py` for the APK stream path | G3.1-G3.5, G4.1-G4.6 |
| 3 — Feedback + Hardening | Pillar 5; end-to-end canary (phone -> `:8000` -> voice -> feedback); privacy audit | G5.1-G5.5, section 10 |

Rules per sprint: one change per PR; canary end-to-end before any deploy; replay on real logs before republishing a verdict; two failed smokes => pause that lever; no live row used as a test suite.

## 10. Final Exit Gates (MVP done)
1. All pillar gates green with measured numbers (n, shape, median and p95 stated).
2. Frontdoor `:8070` latency within noise of the Sprint 0 baseline while drawer, TTS and voice run.
3. `v13.1`/`v14` serving never interrupted (no stack restart outside a declared window).
4. APK installs by one command, completes a text + voice + image turn on LAN (EN and IT), passes the manifest audit.
5. Governance: license ledger clean (no MITNC/AGPL/CC-BY-NC), PII scan clean.
6. Open items stay listed: `thermal_node01`, absence of a prior p95, `ORCHESTRATOR_SKILLBANK_FAILURE_CONTRASTIVE` OFF unless the operator flips it, Italian lexical-stress/proper-noun errors (model-side).

## 11. Risks

| Risk | Mitigation |
|---|---|
| CPU-vs-CPU collapse during voice turns | voice reasons on `:8083`; CPU LLM roles quiesced; Option B moves TTS off CPU; measured in G2.1 |
| `<270 ms` cascade / `<350 ms` TTS target missed | report honestly; tune `QT_CPU_THREADS` within the pinned budget only |
| ROCm1 VRAM exhaustion (drawer + TTS + voice tenant) | G3.1 guard includes TTS reservation; single-tenant drawer lifecycle |
| Reimplementing existing voice code | section 1 rule; review-blocking |
| Scope creep in APK | non-goals above; one module per capability |
