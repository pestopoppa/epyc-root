"""Model-free tests for the captured triad's per-thread CPU witnesses."""

import errno
import unittest
from pathlib import PurePath
from types import SimpleNamespace
from unittest.mock import patch

import triad_placement


class TriadPlacementTest(unittest.TestCase):
    def receipt(self, task_masks):
        process = SimpleNamespace(pid=41000, poll=lambda: None)
        with patch.object(triad_placement, "Path") as proc_path, patch.object(
            triad_placement.os, "sched_getaffinity"
        ) as get_affinity:
            tasks = proc_path.return_value
            if task_masks is None:
                tasks.iterdir.side_effect = FileNotFoundError(errno.ENOENT, "captured process exited")
            else:
                tasks.iterdir.return_value = [PurePath(str(tid)) for tid in task_masks]
                get_affinity.side_effect = task_masks.__getitem__
            result = triad_placement.affinity_receipt(process, {184, 185}, 2)
            proc_path.assert_called_once_with("/proc/41000/task")
            return result

    def test_exact_thread_masks_pass(self):
        result = self.receipt({41000: {184}, 41001: {185}})
        self.assertTrue(result["ok"])
        self.assertEqual(result["task_masks"], {"41000": [184], "41001": [185]})

    def test_wider_thread_mask_fails(self):
        result = self.receipt({41000: {184, 88}, 41001: {185}})
        self.assertFalse(result["ok"])

    def test_empty_thread_mask_fails(self):
        self.assertFalse(self.receipt({41000: set(), 41001: {185}})["ok"])

    def test_empty_task_directory_fails(self):
        self.assertFalse(self.receipt({})["ok"])

    def test_missing_captured_process_fails(self):
        result = self.receipt(None)
        self.assertFalse(result["ok"])
        self.assertEqual(result["task_masks"], {})
        self.assertIn("captured process exited", result["error"])


if __name__ == "__main__":
    unittest.main()
