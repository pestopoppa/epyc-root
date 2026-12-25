---
schema: epyc.brief.v1
id: UFH-ANDROID-INTRANET-APK-1
box_text_sha: t:d5632bb43017dd4c
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-orchestrator:src/api/routes/chat.py@64cabac49
- epyc-orchestrator:src/api/routes/chat_vision.py@64cabac49
- epyc-orchestrator:src/api/routes/documents.py@64cabac49
- epyc-root:handoffs/active/harness-program.md
approach: '1) Scaffold a clean modular Android client project (Kotlin + Jetpack Compose + OkHttp SSE + MediaRecorder/AudioTrack)
  with a configurable local intranet base URL (defaulting to Beelzebub :8000 plus STT/TTS endpoint settings) and separated
  repository/transport/UI layers so future capabilities plug in cleanly. 2) Wire streaming text chat over SSE, multipart image
  and file attachments, push-to-talk audio capture routed to hot STT, streaming PCM/chunked TTS playback with barge-in cancel,
  and per-turn effort/terseness parameter toggles. 3) Verify deterministic headless APK assembly, protocol contract serialization
  tests against Beelzebub :8000 OpenAI/orchestrator schemas, and document one-command adb/sideload installation steps.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ufh_android_apk_contract.py
new_tests:
- tests/unit/test_ufh_android_apk_contract.py
non_goals:
- Do not expose Beelzebub to the public internet or add cloud push/telemetry dependencies (strictly local intranet LAN/Tailscale).
- Do not block S0 v14 kernel sprint promotion (post-v14 User-Facing Harness Sprint).
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-orchestrator:src/api/routes/chat.py@64cabac49: a74ee9ea2800d322c728d106668005f8daec09e0
    epyc-orchestrator:src/api/routes/chat_vision.py@64cabac49: 576b8da1814e4c7f288f0d029a7b2c3d39f95182
    epyc-orchestrator:src/api/routes/documents.py@64cabac49: 57efd50528dc3f47eb5ea770529f9c4a1438087b
    epyc-root:handoffs/active/harness-program.md: 478804cdd208d2963430de25a7a8456180b028c1
---
