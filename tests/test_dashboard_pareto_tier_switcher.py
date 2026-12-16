from pathlib import Path

HTML = (Path(__file__).resolve().parents[1] / "dashboard/static/autopilot.html").read_text()


def test_pareto_tier_switcher_wiring():
    for needle in ('id="tier-switch"', "autopilot_pareto_tier", "frontiers_by_tier",
                   "hv_history_by_tier", "All Tiers", "T1 (Fast)", "T2 (Deep)", "T3 (Full)",
                   "paretoLast", "renderTierSwitch", "data-tier"):
        assert needle in HTML, needle
