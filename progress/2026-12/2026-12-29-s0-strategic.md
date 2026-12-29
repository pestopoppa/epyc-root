# 2026-12-29 S0 strategic — operator decisions (20:34Z)
- YARN-E2 [x] RETIRED/CLOSED: use :8070 Qwen4-35B-A3B native 1M (9/9 NIAH), no YaRN swap of :8083.
- DHM-4 [x] RETIRED/CLOSED: pre-v14 Oct-2026 traces stale vs v14.2.2+.
- HS-STAGE-C [x] CLOSED: lift dry-run = 0 edits (no apply); lint compliance scoped to new/active boxes, 45% legacy target unreachable (cap 29.04%/24.95%). No task_lint code change.

## 21:11Z operator-approved frontier architecture boxes (S0)
- Filed RTG-PROPENSITY-IPS-OPE-1, RTG-DET-VERIFIER-FIRST-CASCADE-1, TD-33-KVPCSPL2-LIVE-ROUTING-1 in routing-program.md (all [non-inference], owner S3).
- Filed INF-THIN-HOTPROXY-WAL-TELEMETRY-1 in engineering-hygiene-backlog.md; design doc docs/design/thin-hotproxy-wal-telemetry-20261229.md.
- No live changes; all flags default-off.
