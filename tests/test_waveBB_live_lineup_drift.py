import json
import time

import pytest

from dashboard import server
from scripts.handoffs import index_state


@pytest.fixture
def lineup(tmp_path, monkeypatch):
    path = tmp_path / "live_lineup.json"
    monkeypatch.setenv("EPYC_LIVE_LINEUP_PATH", str(path))

    def write(drift=(), age=0):
        path.write_text(json.dumps({"schema": "epyc.live_lineup.v1",
                                    "generated_ts": time.time() - age,
                                    "drift": list(drift), "ports": {}, "roles": {}}))
        return path
    return path, write


def test_dashboard_ok_and_drift(lineup):
    _, write = lineup
    write()
    assert server.live_lineup_payload()["status"] == "ok"
    assert server.live_lineup_health()[0] == 200
    write([{"message": "DRIFT: test"}])
    payload = server.live_lineup_payload()
    assert payload["status"] == "drift"
    assert payload["drift_count"] == 1
    assert payload["_freshness"]["data_health"] == "degraded"
    assert payload["_freshness"]["data_errors"] == ["DRIFT: test"]
    assert server.live_lineup_health()[0] == 503
    assert any("DRIFT: test" in row["why"] for row in server.health_payload()["attention"])


def test_dashboard_absent_and_corrupt(lineup):
    path, _ = lineup
    assert server.live_lineup_payload()["status"] == "absent"
    assert server.live_lineup_health()[0] == 200
    path.write_text("{")
    payload = server.live_lineup_payload()
    assert payload["status"] == "degraded"
    assert payload["_freshness"]["data_health"] == "degraded"
    assert payload["_freshness"]["data_errors"][0].startswith("live_lineup unreadable:")
    assert server.live_lineup_health()[0] == 503


def test_index_warnings(lineup, monkeypatch):
    path, write = lineup
    assert index_state.live_lineup_drift_warnings(path, live_probe=False) == []
    write()
    assert index_state.live_lineup_drift_warnings(path, live_probe=False) == []
    write([{"message": "DRIFT: test"}])
    assert index_state.live_lineup_drift_warnings(path, live_probe=False) == ["DRIFT: test"]
    write([{"message": "DRIFT: test"}], age=90000)
    warnings = index_state.live_lineup_drift_warnings(path, live_probe=False)
    assert warnings[0] == "DRIFT: test"
    assert warnings[1].startswith("live_lineup.json is stale")
    monkeypatch.setenv("EPYC_INDEX_SKIP_LIVE_LINEUP", "1")
    assert index_state.live_lineup_drift_warnings() == []
    assert index_state.live_lineup_drift_warnings(path, live_probe=False) == warnings
