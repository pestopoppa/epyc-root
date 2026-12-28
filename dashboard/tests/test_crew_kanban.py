"""Crew Kanban: schema, fallback states, and the read-only invariant."""

import re
from pathlib import Path

from dashboard import crew_kanban, server

BUS = {"agents": [{"id": f"a{i}", "role": "main", "heartbeat_class": "fresh",
                   "task_id": "T1" if i == 0 else None} for i in range(3)],
       "_freshness": {"staleness_class": "fresh", "as_of": "2026-12-28T00:00:00Z"}}
QUEUE = {"rows": [
    {"task_id": "T1", "status": "RUNNING", "claimed_by": "a0", "phase": "Running the tests", "progress": 60},
    {"task_id": "T2", "status": "READY", "title": "next"},
    {"task_id": "T3", "status": "REVIEW", "tests": "pass", "diff": "+10 -2"},
    {"task_id": "T4", "status": "DONE"}],
    "_freshness": {"staleness_class": "fresh"}}
BOARD = {"columns": {"completed": [{"id": "H1", "title": "done"}]}, "_freshness": {"staleness_class": "fresh"}}
TL = {"daily_flow": [{"date": "2026-12-27", "agent_moved": 4, "operator_moved": 1}],
      "_freshness": {"staleness_class": "fresh"}}


def test_schema_columns_grid_links_chart():
    p = crew_kanban.build_payload(bus=BUS, queue=QUEUE, board=BOARD, timeline=TL)
    assert p["column_order"] == ["todo", "working", "ready", "shipped"]
    for col in p["columns"].values():
        assert set(col["freshness"]) == {"as_of", "stale", "source_status"}
    assert len(p["crew"]["slots"]) == 16
    assert [s["slot"] for s in p["crew"]["slots"]] == list(range(1, 17))
    assert p["crew"]["slots"][0]["card_id"] == "T1"
    assert p["crew"]["slots"][0]["progress"] == 60
    assert p["crew"]["slots"][5]["state"] == "empty"
    ready = p["columns"]["ready"]["cards"][0]
    assert ready["badges"]["read_only"] and ready["badges"]["token_queue_url"] == "/bus"
    assert p["columns"]["shipped"]["count"] == 2
    assert p["agent_vs_operator_cards_moved"]["available"]
    assert p["agent_vs_operator_cards_moved"]["points"][0] == {
        "date": "2026-12-27", "agent": 4, "operator": 1}


def test_empty_and_stale_fallbacks():
    p = crew_kanban.build_payload(bus=None, queue={"error": "x"}, board={}, timeline=None)
    assert all(c["empty"] for c in p["columns"].values())
    assert len(p["crew"]["slots"]) == 16
    assert p["_freshness"]["stale"]
    assert p["_freshness"]["source_status"]["queue"] == "absent"
    assert not p["agent_vs_operator_cards_moved"]["available"]
    stale = dict(QUEUE, _freshness={"staleness_class": "stale"})
    p = crew_kanban.build_payload(bus=BUS, queue=stale, board=BOARD, timeline=TL)
    assert p["columns"]["todo"]["freshness"]["stale"]
    assert p["columns"]["todo"]["freshness"]["source_status"] == {"queue": "stale"}


def test_routes_registered_read_only():
    assert server.API_ROUTES["/api/crew-kanban"] is server.crew_kanban_payload
    assert server.HTML_ROUTES["/crew-kanban"].name == "crew_kanban.html"
    assert server.HTML_ROUTES["/crew-kanban"].exists()


def test_no_mutating_http_endpoints():
    src = Path(server.__file__).read_text()
    assert not re.search(r"def do_(POST|PUT|DELETE|PATCH)\b", src)
    assert not re.search(r"\bdo_(POST|PUT|DELETE|PATCH)\s*=", src)
    assert "do_GET" in src
