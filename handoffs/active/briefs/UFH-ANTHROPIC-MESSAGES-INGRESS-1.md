---
schema: epyc.brief.v1
id: UFH-ANTHROPIC-MESSAGES-INGRESS-1
box_text_sha: t:1a78a9e2b41ce7a9
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-orchestrator:src/api/routes/openai_compat.py@ee4e74797
- epyc-orchestrator:src/ufh_controls.py@ee4e74797
- epyc-orchestrator:src/reviewer/t3code_evidence_boundary.py@ee4e74797
- epyc-root:research/deep-dives/intake-20261223-friend-t3-mesh/w0a.md
- epyc-root:research/deep-dives/intake-20261223-friend-t3-mesh/adversarial_codex_review.md
approach: '1) Create a dedicated default-OFF FastAPI router (src/api/routes/anthropic_compat.py behind ORCHESTRATOR_ANTHROPIC_INGRESS_ENABLED=0)
  exposing POST /v1/messages and POST /v1/messages/count_tokens on :8000, translating requests into the existing _run_client_tool_completion
  pipeline rather than proxying raw llama-server /v1/messages (where b50185a54 server-chat.cpp drops is_error and weakens
  named tool_choice). 2) Preserve system blocks, multimodal image content blocks (routed to the existing vision path), parallel
  tool_use/tool_result turns with is_error propagation, exact named tool_choice validation refusing unexpected tool names
  or malformed JSON args, thinking blocks, cache_control accounting, UFHControls verbosity/LoRA flags, and AuditRecord capture.
  3) Verify both streaming SSE event sequences (message_start/content_block_*/message_delta/message_stop) and non-streaming
  replies using offline golden fixtures and an official Anthropic SDK client against a local loopback fake backend.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_anthropic_messages_ingress.py
new_tests:
- tests/unit/test_anthropic_messages_ingress.py
non_goals:
- Do not enable the ingress by default in live serving, do not bypass :8000 straight to llama-server :8070/:8083, and do not
  modify outbound src/backends/anthropic.py.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-orchestrator:src/api/routes/openai_compat.py@ee4e74797: 03861315103e7219dbe1301164609c5415c75201
    epyc-orchestrator:src/ufh_controls.py@ee4e74797: 883ebe44446896df61ca22b937690c6120360d78
    epyc-orchestrator:src/reviewer/t3code_evidence_boundary.py@ee4e74797: ffbf086d862c5b8d13b88fbb8d75195a06f281b3
    epyc-root:research/deep-dives/intake-20261223-friend-t3-mesh/w0a.md: 9da2fd6c55f26c2e11a1a97e1d54dd7ee4ffaf7a
    epyc-root:research/deep-dives/intake-20261223-friend-t3-mesh/adversarial_codex_review.md: 2008a50e4dd768f935713725738539a0b0193c04
---
