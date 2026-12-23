import subprocess
from pathlib import Path

import pytest

AUTOPILOT = Path(__file__).resolve().parents[1] / "static" / "autopilot.html"


@pytest.fixture
def run_scatter():
    html = AUTOPILOT.read_text()
    chart = html[html.index("const SVGNS"):html.index("function drawHV")]
    numbers = html[html.index("const isNum"):html.index("\n", html.index("const num ="))]
    harness = """
const assert = require('node:assert/strict');
class Element {
  constructor(tag) {
    this.tag = tag;
    this.attrs = {};
    this.children = [];
  }
  setAttribute(key, value) { this.attrs[key] = String(value); }
  appendChild(child) { this.children.push(child); }
}
const document = {createElementNS: (_, tag) => new Element(tag)};
const trial = (trial_id, eval_tier, objectives, pareto_status) =>
  ({trial_id, eval_tier, objectives, pareto_status});
const render = (pareto, tier) => {
  paretoTier = tier;
  const svg = new Element('svg');
  drawScatter(svg, pareto);
  return svg.children;
};
"""

    def run(assertions):
        result = subprocess.run(
            ["node"],
            input=f"{harness}\n{numbers}\n{chart}\n{assertions}",
            text=True,
            capture_output=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr

    return run


def test_solo_references_follow_selected_tier(run_scatter):
    run_scatter("""
const models = [
  {id:'qwen4', label:'Qwen4-35B', qph:450, color:'#facc15', measured:true},
  {id:'lfm25', label:'LFM2.5-1.2B', qph:2400, color:'#fb923c', measured:true, expandX:false},
  {id:'ds41f', label:'DS41F', qph:100, color:'#f87171', measured:false},
  {id:'q38fn', label:'Q38FN', qph:200, color:'#34d399', measured:false},
];
const tiers = ['1', '2', '3', '4'];
const by_tier = Object.fromEntries(tiers.map(k => [k, models.map((m, i) =>
  ({...m, q:2 + (i === 1 ? .1 : -i * .1) + Number(k) / 10}))]));
const pareto = {
  solo_model_refs: {by_tier, default_tier:'3'},
  objective_axes: [{key:'rate', index:1}],
  frontiers_by_tier: Object.fromEntries(tiers.map(k => [k, [trial(k, k, [1, 50])]])),
  active_instrument_eras: {eval_quality:'quality-test', autopilot_speed:'speed-test'},
};
for (const sel of [...tiers, 'all']) {
  const k = sel === 'all' ? '2' : sel;
  const resolved = soloRefsForTier(pareto, sel);
  assert.equal(resolved.tierKey, k);
  assert.equal(resolved.refs, by_tier[k]);
  const nodes = render(pareto, sel);
  const texts = nodes.filter(n => n.tag === 'text');
  assert(texts.some(n => n.textContent === 'solo refs: T' + k));
  for (const m of by_tier[k]) {
    const tag = ' (T' + k + (m.measured ? ' measured)' : ' est.)');
    const label = m.label + ' ' + (m.measured ? '' : '~') + m.q.toFixed(2) + tag;
    assert.equal(texts.filter(n => n.textContent === label).length, 1);
    assert(nodes.some(n => n.tag === 'line' && n.attrs.stroke === m.color &&
      n.attrs['stroke-width'] === (m.measured ? '1.8' : '1.1') &&
      n.attrs['stroke-dasharray'] === (m.measured ? '8 3' : '4 4')));
  }
  const badge = texts.find(n => n.textContent === 'LFM2.5-1.2B 2400 q/h →');
  assert(badge);
  const eraRows = texts.filter(n => n.textContent.includes(' era '));
  assert.equal(eraRows.length, 2);
  assert(eraRows.every(n => Number(badge.attrs.y) >= Number(n.attrs.y) + 12));
}
pareto.frontiers_by_tier['2'].push(trial(20, 2, [1.5, 2450]));
const diamonds = render(pareto, 'all').filter(n => n.tag === 'polygon');
for (const m of by_tier['2'].filter(m => m.measured)) {
  const diamond = diamonds.find(n => n.attrs.fill === m.color);
  assert(diamond.children[0].textContent.includes('quality ' + m.q.toFixed(2) + ' (T2 measured)'));
}
by_tier['2'] = [];
assert.deepEqual(soloRefsForTier(pareto, 'all').refs, []);
delete by_tier['2'];
assert.equal(soloRefsForTier(pareto, 'all').refs, by_tier['3']);
""")


def test_close_solo_quality_labels_do_not_overlap(run_scatter):
    run_scatter(r"""
const pareto = {
  solo_model_refs: {by_tier: {'3': [
    {id:'ds41f', label:'DS41F', q:2.275, qph:100, color:'#f87171'},
    {id:'q38fn', label:'Q38FN', q:2.264, qph:200, color:'#34d399'},
  ]}},
  objective_axes: [{key:'rate', index:1}],
  frontiers_by_tier: {'3': [trial(3, '3', [1, 50])]},
};
const labels = render(pareto, '3').filter(n => n.tag === 'text' &&
  (n.textContent.startsWith('DS41F ~2.27') || n.textContent.startsWith('Q38FN ~2.26')));
assert.equal(labels.length, 2);
assert(Math.abs(Number(labels[0].attrs.y) - Number(labels[1].attrs.y)) >= 10);
""")


def test_scatter_tints_non_frontier_points_by_tier(run_scatter):
    run_scatter(r"""
const pareto = {
  frontiers_by_tier: {
    '1': [trial(10, 1, [2, 20]), trial(11, 1, [1, 10])],
    '2': [trial(20, 2, [2, 20])],
    '3': [],
    '4': [],
  },
  dominated: [
    {...trial(1, 1, [1, 7], 'prior_cohort'), core_rotation_index:1},
    trial(2, 2, [.8, 8], 'dominated'),
    trial(3, 3, [.7, 9], 'observational'),
    trial(4, 4, [.6, 10], 'dominated'),
    trial(5, null, [.5, 11], 'dominated'),
    {...trial(6, 1, [.6, 6, 0, 0], 'prior_cohort'), core_rotation_index:1},
  ],
  frontier_hygiene: {enabled:true, current_rotation:2},
};
soloRefsOn = false;
function check(nodes, id, tier, fill, r, opacity, stroke = 'none') {
  const dot = nodes.find(n => n.tag === 'circle' &&
    n.children.some(c => c.textContent.startsWith('trial ' + id + ' ·')));
  assert(dot);
  assert(dot.children[0].textContent.includes(' · tier ' + tier + '\n'));
  assert.deepEqual([dot.attrs.fill, dot.attrs.r, dot.attrs.opacity, dot.attrs.stroke],
    [fill, String(r), String(opacity), stroke]);
}
const nodes = render(pareto, 'all');
check(nodes, 1, 1, '#60a5fa', 2.8, .22);
check(nodes, 2, 2, '#f59e0b', 2.8, .22);
check(nodes, 3, 3, '#a78bfa', 2.2, .14);
check(nodes, 4, 4, '#fb7185', 2.8, .22);
check(nodes, 5, 1, '#60a5fa', 2.8, .22);
check(nodes, 6, 1, '#0d1117', 3.8, .55, '#60a5fa');
check(nodes, 10, 1, '#60a5fa', 6.2, 1, '#0d1117');
check(nodes, 11, 1, '#60a5fa', 3, .26);
check(render(pareto, '3'), 3, 3, '#a78bfa', 2.2, .14);
""")
