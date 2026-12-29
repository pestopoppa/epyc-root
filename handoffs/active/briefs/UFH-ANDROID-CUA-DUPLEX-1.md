---
schema: epyc.brief.v1
id: UFH-ANDROID-CUA-DUPLEX-1
box_text_sha: t:ada3a3be8d51077d
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-orchestrator:src/cua/qwendive_duplex_gateway.py@f197328cd
- epyc-orchestrator:src/cua/bounded_events_guards.py@f197328cd
- epyc-orchestrator:clients/android/ufh-intranet/app/src/main/kotlin/org/epyc/ufh/audio/VadRecorder.kt@f197328cd
- epyc-orchestrator:clients/android/ufh-intranet/app/src/main/kotlin/org/epyc/ufh/transport/VoiceStreamClient.kt@f197328cd
- epyc-orchestrator:src/api/routes/ufh_voice_async.py@f197328cd
approach: '1) Open a persistent LAN/Tailscale streaming channel pairing incremental Android UI-tree diffs with continuous
  voice-activity detection from the existing hands-free overlay so only changed UI snapshots transmit across the wire.

  2) Bind spoken interruptions and mid-flight corrections directly to the server duplex controller''s sticky request-cancellation
  ledger, immediately flushing queued phone gestures, releasing any active touch state, and invalidating stale confirmation
  nonces.

  3) Attach fast per-tick accessibility monitors detecting unexpected popups, repeated unchanged screens, and step/time ceiling
  hits into typed lifecycle events, proving zero post-cancel taps across Kotlin and Python replay suites.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ufh_android_apk_contract.py tests/unit/test_ufh_android_cua_duplex.py
new_tests:
- tests/unit/test_ufh_android_apk_contract.py
- tests/unit/test_ufh_android_cua_duplex.py
non_goals:
- Keep continuous duplex strictly opt-in behind an explicit toggle with hard idle/step timeouts; zero public internet exposure.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/harness-program.md: b476de3db3e6228aa0f6f69f7bf023dfef8d491b
    epyc-orchestrator:src/cua/qwendive_duplex_gateway.py@f197328cd: 5d108ac6f21b04b2986a83e030e7d74db2a6593f
    epyc-orchestrator:src/cua/bounded_events_guards.py@f197328cd: c9ebee609d0fd7e3ac6f953751eccaa549fe601b
    epyc-orchestrator:clients/android/ufh-intranet/app/src/main/kotlin/org/epyc/ufh/audio/VadRecorder.kt@f197328cd: 363ef90c43fa5e461c4da2b498d5aa75b72967ae
    epyc-orchestrator:clients/android/ufh-intranet/app/src/main/kotlin/org/epyc/ufh/transport/VoiceStreamClient.kt@f197328cd: ed50a744e2e005a2b1899c2f3dbb7f34bf3ecffa
    epyc-orchestrator:src/api/routes/ufh_voice_async.py@f197328cd: df0095de4487f1bed3bc2d350e820d36c2ffee37
---
