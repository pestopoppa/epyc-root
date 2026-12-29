---
schema: epyc.brief.v1
id: UFH-ANDROID-CUA-SENSE-1
box_text_sha: t:d00f8aa5d6ccb130
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-orchestrator:clients/android/ufh-intranet/app/src/main/AndroidManifest.xml@f197328cd
- epyc-orchestrator:clients/android/ufh-intranet/app/src/main/kotlin/org/epyc/ufh/transport/ApiSchemas.kt@f197328cd
- epyc-orchestrator:clients/android/ufh-intranet/app/src/main/kotlin/org/epyc/ufh/ui/VoiceModeOverlay.kt@f197328cd
- epyc-orchestrator:src/cua/linux_sandbox_harness.py@f197328cd
- epyc-orchestrator:src/tools/flashcua_ril.py@f197328cd
- epyc-orchestrator:tests/unit/test_ufh_android_apk_contract.py@f197328cd
approach: '1) Add a Kotlin accessibility service package under org.epyc.ufh.cua declared with system service binding metadata
  (no extra user-level permissions beyond the current three), walking active window nodes into a compact JSON snapshot with
  bounds, resource IDs, interaction flags, and a monotonic SHA-256 frame fingerprint.

  2) Enforce an on-device privacy filter blocking protected windows, password vaults, payment apps, OS security settings,
  OTP/lock views, and anti-bot prompts prior to any network call, plus a non-interactive accessibility overlay drawing a translucent
  highlight rectangle over the planned target coordinates without dispatching real touches.

  3) Add a FastAPI route in epyc-orchestrator translating serialized mobile UI snapshots through deterministic fast-path rule
  matching and compact mobile RIL action tokens back to the handset, verified with Gradle unit tests, signed debug APK build
  under /mnt/raid0/llm/tools/android-toolchain/, updated APK contract checks, and Python unit/wiring suites.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ufh_android_apk_contract.py tests/unit/test_ufh_android_cua_sense.py
new_tests:
- tests/unit/test_ufh_android_apk_contract.py
- tests/unit/test_ufh_android_cua_sense.py
non_goals:
- Zero live touch, click, or text injection in Phase 1 (strictly read-only sense + ghost-highlight dry-run).
- Keep zero Firebase/Play Services/analytics and zero AGPL/MITNC dependencies; do not reload live :8000 during AutoPilot.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/harness-program.md: b476de3db3e6228aa0f6f69f7bf023dfef8d491b
    epyc-orchestrator:clients/android/ufh-intranet/app/src/main/AndroidManifest.xml@f197328cd: ddb0c21423ad1fa201a799b36c423bfa04a1e5f1
    epyc-orchestrator:clients/android/ufh-intranet/app/src/main/kotlin/org/epyc/ufh/transport/ApiSchemas.kt@f197328cd: 94f51bdf3182eb1ff6456fcdfea8f5188167518a
    epyc-orchestrator:clients/android/ufh-intranet/app/src/main/kotlin/org/epyc/ufh/ui/VoiceModeOverlay.kt@f197328cd: 0a729a616520f16e28bc43eb1f3197491a0a4283
    epyc-orchestrator:src/cua/linux_sandbox_harness.py@f197328cd: f71c9dd39a5aa16a2800f8eae2f5bbb38f9ad1c6
    epyc-orchestrator:src/tools/flashcua_ril.py@f197328cd: 8f0bade3929b78ab8cf736f96c0edd018b602a5e
    epyc-orchestrator:tests/unit/test_ufh_android_apk_contract.py@f197328cd: 4e6a4e9fff3396e17182e5349a839e3476ba9550
---
