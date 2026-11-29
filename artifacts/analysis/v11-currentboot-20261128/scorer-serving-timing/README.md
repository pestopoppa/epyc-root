# Q38FN CPU96 scorer timing

**TIMING_UNRESOLVED_NO_FOLD.** The ordinary CPU96 row `c23-qsa-score-serving-timing-20261129-r2` completed all ten prespecified blocks on November 29, 2026, from 16:23:37 to 17:45:34 UTC. Its 20 fresh servers all retired. The verified handback at 17:45:40 UTC found zero captured server or controller processes, no grant, no listener on port 27997 and zero KFD clients.

The scope was the selected `43fcf2f4` Q38FN UD-IQ4_XS plus Q8_0 MTP recipe, physical CPUs 0–95, signed draft window/vocabulary settings and scorer trace off. Each visit primed exactly 44,032 tokens, evaluated the fixed cached 2,048-token suffix in native views of 2,044 and 4, and stopped after one generated ID. The prefix and first suffix token matched across all visits and against the unscored readiness witnesses. Fixed prompt/cache counts, stop condition and MTP work matched. The primary metric is the native suffix prompt phase in milliseconds, using the fixed-work ratio OFF/ON. The prefix is outside that endpoint. `VISITS.csv` preserves all native and client times and hash references.

| Fixed contrast | Observations |
|---|---|
| Two stock/OFF control ratios, slower/faster | 1.042881×, 1.030449× |
| Two fresh OFF/OFF control ratios, slower/faster | 1.020296×, 1.046941× |
| Six OFF/ON timing ratios | 1.094800×, 1.016261×, 0.940262×, 1.111335×, 0.995833×, 1.125662× |
| Descriptive median and paired 95% interval | 1.055531×, 0.968047–1.118499× |

Both control sets exceeded the prespecified 1.02 ceiling and the descriptive interval spans parity. The sealed result leaves the +20% hypothesis inconclusive and yields no fold. The data describe this cached suffix on the current host boot and qualified CPU image. The results support no whole-prompt, other-model, GPU, or production throughput claim. The separately retained exact 384-token served readiness and CPU96 operator qualification remain valid in their scoped correctness roles.

Raw `RESULT.json` SHA-256 `736cd28596ac2f38ad32b91323ea3311e7a117f18550e79621ba1d5428598b60`. Verified handback SHA-256 `a1339230483d62d1796035c18e61be62d94ac09e85840e88d1bef1d9a52c749f`. The sanitized terminal receipt includes all ten block hashes, all 20 per-visit launch, output, server log and retirement hashes, image and request digests, and the current boot binding. R1's separate prelaunch failure remains archived.

Independent metadata replay after handback

```bash
python3 -I -B /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/qsa-score-serving-integration-20261129-PROPOSED/accept_served-r2.py timing
```
