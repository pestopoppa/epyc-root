from pathlib import Path

HTML = (Path(__file__).resolve().parents[1] / "dashboard/static/autopilot.html").read_text()


def test_pareto_tier_switcher_wiring():
    for needle in ('id="tier-switch"', "autopilot_pareto_tier", "frontiers_by_tier",
                   "hv_history_by_tier", "All Tiers", "T1 (Fast)", "T2 (Deep)", "T3 (Full)",
                   "paretoLast", "renderTierSwitch", "data-tier"):
        assert needle in HTML, needle


def test_t4_chart_wiring():
    for needle in (
        "'4':'T4 (Live Work)'",
        "'4':'#34d399'",
        "d.t4_sealed_baseline != null",
        "Number(a) - Number(b)",
        "sel === '2' || sel === '3' || sel === '4'",
        "s.tier === '3' || s.tier === '4'",
        "T4-v1.2",
        "function t4Label",
        "sealed T4 baseline — awaiting live AutoPilot T4 trials",
    ):
        assert needle in HTML, needle


def test_t4_charts_render_live_and_sealed_data():
    import subprocess

    script = HTML[HTML.index('function t4Label'):HTML.index('function renderGepa')]
    harness = r"""
const assert = require('assert');
const localStorage = {getItem: () => null};
const isNum = x => typeof x === 'number' && Number.isFinite(x);
const num = (x, n) => isNum(x) ? x.toFixed(n) : '—';
const niceTicks = (a, b) => [a, b];
const tickFmt = x => String(x);
function sv(tag, attrs = {}) { return {tag, attrs, children: [], textContent: '',
  appendChild(c) { this.children.push(c); }, setAttribute(k,v) { this.attrs[k] = v; }}; }
function svText(svg, x, y, text, attrs) { const e = sv('text', {...attrs, x, y});
  e.textContent = text; svg.appendChild(e); return e; }
""" + script + r"""
const base = {quality: 3, task_rate_qph: 900, hypervolume: 100, n_questions: 178, label: 'T4-v1.2 sealed',
  pass_rate: .8, dev_pass_rate: .7, holdout_pass_rate: .9, auroc: .8, reliability: .9};
const d = {canonical_tier: 1, frontiers_by_tier: {}, hv_history_by_tier: {},
  t4_sealed_baseline: base, frontier_hygiene: {enabled:true}, objective_axes: [
  {key:'quality', index:0}, {key:'rate', index:1}]};
assert.deepStrictEqual(tierKeys({...d, frontiers_by_tier:{'10':[], '2':[]}}), ['2','4','10']);
paretoTier = '4'; soloRefsOn = true;
let scatter = sv('svg'); drawScatter(scatter, d);
assert(scatter.children.some(e => e.tag === 'polygon' && e.children[0].textContent.includes('holdout')));
assert(!scatter.children.some(e => /LFM2.5-1.2B|DS41F/.test(e.textContent)));
const t4Ticks = scatter.children.filter(e => e.tag === 'text' && e.attrs['text-anchor'] === 'end')
  .map(e => Number(e.textContent)).filter(Number.isFinite);
assert(Math.min(...t4Ticks) > 2.3);
let hv = sv('svg'); drawHV(hv, d);
assert(hv.children.some(e => e.textContent.includes('T4-v1.2 base 100.00 (sealed 178q)')));
assert(hv.children.some(e => e.tag === 'line' && e.attrs['stroke-dasharray'] === '4 4'));
d.frontiers_by_tier['4'] = [{trial_id:1, objectives:[2, 10]}, {trial_id:2, objectives:[1, 20]}];
d.hv_history_by_tier['4'] = [[1, 2], [2, 3]];
d.frontiers_by_tier['2'] = [{trial_id:3, objectives:[2, 20]}];
for (const tier of ['all', '2']) {
  paretoTier = tier; scatter = sv('svg'); drawScatter(scatter, d);
  const quality = scatter.children.find(e => e.textContent === 'LFM2.5-1.2B ~1.25 (T1/T2 est.)');
  const speed = scatter.children.find(e => e.textContent === 'LFM2.5-1.2B ~2400 q/h →');
  assert(quality && quality.attrs.fill === '#fb923c' && quality.children[0].textContent.includes('T1/T2 est.'));
  assert(speed && speed.attrs.x === 622 && speed.attrs['text-anchor'] === 'end');
  assert(speed.children[0].textContent.includes('2,449 t/s B=8'));
  const xTicks = scatter.children.filter(e => e.tag === 'text' && e.attrs['text-anchor'] === 'middle')
    .map(e => Number(e.textContent)).filter(Number.isFinite);
  assert(Math.max(...xTicks) < 2400);
}
paretoTier = 'all'; scatter = sv('svg'); drawScatter(scatter, d);
assert(scatter.children.some(e => e.tag === 'polyline' && e.attrs.stroke === '#34d399' && e.attrs['stroke-dasharray']));
hv = sv('svg'); drawHV(hv, d);
assert(hv.children.some(e => e.textContent.includes('T4 2.0 → 3.0 (+1.0)')));
paretoTier = '4'; scatter = sv('svg'); drawScatter(scatter, d);
assert(scatter.children.some(e => e.tag === 'polyline' && e.attrs.stroke === '#34d399' && !e.attrs['stroke-dasharray']));
d.frontier_hygiene.enabled = false; hv = sv('svg'); drawHV(hv, d);
assert(hv.children.some(e => e.tag === 'line' && e.attrs['stroke-dasharray'] === '4 4'));
"""
    subprocess.run(
        ["nice", "-n", "19", "taskset", "-c", "20-23", "node", "-e", harness],
        check=True,
        capture_output=True,
        text=True,
    )


def test_t4_label_dynamic_and_stale_plot_preserved():
    import subprocess
    fn = HTML[HTML.index("function t4Label"):HTML.index("const TIER_COLORS")]
    out = subprocess.run(["node", "-e", fn + """
const a=require('assert');
a.strictEqual(t4Label({label:'T4-v1.2 sealed'}),'T4-v1.2 base');
a.strictEqual(t4Label({label:'x T4-v2.0 y'}),'T4-v2.0 base');
a.strictEqual(t4Label({}),'T4 base');"""], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert "|| 178" not in HTML and "T4-v1.1" not in HTML
    assert "const FETCH_MS = 10000" in HTML
    assert "if (!paretoLast) renderPareto(null)" in HTML


def test_solo_refs_per_tier_dynamic_and_legacy():
    import subprocess
    script = HTML[HTML.index('function t4Label'):HTML.index('function renderGepa')]
    harness = r"""
const assert = require('assert');
const localStorage = {getItem: () => null};
const isNum = x => typeof x === 'number' && Number.isFinite(x);
const num = (x, n) => isNum(x) ? x.toFixed(n) : '—';
const niceTicks = (a, b) => [a, b];
const tickFmt = x => String(x);
function sv(tag, attrs = {}) { return {tag, attrs, children: [], textContent: '',
  appendChild(c) { this.children.push(c); }, setAttribute(k,v) { this.attrs[k] = v; }}; }
function svText(svg, x, y, text, attrs) { const e = sv('text', {...attrs, x, y});
  e.textContent = text; svg.appendChild(e); return e; }
""" + script + r"""
const d = {canonical_tier: 1, frontiers_by_tier: {'1':[{trial_id:1, objectives:[1.5, 100]}],
  '2':[{trial_id:2, objectives:[1.5, 100]}], '3':[{trial_id:3, objectives:[1.5, 100]}],
  '4':[{trial_id:4, objectives:[1.5, 100]}]}, hv_history_by_tier: {}, frontier_hygiene: {enabled:true},
  objective_axes: [{key:'quality', index:0}, {key:'rate', index:1}]};
const texts = s => s.children.filter(e => e.tag === 'text').map(e => e.textContent);
soloRefsOn = true;
for (const t of ['1','2','3']) { paretoTier = t; const s = sv('svg'); drawScatter(s, d);
  assert(texts(s).includes('LFM2.5-1.2B ~1.25 (T1/T2 est.)'), t); }
paretoTier = '4'; let s = sv('svg'); drawScatter(s, d);
assert(!texts(s).some(x => /DS41F|LFM2.5/.test(x)));
const mk = (t, k) => [
  {id:'ds41f', label:'DS41F', q:2.3+k, qph:15, color:'#f87171', measured:false, basis:'b'},
  {id:'q38fn', label:'Q38FN', q:1.9+k, qph:110, color:'#2dd4bf', measured:false, basis:'b'},
  {id:'qwen4', label:'Qwen4-35B', q:1.8+k, qph:450, color:'#facc15', measured:true, basis:'b'},
  {id:'lfm25', label:'LFM2.5-1.2B', q:1.2+k, qph:2400, color:'#fb923c', measured:false, expandX:false, basis:'b'}];
d.solo_model_refs = {default_tier:'2', by_tier:{'1':mk(1,0),'2':mk(2,.01),'3':mk(3,.02),'4':mk(4,.03)}};
for (const t of ['1','2','3','4']) { paretoTier = t; s = sv('svg'); drawScatter(s, d);
  const k = (+t-1)*.01 + (t==='1'?0:0), tx = texts(s);
  assert(tx.some(x => x === 'Qwen4-35B ' + (1.8+(+t-1)*.01).toFixed(2) + ' (T'+t+' measured)'), t + tx);
  assert(tx.includes('Qwen4-35B 450 q/h'), t);
  assert(tx.some(x => x.startsWith('DS41F ~') && x.endsWith('(T'+t+' est.)')), t);
  assert(tx.includes('DS41F ~15 q/h') && tx.includes('Q38FN ~110 q/h'), t);
  assert(tx.includes('LFM2.5-1.2B ~2400 q/h →'), t);
  assert(!tx.includes('LFM2.5-1.2B ~2400 q/h'), t);
  assert(s.children.some(e => e.tag === 'polygon' && e.attrs.fill === '#facc15'), t);
}
paretoTier = 'all'; s = sv('svg'); drawScatter(s, d);
assert(texts(s).some(x => x.includes('(T2 measured)')));
"""
    r = subprocess.run(["nice", "-n", "19", "taskset", "-c", "20-23", "node", "-e", harness],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def _db1_harness(body):
    import subprocess
    script = HTML[HTML.index('function t4Label'):HTML.index('function renderGepa')]
    harness = r"""
const assert = require('assert');
const localStorage = {getItem: () => null};
const isNum = x => typeof x === 'number' && Number.isFinite(x);
const num = (x, n) => isNum(x) ? x.toFixed(n) : '—';
const niceTicks = (a, b) => [a, b];
const tickFmt = x => String(x);
function sv(tag, attrs = {}) { return {tag, attrs, children: [], textContent: '',
  appendChild(c) { this.children.push(c); }, setAttribute(k,v) { this.attrs[k] = v; }}; }
function svText(svg, x, y, text, attrs) { const e = sv('text', {...attrs, x, y});
  e.textContent = text; svg.appendChild(e); return e; }
""" + script + body
    r = subprocess.run(["nice", "-n", "19", "taskset", "-c", "20-23", "node", "-e", harness],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_pareto2d_envelope_drops_2d_dominated_4d_points():
    _db1_harness(r"""
const P = (id, x, y) => ({t:{trial_id:id}, tier:'2', x, y});
const pts = [P(1889,266,1.97), P(1662,266,1.86), P(1632,360,1.58), P(1628,389,1.48), P(1742,396,1.82)];
const {envelope, demoted4d} = pareto2dEnvelope(pts);
assert.deepStrictEqual(envelope.map(p => p.t.trial_id), [1889, 1742]);
assert.deepStrictEqual(demoted4d.map(p => p.t.trial_id).sort(), [1628, 1632, 1662]);
for (let i = 1; i < envelope.length; i++) assert(envelope[i].x > envelope[i-1].x && envelope[i].y < envelope[i-1].y);
const dup = pareto2dEnvelope([P(5,10,1), P(9,10,1)]);
assert.deepStrictEqual(dup.envelope.map(p => p.t.trial_id), [9]);
""")


def test_scatter_labels_only_on_2d_envelope_all_tiers():
    _db1_harness(r"""
const mk = (id, q, r) => ({trial_id:id, objectives:[q, r]});
const d = {canonical_tier: 2, hv_history_by_tier: {}, frontier_hygiene: {enabled:true},
  objective_axes: [{key:'quality', index:0}, {key:'rate', index:1}],
  frontiers_by_tier: {'2': [mk(1889,1.97,266), mk(1662,1.86,266), mk(1632,1.58,360), mk(1628,1.48,389), mk(1742,1.82,396)],
                      '1': [mk(11,1.5,100), mk(12,1.2,200)]},
  dominated: [mk(777,1.0,50)]};
soloRefsOn = false;
for (const tier of ['all', '2', '1']) {
  paretoTier = tier; const s = sv('svg'); drawScatter(s, d);
  const labels = s.children.filter(e => e.tag === 'text' && e.attrs.fill === '#34d399' && /^\d+$/.test(e.textContent)).map(e => e.textContent);
  for (const bad of ['1662', '1632', '1628', '777']) assert(!labels.includes(bad), tier + bad);
  if (tier !== '1') { assert(labels.includes('1889') && labels.includes('1742'), tier); }
  assert(s.children.some(e => e.tag === 'circle' && e.attrs.r === 3.2 && e.children[0].textContent.includes('dominated on 2D')) || tier === '1');
}
""")
