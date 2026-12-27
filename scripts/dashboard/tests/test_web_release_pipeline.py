"""Receipt integrity, serving metadata, and fail-closed publication gates."""
from __future__ import annotations

import copy
import json
import os
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/dashboard'))

from compile_web_catalog import (  # noqa: E402
    check_no_unexplained_regression,
    compile_catalog,
    load_manifest,
    parse_server_command,
    read_receipt,
    receipt_bindings,
    receipt_facts,
)
from verify_web_release import validate_catalog, verify_release  # noqa: E402

EIR = Path(os.environ.get('EPYC_EIR_REPO', '/mnt/raid0/llm/epyc-inference-research'))
# Point at a staging worktree (e.g. EPYC_WEB_DIR=/mnt/raid0/llm/tmp/wt-...-web-site) before publication.
WEB = Path(os.environ.get('EPYC_WEB_DIR', '/mnt/raid0/llm/epyc-web'))


@pytest.fixture
def manifest():
    return load_manifest(ROOT / 'data/web_release_manifest.yaml')


@pytest.fixture
def catalog():
    return json.loads((ROOT / 'dashboard/static/amd-ai-lab/data/catalog.json').read_text())


def card(catalog, identity):
    return next(c for c in catalog['scoreboard'] if c['id'] == identity)


@pytest.fixture
def sites(tmp_path, catalog):
    root, web = tmp_path / 'root', tmp_path / 'web'
    snapshot = root / 'dashboard/static/amd-ai-lab'
    for directory in (web, snapshot):
        (directory / 'data').mkdir(parents=True)
        (directory / 'data/catalog.json').write_text(json.dumps(catalog))
        for name in ('app.js', 'index.html', 'README.md', 'styles.css'):
            shutil.copyfile(WEB / name, directory / name)
    (root / 'data').mkdir()
    shutil.copyfile(ROOT / 'data/serving_scoreboard.json', root / 'data/serving_scoreboard.json')
    return root, web


def test_live_release_passes(manifest):
    assert len(verify_release(manifest, WEB, ROOT, EIR)) == 5


def test_baseline_self_passes(manifest, catalog):
    validate_catalog(catalog, manifest, EIR, copy.deepcopy(catalog))


def test_manifest_forbids_v12_and_v11_tokens(manifest):
    assert manifest['forbidden_prior_tokens'] == ['v12', 'fdfabc802', 'b11498', 'v11', '32a68f07a', 'b10944']
    assert (manifest['release_id'], manifest['commit'], manifest['build']) == ('v14', '3be46ad2a', 'b11551')
    assert len(manifest['cards']) == 14


@pytest.mark.parametrize('token', ['v11', 'v12', 'fdfabc802', 'b11498'])
@pytest.mark.parametrize('surface', ['kernel_policy', 'hardware_envelope', 'scoreboard'])
def test_stale_token_fails(manifest, catalog, surface, token):
    if surface == 'kernel_policy':
        catalog[surface] += f' {token}'
    elif surface == 'scoreboard':
        catalog[surface][0]['notes'] += f' {token}'
    else:
        catalog[surface]['stale'] = token
    with pytest.raises(ValueError, match='G1 forbidden'):
        validate_catalog(catalog, manifest, EIR)


@pytest.mark.parametrize('token', ['v11', 'v12'])
@pytest.mark.parametrize('filename', ['index.html', 'README.md'])
def test_stale_site_file_fails(manifest, sites, filename, token):
    root, web = sites
    with (web / filename).open('a') as f:
        f.write(token)
    with pytest.raises(ValueError, match='G1 forbidden'):
        verify_release(manifest, web, root, EIR)


def test_no_drafter_on_mtp_receipt_fails(manifest, catalog):
    target = card(catalog, 'cpu-qwen38-flash-next')
    declaration = next(c for c in manifest['cards'] if c['id'] == target['id'])
    ref = declaration['receipts'][0]
    receipt = read_receipt(str(EIR), ref['sha'], ref['path'])
    assert '-md' in receipt['server_cmd']['1'][0]
    assert receipt_facts(receipt, 1)['drafter_label'] == 'MTP d=3'
    target['spec'] = '48T-MI · no drafter'
    with pytest.raises(ValueError, match='drafter presence'):
        validate_catalog(catalog, manifest, EIR)


def test_mtp_on_plain_receipt_fails(manifest, catalog):
    card(catalog, 'cpu-qwen3-vl-30b')['spec'] = 'MTP d=4'
    with pytest.raises(ValueError, match='drafter absence'):
        validate_catalog(catalog, manifest, EIR)


@pytest.mark.parametrize('identity,variant', [
    ('gpu-qwen4-35b-a3b', None), ('gpu-qwen4-35b-a3b', 'q4_k_m'),
    ('gpu-qwen38-27b', 'exl3_4p00bpw'), ('cpu-qwen4-35b-a3b', 'q4_k_m'), ('gpu-qwen38-flash-next', None)])
def test_fabricated_cell_fails(manifest, catalog, identity, variant):
    target = card(catalog, identity)
    if variant:
        target = next(v for v in target['quant_variants'] if v['id'] == variant)
    target['ctx_np_matrix']['rows'][0]['cells'][0]['num'] += 1
    with pytest.raises(ValueError, match='receipt cell mismatch'):
        validate_catalog(catalog, manifest, EIR)


def test_fabricated_prefill_fails(manifest, catalog):
    catalog['scoreboard'][0]['ctx_np_matrix']['prefill_by_col'][0]['num'] += 1
    with pytest.raises(ValueError, match='receipt prefill mismatch'):
        validate_catalog(catalog, manifest, EIR)


def test_missing_receipt_fails_closed(manifest, catalog):
    manifest['cards'][0]['receipts'][0]['path'] = 'data/missing.json'
    with pytest.raises(Exception):
        validate_catalog(catalog, manifest, EIR)


@pytest.mark.parametrize('surface', ['scoreboard', 'records'])
def test_retired_card_fails(manifest, catalog, surface):
    catalog[surface].append({'id': 'gpu-inkling2-mini'})
    with pytest.raises(ValueError, match='G2'):
        validate_catalog(catalog, manifest, EIR)


def test_duplicate_parenthetical_fails(manifest, catalog):
    catalog['kernel_policy'] += ' (MTP) (MTP)'
    with pytest.raises(ValueError, match='duplicate parenthetical'):
        validate_catalog(catalog, manifest, EIR)


def test_48t_downgrade_requires_reason(catalog):
    before = copy.deepcopy(card(catalog, 'cpu-qwen3-vl-30b'))
    after = copy.deepcopy(before)
    after['spec'] = '48T · no drafter'
    for row in after['ctx_np_matrix']['rows']:
        row['row'] += ' · 48T'
        for cell in row['cells']:
            cell['num'] *= .7
    with pytest.raises(ValueError, match='unexplained regression'):
        check_no_unexplained_regression(before, after)
    check_no_unexplained_regression(before, after, 'Prior corpus invalidated; reviewed replacement corpus.')
    for row, old_row in zip(after['ctx_np_matrix']['rows'], before['ctx_np_matrix']['rows']):
        for cell, old in zip(row['cells'], old_row['cells']):
            cell['num'] = old['num'] * 1.1
    check_no_unexplained_regression(before, after)  # 48T is allowed when faster.


def test_gate_baseline_silent_regression_fails(manifest, catalog):
    baseline = copy.deepcopy(catalog)
    test_manifest = copy.deepcopy(manifest)
    next(c for c in test_manifest['cards'] if c['id'] == 'hybrid-deepseek-v41-flash').pop('allow_regression_reason', None)
    target = card(baseline, 'hybrid-deepseek-v41-flash')
    target['ctx_np_matrix']['rows'][0]['cells'][0]['num'] *= 1.2
    with pytest.raises(ValueError, match='unexplained regression'):
        validate_catalog(catalog, test_manifest, EIR, baseline)


def test_gate_byte_drift_fails(manifest, sites):
    root, web = sites
    with (web / 'data/catalog.json').open('a') as f:
        f.write('\n')
    with pytest.raises(ValueError, match='byte parity'):
        verify_release(manifest, web, root, EIR)


def test_gate_invalid_js_fails(manifest, sites):
    root, web = sites
    (web / 'app.js').write_text('const = ;')
    import subprocess
    with pytest.raises(subprocess.CalledProcessError):
        verify_release(manifest, web, root, EIR)


@pytest.mark.parametrize('quant', ['Q8_0', 'Q4_K_M', 'UD-IQ4_XS', 'MXFP4'])
@pytest.mark.parametrize('threads', [48, 96])
def test_command_parser(quant, threads):
    facts = parse_server_command(f'llama-server -m /models/model-{quant}.gguf -t {threads} '
                                 '-ctk q8_0 -ctv q4_0 -md /models/mtp.gguf '
                                 '--spec-type draft-mtp --spec-draft-n-max 4')
    assert facts == dict(has_drafter=True, drafter_label='MTP d=4', quant=quant,
                         kv_quant='q8_0/q4_0', threads=threads, topology=f'{threads}T')


def test_dflash_parser():
    facts = parse_server_command(['llama-server', '-m', 'main-Q8_0.gguf', '-md', 'draft.gguf',
                                  '--spec-type', 'draft-dflash'])
    assert facts['has_drafter'] and facts['drafter_label'] == 'DFlash2'
    assert facts['topology'] == 'single-MI210'


def test_merged_gpu_receipts_have_raw_argv_for_every_numeric_cell(manifest):
    declaration = manifest['cards'][0]
    bindings = receipt_bindings(declaration, EIR, manifest)
    assert all(facts is not None for evidence, facts in bindings.values() if evidence.get('value') is not None)
    assert {facts['has_drafter'] for _, facts in bindings.values() if facts} == {True, False}


def test_compile_preserves_layout_history_and_unselected_cards(manifest, catalog):
    original = copy.deepcopy(catalog)
    compiled = compile_catalog(manifest, EIR, catalog, ['cpu-qwen38-flash-next'])
    assert catalog == original  # No mutation of input.
    for key in ('levers', 'lever_history_eras', 'records'):
        assert compiled[key] == catalog[key]
    for before, after in zip(catalog['scoreboard'], compiled['scoreboard']):
        if before['id'] != 'cpu-qwen38-flash-next':
            assert before == after
    validate_catalog(compiled, manifest, EIR)


def test_compile_full_catalog(manifest, catalog):
    compiled = compile_catalog(manifest, EIR, catalog)
    validate_catalog(compiled, manifest, EIR)
    assert compiled['levers'] == catalog['levers']
    qwen = compiled['scoreboard'][0]
    default = qwen['quant_variants'][0]
    assert all(qwen[k] == v for k, v in default.items() if k not in ('id', 'label'))


def test_max_measured_throughput_selection(manifest, monkeypatch):
    import compile_web_catalog as compiler
    declaration = {
        'id': 'cpu-example', 'selection_policy': 'max_measured_throughput', 'columns': ['Short'],
        'receipts': [dict(sha=sha, path='matrix.json', rows={'np=1': 1})
                     for sha in ('a' * 40, 'b' * 40)],
    }

    def receipt(repo, sha, path):
        faster = sha.startswith('b')
        return dict(commit=manifest['commit'], build=manifest['build'],
                    server_cmd=f'llama-server -m model-Q8_0.gguf -t {48 if faster else 96}',
                    cells={'np1@Short': {'value': 110 if faster else 100}})

    monkeypatch.setattr(compiler, 'read_receipt', receipt)
    selected = compiler.receipt_bindings(declaration, EIR, manifest)['default', 'np=1', 'Short']
    assert selected[0]['value'] == 110
    assert selected[1]['threads'] == 48


def test_compiler_rejects_missing_card(manifest, catalog):
    catalog['scoreboard'].pop()
    with pytest.raises(ValueError, match='roster'):
        compile_catalog(manifest, EIR, catalog)


def test_compile_expands_matrix_from_manifest(manifest, catalog):
    # The committed evidence still covers all columns; emulate an older short grid.
    target = card(catalog, 'cpu-qwen3-vl-30b')['ctx_np_matrix']
    target['columns'].pop()
    target['prefill_by_col'].pop()
    for row in target['rows']:
        row['cells'].pop()
    compiled = compile_catalog(manifest, EIR, catalog, ['cpu-qwen3-vl-30b'])
    validate_catalog(compiled, manifest, EIR)
    assert len(card(compiled, 'cpu-qwen3-vl-30b')['ctx_np_matrix']['columns']) == 4


def test_cli_check_and_dry_run_do_not_write(manifest, sites):
    import subprocess
    root, web = sites
    watched = [web / name for name in ('styles.css', 'index.html', 'data/catalog.json')]
    watched += [root / 'dashboard/static/amd-ai-lab/data/catalog.json']
    before = {p: p.read_bytes() for p in watched}
    base = ['nice', '-n', '19', 'taskset', '-c',
            os.environ.get("WEB_RELEASE_TASKSET_CPUS", "22-23"), sys.executable,
            str(ROOT / 'scripts/dashboard/compile_web_catalog.py'),
            '--manifest', str(ROOT / 'data/web_release_manifest.yaml'),
            '--eir-repo', str(EIR), '--catalog', str(web / 'data/catalog.json')]
    for mode in ('--check', '--dry-run'):
        subprocess.run([*base, mode], check=True, capture_output=True,
                       env={**os.environ, 'HIP_VISIBLE_DEVICES': '-1'})
    assert {p: p.read_bytes() for p in watched} == before


def test_v13_quant_and_gpu_topology():
    from compile_web_catalog import parse_server_command as psc
    assert psc(['-m', '/m/Qwen3.8-Flash-Next-EXL3-3.05bpw.gguf'])['quant'] == 'EXL3-3.05bpw'
    assert psc(['-m', '/m/x-UD-Q4_K_M.gguf'])['quant'] == 'UD-Q4_K_M'
    assert psc(['-m', '/m/x-Q4_K_M.gguf'])['quant'] == 'Q4_K_M'
    one = psc(['-m', 'a.gguf', '--device', 'ROCm0', '-ngl', '99', '-t', '8'])
    assert one['topology'] == 'single-MI210'
    two = psc(['-m', 'a.gguf', '--device', 'ROCm0,ROCm1', '-ngl', '99', '-t', '8'])
    assert two['topology'] == '2× MI210'
    assert psc(['-m', 'a.gguf', '-t', '8'])['topology'] == '8T'


def test_v13_per_cell_command_receipt():
    import subprocess

    from compile_web_catalog import receipt_facts
    for repo in ('/mnt/raid0/llm/epyc-inference-research',):
        try:
            raw = subprocess.check_output(
                ['git', '-C', repo, 'show', '5c308be96:data/gpu-showcase-matrix/gpu_qwen3_vl_30b_v13.json'],
                stderr=subprocess.DEVNULL, text=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            pytest.skip('EIR@5c308be96 unavailable')
        doc = json.loads(raw)
        passed = [(k, c) for k, c in doc['cells'].items() if c.get('status') == 'PASS']
        assert len(passed) == 15
        for k, c in passed:
            f = receipt_facts(doc, c['np'], cell=c)
            assert f['topology'] == 'single-MI210' and f['quant'] == 'Q4_K_M', k


def test_allowed_releases_supports_v13_and_v13p1_fail_closed(monkeypatch):
    import compile_web_catalog as compiler

    manifest = {
        "release_id": "v13.1",
        "branch": "production-consolidated-v13.1",
        "commit": "b50185a54",
        "build": "b11518",
        "allowed_releases": [{"commit": "940a961bf", "build": "b11517"}],
    }
    declaration = {
        "id": "gpu-example",
        "selection_policy": "max_measured_throughput",
        "columns": ["Short"],
        "receipts": [{"sha": "a" * 40, "path": "r.json", "rows": {"np=1": 1}}],
    }

    for commit, build, ok in (
        ("b50185a545b9a21511a828424ae4be5f69121d56", "b11518", True),
        ("940a961bf10a1f0663a0695acfb196e32b18ae61", "b11517", True),
        ("fdfabc802ac26c13b1b1bd9dfd6de53508b80972", "b11498", False),
        ("940a961bf10a1f0663a0695acfb196e32b18ae61", "b11518", False),
    ):
        monkeypatch.setattr(
            compiler,
            "read_receipt",
            lambda _r, _s, _p, c=commit, b=build: {
                "commit": c,
                "build": b,
                "command": "llama-server -m m-Q8_0.gguf -ngl 99 --device ROCm0",
                "cells": {"np1@Short": {"value": 100.0}},
            },
        )
        if ok:
            bound = compiler.receipt_bindings(declaration, EIR, manifest)
            assert bound["default", "np=1", "Short"][0]["value"] == 100.0
        else:
            with pytest.raises(ValueError, match="receipt release mismatch"):
                compiler.receipt_bindings(declaration, EIR, manifest)


def test_undeclared_unmeasured_cell_fails_closed(manifest, catalog):
    declaration = next(c for c in manifest['cards'] if c['id'] == 'cpu-qwen4-35b-a3b')
    assert len(declaration['unmeasured_cells']) == 18  # 2 rows x 3 cols x {default, q8_0, q4_k_m}
    validate_catalog(catalog, manifest, EIR)
    declaration['unmeasured_cells'].pop('q4_k_m|np=4 (4x12T · cool 2-node)|d1M')
    with pytest.raises(ValueError, match='missing receipt cell'):
        validate_catalog(catalog, manifest, EIR)


def test_quant_mislabel_fails(manifest, catalog):
    target = next(v for v in card(catalog, 'gpu-qwen38-27b')['quant_variants'] if v['id'] == 'exl3_4p00bpw')
    target['quant'] = 'Q8_0'
    with pytest.raises(ValueError, match='weight quant mismatch'):
        validate_catalog(catalog, manifest, EIR)


def test_v13p1_receipts_pin_full_shas_and_allowed_releases(manifest):
    for declaration in manifest['cards']:
        for ref in declaration['receipts']:
            assert len(ref['sha']) == 40, (declaration['id'], ref['sha'])
            doc = read_receipt(str(EIR), ref['sha'], ref['path'])
            assert (str(doc['commit'])[:9], doc['build']) in {
                ('3be46ad2a', 'b11551'),
                ('b50185a54', 'b11518'),
                ('940a961bf', 'b11517'),
            }


def test_unexplained_v13p1_regression_fails_against_baseline(manifest, catalog):
    baseline = copy.deepcopy(catalog)
    card(baseline, 'gpu-qwen3-vl-30b')['ctx_np_matrix']['rows'][0]['cells'][0]['num'] *= 1.2
    validate_catalog(catalog, manifest, EIR, baseline)  # declared reason covers it
    next(c for c in manifest['cards'] if c['id'] == 'gpu-qwen3-vl-30b').pop('allow_regression_reason')
    with pytest.raises(ValueError, match='unexplained regression'):
        validate_catalog(catalog, manifest, EIR, baseline)
