"""Qualify stock resume and tools for both frozen inputs without model compute."""
import gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import threading

from job import (HERE, SAMPLING, TESTS, app_scaffold, drive, final_answer, json_read, json_write,
                 read_cases, setup_case, setup_sandbox, transport)

OUT = HERE / "offline-worker-qualification"
TOOLS = {"edit", "glob", "grep", "question", "read", "shell", "skill", "subagent",
         "webfetch", "websearch", "write", "execute"}

class Stub(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        prompt = self.server.prompt
        messages = payload["messages"]
        self.server.traffic.append(payload)
        last_user = [idx for idx, item in enumerate(messages) if item["role"] == "user"
                     and item.get("content") == prompt]
        current = messages[last_user[-1]+1:] if last_user else []
        if not current and last_user and self.server.case == "w66-repair":
            body = {"tool_calls": [{"id": "call_offline_fixture_read", "index": 0, "type": "function",
                    "function": {"name": "read", "arguments": json.dumps({
                        "path": "/case/scripts/kernel_rnd/autokernel/loop/test_runtime_keep_source_continuity.py",
                        "limit": 2})}}]}
            end = "tool_calls"
        else:
            body, end = {"content": "Offline wire control only."}, "stop"
        events = []
        for delta, finish in (({"role": "assistant", **body}, None), ({}, end)):
            frame = {"id": "chatcmpl_diagnostic", "object": "chat.completion.chunk", "created": 1,
                     "model": payload["model"], "choices": [{"index": 0, "delta": delta,
                                                             "finish_reason": finish}]}
            if finish:
                frame["usage"] = {"prompt_tokens": 500, "completion_tokens": 4, "total_tokens": 504}
            events.append(b"data: " + json.dumps(frame).encode() + b"\n\n")
        data = b"".join(events) + b"data: [DONE]\n\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def qualify(name, case, upstream, preserve):
    staged = HERE / "frozen" / name
    out = OUT / f"{name}-{int(preserve)}"
    out.mkdir()
    prompt = (staged / "prompt.md").read_text()
    upstream.prompt = prompt
    upstream.case = name
    upstream.traffic = []
    limits = transport.Limits(wall_s=45, output_cap=8192, cumulative_output=16000)
    with transport.proxy(upstream.server_port, out / "wire", limits=limits, backend="gpu", slot=0,
                         task=name, label="offline", thinking=False, sampling=SAMPLING) as proxy:
        proxy.preserve_resume = preserve
        box = setup_case(out, proxy, staged, json_read(staged / "tree.json"), cpus="85")
        with box.running():
            old = box.export(case["session"])
            _, result, _ = drive.run(box, limits, proxy.rows, prompt, session=case["session"])
            content, idle = final_answer(old, result, prompt)
            assert content.strip() == "Offline wire control only." and idle == "succeeded"
            if name == "w66-repair" and not preserve:
                test = box.command(TESTS, text=True, capture_output=True, timeout=20)
                (out / "worker-tests.log").write_text(test.stdout + test.stderr)
                assert test.returncode == 0, test.stdout
        retired = subprocess.run(["docker", "inspect", box.container], capture_output=True, text=True, timeout=10)
        assert retired.returncode == 1 and "no such object" in retired.stderr.lower()
        assert not limits.pending
    first = upstream.traffic[0]
    assert first["messages"][-1]["content"] == prompt
    assert len(first["messages"]) > 10
    assert {tool["function"]["name"] for tool in first["tools"]} == TOOLS
    if name == "w66-repair":
        assert len(upstream.traffic) == 2
        result = upstream.traffic[1]["messages"][-1]
        assert result["role"] == "tool" and "test_runtime_keep_source_continuity.py" in str(result["content"])
    else:
        assert len(upstream.traffic) == 1
    first.get("chat_template_kwargs", {}).pop("preserve_thinking", None)
    first.get("chat_template_kwargs", {}).pop("preserve_reasoning", None)
    return first


def main():
    OUT.mkdir()
    cases = read_cases()
    setup_sandbox(app_scaffold(OUT))
    with ThreadingHTTPServer(("127.0.0.1", 0), Stub) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            rows = {}
            for case, item in cases.items():
                off = qualify(case, item, server, False)
                on = qualify(case, item, server, True)
                assert off == on, f"First request differs except preservation: {case}"
                rows[case] = {"first_request_identity_except_preservation": True,
                              "restored_input_messages": len(off["messages"]),
                              "tools": sorted(TOOLS), "owned_container_removed": True}
        finally:
            server.shutdown()
    json_write(OUT / "RESULT.json", rows)


if __name__ == "__main__":
    main()
