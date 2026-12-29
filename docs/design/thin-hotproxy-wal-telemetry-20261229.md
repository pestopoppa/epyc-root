# Thin hot-proxy + WAL telemetry split for :8000 (2026-12-29)
Box: INF-THIN-HOTPROXY-WAL-TELEMETRY-1 (engineering-hygiene-backlog). Owner S3. Status: design, no live change.

## Current :8000 bottlenecks
- One uvicorn service runs 6 Python workers; each imports the full orchestrator, so RSS is duplicated (~6 GB total).
- All workers share one host CPU budget (NI/nice contention). GIL-bound work (JSON, SSE chunk relay, telemetry writes) stalls streaming.
- Streaming relay and structured telemetry run in the request path of the same workers that run routing logic.
- CPU-contention stalls trigger worker recycles (e.g. Watchdog #98), which drop in-flight SSE streams.
- Telemetry writers from 6 processes contend on SQLite/JSONL files.

## Goals
- Relay SSE/HTTP with no GIL on the hot path. Cut duplicated RSS. Keep AutoPilot and control-plane in Python.
- Telemetry writes never block a request.

## Phase 1: WAL telemetry sink (Python)
Interface (`src/telemetry/wal_sink.py`):
- `emit(kind: str, payload: dict, ts: float | None = None) -> None`. Non-blocking: puts on a bounded in-process queue (default 10k). When full it drops the oldest and increments `dropped_total`.
- A single writer thread per process batches inserts (<=500 rows or 50 ms) into `telemetry.db` (SQLite, `journal_mode=WAL`, `synchronous=NORMAL`, `busy_timeout=250`).
- Table `events(id INTEGER PK, ts REAL, kind TEXT, worker INT, payload JSON)`, index on `(kind, ts)`.
- `flush(timeout)` and `close()` for shutdown and tests. `stats()` returns queued, written, dropped, last_error.
- Flag: `ORCHESTRATOR_FEATURE_WAL_TELEMETRY=0` (default off); off keeps the existing writers.
- Retention: a reaper deletes rows older than N days and runs `wal_checkpoint(TRUNCATE)`.

## Phase 2: thin SSE proxy (Rust or Go)
Boundary:
- The proxy terminates client HTTP/SSE on :8000 and forwards to the Python app on a unix socket or loopback port. Python keeps routing, auth/policy, AutoPilot and the control plane.
- The proxy owns: connection accept, TLS if any, header passthrough, SSE chunk relay with flush-per-event, client-disconnect propagation (cancels upstream), per-request timeouts, and telemetry emission to the WAL sink (direct SQLite writes).
- It does not parse prompts or make routing decisions. It calls Python only for a routing/decision endpoint, then streams directly from the chosen llama-server (:8070/:8083/:8074).
- Python workers drop to 1-2 control-plane workers, which frees most of the ~6 GB.
- Language choice (Rust vs Go) is decided at the Phase 2 go/no-go. The criterion is a static binary, no GC pauses over 5 ms at p99, and ease of ops.

## Acceptance gates
- Phase 1: sink unit tests (ordering, overflow drop, crash-safe WAL recovery); p99 `emit()` < 50 us; zero added request latency at p95 on a replay load; flag-off is byte-identical.
- Phase 2: SSE conformance suite (first-token latency, chunk order, disconnect cancel) matches direct :8000 on a recorded corpus; RSS drops >= 3 GB; no dropped streams during a worker recycle; p95 TTFT regression <= 2%.

## Rollback
- Phase 1: set the flag to 0 and restart; the old writers resume and `telemetry.db` is left read-only for audit.
- Phase 2: a one-line service change points :8000 back to the uvicorn workers (keep the 6-worker unit file). Rollback drill required before any cutover.
- Cutover needs operator approval and a canary window with Watchdog alarms watched; there is no live change in this box until then.
