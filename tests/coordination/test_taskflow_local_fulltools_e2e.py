"""Opt-in normal dispatch against pinned stock OpenCode and Docker, with no inference.

Run with TASKFLOW_FULLTOOLS_E2E=1, a Docker-visible pytest --basetemp, and
the approved CPU affinity. The pytest directory retains the wire, ledger,
worker sessions, and patch receipts.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

pytestmark = pytest.mark.skipif(
    os.environ.get("TASKFLOW_FULLTOOLS_E2E") != "1",
    reason="requires the pinned stock OpenCode and Docker with a visible pytest --basetemp",
)

COMMAND = "python3 -m pytest -q tests/test_fixture.py"
CLAIM = 'TASKFLOW-RESULT {"claimed_done":true,"summary":"fixture candidate reported done","paths":["solution.py"]}'
TOOLS = {
    "edit", "execute", "glob", "grep", "question", "read", "shell", "skill",
    "subagent", "webfetch", "websearch", "write",
}
GREP = "git grep BASE_MARKER -- solution.py"
GRADE_GREP = "git grep test_actual_answer -- tests/test_fixture.py"
CODE = "return await tools.opencode.models({});"
REASONING = "SCRIPTED-PRIOR-REASONING"
LATE = "SCRIPTED-LATE-COMPLETION"


class ScriptedModel(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        assert self.path == "/v1/chat/completions"
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        role = self.headers.get("X-Taskflow-Role")
        self.server.requests.append({"role": role, "body": body})
        if role == "reviewer":
            # Deliberately overconfident. Trusted assertions must decide before this hook.
            content = json.dumps({"verdict": "done", "reason": "scripted false positive"})
            self.send_payload(json.dumps({"choices": [{"message": {"content": content},
                                                       "finish_reason": "stop"}]}).encode(), "application/json")
            return
        if not body.get("tools"):
            self.respond(body, {"content": "Scripted title"})
            return

        users = [message["content"] for message in body["messages"] if message["role"] == "user"]
        original = json.dumps(users[0])
        if "SMOKE-TIMEOUT" in original:
            self.wait_past_deadline(body)
            return
        case = "refusal" if "SMOKE-REFUSAL" in original else "correction"
        correction = self.server.initial_users.setdefault(case, original) != original or len(users) > 1
        calls = {
            call["id"]
            for message in body["messages"]
            for call in message.get("tool_calls", ())
        }
        if correction and "SMOKE-QUARANTINE" in original:
            step = sum(call.startswith("call-taskflow-quarantine-") for call in calls)
            if not step:
                self.call(body, "write", {"path": "/case/solution.py", "content": source(42)}, "quarantine-0")
            elif step == 1 and "OUTSIDE" in original:
                self.call(body, "write", {"path": "/case/unapproved.txt", "content": "private outside control\n"},
                          "quarantine-1")
            else:
                self.call(body, "shell", {"command": f"git grep -n -e BASE_MARKER -e cutoff-{step} -- solution.py"},
                          f"quarantine-{step}")
            return
        if (correction and "call-taskflow-corrected" in calls) or (not correction and "call-taskflow-first" in calls):
            self.respond(body, {"content": CLAIM, "reasoning_content": REASONING})
        elif correction:
            self.call(body, "write", {
                "path": "/case/solution.py",
                "content": source(42 if case == "correction" else 3),
            }, "corrected")
        elif "call-taskflow-grep" not in calls:
            self.call(body, "shell", {"command": GREP}, "grep")
        elif "call-taskflow-catalog" not in calls:
            self.call(body, "execute", {"code": CODE}, "catalog")
        else:
            self.call(body, "write", {"path": "/case/solution.py", "content": source(2)}, "first")

    def call(self, body, name, arguments, label):
        self.respond(body, {"reasoning_content": REASONING, "tool_calls": [{
            "id": f"call-taskflow-{label}", "index": 0, "type": "function",
            "function": {"name": name, "arguments": json.dumps(arguments)},
        }]}, "tool_calls")

    def respond(self, request, delta, finish="stop"):
        self.send_payload(self.frames(request, delta, finish), "text/event-stream")

    @staticmethod
    def frames(request, delta, finish):
        frames = []
        for part, ending in (({"role": "assistant", **delta}, None), ({}, finish)):
            frame = {
                "id": "chatcmpl-taskflow-control", "object": "chat.completion.chunk",
                "created": 1, "model": request["model"],
                "choices": [{"index": 0, "delta": part, "finish_reason": ending}],
            }
            if ending:
                frame["usage"] = {"prompt_tokens": 50, "completion_tokens": 4, "total_tokens": 54}
            frames.append(b"data: " + json.dumps(frame).encode() + b"\n\n")
        return b"".join(frames) + b"data: [DONE]\n\n"

    def send_payload(self, payload, content_type):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def wait_past_deadline(self, request):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        self.wfile.write(b": waiting for the dispatch deadline\n\n")
        self.wfile.flush()
        if self.server.release.wait(timeout=25):
            try:
                self.wfile.write(self.frames(request, {"content": LATE}, "stop"))
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                self.server.late_sent.set()


def source(value):
    return f"# BASE_MARKER\ndef answer():\n    return {value}\n"


def fixture_repo(repo):
    repo.mkdir()
    (repo / "tests").mkdir()
    (repo / ".gitignore").write_text("__pycache__/\n.pytest_cache/\n")
    (repo / "solution.py").write_text(source(0))
    (repo / "tests/test_fixture.py").write_text(
        "from solution import answer\n\ndef test_actual_answer():\n    assert answer() == 42\n"
    )

    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()

    git("init", "--quiet")
    git("add", ".gitignore", "solution.py", "tests/test_fixture.py")
    git("-c", "user.name=Fixture", "-c", "user.email=fixture@localhost", "commit", "-qm", "Original")
    base = git("rev-parse", "HEAD")
    git("update-ref", "refs/remotes/origin/main", base)
    return base


def packet(key):
    return {
        "key": key, "id": key, "handoff": "fixture.md", "repo": "epyc-root",
        "goal": f"{key}: change solution.py so the trusted fixture passes.",
        "inputs": ["solution.py"], "outputs": [], "forbidden": [], "refs": [],
        "kind": "code", "tier": "terra", "brief_mode": "off",
        "brief_state": "fresh", "brief_accepted": "auto",
        "done_when": COMMAND, "acceptance": COMMAND, "test_cmds": [COMMAND, GRADE_GREP],
        "budget": {"wall_s": 45, "turns": 12, "tokens": 2048, "ctx": 32768, "excerpt_chars": 4000},
    }


@pytest.fixture
def sandbox_dispatch(tmp_path, monkeypatch):
    from taskflow import dispatch

    root = tmp_path / "original"
    base = fixture_repo(root)
    monkeypatch.setenv("TASKFLOW_LANE_ROOT", str(tmp_path / "lanes"))
    monkeypatch.setitem(dispatch.schema.REPOS, "epyc-root", root)
    out = tmp_path / "dispatch"
    def run(tasks):
        with ThreadingHTTPServer(("127.0.0.1", 0), ScriptedModel) as endpoint:
            endpoint.requests = []
            endpoint.initial_users = {}
            endpoint.release = threading.Event()
            endpoint.late_sent = threading.Event()
            thread = threading.Thread(target=endpoint.serve_forever, daemon=True)
            thread.start()
            try:
                rows = dispatch.run(tasks, f"http://127.0.0.1:{endpoint.server_port}/v1", out,
                                    apply=False, use_reviewer=True, gnx_trigger=False)
            finally:
                endpoint.release.set()
                endpoint.shutdown()
                thread.join()
                (out / "scripted-wire.json").write_text(json.dumps(endpoint.requests, indent=2) + "\n")
            if any(task["id"] == "SMOKE-TIMEOUT" for task in tasks):
                assert endpoint.late_sent.wait(timeout=2)
        return rows, endpoint.requests

    return root, base, out, run


def test_local_fulltools_dispatch(sandbox_dispatch):
    root, base, out, run = sandbox_dispatch
    rows, requests = run([packet("SMOKE-CORRECTION"), packet("SMOKE-REFUSAL")])

    accepted, refused = rows
    assert (accepted["verdict"], accepted["reason"]) == ("verified", "mechanical"), rows
    assert (refused["verdict"], refused["reason"]) == ("rejected", "tests-fail"), rows
    assert [row["verdict"] for row in accepted["local_verification"]] == ["rejected", "verified"]
    assert [row["verdict"] for row in refused["local_verification"]] == ["rejected", "rejected"]
    for row in rows:
        assert row["steps"] == 6
        assert row["tokens"] == {"prompt": 300, "cached": 0, "uncached": 300, "output": 24}
    assert all(request["role"] != "reviewer" for request in requests)

    worker = [request["body"] for request in requests if request["body"].get("tools")]
    assert worker
    titles = [request["body"] for request in requests if not request["body"].get("tools")]
    assert titles and all(body["max_completion_tokens"] == 64 for body in titles)
    assert all({tool["function"]["name"] for tool in body["tools"]} == TOOLS for body in worker)
    assert all(body["chat_template_kwargs"] == {
        "enable_thinking": False, "preserve_thinking": True,
    } for body in worker)
    tool_results = [
        json.dumps(step["content"])
        for body in worker for step in body["messages"] if step["role"] == "tool"
    ]
    assert any("solution.py:# BASE_MARKER" in content for content in tool_results)
    assert any("taskflow-local" in content and "providers" in content for content in tool_results)
    assert any(step.get("reasoning_content") == REASONING
               for body in worker for step in body["messages"])
    continuations = [body for body in worker if any(
        step["role"] == "user" and "LOCAL ACCEPTANCE FEEDBACK" in json.dumps(step["content"])
        and "tests-fail" in json.dumps(step["content"]) for step in body["messages"]
    )]
    assert continuations
    assert all(sum(step["role"] == "user" for step in body["messages"]) == 2 for body in continuations)
    assert all(any(step.get("reasoning_content") == REASONING for step in body["messages"])
               for body in continuations)
    for case in ("t00", "t01"):
        initial, correction = (
            json.loads((out / case / attempt / "receipt.json").read_text())
            for attempt in ("worker", "correction")
        )
        assert initial["base_sha"] == base and correction["base_sha"] != base
        assert initial["session"] == correction["session"]
        assert initial["model_requests"] == 4 and correction["model_requests"] == 2
        assert correction["generated_ceiling"] < initial["generated_ceiling"]
        assert correction["wall_budget_s"] < initial["wall_budget_s"]
        assert "+    return 2" in (out / case / "worker.patch").read_text()
        assert "-    return 2" in (out / case / "correction/candidate.patch").read_text()
        for attempt in ("worker", "correction"):
            session = json.loads((out / case / attempt / "session.json").read_text())
            receipt = initial if attempt == "worker" else correction
            assert session["info"]["id"] == receipt["session"]
            assert session["messages"][-1]["type"] == "idle"
            container = json.loads((out / case / attempt / "sandbox/CONTAINER.json").read_text())
            settings = container["HostConfig"]
            assert settings["CpusetCpus"] in {"0-71", ",".join(map(str, range(72)))}
            assert settings["CpusetMems"] == "0-2"
            assert settings["NetworkMode"] == "none"
            assert not settings["Privileged"] and not settings["Devices"]

    assert (root / "solution.py").read_text() == source(0)
    assert subprocess.check_output(["git", "-C", str(root), "rev-parse", "origin/main"], text=True).strip() == base
    assert "+    return 42" in (out / "t00/diff.patch").read_text()
    assert "+    return 3" in (out / "t01/diff.patch").read_text()
    grading = [check for path in (out / "t00/correction-checks").rglob("checks.json")
               for check in json.loads(path.read_text())]
    assert any(check["cmd"] == GRADE_GREP and check["rc"] == 0 and "def test_actual_answer" in check["tail"]
               for check in grading)


def test_local_fulltools_timeout(sandbox_dispatch):
    root, _, out, run = sandbox_dispatch
    task = packet("SMOKE-TIMEOUT")
    task["budget"]["wall_s"] = 12
    task["preserve_thinking"] = False
    [row], requests = run([task])
    primary = [request["body"] for request in requests if request["body"].get("tools")]
    assert primary and all(body["chat_template_kwargs"] == {
        "enable_thinking": False, "preserve_thinking": False,
    } for body in primary)
    assert not any(request["role"] == "reviewer" for request in requests)
    assert row["verdict"] == "rejected" and row["reason"] == "worker-stopped"
    result = json.loads((out / "t00/worker/receipt.json").read_text())
    assert result["timed_out"] is True and result["status"] == "interrupted"
    assert "response" in result["interrupt"]
    assert result["pending_output"] == 0
    assert result["generation_unknown"] == 1 and result["output_charged"] == result["request_cap"]
    wire = (out / "t00/worker/wire/requests.jsonl").read_text().splitlines()
    assert any(not record["generation_complete"] and record["transport_error"]
               for record in map(json.loads, wire))
    session = json.loads((out / "t00/worker/session.json").read_text())
    assert session["info"]["id"] == result["session"]
    assert session["messages"][-1]["type"] == "idle"
    assert LATE not in json.dumps(session)
    assert (root / "solution.py").read_text() == source(0)
    assert not (out / "t00/diff.patch").exists()
    assert result["quarantine"]["state"] == "empty"


@pytest.mark.parametrize("outside", [False, True])
def test_local_fulltools_cutoff_quarantines_only_scoped_correction(sandbox_dispatch, tmp_path, outside):
    from taskflow.harness.opencode_derived import workspace

    root, base, out, run = sandbox_dispatch
    key = "SMOKE-QUARANTINE-OUTSIDE" if outside else "SMOKE-QUARANTINE"
    task = packet(key)
    task["budget"]["turns"] = 16
    [row], requests = run([task])
    correction_dir = out / "t00/correction"
    receipt = json.loads((correction_dir / "receipt.json").read_text())
    assert (row["verdict"], row["reason"]) == ("rejected", "worker-stopped")
    assert row["correction"] == "dispatched" and "applied" not in row
    assert receipt["resumed"] and receipt["status"] in {"worker_error", "interrupted"}
    assert receipt["model_requests"] == receipt["turn_limit"] == 12
    resumed_requests = [request for request in requests if request["body"].get("tools") and any(
        "LOCAL ACCEPTANCE FEEDBACK" in json.dumps(message.get("content"))
        for message in request["body"]["messages"] if message["role"] == "user"
    )]
    assert len(resumed_requests) == 12
    assert receipt["quarantine"]["budget_exhausted"] is True
    assert not (correction_dir / "candidate.patch").exists() and not (correction_dir / "checkpoint.json").exists()
    assert not (out / "t00/correction-checks").exists()
    assert not any(request["role"] == "reviewer" for request in requests)
    lane = Path(row["lane_kept"])
    assert workspace.git(lane, "rev-parse", "HEAD").decode().strip() == receipt["base_sha"] != base
    assert not workspace.git(lane, "status", "--porcelain")
    assert (root / "solution.py").read_text() == source(0)
    assert (lane / "solution.py").read_text() == source(2)
    assert not (lane / "unapproved.txt").exists()

    file = correction_dir / "quarantine/partial.patch"
    if outside:
        session = json.loads((correction_dir / "session.json").read_text())
        assert any(tool.get("state", {}).get("input", {}).get("path") == "/case/unapproved.txt"
                   and tool["state"].get("status") == "completed"
                   for message in session["messages"] for tool in message.get("content", [])
                   if tool.get("type") == "tool")
        assert receipt["quarantine"]["state"] == "refused"
        assert receipt["quarantine"]["reason"] == "scope-or-file-type"
        assert not file.exists()
        return

    assert receipt["quarantine"]["state"] == "retained"
    assert receipt["quarantine"]["base_sha"] == receipt["base_sha"]
    assert file.stat().st_mode & 0o777 == 0o600 and file.parent.stat().st_mode & 0o777 == 0o700
    patch = file.read_bytes()
    assert receipt["quarantine"]["sha256"] == hashlib.sha256(patch).hexdigest()
    assert receipt["quarantine"]["bytes"] == len(patch) and receipt["quarantine"]["path_count"] == 1
    tracked = [os.fsdecode(name) for name in workspace.git(lane, "ls-files", "-z").split(b"\0") if name]
    staged = {"baseline": {name: workspace.metadata(lane / name) for name in tracked}, "external": {}}
    staged_hash = hashlib.sha256(json.dumps(staged, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    assert receipt["quarantine"]["staged_input_sha256"] == staged_hash
    replay = tmp_path / "replay"
    workspace.git(tmp_path, "clone", "--quiet", "--no-hardlinks", str(lane), str(replay))
    assert workspace.git(replay, "rev-parse", "HEAD").decode().strip() == receipt["base_sha"]
    workspace.git(replay, "apply", "--binary", "-", input=patch)
    assert workspace.git(replay, "diff", "--name-only").decode().strip() == "solution.py"
    assert (replay / "solution.py").read_text() == source(42)
