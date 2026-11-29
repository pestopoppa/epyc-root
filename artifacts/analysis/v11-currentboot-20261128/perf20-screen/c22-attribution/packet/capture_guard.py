"""Bound a single owned profiler/server process tree and its storage use."""
import os
from pathlib import Path
import shutil
import subprocess
import signal
import threading
import time


def proc_info(pid):
    path = Path("/proc") / str(pid)
    fields = (path / "stat").read_text().rsplit(")", 1)[1].split()
    return {"pid": pid, "state": fields[0], "start_ticks": int(fields[19]),
            "exe": os.readlink(path / "exe")}


def proc_children(pid):
    path = Path("/proc") / str(pid) / "task"
    result = set()
    for thread in path.iterdir():
        try:
            result.update(map(int, (thread / "children").read_text().split()))
        except FileNotFoundError:
            continue
    return result


class Custody:
    def __init__(self, process, expected_exe):
        self.process = process
        self.expected = str(Path(expected_exe).resolve())
        self.identities = {}
        self.lock = threading.RLock()
        self.wrapper = proc_info(process.pid)
        self.server = None
        self.termination = []
        self.closed = False
        self._capture(self.wrapper)

    def _capture(self, info):
        pid, start = info["pid"], info["start_ticks"]
        key = pid, start
        if key not in self.identities:
            descriptor = os.pidfd_open(pid)
            try:
                if proc_info(pid)["start_ticks"] != start:
                    raise ProcessLookupError(pid)
            except BaseException:
                os.close(descriptor)
                raise
            self.identities[key] = (info, descriptor)
        else:
            old, descriptor = self.identities[key]
            self.identities[key] = ({**old, **info}, descriptor)

    def _owned(self, pid, start):
        try:
            info = proc_info(pid)
        except (FileNotFoundError, ProcessLookupError):
            return
        if info["start_ticks"] == start and info["state"] != "Z":
            return info

    def _tree(self):
        with self.lock:
            result = []
            if self.closed:
                return result
            root = self._owned(self.wrapper["pid"], self.wrapper["start_ticks"])
            if root is None:
                return result
            stack, seen = [root["pid"]], set()
            while stack:
                pid = stack.pop()
                if pid in seen:
                    continue
                seen.add(pid)
                try:
                    info = proc_info(pid)
                    if info["state"] == "Z":
                        continue
                    self._capture(info)
                    result.append(info)
                    stack.extend(proc_children(pid))
                except (FileNotFoundError, ProcessLookupError):
                    continue
            return result

    def locate_server(self):
        with self.lock:
            matches = [info for info in self._tree() if info["exe"] == self.expected]
            if len(matches) > 1:
                raise ValueError("multiple exact server executables in owned process tree")
            if not matches:
                return None
            found = matches[0]
            if self.server and (found["pid"], found["start_ticks"]) != (
                self.server["pid"], self.server["start_ticks"],
            ):
                raise ValueError("verified server PID/start identity changed")
            self.server = found
            return found

    def observe(self):
        self._tree()

    def _signal(self, key, signum):
        if self.closed:
            return
        info, descriptor = self.identities[key]
        try:
            signal.pidfd_send_signal(descriptor, signum)
            self.termination.append({"pid": info["pid"], "start_ticks": info["start_ticks"], "signal": signum})
        except ProcessLookupError:
            pass

    def abort(self):
        """Interrupt a blocked API call by NACKing the exact owned server."""
        with self.lock:
            self._tree()
            if self.server:
                self._signal((self.server["pid"], self.server["start_ticks"]), signal.SIGTERM)
            else:
                for key in tuple(self.identities):
                    self._signal(key, signal.SIGTERM)

    def interrupt(self):
        # On a violated budget the trace is already invalid; stop both server and profiler flush.
        with self.lock:
            if self.closed:
                return
            self._tree()
            for key in self.live_identities():
                self._signal(key, signal.SIGTERM)
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            if not self.live_identities():
                return
            time.sleep(.05)
        with self.lock:
            for key in self.live_identities():
                self._signal(key, signal.SIGKILL)

    def retire(self, grace_seconds=20):
        # Let server shutdown finish and let the profiler parent flush naturally.
        self.abort()
        deadline = time.monotonic() + grace_seconds
        while time.monotonic() < deadline:
            self.process.poll()
            self._tree()
            if not self.live_identities() and self.process.returncode is not None:
                break
            time.sleep(.05)
        with self.lock:
            for key in self.live_identities():
                self._signal(key, signal.SIGKILL)
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass
        finally:
            for _ in range(100):
                if not self.live_identities():
                    break
                time.sleep(.05)
            with self.lock:
                left = self.live_identities()
                receipt = {"wrapper": self.wrapper, "server": self.server,
                           "captured": [info for info, _ in self.identities.values()],
                           "signals": self.termination, "left": left, "wrapper_rc": self.process.returncode}
                self.closed = True
                for _, descriptor in self.identities.values():
                    os.close(descriptor)
        return receipt

    def live_identities(self):
        with self.lock:
            return [key for key in self.identities if self._owned(*key) is not None]


def tree_bytes(paths):
    total = 0
    for root in paths:
        for path in root.rglob("*"):
            try:
                if path.is_file():
                    total += path.stat().st_size
            except FileNotFoundError:
                continue  # rotating profiler temp files can disappear between checks
    return total


class BudgetGuard:
    def __init__(self, output, paths, deadline, byte_cap, minimum_free, should_stop, abort, interval=.5,
                 monotonic=time.monotonic, size=None, free=None, observe=None):
        self.output, self.paths, self.deadline = output, paths, deadline
        self.byte_cap, self.minimum_free = byte_cap, minimum_free
        self.should_stop, self.abort, self.interval = should_stop, abort, interval
        self.monotonic = monotonic
        self.observe = observe
        self.size = size or (lambda: tree_bytes(paths))
        self.free = free or (lambda: shutil.disk_usage(output).free)
        self.done = threading.Event()
        self.violated = threading.Event()
        self.reason = None
        self.max_bytes = 0
        self.min_free = None
        self.thread = threading.Thread(target=self.run, daemon=True)

    def run(self):
        while not self.done.is_set():
            try:
                if self.observe:
                    self.observe()
                self.max_bytes = max(self.max_bytes, self.size())
                free = self.free()
                self.min_free = free if self.min_free is None else min(self.min_free, free)
                if self.should_stop():
                    self.reason = "booker STOP/deadline"
                elif self.monotonic() >= self.deadline:
                    self.reason = "visit deadline reached cleanup reserve"
                elif self.max_bytes > self.byte_cap:
                    self.reason = "trace aggregate cap during capture/prime"
                elif free < self.minimum_free:
                    self.reason = "disk emergency floor during capture/prime"
            except (OSError, ValueError) as error:
                self.reason = f"capture guard unavailable: {error}"
            if self.reason:
                self.violated.set()
                self.abort()
                return
            self.done.wait(self.interval)

    def check(self):
        if self.violated.is_set():
            raise TimeoutError(self.reason)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.done.set()
        self.thread.join(5)
        if self.thread.is_alive():
            raise RuntimeError("owned capture budget monitor did not retire")
        self.check()
