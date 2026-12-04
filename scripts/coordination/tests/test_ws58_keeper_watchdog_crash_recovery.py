#!/usr/bin/env python3
"""LOOP-12: the real ws58-keeper-watchdog.sh and the real `churn_up.sh --supervise-watchdog` on TEMP flags only.

Proves: the watchdog restarts a dead keeper and never duplicates a live one; a SIGKILLed watchdog is restarted
by the supervisor exactly once, and recovery does not start a second keeper. No live flags dir or daemon is touched.
"""
import os
import shutil
import signal
import subprocess
import tempfile
import time
import unittest

_TESTS = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(os.path.dirname(_TESTS), "churn")
WD_SRC = os.path.join(CH, "ws58-keeper-watchdog.sh")
CU = os.path.join(CH, "churn_up.sh")
LIVE_FLAGS = "/mnt/raid0/llm/tmp/compute-flags"
KEEPER = "fake-keeper-loop12.sh"


def argv_pids(needle):
    out = subprocess.run(["pgrep", "-f", needle], capture_output=True, text=True, check=False).stdout.split()
    return sorted(int(p) for p in out if int(p) != os.getpid())


def wait_for(pred, timeout=15.0):
    end = time.time() + timeout
    while time.time() < end:
        v = pred()
        if v:
            return v
        time.sleep(0.2)
    return pred()


class Tests(unittest.TestCase):
    def setUp(self):
        self.F = tempfile.mkdtemp(prefix="wd-loop12-")
        self.assertNotEqual(os.path.realpath(self.F), LIVE_FLAGS)
        self.wd = os.path.join(self.F, "ws58-keeper-watchdog.sh")
        shutil.copy(WD_SRC, self.wd)
        with open(os.path.join(self.F, KEEPER), "w") as f:   # records its own main-loop pid like the real keeper
            f.write('#!/bin/bash\necho $$ > "$(dirname "$0")/ws58-calendar-keeper.pid"\nwhile :; do sleep 1; done\n')
        with open(os.path.join(self.F, "ws58-calendar-keeper.current"), "w") as f:
            f.write(KEEPER + "\n")
        self.env = dict(os.environ, CHURN_FLAGS=self.F, WS58_WD_POLL_S="1", WS58_WD_SETTLE_S="1",
                        CHURN_SHADOW_OUT=os.path.join(self.F, "shadow"), CHURN_TMUX_SESSION="churn-test-absent")
        self.procs = []

    def tearDown(self):
        for p in self.procs:
            if p.poll() is None:
                p.kill()
                p.wait(timeout=10)
        for needle in (self.F,):   # everything started here carries the temp dir in argv
            for pid in argv_pids(needle):
                try:
                    os.kill(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
        shutil.rmtree(self.F, ignore_errors=True)

    def keepers(self):
        return argv_pids(os.path.join(self.F, KEEPER))

    def watchdogs(self):
        """Top-level watchdogs only: its `$(...)` substitutions are transient forks that share its argv."""
        pids = set(argv_pids("bash " + self.wd))
        out = []
        for pid in pids:
            try:
                with open(f"/proc/{pid}/stat") as fh:
                    ppid = int(fh.read().rsplit(")", 1)[1].split()[1])
            except (OSError, IndexError, ValueError):
                continue
            if ppid not in pids:
                out.append(pid)
        return sorted(out)

    def start_watchdog(self):
        p = subprocess.Popen(["bash", self.wd], env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.procs.append(p)
        return p

    def test_watchdog_starts_dead_keeper_once(self):
        self.start_watchdog()
        self.assertTrue(wait_for(self.keepers))
        time.sleep(3)   # several poll cycles with a live keeper: no duplicate
        self.assertEqual(len(self.keepers()), 1)

    def test_watchdog_restarts_killed_keeper(self):
        self.start_watchdog()
        k = wait_for(self.keepers)
        os.kill(k[0], signal.SIGKILL)
        new = wait_for(lambda: [p for p in self.keepers() if p != k[0]])
        self.assertTrue(new)
        time.sleep(3)
        self.assertEqual(len(self.keepers()), 1)

    def test_live_keeper_survives_watchdog_crash_and_restart(self):
        w = self.start_watchdog()
        k = wait_for(self.keepers)
        w.send_signal(signal.SIGKILL)
        w.wait(timeout=5)
        self.assertEqual(self.keepers(), k)   # watchdog death never takes the keeper down
        self.start_watchdog()
        time.sleep(3)
        self.assertEqual(self.keepers(), k)   # restarted watchdog adopts the live keeper, no second start

    def supervise_once(self):
        """One live supervisor pass (its first pass is immediate), then stop the supervisor itself."""
        s = subprocess.Popen(["bash", CU, "--supervise-watchdog"], env=self.env,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            wait_for(self.watchdogs)
            time.sleep(2)   # let the watchdog's transient keeper-start subshell (same argv) exit before counting
            return self.watchdogs()
        finally:
            os.killpg(s.pid, signal.SIGKILL)
            s.wait(timeout=10)

    def test_supervisor_restarts_sigkilled_watchdog_exactly_once(self):
        w1 = self.supervise_once()
        self.assertEqual(len(w1), 1)
        k = wait_for(self.keepers)
        self.assertEqual(len(k), 1)
        os.kill(w1[0], signal.SIGKILL)                       # simulated watchdog crash
        self.assertTrue(wait_for(lambda: not self.watchdogs(), 5))
        w2 = self.supervise_once()
        self.assertEqual(len(w2), 1)
        self.assertNotEqual(w2, w1)
        time.sleep(3)
        self.assertEqual(len(self.watchdogs()), 1)
        self.assertEqual(self.keepers(), k)                   # recovery did not start a second keeper

    def test_supervisor_does_not_duplicate_live_watchdog(self):
        w1 = self.supervise_once()
        w2 = self.supervise_once()
        self.assertEqual(w1, w2)


if __name__ == "__main__":
    unittest.main()
