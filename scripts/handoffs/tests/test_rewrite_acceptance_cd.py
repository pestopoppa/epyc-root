import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location('rewrite_acceptance_cd', Path(__file__).parents[1] / 'rewrite_acceptance_cd.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_rewrites_only_acceptance_prefix_and_is_idempotent():
    source = "---\nid: x\napproach: cd /workspace/repos/x && keep\nacceptance: 'cd /workspace/repos/x && pytest -q'\n---\nbody\n"
    expected = source.replace("acceptance: 'cd /workspace/repos/x && ", "acceptance: '")
    assert module.rewrite(source) == expected
    assert module.rewrite(expected) == expected


def test_refuses_to_change_yaml_meaning():
    source = '---\nacceptance: cd /workspace/repos/x && ! grep x y\n---\n'
    with pytest.raises(ValueError, match='change other content'):
        module.rewrite(source)


def test_leaves_nonleading_and_relative_cd_alone():
    source = '---\nacceptance: echo hi && cd subdir\n---\n'
    assert module.rewrite(source) == source
