---
schema: epyc.brief.v1
id: UFH-ANDROID-CUA-EXEC-1
box_text_sha: t:9243371258c04af8
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-orchestrator:src/cua/bounded_events_guards.py@f197328cd
- epyc-orchestrator:src/api/a2ui_preference_capture.py@f197328cd
- epyc-orchestrator:clients/android/ufh-intranet/app/src/main/kotlin/org/epyc/ufh/transport/ApiSchemas.kt@f197328cd
- epyc-orchestrator:tests/unit/test_ufh_android_apk_contract.py@f197328cd
approach: '1) Implement a guarded mobile action runner inside the Kotlin accessibility service mapping planned primitives
  to Android gesture paths, node actions, and global navigation keys strictly for packages enabled in the user allowlist,
  verifying that the foreground package and node-tree digest match the planned generation token immediately before firing.

  2) Render a persistent floating Pause/Kill chip via the accessibility overlay window so a single hardware tap halts execution
  mid-sequence, and gate text entry or state-mutating clicks behind a single-use HMAC-signed confirmation prompt accepting
  either voice or button approval.

  3) Wire opt-in Android 11+ screenshot capture downscaled strictly as a visual fallback when accessibility labels are empty,
  automatically refusing secure or denylisted surfaces, and validate every abort and confirmation path via Kotlin unit tests,
  APK build, and Python pytest.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ufh_android_apk_contract.py tests/unit/test_ufh_android_cua_exec.py
new_tests:
- tests/unit/test_ufh_android_apk_contract.py
- tests/unit/test_ufh_android_cua_exec.py
non_goals:
- Never bypass sensitive-app denylists or OS FLAG_SECURE restrictions; never auto-execute Send/Delete/Pay/Call/Install without
  human confirmation.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/harness-program.md: b476de3db3e6228aa0f6f69f7bf023dfef8d491b
    epyc-orchestrator:src/cua/bounded_events_guards.py@f197328cd: c9ebee609d0fd7e3ac6f953751eccaa549fe601b
    epyc-orchestrator:src/api/a2ui_preference_capture.py@f197328cd: 0cf51899b6413472cebaa0208b5ce559be5c6e1f
    epyc-orchestrator:clients/android/ufh-intranet/app/src/main/kotlin/org/epyc/ufh/transport/ApiSchemas.kt@f197328cd: 94f51bdf3182eb1ff6456fcdfea8f5188167518a
    epyc-orchestrator:tests/unit/test_ufh_android_apk_contract.py@f197328cd: 4e6a4e9fff3396e17182e5349a839e3476ba9550
---
