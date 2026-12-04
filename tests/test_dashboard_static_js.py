"""Parse guard for the inline JavaScript in ``dashboard/static/*.html``.

WHY THIS EXISTS. On 2026-08-10 the backlog-graph renderer was added to
``handoffs.html`` with a top-level ``const el = ...``. That name was already
taken at line 375 by the page's HTML element helper. A duplicate top-level
``const`` is a **SyntaxError**, and a SyntaxError anywhere in a ``<script>``
block aborts the WHOLE block — so the entire dashboard would have gone dead:
no board, no flow, no timeline, no kanban. It fails silently as a blank page,
not as an error anyone sees.

Nothing in the 157-test dashboard suite parsed this file's JavaScript. Every
existing test exercises ``dashboard/server.py`` and ``dashboard/panels.py`` —
the Python that *serves* the page — so a page that parses to nothing still
passed everything. This closes that gap.

TWO CHECKS, and the split is deliberate:

* ``test_no_duplicate_top_level_declarations`` is pure Python and ALWAYS runs.
  It catches the exact class that bit, and it must not depend on a toolchain
  that may be absent — a guard that quietly skips is a guard nobody can tell is
  dead, which is the same failure mode the panel registry exists to prevent.
* ``test_scripts_parse`` shells out to ``node --check`` for full syntax coverage
  and skips when node is unavailable. It is the broader net, not the load-bearing
  one; the check above is what holds when it is missing.

A third check used to execute ``kernel.html``'s renderers under node, on the
reasoning that parsing cannot catch a free identifier that throws only when a
card is actually drawn. It was retired with that page on 2026-08-30. Both checks
above glob ``dashboard/static/*.html`` rather than naming pages, so they picked
up ``loop.html`` — now the Kernel R&D surface — the moment it landed, and nothing
here had to be re-pointed.

Run: ``python3 -m unittest tests.test_dashboard_static_js``
"""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

_STATIC = Path(__file__).resolve().parents[1] / "dashboard" / "static"

#: Inline blocks only. ``<script src=...>`` has no body to parse here.
_SCRIPT = re.compile(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", re.S)

#: A declaration at column 0 inside a script block is top-level, and two of the
#: same name in one scope is a SyntaxError. Indented declarations are inside some
#: function/block and are legitimately allowed to shadow.
_TOP_DECL = re.compile(r"^(?:const|let|class)\s+([A-Za-z_$][\w$]*)", re.M)

#: `function foo()` and `async function foo()` at column 0. Redeclaring a
#: *function* is legal JS (the later one wins), so this is reported separately as
#: a shadowing smell rather than a hard failure.
_TOP_FUNC = re.compile(r"^(?:async\s+)?function\s+([A-Za-z_$][\w$]*)", re.M)


def _pages() -> list[Path]:
    return sorted(_STATIC.glob("*.html"))


def _scripts(path: Path) -> list[str]:
    return _SCRIPT.findall(path.read_text(encoding="utf-8", errors="replace"))


class StaticJsTest(unittest.TestCase):

    def test_there_are_pages_to_check(self):
        """A guard that silently has nothing to guard is not a guard.

        If the static directory is renamed or emptied, every other test in this
        file would pass vacuously. This is the tripwire for that.
        """
        pages = _pages()
        self.assertTrue(pages, f"no *.html under {_STATIC}")
        self.assertTrue(
            any(_scripts(p) for p in pages),
            "no inline <script> blocks found in any static page — either the "
            "pages stopped carrying JS or the extractor regex stopped matching")

    def test_no_duplicate_top_level_declarations(self):
        """The exact defect: two top-level `const`/`let`/`class` of one name.

        Checked per page across ALL of its inline blocks together, because
        separate <script> blocks in one document share the global scope — the
        duplicate does not have to be inside a single block to be fatal.
        """
        for page in _pages():
            blocks = _scripts(page)
            if not blocks:
                continue
            seen: dict[str, int] = {}
            for src in blocks:
                for name in _TOP_DECL.findall(src):
                    seen[name] = seen.get(name, 0) + 1
            dupes = sorted(n for n, c in seen.items() if c > 1)
            self.assertEqual(
                dupes, [],
                f"{page.name}: top-level const/let/class declared more than once: "
                f"{dupes}. This is a SyntaxError and it aborts the ENTIRE script "
                f"block, so the whole page goes blank — not just the feature that "
                f"introduced the name.")

    def test_top_level_functions_are_not_shadowed(self):
        """Redeclaring a top-level function is legal but silently changes behaviour.

        Not a SyntaxError, so `node --check` will not catch it: the last
        definition simply wins and the earlier one is unreachable. On a page where
        two features each define `loadGraph`, one of them stops working with no
        error anywhere.
        """
        for page in _pages():
            counts: dict[str, int] = {}
            for src in _scripts(page):
                for name in _TOP_FUNC.findall(src):
                    counts[name] = counts.get(name, 0) + 1
            dupes = sorted(n for n, c in counts.items() if c > 1)
            self.assertEqual(
                dupes, [],
                f"{page.name}: top-level function(s) defined more than once: "
                f"{dupes}. Legal JS, so nothing errors — the later definition "
                f"just wins and the earlier feature silently stops working.")

    def test_handoff_freshness_and_refresh_controls(self):
        html = (_STATIC / "handoffs.html").read_text(encoding="utf-8")
        for needle in ('id="refresh-all"', 'HEAD @', 'fresh-board', 'fresh-graph',
                       'fresh-timeline', 'fresh-box', 'fresh-pipeline',
                       'commits_behind_handoffs', '?bust=1', "cache:'no-store'",
                       'loadBoard(true)', 'loadTimeline(true)', 'loadGraph(true)',
                       'window.loadPipeline(true)', 'setInterval(()=>loadTimeline(), 45000)',
                       'setInterval(()=>loadGraph(), 45000)', 'as of ', 'stroke-dasharray',
                       'ISO week (Mon-Sun)', 'rolling 7d', 'bk.reconciliation'):
            self.assertIn(needle, html)

    @unittest.skipIf(shutil.which("node") is None, "node unavailable")
    def test_churn_metrics_fallback_and_window(self):
        html = (_STATIC / "handoffs.html").read_text(encoding="utf-8")
        js = html[html.index("function topoMetrics("):html.index("function topoBindOnce(")]
        code = js + """
const assert = require('assert');
assert.equal(topoMetrics({inflow:{churn_7d:0, closed_7d:8}}, '7d').closed, 0);
assert.equal(topoMetrics({inflow:{closed_48h:3}}, '48h').closed, 3);
assert.equal(topoMetrics({inflow:{churn_48h:4, closed_48h:3}}, '48h').closed, 4);
"""
        proc = subprocess.run([shutil.which("node"), "-e", code], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    @unittest.skipIf(shutil.which("node") is None, "node unavailable")
    def test_scripts_parse(self):
        """Full syntax check of each inline block via ``node --check``.

        Wrapped in a function expression so DOM references are only *parsed*,
        never executed — this asserts the page's JS is syntactically valid, not
        that it runs headless.
        """
        node = shutil.which("node")
        for page in _pages():
            for i, src in enumerate(_scripts(page)):
                with tempfile.NamedTemporaryFile(
                        "w", suffix=".js", delete=False, encoding="utf-8") as fh:
                    fh.write("(function(){\n" + src + "\n});\n")
                    tmp = Path(fh.name)
                try:
                    proc = subprocess.run(
                        [node, "--check", str(tmp)],
                        capture_output=True, text=True, timeout=60)
                finally:
                    tmp.unlink(missing_ok=True)
                self.assertEqual(
                    proc.returncode, 0,
                    f"{page.name} script block #{i} does not parse:\n{proc.stderr}")


if __name__ == "__main__":
    unittest.main()
