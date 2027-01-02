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


def test_close_solo_speed_labels_use_short_names_and_stagger(run_scatter):
    run_scatter(r"""
const pareto = {
  solo_model_refs: {by_tier: {'4': [
    {id:'ds41f', label:'DS41F-1214 (1/3 strat. measured)', q:2.10, qph:28, color:'#f87171', measured:true, stratified_subset:true},
    {id:'q38fn', label:'orcarouter_Qwen3.8-27B-Uncensored-Q8_0 + DFlash2-Q8_0 (1/3 strat. measured)', q:1.92, qph:93, color:'#2dd4bf', measured:true, stratified_subset:true},
    {id:'qwen4', label:'Qwen4-35B-A3B-Q4_K_M + DFlash2-Q8_0', q:1.78, qph:163, color:'#facc15', measured:true},
  ]}},
  objective_axes: [{key:'rate', index:1}],
  frontiers_by_tier: {'4': [trial(4, '4', [1.8, 120])]},
};
const nodes = render(pareto, '4');
const texts = nodes.filter(n => n.tag === 'text');
// Full model names stay intact on horizontal quality lines & tooltips
assert(texts.some(n => n.textContent.startsWith('orcarouter_Qwen3.8-27B-Uncensored-Q8_0 + DFlash2-Q8_0 (1/3 strat. measured) 1.92')));
assert(texts.some(n => n.textContent.startsWith('Qwen4-35B-A3B-Q4_K_M + DFlash2-Q8_0 1.78')));
// Bottom x-axis speed labels use concise short names
const s27 = texts.find(n => n.textContent === '27B* 93 q/h');
const sq4 = texts.find(n => n.textContent === 'Qwen4 163 q/h');
assert(s27, 'expected concise 27B* 93 q/h speed label');
assert(sq4, 'expected concise Qwen4 163 q/h speed label');
assert(s27.children[0].textContent.includes('orcarouter_Qwen3.8-27B-Uncensored-Q8_0'));

// Ultra-tight speed cluster (93 q/h vs 98 q/h) must stagger vertically >= 10px
const tight = {
  solo_model_refs: {by_tier: {'4': [
    {id:'ds41f', label:'DS41F-1214 (1/3 strat. measured)', q:2.10, qph:28, color:'#f87171', measured:true, stratified_subset:true},
    {id:'q38fn', label:'orcarouter_Qwen3.8-27B-Uncensored-Q8_0 (1/3 strat. measured)', q:1.92, qph:93, color:'#2dd4bf', measured:true, stratified_subset:true},
    {id:'qwen4', label:'Qwen4-35B', q:1.78, qph:98, color:'#facc15', measured:true},
  ]}},
  objective_axes: [{key:'rate', index:1}],
  frontiers_by_tier: {'4': [trial(4, '4', [1.8, 300])]},
};
const tightTexts = render(tight, '4').filter(n => n.tag === 'text');
const t27 = tightTexts.find(n => n.textContent === '27B* 93 q/h');
const tq4 = tightTexts.find(n => n.textContent === 'Qwen4 98 q/h');
assert(t27 && tq4);
assert(Math.abs(Number(t27.attrs.y) - Number(tq4.attrs.y)) >= 10);
""")


def test_latest_demoted_trial_is_ringed_and_labelled(run_scatter):
    run_scatter(r"""
const pareto = {
  objective_axes: [{key:'rate', index:1}],
  frontiers_by_tier: {'4': [trial(2000, '4', [2, 100]), trial(2074, '4', [1.5, 50])]},
  active_instrument_eras: {eval_quality:'q', autopilot_speed:'s'},
};
pareto.frontiers_by_tier['4'][1].timestamp = '2027-01-02T10:02:15+00:00';
soloRefsOn = false;
const nodes = render(pareto, '4');
const texts = nodes.filter(n => n.tag === 'text').map(n => n.textContent);
assert(nodes.some(n => n.tag === 'circle' && n.attrs.stroke === '#38bdf8' && n.attrs.fill === 'none'));
assert(texts.includes('#2074 (latest)'));
assert(texts.includes('latest #2074 (10:02Z)'));
""")


def test_low_fast_worker_ref_does_not_crush_y_axis(run_scatter):
    run_scatter(r"""
const pareto = {
  solo_model_refs: {by_tier: {'4': [
    {id:'ds41f', label:'DS41F', q:1.9, qph:28, color:'#f87171', measured:true},
    {id:'lfm25', label:'LFM2.5-1.2B', q:0.35, qph:8935, color:'#fb923c', measured:true, expandX:false},
  ]}},
  objective_axes: [{key:'rate', index:1}],
  frontiers_by_tier: {'4': [trial(4, '4', [1.6, 40])]},
};
soloRefsOn = true;
const texts = render(pareto, '4').filter(n => n.tag === 'text');
const ticks = texts.filter(n => n.attrs['text-anchor'] === 'end' && n.attrs.x === '46').map(n => Number(n.textContent));
assert(ticks.length && Math.min(...ticks) > 1.0, String(ticks));
const b = texts.find(n => n.textContent === '↓ LFM2.5 q=0.35, 8935 q/h');
assert(b && b.children[0].textContent.includes('0.35'));
""")


def test_solo_ref_dates_from_artifact_paths(run_scatter):
    run_scatter(r"""
const pareto = {
  solo_model_refs: {
    artifact_path: 'x/qwen4_solo_20270101.json',
    q38fn_artifact_path: 'x/qwen38_27b_solo_t1_t4_baseline_20270102.json',
    ds41f_artifact_path: 'x/ds41f_solo_20270102.json',
    lfm25_artifact_path: 'x/lfm25_solo_20261223.json',
    by_tier: {'4': [
      {id:'ds41f', label:'DS41F', q:2.0, qph:28, color:'#f87171', measured:true},
      {id:'q38fn', label:'Q38FN', q:1.9, qph:93, color:'#2dd4bf', measured:true},
      {id:'qwen4', label:'Qwen4', q:1.8, qph:163, color:'#facc15', measured:true},
      {id:'lfm25', label:'LFM2.5', q:1.7, qph:2400, color:'#fb923c', measured:true, expandX:false},
    ]},
  },
  objective_axes: [{key:'rate', index:1}],
  frontiers_by_tier: {'4': [trial(4, '4', [1.8, 120])]},
};
soloRefsOn = true;
const texts = render(pareto, '4').filter(n => n.tag === 'text');
assert(texts.some(n => n.textContent === 'solo refs: T4 (2027-01-02)'));
const tip = (pfx, d) => assert(texts.find(n => n.textContent.startsWith(pfx)).children[0].textContent.includes('measured ' + d), pfx);
tip('DS41F 2.00', '2027-01-02'); tip('Q38FN 1.90', '2027-01-02');
tip('Qwen4 1.80', '2027-01-01'); tip('LFM2.5 1.70', '2026-12-23');
""")
