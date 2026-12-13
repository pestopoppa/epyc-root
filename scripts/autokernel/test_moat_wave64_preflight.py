"""Synthetic MOAT screens: no compiler, GPU, server, or repository writes."""
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location('moat', Path(__file__).with_name('reciprocal_source_preflight.py'))
moat = importlib.util.module_from_spec(spec)
spec.loader.exec_module(moat)


@pytest.mark.parametrize('rule,text', [
    ('ballot-truncation', 'uint32_t m = __ballot(p);'),
    ('ballot-truncation', 'unsigned int m = __ballot_sync(mask, p);'),
    ('ballot-truncation', 'unsigned m; m = __ballot(p);'),
    ('ballot-truncation', 'auto m = (uint32_t)__ballot(p);'),
    ('ballot-truncation', 'auto m = static_cast<unsigned int>(__ballot_sync(mask, p));'),
    ('ballot-truncation', 'uint32_t m =\n (__ballot(p));'),
    ('shuffle-width', '__shfl_down(x, 1, 32);'),
    ('shuffle-width', '__shfl_xor_sync(mask, f(x, y), 1, 16);'),
    ('shuffle-width', '__shfl_up(x, 1, 128);'),
    ('shuffle-width', '__shfl(x, 1, min(warpSize, 32));'),
    ('shuffle-width', '__shfl(x, 1, warpSize);'),
    ('shuffle-width', '__shfl_down(x, 1, 32u);'),
    ('shared-lanes', '__shared__ float scratch[32];'),
    ('shared-lanes', '__shared__\n float scratch[4][warpSize];'),
    ('shared-lanes', '__shared__ float scratch[warpSize / 2];'),
    ('hip-platform-order', '#include <hip/hip_runtime.h>'),
    ('hip-platform-order', '#include "hip/hip_runtime.h"\n#define __HIP_PLATFORM_AMD__'),
    ('hip-platform-order', '#define __HIP_PLATFORM_AMD__\n#undef __HIP_PLATFORM_AMD__\n#include <hip/hip_runtime.h>'),
    ('fp-contract', 'FLAGS="-ffp-contract=fast"'),
    ('fp-contract', 'FLAGS=-ffast-math'),
    ('fp-contract', 'FLAGS=-Ofast'),
    ('fp-contract', 'FLAGS=-funsafe-math-optimizations'),
    ('fp-contract', '#pragma STDC FP_CONTRACT ON'),
    ('fp-contract', '#pragma fp_contract fast'),
    ('fp-contract', '#pragma clang fp contract(fast)'),
])
def test_faults(rule, text):
    findings = moat.check_moat_wave64(text)
    assert rule in {f['rule'] for f in findings}
    assert all(f['line'] >= 1 and f['message'] for f in findings)


@pytest.mark.parametrize('text', [
    'uint64_t m = __ballot(p);',
    'unsigned long long m = __ballot_sync(mask, p);',
    'auto m = static_cast<uint64_t>(__ballot(p));',
    '__shfl_down(x, 1, 64);',
    '__shfl_sync(mask, x, 1, 64);',
    '__shfl_down(x, 1);',
    '__shfl_xor_sync(mask, f(x,y), 1);',
    '__shared__ float scratch[64];',
    '__shared__ float scratch[4][64];',
    'float ordinary[32];',
    '#ifndef __HIP_PLATFORM_AMD__\n#define __HIP_PLATFORM_AMD__\n#endif\n#include <hip/hip_runtime.h>',
    '#define __HIP_PLATFORM_AMD__ 1\n#include "hip/hip_runtime.h"',
    '#pragma STDC FP_CONTRACT OFF',
    '#pragma clang fp contract(off)',
    'FLAGS="-ffp-contract=off -fno-fast-math -O3"',
    '// uint32_t m = __ballot(p);\n/* __shared__ float x[32]; */',
    '// #include <hip/hip_runtime.h>\n/* -ffast-math */',
    'const char *example = "uint32_t m = __ballot(p);";',
])
def test_safe_examples(text):
    assert moat.check_moat_wave64(text) == []


def test_flags_respect_contract():
    flags = ('-O3', '-ffp-contract=fast')
    assert moat.check_moat_wave64('', build_flags=flags)[0]['rule'] == 'fp-contract'
    assert moat.check_moat_wave64('', build_flags=flags, bit_exact=False) == []
    assert moat.check_moat_wave64('#pragma fp_contract ON', bit_exact=False) == []
    assert moat.check_moat_wave64('__shared__ float x[32];', bit_exact=False)


def test_line_numbers_and_combined_faults():
    text = '// ignored\nuint32_t m = __ballot(p);\n__shared__ float x[32];'
    assert [(f['rule'], f['line']) for f in moat.check_moat_wave64(text)] == [
        ('ballot-truncation', 2), ('shared-lanes', 3)]
