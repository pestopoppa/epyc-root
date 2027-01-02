---
schema: epyc.brief.v1
id: INF-THIN-HOTPROXY-WAL-TELEMETRY-1
box_text_sha: t:c183c79cde58d2b6
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/engineering-hygiene-backlog.md
- epyc-root:docs/design/thin-hotproxy-wal-telemetry-20261229.md
- epyc-root:docs/governance/rulings/RULING-20270102-007.md
approach: '1) Provision a user-space Rust toolchain (rustc/cargo absent on default PATH) and build a lightweight static Rust
  HTTP/SSE reverse proxy crate in epyc-orchestrator that calls the Python control plane (with DM-LoRA v7 unchanged) only for
  routing decisions and streams raw SSE chunks directly from backend ports with flush-per-event and upstream disconnect cancellation.

  2) Emit structured request/stream telemetry directly into the shared Phase-1 SQLite WAL schema (EO@6b62c7fd4 src/telemetry/wal_sink.py)
  without blocking SSE chunk forwarding, preserving full rollback to the 6-worker uvicorn unit.

  3) Run the existing EO@6b62c7fd4 conformance harness (src/telemetry/sse_conformance.py) plus disconnect-cancel, WAL recovery,
  and rollback-drill tests with zero live :8000 cutover.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_thin_hotproxy_phase2_rust.py
new_tests:
- tests/unit/test_thin_hotproxy_phase2_rust.py
non_goals:
- No live :8000 cutover or Python routing/DM-LoRA v7 changes; keep 6-worker uvicorn rollback unit intact.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/engineering-hygiene-backlog.md: 27146c8a8850376b09d942380e17e6173b67cda6
    epyc-root:docs/design/thin-hotproxy-wal-telemetry-20261229.md: f4cc4bbd9fbed6561fe7b4eafe5ed99ebc41938f
    epyc-root:docs/governance/rulings/RULING-20270102-007.md: e7fc002efe1bef864d5ad9de06685fcc7580fe7b
---
