import os
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import falsifier_rubric as FR
import rulings_ledger as RL
import task_lint as L

TPL = """---
id: {id}
date: 2026-12-30
status: {status}
question: Q?
options_shown: [a, b]
verbatim: {verb}
source_pointer: chat
supersedes: {sup}
---
note
"""
def mk(d, i='RULING-20261230-001', status='active', verb='go ahead', sup='null'):
    p = d / f'{i}.md'; p.write_text(TPL.format(id=i, status=status, verb=verb, sup=sup)); return p

def test_valid_and_seed():
    assert RL.validate_ruling(RL.parse_text(TPL.format(id='RULING-20261230-001', status='active', verb='x', sup='null'))) == []
    seed = os.path.join(RL.DEFAULT_DIR, 'RULING-20261230-001.md')
    assert RL.validate_ruling(RL.load_ruling(seed)) == []

@pytest.mark.parametrize('field', ['verbatim', 'question', 'options_shown'])
def test_missing_required(field):
    rec = RL.parse_text(TPL.format(id='RULING-20261230-001', status='active', verb='x', sup='null'))
    rec[field] = None
    assert any(field in e for e in RL.validate_ruling(rec))

def test_bad_status_and_id_and_hash():
    rec = RL.parse_text(TPL.format(id='RULING-1', status='maybe', verb='x', sup='null'))
    e = ' '.join(RL.validate_ruling(rec)); assert 'bad status' in e and 'bad id' in e
    rec = RL.parse_text(TPL.format(id='RULING-20261230-001', status='active', verb='x', sup='null'))
    rec['content_sha256'] = 'deadbeef'
    assert any('content_sha256' in e for e in RL.validate_ruling(rec))
    rec['content_sha256'] = RL.canonical_sha256(rec)
    assert RL.validate_ruling(rec) == []

def test_supersedes_cycle(tmp_path):
    mk(tmp_path, 'RULING-20261230-001', sup='[RULING-20261230-002]')
    mk(tmp_path, 'RULING-20261230-002', sup='[RULING-20261230-001]')
    assert any('cycle' in e for e in RL.validate_ledger(RL.load_ledger(str(tmp_path))))

def test_supersedes_unknown(tmp_path):
    mk(tmp_path, sup='[RULING-20261230-009]')
    assert any('unknown' in e for e in RL.validate_ledger(RL.load_ledger(str(tmp_path))))

def test_resolver(tmp_path):
    mk(tmp_path); led = RL.load_ledger(str(tmp_path))
    ok, bad = RL.resolve_citations('see RULING-20261230-001 and RULING-20261230-777', led)
    assert list(ok) == ['RULING-20261230-001'] and bad == ['RULING-20261230-777']

def _repo(tmp_path):
    g = lambda *a: subprocess.run(['git', '-C', str(tmp_path), '-c', 'user.email=t@t', '-c', 'user.name=t', *a], check=True, capture_output=True)
    g('init', '-q'); return g

def test_git_integrity(tmp_path):
    g = _repo(tmp_path); d = tmp_path / 'r'; d.mkdir(); p = mk(d)
    assert RL.verify_ruling_git_integrity(p, tmp_path)[0] == 'untracked'
    g('add', '.'); g('commit', '-qm', 'add')
    assert RL.verify_ruling_git_integrity(p, tmp_path)[0] == 'ok'
    p.write_text(p.read_text().replace('status: active', 'status: superseded'))   # allowed metadata edit
    assert RL.verify_ruling_git_integrity(p, tmp_path)[0] == 'ok'
    p.write_text(p.read_text().replace('go ahead', 'do not go ahead'))            # silent verbatim edit
    st, _ = RL.verify_ruling_git_integrity(p, tmp_path)
    assert st == 'mutated' and RL.check_all(str(d), str(tmp_path))

def test_lint_recognition():
    assert L.AUTH_ISSUED.search('per RULING-20261230-001 we proceed')
    assert L.decision_kind('operator picked X per RULING-20261230-001') == 'issued-authorization'

def test_citation_check(tmp_path):
    mk(tmp_path); d = str(tmp_path)
    assert L.check_ruling_citations('- [x] **A** done per RULING-20261230-001', d, True) == []
    assert any('unknown ruling' in f for f in L.check_ruling_citations('RULING-20261230-999', d))
    tag = '- [x] **A** [operator-decision] pick'
    assert any('no valid' in f for f in L.check_ruling_citations(tag, d, True))
    assert L.check_ruling_citations(tag + ' RULING-20261230-001', d, True) == []
    assert L.check_ruling_citations(tag + ' operator decision 2026-12-30', d, True) == []

def test_non_retroactive():
    hist = '- [x] **OLD-1** [operator-decision] chose A earlier, no citation'
    assert L.check_ruling_citations(hist, '/nonexistent', False) == []   # unresolved/historical boxes never flagged
    assert L.publish_findings(hist) is not None

def test_falsifier_rank():
    full = {'cheapest_falsifier': 'grep', 'claimed_contribution': 'c', 'paired_ablation_control': 'abl', 'kill_criterion': '<0'}
    a = FR.FalsifierPlan('a', falsification_cost_tier='colab-cu', **full)
    b = FR.FalsifierPlan('b', falsification_cost_tier='cpu-seconds', **full)
    c = FR.FalsifierPlan('c', falsification_cost_tier='cpu-seconds')
    d = FR.FalsifierPlan('d', falsification_cost_tier='bogus', **full)
    assert FR.validate(b) == [] and len(FR.validate(c)) == 4 and any('tier' in e for e in FR.validate(d))
    assert [p.name for p in FR.rank([a, d, c, b])] == ['b', 'c', 'a', 'd']
