import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

RUNNER = Path(__file__).with_name('run_p8_canaries.py')
spec = importlib.util.spec_from_file_location('runner', RUNNER)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class RunnerTests(unittest.TestCase):
    def run_fixture(self, defect):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            binary = root / 'fake_backend'
            binary.write_text('''#!/usr/bin/env python3
import sys
import time
args = sys.argv[1:]
defect = %r
if defect == 'timeout':
    time.sleep(2)
fault = '--canary-fault-inject' in args
race = '--canary-race' in args
boundary = '--canary-boundary' in args
ops = %r
case = 0
for op in ops:
    count = 13 * boundary + race
    stress = 1
    if op == 'FLASH_ATTN_EXT':
        count *= 3
        stress = 3
    if op in ('QSA_SPARSE_ATTN', 'TOPK_MOE'):
        count *= 2
        stress = 2
    if op == 'CONCAT':
        count = count * 4 + boundary
        stress = 4
    if defect == 'missing' and op == 'ARGSORT':
        continue
    for n in range(count):
        repeats = 3 if race and n < stress else 0
        if defect == 'short_repeat' and fault and race:
            repeats = 2
        caught = fault and defect != 'uncaught'
        passed = not fault
        if defect == 'champion_fail' and not fault:
            passed = False
        print('P8_CANARY op=%%s case=%%d repeats=%%d injected=%%d caught=%%d passed=%%d elapsed_us=5 shape=fixture' %%
              (op, case, repeats, fault, caught, passed))
        case += 1
sys.exit(1 if fault else 0)
''' % (defect, runner.OPS))
            binary.chmod(0o755)
            receipt = root / 'receipt.json'
            command = ['python3', str(RUNNER), '--binary', str(binary),
                       '--receipt', str(receipt), '--repeats', '3']
            if defect == 'timeout':
                command += ['--budget', '0.1']
            result = subprocess.run(command, capture_output=True, text=True)
            data = json.loads(receipt.read_text())
            self.assertEqual(result.returncode, 0 if defect == 'none' else 1)
            self.assertEqual(data['verdict'], 'PASS' if defect == 'none' else 'FAIL')
            self.assertEqual(set(data['passes']), {'champion', 'boundary_fault', 'race_fault'})
            if defect == 'none':
                self.assertTrue(all(all(matrix.values()) for matrix in data['seeded_fault_detection_matrix'].values()))
            if defect == 'timeout':
                self.assertTrue(all(item['timeout'] for item in data['passes'].values()))

    def test_complete_detection(self):
        self.run_fixture('none')

    def test_missing_op_rejected(self):
        self.run_fixture('missing')

    def test_uncaught_fault_rejected(self):
        self.run_fixture('uncaught')

    def test_champion_failure_rejected(self):
        self.run_fixture('champion_fail')

    def test_incomplete_race_repeats_rejected(self):
        self.run_fixture('short_repeat')

    def test_watchdog(self):
        self.run_fixture('timeout')


if __name__ == '__main__':
    unittest.main()
