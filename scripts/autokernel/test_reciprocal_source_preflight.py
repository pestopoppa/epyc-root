"""Synthetic identity checks; these do not build or run the candidate."""
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location('preflight', Path(__file__).with_name('reciprocal_source_preflight.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True, stdout=subprocess.PIPE).stdout.decode().strip()


@pytest.fixture
def candidate(tmp_path):
    source = tmp_path / 'source'
    source.mkdir()
    git(source, 'init', '-q')
    git(source, 'config', 'user.name', 'fixture')
    git(source, 'config', 'user.email', 'fixture@example.invalid')
    (source / 'file').write_text('base')
    git(source, 'add', 'file')
    tree = git(source, 'write-tree')
    commit = git(source, 'commit-tree', tree, '-m', 'fixture')
    git(source, 'update-ref', 'HEAD', commit)
    head, tree = git(source, 'rev-parse', 'HEAD'), git(source, 'rev-parse', 'HEAD^{tree}')
    (source / 'file').write_text('candidate')
    manifest = tmp_path / 'manifest.json'
    manifest.write_text(json.dumps({'schema': 'autokernel-candidate-source-v1', 'head_commit': head,
        'base_tree': tree, 'changed_paths': ['file'], 'files': [{'path': 'file', 'mode': '100644',
        'sha256': hashlib.sha256(b'candidate').hexdigest()}]}))
    return source, manifest, hashlib.sha256(manifest.read_bytes()).hexdigest()


def test_accepts_matching_checkout(candidate):
    assert mod.verify_candidate_source(*candidate)['status'] == 'PASS'


def test_refuses_tampered_checkout(candidate):
    (candidate[0] / 'file').write_text('other')
    with pytest.raises(ValueError, match='file SHA-256'):
        mod.verify_candidate_source(*candidate)


def test_refuses_untracked_and_manifest_mismatch(candidate):
    (candidate[0] / 'unexpected').write_text('other')
    with pytest.raises(ValueError, match='untracked'):
        mod.verify_candidate_source(*candidate)
    with pytest.raises(ValueError, match='manifest SHA-256'):
        mod.verify_candidate_source(candidate[0], candidate[1], '0' * 64)


def test_wave64_gate_checks_flags_even_without_code(candidate):
    with pytest.raises(ValueError, match='fp-contract'):
        mod.verify_candidate_source(*candidate, wave64=True, build_flags=('-ffast-math',))
    assert mod.verify_candidate_source(*candidate, wave64=True, bit_exact=False,
                                       build_flags=('-ffast-math',))['status'] == 'PASS'


def test_wave64_gate_scans_manifest_source(candidate):
    source, manifest, _ = candidate
    git(source, 'mv', 'file', 'kernel.hip')
    (source / 'kernel.hip').write_text('__shared__ float scratch[32];')
    data = json.loads(manifest.read_text())
    data['changed_paths'] = ['file']
    # Track the rename in the base so the source identity checks remain meaningful.
    git(source, 'add', 'kernel.hip')
    tree = git(source, 'write-tree')
    commit = git(source, 'commit-tree', tree, '-p', data['head_commit'], '-m', 'fixture rename')
    git(source, 'update-ref', 'HEAD', commit)
    data.update(head_commit=commit, base_tree=tree, changed_paths=[])
    data['files'][0].update(path='kernel.hip',
        sha256=hashlib.sha256((source / 'kernel.hip').read_bytes()).hexdigest())
    manifest.write_text(json.dumps(data))
    digest = hashlib.sha256(manifest.read_bytes()).hexdigest()
    assert mod.verify_candidate_source(source, manifest, digest)['status'] == 'PASS'
    with pytest.raises(ValueError, match='shared-lanes'):
        mod.verify_candidate_source(source, manifest, digest, wave64=True)
