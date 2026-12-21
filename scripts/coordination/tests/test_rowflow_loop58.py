"""LOOP-58: the legacy migration path must refuse null/empty decision_rule / result_path, not substitute placeholders."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
sys.path.insert(0, os.path.join(os.path.dirname(_HERE), 'rowflow'))
import rowflow as rf
from test_rowflow import Fixture
from test_rowflow_migrate_manifest import ready_manifest


class Loop58Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fx = Fixture()

    @classmethod
    def tearDownClass(cls):
        cls.fx.cleanup()

    def test_valid_legacy_row_unaffected(self):
        spec = rf.spec_from_legacy(ready_manifest(self.fx, 'l58-ok'), self.fx.flags)
        self.assertEqual(spec['decision_rule'], 'pass when tests pass')
        self.assertTrue(spec['result_path'].endswith('results.jsonl'))

    def test_refuses_bad_decision_rule(self):
        for bad in (None, '', '   ', 5, 'MIGRATED: owner to fill', '  MIGRATED: x'):
            with self.subTest(bad=bad), self.assertRaises(rf.Refused):
                rf.spec_from_legacy(ready_manifest(self.fx, 'l58-dr', decision_rule=bad), self.fx.flags)

    def test_refuses_bad_result_path(self):
        for bad in (None, '', '  ', 7):
            with self.subTest(bad=bad), self.assertRaises(rf.Refused):
                rf.spec_from_legacy(ready_manifest(self.fx, 'l58-rp', result_path=bad), self.fx.flags)

    def test_missing_keys_refused(self):
        for k in ('decision_rule', 'result_path'):
            m = ready_manifest(self.fx, 'l58-miss')
            del m[k]
            with self.assertRaises(rf.Refused):
                rf.spec_from_legacy(m, self.fx.flags)


if __name__ == '__main__':
    unittest.main()
