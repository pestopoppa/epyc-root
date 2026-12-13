#!/usr/bin/env python3
"""Compile receipt-backed serving matrices without changing layout or lever history.

Receipts are read with git show at immutable commits, never from the EIR worktree.
GPU collector spec.model/spec.flags is the recorded argv equivalent when no cmd
is stored. Merged receipts must bind each measured cell to a raw command receipt.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import re
import shlex
import subprocess
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def load_manifest(path):
    manifest = yaml.safe_load(Path(path).read_text())
    required = ('release_id', 'branch', 'commit', 'build', 'forbidden_prior_tokens',
                'retired_card_ids', 'protected_static_files', 'cards')
    if not isinstance(manifest, dict) or any(k not in manifest for k in required):
        raise ValueError('incomplete release manifest')
    cards = manifest['cards']
    if not cards or len({c['id'] for c in cards}) != len(cards):
        raise ValueError('missing or duplicate manifest cards')
    for card in cards:
        if card['selection_policy'] != 'max_measured_throughput':
            raise ValueError(f"unsupported selection policy: {card['id']}")
        if not card.get('receipts') and not card.get('carry_forward_reason'):
            raise ValueError(f"missing receipt or explicit carry-forward: {card['id']}")
    return manifest


@lru_cache(maxsize=256)
def read_receipt(repo, sha, path):
    if not re.fullmatch(r'[0-9a-f]{9,40}', sha) or path.startswith(('/', '-')) or '..' in Path(path).parts:
        raise ValueError('receipt needs immutable SHA and repository-relative path')
    return json.loads(subprocess.check_output(
        ['git', '-C', str(repo), 'show', f'{sha}:{path}'], stderr=subprocess.PIPE, text=True))


def parse_server_command(command, *, multi_instance=False, total_threads=None):
    """Derive serving facts from argv; never infer drafter absence from prose."""
    argv = shlex.split(command) if isinstance(command, str) else list(command)
    opts = {}
    for i, token in enumerate(argv):
        if token.startswith('-'):
            if '=' in token:
                key, value = token.split('=', 1)
                opts[key] = value
            elif i + 1 < len(argv):
                opts[token] = argv[i + 1]
    draft = opts.get('-md', opts.get('--model-draft'))
    kind = opts.get('--spec-type', '')
    has_drafter = bool(draft or kind.startswith('draft-'))
    if kind == 'draft-mtp':
        depth = opts.get('--spec-draft-n-max', opts.get('--draft-max'))
        if depth is None:
            raise ValueError('MTP command missing draft model or draft depth')
        label = f"MTP d={depth}"
    elif kind == 'draft-dflash':
        label = 'DFlash2'
    else:
        label = 'drafter' if has_drafter else 'no drafter'
    model = opts.get('-m', opts.get('--model', ''))
    exl3 = re.search(r'EXL3[-_]?(\d+(?:\.\d+)?)BPW', model, re.IGNORECASE)
    quant = f'EXL3-{exl3.group(1)}bpw' if exl3 else next(
        (q for q in ('UD-IQ4_XS', 'UD-Q4_K_M', 'Q4_K_M', 'Q8_0', 'MXFP4') if q in model.upper()), None)
    threads = int(opts.get('-t', opts.get('--threads', 0))) or None
    total = total_threads or threads
    ngl = opts.get('-ngl', opts.get('--n-gpu-layers'))
    device = opts.get('--device', '')
    gpu = device.startswith('ROCm') or (ngl is not None and ngl != '0')
    if gpu:
        n_dev = len([d for d in device.split(',') if d.startswith('ROCm')])
        multi = n_dev > 1 or opts.get('-sm', opts.get('--split-mode')) in ('layer', 'tensor', 'row')
        topology = '2\u00d7 MI210' if multi else 'single-MI210'
    else:
        topology = f'{total}T' + ('-MI' if multi_instance else '') if total else 'single-MI210'
    return dict(has_drafter=has_drafter, drafter_label=label, quant=quant,
                kv_quant=f"{opts.get('-ctk', 'f16')}/{opts.get('-ctv', 'f16')}",
                threads=threads, topology=topology)


def receipt_facts(doc, np, cell=None):
    if isinstance(cell, dict) and (cell.get('command') or cell.get('command_argv')):
        return parse_server_command(cell.get('command') or cell['command_argv'])
    command = doc.get('server_cmd', doc.get('cmd', doc.get('command', doc.get('command_argv'))))
    mi = isinstance(command, dict)
    if mi:
        commands = command.get(str(np))
        if not commands:
            raise ValueError(f'missing argv for np={np}')
        facts = [parse_server_command(c) for c in commands]
        if len({(f['has_drafter'], f['drafter_label'], f['quant'], f['kv_quant']) for f in facts}) != 1:
            raise ValueError('inconsistent multi-instance argv')
        return parse_server_command(commands[0], multi_instance=True,
                                    total_threads=sum(f['threads'] or 0 for f in facts))
    if command:
        return parse_server_command(command)
    spec = doc.get('spec', {})
    if isinstance(spec, dict) and spec.get('model') and 'flags' in spec:
        return parse_server_command(['-m', spec['model'], *spec['flags']])
    raise ValueError('receipt has no recorded command or collector spec')


def numeric(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def matrix_cells(card):
    matrix = card['ctx_np_matrix']
    columns = matrix['columns']
    if len(set(columns)) != len(columns):
        raise ValueError('duplicate matrix columns')
    result = {}
    for row in matrix['rows']:
        if len(row['cells']) != len(columns):
            raise ValueError('ragged matrix')
        for col, cell in zip(columns, row['cells']):
            key = row['row'], col
            if key in result:
                raise ValueError('duplicate matrix row')
            if cell.get('num') is not None and not numeric(cell['num']):
                raise ValueError('invalid numeric matrix cell')
            result[key] = cell
    return result


def check_no_unexplained_regression(old_card, new_card, allow_reason=None):
    """Compare overlapping row/column performance, independently of thread count."""
    old = matrix_cells(old_card)
    new = matrix_cells(new_card)
    # Thread counts are serving metadata, not row identity for regression checks.
    def key(k):
        m = re.search(r'np\s*=?\s*(\d+)', k[0])
        return (int(m[1]) if m else k[0], k[1])
    prior = {}
    for k, c in old.items():
        if numeric(c.get('num')):
            prior[key(k)] = max(prior.get(key(k), 0), c['num'])
    for k, c in new.items():
        exact = old.get(k, {}).get('num')
        before = exact if numeric(exact) else prior.get(key(k))
        if before and (c.get('num') is None or c['num'] < before * .95) and not (allow_reason or '').strip():
            raise ValueError(f"unexplained regression {new_card.get('id', '')} {k}: {before} -> {c.get('num')}")


def _receipt_matches_release(doc, manifest):
    allowed = [(manifest['commit'], manifest['build'])]
    for entry in manifest.get('allowed_releases', ()):
        allowed.append((entry['commit'], entry['build']))
    commit, build = str(doc['commit']), doc['build']
    return any(commit.startswith(c) and build == b for c, b in allowed)


def receipt_bindings(declaration, repo, manifest):
    """Map variant + displayed row + column to committed cell and command facts."""
    bindings = {}
    for ref in declaration['receipts']:
        doc = read_receipt(str(repo), ref['sha'], ref['path'])
        if not _receipt_matches_release(doc, manifest):
            raise ValueError(f"receipt release mismatch: {ref['path']}")
        for row_name, np in ref['rows'].items():
            for col in declaration['columns']:
                key = f'np{np}@{col}'
                if key not in doc['cells']:
                    continue
                cell = doc['cells'][key]
                facts = None
                if numeric(cell.get('value')):
                    source = doc
                    if key in ref.get('command_receipts', {}):
                        raw = ref['command_receipts'][key]
                        source = read_receipt(str(repo), raw['sha'], raw['path'])
                        if (not _receipt_matches_release(source, manifest)
                                or abs(source['cells'][key]['value'] - cell['value']) > .05):
                            raise ValueError(f'raw/merged receipt mismatch: {key}')
                    facts = receipt_facts(source, np, cell=source['cells'].get(key, cell))
                target = (ref.get('variant', 'default'), row_name, col)
                if target in bindings:
                    before = bindings[target][0].get('value')
                    after = cell.get('value')
                    if numeric(before) and (not numeric(after) or before >= after):
                        continue
                bindings[target] = cell, facts
    return bindings


def validate_spec(spec, facts):
    lower = spec.lower()
    if facts['has_drafter']:
        if 'no drafter' in lower or not any(x in lower for x in ('mtp', 'dflash', 'drafter')):
            raise ValueError('spec pill contradicts receipt drafter presence')
        expected = facts['drafter_label']
        if expected.startswith('MTP') and 'mtp' not in lower:
            raise ValueError('spec pill omits MTP')
        if expected == 'DFlash2' and 'dflash' not in lower:
            raise ValueError('spec pill omits DFlash2')
        depth = re.search(r'd\s*=\s*(\d+)', lower)
        if depth and expected.startswith('MTP') and int(depth[1]) != int(expected.split('=')[1]):
            raise ValueError('spec pill draft depth mismatch')
    elif 'no drafter' not in lower and 'pure' not in lower:
        raise ValueError('spec pill contradicts receipt drafter absence')


def validate_card(card, declaration, repo, manifest):
    bindings = receipt_bindings(declaration, repo, manifest)
    variants = [('default', card), *[(v['id'], v) for v in card.get('quant_variants', [])]]
    if [v['id'] for v in card.get('quant_variants', [])] != declaration.get('quant_variants', []):
        raise ValueError(f"quant variant roster mismatch: {card['id']}")
    for variant, target in variants:
        if target['ctx_np_matrix']['columns'] != declaration['columns']:
            raise ValueError(f"column mismatch: {card['id']}")
        for (row, col), cell in matrix_cells(target).items():
            binding = bindings.get((variant, row, col))
            if not declaration['receipts']:
                continue  # Explicitly declared legacy/non-LLM carry-forward.
            if (not binding and cell.get('num') is None
                    and declaration.get('unmeasured_cells', {}).get(f'{variant}|{row}|{col}')):
                continue
            if not binding:
                raise ValueError(f'missing receipt cell: {card["id"]} {variant} {row} {col}')
            evidence, facts = binding
            actual, expected = cell.get('num'), evidence.get('value')
            if numeric(actual) != numeric(expected) or (numeric(actual) and abs(actual - expected) > .05 + 1e-9):
                raise ValueError(f'receipt cell mismatch: {card["id"]} {variant} {row} {col}')
            if numeric(actual):
                rendered = re.match(r'^([0-9]+(?:\.[0-9]+)?)\s+t/s$', cell.get('value', ''))
                if not rendered or abs(float(rendered[1]) - expected) > .05 + 1e-9:
                    raise ValueError('rendered receipt cell mismatch')
            elif evidence.get('status', '').startswith('OOM') and cell.get('value') != '64 GiB OOM':
                raise ValueError('receipt OOM mislabeled')
            if facts:
                validate_spec(target.get('spec', card['spec']), facts)
                if target.get('quant', card.get('quant')) != facts['quant']:
                    raise ValueError('weight quant mismatch')


        prefill = target['ctx_np_matrix'].get('prefill_by_col', [])
        if prefill and len(prefill) != len(declaration['columns']):
            raise ValueError('ragged prefill matrix')
        for col, cell in zip(declaration['columns'], prefill):
            if declaration['receipts'] and numeric(cell.get('num')):
                candidates = [e[0].get('pp_tps') for k, e in bindings.items()
                              if k[0] == variant and k[2] == col and k[1].startswith('np=1')]
                if not any(numeric(v) and abs(cell['num'] - v) <= .05 + 1e-9 for v in candidates):
                    raise ValueError(f'receipt prefill mismatch: {col}')


def compile_catalog(manifest, repo, catalog, card_ids=None):
    result = copy.deepcopy(catalog)
    roster = [c['id'] for c in catalog['scoreboard']]
    expected_roster = {c['id'] for c in manifest['cards']}
    if len(roster) != len(set(roster)) or set(roster) != expected_roster:
        raise ValueError('catalog roster must match manifest before compilation')
    selected = set(card_ids or expected_roster)
    declarations = {c['id']: c for c in manifest['cards']}
    if selected - declarations.keys():
        raise ValueError('unknown card selection')
    for card in result['scoreboard']:
        if card['id'] not in selected:
            continue
        decl = declarations[card['id']]
        bindings = receipt_bindings(decl, repo, manifest)
        previous = copy.deepcopy(card)
        if decl.get('quant_variants'):
            existing = {v['id']: v for v in card.get('quant_variants', [])}
            card['quant_variants'] = [existing.get(identity, dict(
                {k: copy.deepcopy(v) for k, v in card.items() if k != 'quant_variants'},
                id=identity, label=identity.upper())) for identity in decl['quant_variants']]
        for variant, target in [('default', card), *[(v['id'], v) for v in card.get('quant_variants', [])]]:
            all_facts = []
            if decl['receipts']:
                old_cells = matrix_cells(target)
                rows = list(dict.fromkeys(row for ref in decl['receipts']
                            if ref.get('variant', 'default') == variant for row in ref['rows']))
                if not rows:
                    raise ValueError(f'missing receipt rows for variant {variant}')
                target['ctx_np_matrix']['columns'] = list(decl['columns'])
                target['ctx_np_matrix']['rows'] = [dict(row=row, cells=[
                    copy.deepcopy(old_cells.get((row, col), {'num': None, 'value': 'Not measured'}))
                    for col in decl['columns']]) for row in rows]
            for (row, col), cell in matrix_cells(target).items():
                if (variant, row, col) not in bindings:
                    if (decl['receipts'] and not (cell.get('num') is None and
                            decl.get('unmeasured_cells', {}).get(f'{variant}|{row}|{col}'))):
                        raise ValueError(f'missing binding {row} {col}')
                    continue
                evidence, facts = bindings[variant, row, col]
                value = evidence.get('value')
                cell['num'] = round(value, 2) if numeric(value) else None
                cell['value'] = f"{value:.2f} t/s" if numeric(value) else '64 GiB OOM'
                if facts:
                    all_facts.append(facts)
                    cell['sub'] = f"{facts['topology']} · {facts['drafter_label']} · {col}"
            if all_facts:
                labels = list(dict.fromkeys(f['drafter_label'] for f in all_facts))
                target['spec'] = ' · '.join(labels).replace('no drafter', 'pure') if len(labels) > 1 else labels[0]
                target['quant'] = all_facts[0]['quant']
                target['serving_facts'] = list({json.dumps(f, sort_keys=True): f for f in all_facts}.values())
                measured = [(row, col, cell['num']) for (row, col), cell in matrix_cells(target).items()
                            if numeric(cell.get('num'))]
                anchor = next((x for x in measured if x[1] == 'd32k'), measured[0])
                target['headline_value'] = f'{anchor[2]:.2f} t/s'
                target['headline_unit'] = f'{anchor[0]} · {anchor[1]}'
                target['single_stream'] = {'value': ' · '.join(
                    f'{col} {value:.2f}' for row, col, value in measured if row == anchor[0])}
                target['concurrent'] = {'label': 'Measured serving rates', 'value': ' · '.join(
                    f'{row} {value:.2f} sum' for row, col, value in measured
                    if col == anchor[1] and row != anchor[0])}
                release_text = f"{manifest['branch']} ({manifest['commit']}, {manifest['build']})"
                target['notes'] = release_text + '. Committed EIR receipts: ' + ', '.join(
                    f"{r['sha']}:{r['path']}" for r in decl['receipts'])
                if decl.get('allow_regression_reason'):
                    target['notes'] += '. Caveat: ' + decl['allow_regression_reason']
                target['public_summary'] = f"{anchor[2]:.2f} t/s at {anchor[1]}. {target['spec']}."
                target['gain_display'] = f"{manifest['release_id']} receipt verified"
                target['ctx_np_matrix']['metric_note'] = f"{release_text} · {target['spec']} · tok/s"
                prefill = []
                for col in target['ctx_np_matrix']['columns']:
                    evidence = bindings.get((variant, anchor[0], col))
                    rate = evidence[0].get('pp_tps') if evidence else None
                    prefill.append({'num': rate, 'sub': f'{col} receipt prefill'})
                target['ctx_np_matrix']['prefill_by_col'] = prefill
                rate = prefill[target['ctx_np_matrix']['columns'].index(anchor[1])]['num']
                target['prefill_display'] = f'{rate:,.1f} t/s ({anchor[1]})' if numeric(rate) else 'Not measured'
                target['depth_points'] = [{'label': f'{row} {col}', 'value': f'{value:.2f} t/s'}
                                          for row, col, value in measured if row == anchor[0]]
                target.pop('prompt_breakdown', None)
                target.pop('bandwidth_profile', None)
        if decl.get('default_quant_variant'):
            default = next(v for v in card['quant_variants'] if v['id'] == decl['default_quant_variant'])
            card.update({k: copy.deepcopy(v) for k, v in default.items() if k not in ('id', 'label')})
        check_no_unexplained_regression(previous, card, decl.get('allow_regression_reason'))
        previous_variants = {v['id']: v for v in previous.get('quant_variants', [])}
        for variant in card.get('quant_variants', []):
            if variant['id'] in previous_variants:
                check_no_unexplained_regression(previous_variants[variant['id']], variant,
                                                decl.get('allow_regression_reason'))
        validate_card(card, decl, repo, manifest)
    release = {k: manifest[k] for k in ('release_id', 'branch', 'commit', 'build')}
    result['kernel_policy'] = '{branch} ({commit}, {build}) · {release_id} receipt-backed release'.format(**release)
    track = result.setdefault('tracks', {}).setdefault('production', {})
    track.update(id=manifest['release_id'], label=f"Production {manifest['release_id']}",
                 short_label=manifest['release_id'], commit=manifest['commit'], tag=manifest['branch'],
                 binary_id=manifest['build'].removeprefix('b'),
                 release_url=manifest.get('release_url', f"https://github.com/pestopoppa/llama.cpp/tree/{manifest['branch']}"))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=ROOT / 'data/web_release_manifest.yaml')
    parser.add_argument('--eir-repo', type=Path, required=True)
    parser.add_argument('--catalog', type=Path, default=ROOT / 'dashboard/static/amd-ai-lab/data/catalog.json')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--card', action='append', help='Compile only this card (repeatable)')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='Validate existing catalog without writing')
    mode.add_argument('--dry-run', action='store_true', help='Compile and validate without writing')
    args = parser.parse_args()
    try:
        manifest = load_manifest(args.manifest)
        catalog = json.loads(args.catalog.read_text())
        if args.check:
            roster = [c['id'] for c in catalog['scoreboard']]
            if len(roster) != len(set(roster)) or set(roster) != {c['id'] for c in manifest['cards']}:
                raise ValueError('catalog roster mismatch')
            for card in catalog['scoreboard']:
                decl = next(c for c in manifest['cards'] if c['id'] == card['id'])
                validate_card(card, decl, args.eir_repo, manifest)
        else:
            result = compile_catalog(manifest, args.eir_repo, catalog, args.card)
            if not args.dry_run:
                if not args.out or args.out.suffix != '.json':
                    raise ValueError('--out must name a catalog JSON file')
                args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
        print('PASS: receipt catalog validation' if args.check else 'PASS: receipt catalog compilation')
        return 0
    except (ValueError, KeyError, TypeError, OSError, StopIteration, subprocess.SubprocessError) as exc:
        print(f'FAIL: {exc}')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
