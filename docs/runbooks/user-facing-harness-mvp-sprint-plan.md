# User-Facing Harness + Android Intranet APK — MVP Sprint Blueprint

Status: PLAN (no code written). Date: 2026-12-25. Start prerequisite: `v14` cutover complete. Zero disruption to live `v13.1`.
Brief of record: `handoffs/active/briefs/UFH-ANDROID-INTRANET-APK-1.md` (tier luna; non-goal: never block the S0 v14 kernel sprint).
Placement evidence: `docs/reports/speech-gpu1-placement-slo-check-2026-12-12.md`.

## 0. Governance (hard rules)
- ZERO code or derivative reuse from `alesha-pro/llm.asm` (MITNC-1.0), AGPL-3.0 OmniParser, or any CC-BY-NC code. Reference-only reading is not permitted either; clean-room from our own sources.
- Every new dependency gets a license line in the PR (Apache-2.0/MIT/BSD only).
- No bare 12-to-19 digit integers in markdown (PII pre-commit). Use dates and hex SHAs only.
- Strictly local: LAN/Tailscale only. No public ingress, no cloud push, no telemetry SDKs (no Firebase, no Play Services analytics).

## 1. Pillar 1 — Web UI over `:8000`
Built atop `HARNESS-A2UI-AND-PREFERENCE-CAPTURE-1` (`epyc-orchestrator@671fc04a3`): allowlisted 8-component A2UI SSE frames, single-use HMAC replay nonces, zero arbitrary HTML/script.

| Feature | Source of truth | Acceptance |
|---|---|---|
| Streaming tokens | SSE from `src/api/routes/chat.py` | first token rendered on first frame; no buffering of whole reply |
| Role/escalation badge | frame field naming role: `frontdoor` / `worker_fast` / `coder_escalation` / `architect_general` / `architect_critic` | badge updates live on escalation; unknown role renders as neutral "unknown", never crashes |
| Thought/tool traces | A2UI collapsible component (allowlisted) | collapsed by default; content rendered as text only |
| Session history | existing session store behind `:8000` | reload restores last N turns; delete removes server-side |
| Effort control | `ultra_fast` / `fast` / `balanced` / `quality` (`epyc-orchestrator@4ac426fde`) | per-turn value sent in request; server echo confirms applied value |
| Terseness slider | per-turn request param (new, additive, default = current behavior) | omitted param => byte-identical legacy behavior |

Gates:
- G1.1 Renderer accepts only the 8 allowlisted component types; fuzz test with unlisted type, `<script>`, `javascript:` URL, and oversized frame => all dropped, logged.
- G1.2 A replayed nonce is rejected (second use => 4xx), expired nonce rejected.
- G1.3 CSP `default-src 'self'`; zero inline script; zero third-party origin (static grep gate).
- G1.4 Served as static assets by `:8000` (or a sibling static route); no new open port.

## 2. Pillar 2 — Always-Hot Speech Loop
Isolated from the ROCm0 `:8070` frontdoor and from Nodes 2+3 (`DS41F-1214`). Speech never touches a GPU: both services run with `HIP_VISIBLE_DEVICES=-1`.

| Stage | Service | Device / pin | Notes |
|---|---|---|---|
| STT (default, frozen prod) | `whisper-large-v3-turbo` `:9000` | CPU, `HIP_VISIBLE_DEVICES=-1`, cpuset 0-23 (declared) | production path; no change in Sprint 1 |
| STT (candidate) | `Parakeet v3` via `transcribe.cpp` / `CrispASR` | CPU, Node 0/1 | shadow A/B only; promote only on WER + latency win; EOU arm precedent: `scripts/speech/parakeet_eou/` |
| TTS | hot `qwen-tts` `:9002` | CPU, `QT_CPU_THREADS=4`, `HIP_VISIBLE_DEVICES=-1`, cpuset 24-39 (declared) | kept resident; no cold start |
| Interaction | push-to-talk + barge-in | client side + cancel endpoint | barge-in cancels in-flight TTS stream and LLM turn |

Targets and gates:
- G2.1 First TTS audio packet `< 350 ms` from text-ready. Report median AND p95 with n >= 30 per shape (threads/ctx/voice/text length stated with every number).
- G2.2 Barge-in: audio stops `< 150 ms` after cancel; server frees the TTS slot (verified by next request latency).
- G2.3 Voice turns reason on `:8083` (GPU1) only, per the placement receipt. CPU LLM roles must not generate during a voice turn; CPU-vs-CPU overlap on 0-39 measured as a collapse hazard (up to 100x).
- G2.4 Honest caveat, carried verbatim: open discrepancy `thermal_node01` — the declared speech cpusets sit on Node 0/1, which the thermal policy (DIMMA-F) wants avoided. The layout is pinned by a measured hang-avoidance rule. This plan does NOT claim it resolved; the receipt states `positive_p95_slo_pass_claimed: false` and Sprint 1 must produce the first real voice-path p95 before any SLO-pass claim.
- G2.5 Speech services start/stop through the stack tooling only (managed services), never ad-hoc.

## 3. Pillar 3 — On-Demand Multimodal Drawer
Exclusive ROCm1 / dynamic GPU1 slot `:8083` (`policy: exclusive_on_demand`) when idle; never contends with ROCm0 `:8070`.

| Capability | Path | Budget / lifecycle |
|---|---|---|
| VLM inspection | `src/api/routes/chat_vision.py` (multipart image) | tenant `worker_vision`; warm on first use |
| Image gen | `ERNIE-Image-Turbo`, 1024x1024, 8-step DiT (`EIR@5bcee386b`) | evict after idle TTL; never co-resident with a 27B voice-turn tenant unless VRAM guard passes |

Lifecycle: `cold -> warming -> warm -> evicting -> cold`; one drawer tenant at a time.
- G3.1 VRAM budget guard: before load, query free VRAM on ROCm1; refuse (HTTP 503 + reason) if `free < model_need + headroom`. Headroom value fixed in Sprint 2 from a measured number, not a guess.
- G3.2 Preemption by drain, never force-kill: in-flight voice/LLM turn finishes or is cancelled cleanly before eviction.
- G3.3 Zero allocation on ROCm0 (`:8070`) — verified by device-visibility env + a before/after frontdoor latency check within noise.
- G3.4 Cold-start time and warm latency reported with n and shape; no "fast" claim without them.
- G3.5 Image output returned as bytes via the allowlisted image component only.

## 4. Pillar 4 — Android APK (`UFH-ANDROID-INTRANET-APK-1`)
Minimal, sideloadable, LAN/Tailscale only.

| Layer | Choice |
|---|---|
| Language/UI | Kotlin, Jetpack Compose |
| Transport | OkHttp SSE (chat), OkHttp multipart (attachments) |
| Audio | `MediaRecorder` (push-to-talk) / `AudioTrack` (streaming PCM or chunked TTS) |
| Config | base URL + STT/TTS endpoints editable in-app; defaults `:8000` / `:9000` / `:9002` on the intranet host |
| Modules | `ui/` , `repo/` , `transport/` , `audio/` — separated so new capabilities plug in |

Features: streaming text; image/file multipart to `chat_vision.py` / `documents.py`; push-to-talk STT; streaming TTS with barge-in; Effort + Terseness controls; role badge.

Gates:
- G4.1 `pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ufh_android_apk_contract.py` passes (brief acceptance): request/response serialization against `:8000` schemas, SSE frame parsing, Effort/Terseness param names, multipart field names.
- G4.2 Manifest audit: only `INTERNET` + `RECORD_AUDIO` permissions; `usesCleartextTraffic` limited via network-security-config to RFC1918 + Tailscale CGNAT ranges; no analytics/crash-reporting libs (dependency-lock grep gate).
- G4.3 Reproducible headless assembly (`./gradlew assembleDebug` in a pinned container; same inputs => same unsigned APK content hash recorded).
- G4.4 One-command sideload: `scripts/android/install.sh` wraps `adb install -r <apk>`; documented in the runbook; works over USB or `adb connect` on LAN.
- G4.5 Offline-safe: server unreachable => visible error state, no crash, no retry storm (bounded backoff).
- Non-goals: no public exposure of the host, no cloud push, no Play Store release in MVP.

## 5. Pillar 5 — Passive Feedback Capture
Wire `PreferenceCaptureLog` (`epyc-orchestrator@671fc04a3`) into learning loops.

| Signal | Writer | Consumer |
|---|---|---|
| `accept` / `reject` / `revise` (SHA-256 chained) | UI + APK buttons, `actor="human"` | SkillBank, episodic store, T4 |
| system outcomes | orchestrator, `actor="system"` | kept in a separate partition; never counted as human preference |

Wiring:
1. SkillBank (`epyc-orchestrator@3331933c1`): human `reject`/`revise` pairs feed failure-contrastive delta-skill distillation and stale-skill decay. Flag `ORCHESTRATOR_SKILLBANK_FAILURE_CONTRASTIVE` stays default-OFF; flipping it is an operator decision, not part of this sprint's merge.
2. Episodic store: each captured event links to the turn id and role path; revise text stored as the preferred continuation.
3. T4: offline drift regression via `servelearnbench_drift_gate.py`; nothing learned from feedback is promoted unless the T4 gate passes.

Gates:
- G5.1 Chain verification: tamper any record => verifier fails at that index.
- G5.2 Partition test: a `system` event can never satisfy a human-preference query (and vice versa).
- G5.3 Capture is passive: zero extra prompts or blocking UI; one tap per event.
- G5.4 With the flag OFF, SkillBank behavior is byte-identical to baseline (regression test).
- G5.5 Feedback data stays on-host; export is manual and local only.

## 6. Hardware / Port Placement

| Component | Port | Device | CPU pin / env | Contention rule |
|---|---|---|---|---|
| Orchestrator API + Web UI | `:8000` | CPU | existing | unchanged |
| Frontdoor | `:8070` | ROCm0 | existing | never shared with drawer |
| Dynamic GPU1 slot (voice reasoning, VLM, ERNIE) | `:8083` | ROCm1 | `GPU_Q2_LANE` 64-71,160-167 | exclusive on demand |
| STT whisper-large-v3-turbo | `:9000` | CPU | 0-23, `HIP_VISIBLE_DEVICES=-1` | no CPU LLM generation during voice turn |
| TTS qwen-tts | `:9002` | CPU | 24-39, `HIP_VISIBLE_DEVICES=-1`, `QT_CPU_THREADS=4` | same |
| Nodes 2+3 (`DS41F-1214`) | — | CPU | untouched | speech must not land here |

## 7. Security / Privacy Guardrails
- Bind services to LAN/Tailscale interfaces only; firewall deny from any other source; no port-forward.
- UI: A2UI allowlist + HMAC single-use nonces; server never emits raw HTML/JS.
- Auth: per-device token issued locally; revocable; stored in Android Keystore.
- Uploads: size cap, MIME allowlist, stored under a local path with retention policy; no remote fetch of user-supplied URLs.
- Logs: no audio or image bytes in logs; transcripts only if the operator enables them.
- Feedback and audio never leave the host.

## 8. Sprint Schedule (start after `v14` cutover; v13.1 untouched until then)

| Sprint | Scope | Exit gate |
|---|---|---|
| 0 — Prereqs | confirm `v14` live; freeze port/cpuset table; stub `test_ufh_android_apk_contract.py`; baseline `:8070` latency; Effort/Terseness param plumbing (additive) | baseline recorded; param default is byte-identical; contract test file exists (red is OK) |
| 1 — Web UI + Speech | Pillar 1 and Pillar 2; first real voice-path p95 (resolves the "no p95" gap) | G1.1-G1.4, G2.1-G2.5 |
| 2 — Drawer + APK | Pillar 3 and Pillar 4; VRAM guard headroom measured | G3.1-G3.5, G4.1-G4.5 |
| 3 — Feedback + Hardening | Pillar 5; end-to-end canary (phone -> `:8000` -> voice -> feedback); privacy audit | G5.1-G5.5, section 9 |

Rules per sprint: one change per PR; canary run end-to-end before any deploy; replay on real logs before republishing a verdict; two failed smokes => pause that lever; no live row used as a test suite.

## 9. Final Exit Gates (MVP done)
1. All pillar gates green with measured numbers (n, shape, median and p95 stated).
2. Frontdoor `:8070` latency within noise of the Sprint 0 baseline while drawer and voice run.
3. `v13.1`/`v14` serving never interrupted (no stack restart outside a declared window).
4. APK installs by one command, completes a text + voice + image turn on LAN, and passes the manifest audit.
5. Governance: license ledger clean (no MITNC/AGPL/CC-BY-NC), PII scan of the doc clean.
6. Open items stay listed, not hidden: `thermal_node01`, absence of a prior p95, flag `ORCHESTRATOR_SKILLBANK_FAILURE_CONTRASTIVE` still OFF unless the operator flips it.

## 10. Risks
| Risk | Mitigation |
|---|---|
| CPU-vs-CPU collapse during voice turns | voice reasons on `:8083`; CPU LLM roles quiesced; measured in G2.1 |
| `<350 ms` TTS target missed on shared CPU | report honestly; tune `QT_CPU_THREADS` within the pinned cpuset only |
| ROCm1 VRAM exhaustion by drawer | G3.1 guard + single-tenant lifecycle |
| Scope creep in APK | non-goals above; one module per capability |
