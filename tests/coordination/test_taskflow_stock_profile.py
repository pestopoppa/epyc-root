import json
import sys
import threading
from contextlib import contextmanager
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "coordination"))

from taskflow.harness.opencode_derived import adapter, workspace
from taskflow.harness.opencode_derived.transport import DEFAULT_MODEL, Limits, proxy


@contextmanager
def model_endpoint(received):
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            received.append((self.path, payload))
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"choices":[{"finish_reason":"stop"}],"usage":{"completion_tokens":1}}')

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        worker = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05})
        worker.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            worker.join()


def completion(port, payload):
    connection = HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        connection.request("POST", "/v1/chat/completions", json.dumps(payload))
        response = connection.getresponse()
        response.read()
        return response.status
    finally:
        connection.close()


@pytest.mark.parametrize(("thinking", "preserve"), [(False, True), (False, False), (True, True), (True, False)])
def test_stock_proxy_controls_native_thinking_without_rewriting_tools(tmp_path, thinking, preserve):
    received = []
    limits = Limits(wall_s=10, output_cap=8, cumulative_output=30, turns=1)
    model = DEFAULT_MODEL
    base = {"model": model.id, "messages": [], "id_slot": 44, "max_output_tokens": 999,
            "chat_template_kwargs": {"enable_thinking": not thinking, "preserve_thinking": not preserve,
                                     "preserve_reasoning": True, "reasoning_effort": "xhigh"}}
    tools = [{"type": "function", "function": {"name": name}} for name in ("execute", "task", "question", "webfetch")]
    with (
        model_endpoint(received) as upstream,
        proxy(upstream, tmp_path, limits=limits, backend="local", slot=None, task="row", label="worker",
                   model=model, thinking=thinking, preserve_resume=preserve) as transport,
    ):
        assert completion(transport.server_port, dict(base, tools=tools)) == 200
        assert completion(transport.server_port, dict(base, model=model.title_id)) == 200
        assert completion(transport.server_port, dict(base, tools=tools)) == 429
    assert [path for path, _ in received] == ["/v1/chat/completions"] * 2
    primary, title = (body for _, body in received)
    assert primary["tools"] == tools
    assert primary["chat_template_kwargs"] == {"enable_thinking": thinking, "preserve_thinking": preserve}
    assert title["chat_template_kwargs"] == {"enable_thinking": False, "preserve_thinking": False}
    assert title["model"] == primary["model"] == model.id
    assert "id_slot" not in primary
    assert primary["max_completion_tokens"] == 8
    assert limits.primary_requests == 1 and limits.exhausted


@pytest.mark.parametrize("url", [
    "https://127.0.0.1:8100/v1", "http://127.0.0.2:8100/v1", "http://127.0.0.1.example.test:8100/v1",
    "http://user@localhost:8100/v1", "http://127.0.0.1:8100/admin", "http://127.0.0.1:8100/v1?foo=bar",
])
def test_stock_adapter_refuses_nonlocal_or_unapproved_endpoint(url):
    with pytest.raises(ValueError, match="loopback"):
        adapter.endpoint_port(url)


def test_private_checkout_projects_only_validated_candidate(tmp_path):
    lane = tmp_path / "lane"
    lane.mkdir()
    workspace.git(lane, "init", "-q")
    (lane / "source.txt").write_text("before\n")
    (lane / "credentials.txt").write_text("untracked workspace data\n")
    workspace.git(lane, "add", "source.txt")
    workspace.git(lane, "commit", "-qm", "Trusted baseline")
    root = tmp_path / "sandbox"
    work = root / "work"
    work.mkdir(parents=True)
    box = SimpleNamespace(root=root, workspace=work, refs=None)
    baseline, external = workspace.stage(lane, box, {})
    assert "source.txt" in baseline
    assert not (work / "credentials.txt").exists()
    assert not (work / ".git/objects/info/alternates").exists()
    (work / "source.txt").write_text("after\n")
    escaping = work / "escape"
    escaping.symlink_to(lane / "credentials.txt")
    with pytest.raises(ValueError, match="changed symlink"):
        workspace.changed_files(work, baseline, external)
    escaping.unlink()
    changes = workspace.changed_files(work, baseline, external)
    artifact = tmp_path / "patch"
    workspace.publish(lane, work, baseline, changes, artifact)
    assert (lane / "source.txt").read_text() == "after\n"
    assert b"credentials" not in artifact.read_bytes()
    assert not workspace.git(lane, "diff", "--cached")


@pytest.mark.parametrize("case", ["candidate-tamper", "base-tamper", "symlink", "unconfirmed-teardown", "worker-error"])
def test_stock_hard_stop_quarantine_never_trusts_modified_evidence(tmp_path, monkeypatch, capsys, case):
    lane = tmp_path / "lane"
    lane.mkdir()
    workspace.git(lane, "init", "-q")
    (lane / "source.txt").write_text("original input\n")
    workspace.git(lane, "add", "source.txt")
    workspace.git(lane, "commit", "-qm", "Trusted baseline")
    base = workspace.git(lane, "rev-parse", "HEAD")
    run_dir = tmp_path / "worker"
    monkeypatch.setattr(adapter, "RAID_TMP", tmp_path)

    class Box:
        def __init__(self, root):
            self.root = root
            self.workspace = root / "work"
            self.workspace.mkdir()
            self.config_path = root / "config.json"
            self.config_path.write_text("{}")
            self.assets = SimpleNamespace(image="fixture", executable_sha256="fake")

        @contextmanager
        def running(self, *, limits):
            yield
            if case == "unconfirmed-teardown":
                raise RuntimeError("unconfirmed private test container teardown")

        def new_session(self):
            return "fixture"

    @contextmanager
    def proxy_stub(*args, **kwargs):
        yield SimpleNamespace(server_port=1, rows=[])

    def drive(box, limits, *_args, **_kwargs):
        (box.workspace / "source.txt").write_text("partial private candidate\n")
        if case == "base-tamper":
            workspace.git(lane, "commit", "-qm", "Changed checkout underneath dispatch", "--allow-empty")
        if case == "symlink":
            (box.workspace / "escape").symlink_to(lane / "source.txt")
        if case == "worker-error":
            raise RuntimeError("private worker failure details")
        _, cap = limits.reserve(1)
        limits.finish(cap, 1)
        with pytest.raises(RuntimeError, match="turn"):
            limits.reserve(1)
        return "fixture", {"messages": []}, []

    original_changes = workspace.changed_files

    def changed_files(work, *args):
        changed = original_changes(work, *args)
        if case == "candidate-tamper":
            (work / "source.txt").write_text("bytes changed after scan\n")
        return changed

    monkeypatch.setattr(adapter, "_box", lambda root, **kwargs: Box(root))
    monkeypatch.setattr(adapter, "proxy", proxy_stub)
    monkeypatch.setattr(adapter.drive, "run", drive)
    monkeypatch.setattr(workspace, "changed_files", changed_files)
    task = {"id": "QUARANTINE-TEST", "handoff": "fixture.md", "goal": "Update source.txt", "repo": "epyc-root",
            "inputs": ["source.txt"], "outputs": [], "forbidden": [],
            "budget": {"wall_s": 20, "turns": 1, "tokens": 1024}}
    result = adapter.spawn(task, lane, run_dir, "http://127.0.0.1:1/v1")
    receipt = json.loads((run_dir / "receipt.json").read_text())
    assert result["hard_stop"] and result["rc"] == 1
    assert receipt["base_sha"].encode() == base.strip()
    assert (lane / "source.txt").read_text() == "original input\n"
    assert not workspace.git(lane, "status", "--porcelain")
    assert not (run_dir / "candidate.patch").exists() and not (run_dir / "checkpoint.json").exists()
    quarantined = run_dir / adapter.QUARANTINE_PATCH
    if case == "worker-error":
        assert receipt["status"] == "harness_or_environment_error"
        assert receipt["quarantine"]["state"] == "retained" and quarantined.is_file()
        assert receipt["quarantine"]["terminal_error_type"] == "RuntimeError"
    else:
        assert not quarantined.exists()
        assert receipt["quarantine"]["state"] in {"refused", "capture-error"}
    if case == "base-tamper":
        assert receipt["quarantine"]["reason"] == "base-changed"
    if case == "unconfirmed-teardown":
        assert receipt["quarantine"]["reason"] == "sandbox-not-confirmed-stopped"
    assert capsys.readouterr().out == ""


def test_stock_export_keeps_usage_tools_and_final_text(tmp_path):
    from taskflow.harness.local_llm import parse_events

    path = tmp_path / "events"
    adapter._events({"messages": [{"type": "user", "content": [{"type": "text", "text": "user text"}]},
                                  {"type": "assistant", "tokens": {"input": 20, "output": 8},
                                   "content": [{"type": "tool", "name": "bash"},
                                               {"type": "text", "text": 'TASKFLOW-RESULT {"claimed_done": true}'}]}]}, path)
    events = parse_events(path)
    assert events["usage"]["input"] == 20
    assert events["tools"] == ["bash"]
    assert events["result"] == {"claimed_done": True}
    assert "user text" not in events["text_tail"]


def test_stock_proxy_refuses_host_media_and_preserves_explicit_sampling(tmp_path):
    received = []
    limits = Limits(wall_s=10, output_cap=8, cumulative_output=30)
    with (
        model_endpoint(received) as upstream,
        proxy(upstream, tmp_path, limits=limits, backend="local", slot=None, task="row", label="worker",
                   thinking=False, sampling={"temperature": 0.6, "top_p": 0.95}) as transport,
    ):
        def media(url):
            return {"model": DEFAULT_MODEL.id, "messages": [{"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": url}},
            ]}]}
        assert completion(transport.server_port, media("http://127.0.0.1/example")) == 400
        assert completion(transport.server_port, media("file:///example")) == 400
        assert completion(transport.server_port, media("data:image/png;base64,QQ==")) == 200
    assert len(received) == 1
    _, request = received[0]
    assert (request["temperature"], request["top_p"]) == (0.6, 0.95)
    assert request["messages"][0]["content"][0]["image_url"]["url"] == "data:image/png;base64,QQ=="


def test_stock_checkpoint_rejects_altered_prior_export(tmp_path):
    from taskflow.harness.opencode_derived import continuation

    lane = tmp_path / "lane"
    lane.mkdir()
    workspace.git(lane, "init", "-q")
    workspace.git(lane, "commit", "-qm", "base", "--allow-empty")
    base = workspace.git(lane, "rev-parse", "HEAD").decode().strip()
    run_dir = tmp_path / "correction"
    prior = tmp_path / "worker"
    prior.mkdir()
    session = tmp_path / "original" / continuation.DATABASE
    session.mkdir(parents=True)
    (session / "opencode.db").write_bytes(b"private fixture bytes")
    first = {"base_sha": base, "status": "completed", "session": "stock-session", "candidate_state": {},
             "database_sha256": continuation.capture(tmp_path / "original", prior)}
    (prior / "receipt.json").write_text(json.dumps(first))
    (prior / "session.json").write_text('{"messages":[]}')
    (prior / "prompt.md").write_text("original prompt")
    (prior / "checkpoint.json").write_text(json.dumps(continuation.seal(prior)))
    box = SimpleNamespace(session=tmp_path / "restored")
    assert continuation.restore(prior, run_dir, box, first, lane)[0] == "stock-session"
    (prior / "session.json").write_text('{"messages":[] }')
    with pytest.raises(ValueError, match="changed after the first attempt"):
        continuation.restore(prior, run_dir, box, first, lane)
