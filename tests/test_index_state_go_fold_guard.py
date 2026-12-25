import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts" / "handoffs"))
import index_state as ix  # noqa: E402

OPEN = "- [ ] **V141-OPEN-TEST** open box\n"


def run(tmp_path, rows, **kw):
    d = tmp_path / "handoffs" / "active"
    d.mkdir(parents=True, exist_ok=True)
    (d / "h.md").write_text(OPEN + "- [x] **CLOSED-1** done\n" + rows)
    return ix.go_fold_problems(tmp_path, **kw)


def row(extra="", date="2026-12-27", verdict="GO"):
    return f"- [x] **T-1** thing {date} verdict **{verdict}** {extra}\n"


def test_missing_fold_fails(tmp_path):
    assert len(run(tmp_path, row())) == 1
    assert "h.md:3 T-1" in run(tmp_path, row())[0]


def test_wired_passes(tmp_path):
    assert not run(tmp_path, row("FOLD: wired@e197336b4"))
    assert not run(tmp_path, row("FOLD: wired@epyc-orchestrator@e197336b4"))


def test_box_open_passes(tmp_path):
    assert not run(tmp_path, row("FOLD: box=V141-OPEN-TEST"))


def test_box_missing_or_closed_fails(tmp_path):
    assert run(tmp_path, row("FOLD: box=MISSING-ID"))
    assert run(tmp_path, row("FOLD: box=CLOSED-1"))


def test_no_code_superseded_pass(tmp_path):
    assert not run(tmp_path, row("FOLD: no-code (x)"))
    assert not run(tmp_path, row("FOLD: superseded/no-code"))


def test_negative_verdicts_pass(tmp_path):
    for v in ("NO-GO", "REJECT", "RETIRED"):
        assert not run(tmp_path, row(verdict=v))


def test_grandfathered(tmp_path):
    assert not run(tmp_path, row(date="2026-12-25"))


def test_continuation_line(tmp_path):
    assert not run(tmp_path, row() + "  FOLD: no-code\n")


def test_check_staged(tmp_path):
    g = lambda *a: subprocess.run(["git", *a], cwd=tmp_path, check=True, capture_output=True)
    g("init", "-q")
    g("config", "user.email", "a@b.c"); g("config", "user.name", "t")
    d = tmp_path / "handoffs" / "active"
    d.mkdir(parents=True)
    f = d / "h.md"
    f.write_text("- [ ] **T-1** x\n")
    g("add", "."); g("commit", "-qm", "i")
    f.write_text("- [x] **T-1** x verdict GO\n")
    g("add", ".")
    assert len(ix.go_fold_problems(tmp_path, staged=True)) == 1
    f.write_text("- [x] **T-1** x verdict GO FOLD: wired@abc1234\n")
    g("add", ".")
    assert ix.go_fold_problems(tmp_path, staged=True) == []


def test_real_repo():
    for flag in ("--check", "--strict-go-fold"):
        r = subprocess.run([sys.executable, str(REPO / "scripts/handoffs/index_state.py"), flag],
                           cwd=REPO, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout[-500:]
