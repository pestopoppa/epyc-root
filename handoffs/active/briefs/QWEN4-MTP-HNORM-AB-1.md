---
schema: epyc.brief.v1
id: QWEN4-MTP-HNORM-AB-1
box_text_sha: t:c94605c6098da88a
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:src/models/qwen4exp.cpp::graph_mtp
approach: 'The upstream change is two hunks: hnorm loads as one flat hc*n_embd weight and the norm runs before the reshape,
  on every draft step including depth 1. The stored bytes are unchanged, but the new loader is strict about shape, so local
  conversions are checked first. Q38FN shares the graph but its MTP training convention is not known here, so it gets its
  own arm and a reject rule. All lane MTP acceptance numbers on Qwen4 predate this check. Both patches edit graph_mtp in qwen4exp.cpp;
  cherry-pick 0a069810 on top of the PR 33702 port, on a lane branch cut from champion/llama-cpp.

  '
acceptance: 'a JSON receipt holds the merge-base result, the hnorm shape per registry GGUF with a one-token load on the patched
  binary, and for 40 frozen greedy prompts (20 code copy/edit, 20 mixed chat, >= 256 tokens each, depth 3) the accepted-token
  count per draft position for old and new binaries on both devices and on Q38FN, zero token differences in no-speculation
  output, and a per-model verdict: adopt, gate per model family, or reject. Stop rule: model Qwen4-35B-A3B Q8_0, Q38FN UD-IQ4_XS
  + MTP · build Super-Champion 97163a1a5 with and without the 2-hunk change · metric accepted tokens per draft position (higher)
  · question: does the global hidden norm raise MTP acceptance at depth >= 2 on our GGUFs · effect vs error: about 10k drafted
  tokens per arm gives acceptance SE near 0.5 pp; the upstream commit message claims a gain only for self-fed draft steps
  · checkpoints: 20 prompts, then 40 · stop on answer: code-arm position 2+3 acceptance up >= 3 pp with interval excluding
  0 at 20 prompts · futility: |delta| < 1 pp with interval width < 2 pp at 40 prompts; reject on Q38FN if any position falls
  > 1 pp'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:src/models/qwen4exp.cpp: 5c616bc4310a071f45cacbc2b6d530822be836c6
---
