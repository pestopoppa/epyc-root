"""Meter the unchanged OpenCode tool wire against one owned inference slot."""
import gzip
import http.client
import json
import re
import select
import socket
import threading
import time
from contextlib import closing, contextmanager
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from weakref import WeakValueDictionary

REASONING_MODE = ("preserve_reasoning", "preserve_thinking")
PATH = "/v1/chat/completions"
@dataclass(frozen=True)
class Model:
    id: str
    name: str

    def __post_init__(self):
        if not isinstance(self.id, str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}", self.id) is None:
            raise ValueError("local model ID must be one explicit provider alias")
        if not isinstance(self.name, str) or not self.name.strip() or not self.name.isprintable():
            raise ValueError("local model name must be printable")

    @property
    def title_id(self):
        return f"{self.id}-title"


DEFAULT_MODEL = Model("q35-a3b", "Qwen3.6-35B-A3B-MTP")
MODEL_ID = DEFAULT_MODEL.id
TITLE_MODEL_ID = DEFAULT_MODEL.title_id
TITLE_OUTPUT_CAP = 64
TITLE_SAMPLING = {"temperature": 0.0, "top_k": 1, "top_p": 1.0, "min_p": 0.0,
                  "presence_penalty": 0.0, "repeat_penalty": 1.0}
OUT_KEYS = ("n_predict", "max_tokens", "max_completion_tokens", "maxOutputTokens")
SAMPLING_KEYS = {"seed", "temperature", "top_p", "top_k", "min_p", "repeat_penalty", "presence_penalty", "frequency_penalty"}


def require_reasoning_effort(effort, *, backend, model, thinking):
    if (not isinstance(effort, str) or effort not in ("xhigh", "medium", "low")
            or backend != "gpu" or model.id != "qwen38-27b-dflash2" or thinking is not True):
        raise ValueError("reasoning_effort requires xhigh, medium or low on thinking-on GPU 27B")


def require_disabled_shared_cache(argv):
    values = [argv[i + 1] if i + 1 < len(argv) else None
              for i, arg in enumerate(argv) if arg in (b"--cache-ram", b"-cram")]
    if values != [b"0"]:
        raise ValueError("this C22 serving route requires explicit --cache-ram 0")


class SlotGate:
    """Serialize requests before a busy pinned slot can be touched by C22."""
    def __init__(self):
        self.changed = threading.Condition()
        self.busy = False

    def acquire(self, server, client):
        with self.changed:
            while True:
                remaining = server.limits.seconds_left()
                if server.closed:
                    raise RuntimeError("case cancelled while waiting for the owned slot")
                if remaining <= 0:
                    raise RuntimeError("approved wall deadline expired waiting for the owned slot")
                try:
                    if select.select([client], [], [], 0)[0] and not client.recv(1, socket.MSG_PEEK | socket.MSG_DONTWAIT):
                        raise RuntimeError("client disconnected while waiting for the owned slot")
                except OSError as error:
                    raise RuntimeError("client disconnected while waiting for the owned slot") from error
                if not self.busy:
                    self.busy = True
                    return
                self.changed.wait(min(remaining, 0.1))

    def release(self):
        with self.changed:
            self.busy = False
            self.changed.notify_all()

    def wake(self):
        with self.changed:
            self.changed.notify_all()


GATES = WeakValueDictionary()
GATES_LOCK = threading.Lock()


class Limits:
    """Reserve output bounds for primary, side and subagent requests."""
    def __init__(self, *, wall_s, output_cap, cumulative_output, turns=None):
        if wall_s <= 0 or output_cap <= 0 or cumulative_output <= 0:
            raise ValueError("invalid approved wall or token bounds")
        self.started = time.monotonic()
        self.deadline = self.started + wall_s
        self.wall_s = wall_s
        self.output_cap = output_cap
        self.ceiling = cumulative_output
        self.charged = self.observed = self.unknown = self.pending = self.seq = 0
        self.lock = threading.Lock()
        self.turns = turns
        self.primary_requests = 0
        self.exhausted = False

    def seconds_left(self):
        return max(0, self.deadline - time.monotonic())

    def reserve(self, requested, *, is_title=False):
        with self.lock:
            remaining = self.ceiling - self.charged - self.pending
            cap = min(requested, self.output_cap, remaining)
            if self.seconds_left() <= 0 or cap < 1 or (
                    not is_title and self.turns is not None and self.primary_requests >= self.turns):
                self.exhausted = True
                raise RuntimeError("request wall, turn or cumulative generated-token bound exhausted")
            self.primary_requests += not is_title
            self.pending += cap
            self.seq += 1
            return self.seq, cap

    def finish(self, cap, generated):
        with self.lock:
            self.pending -= cap
            if generated is None:
                self.unknown += 1
                self.charged += cap
            else:
                self.observed += generated
                self.charged += generated
                if generated > cap:
                    self.exhausted = True


class EventMeter:
    def __init__(self):
        self.timings = {}
        self.usage = {}
        self.error = None
        self.outcome = None
        self.first_token = self.delivered = None
        self.reasoning_chars = self.tool_calls = 0

    def read(self, value, elapsed):
        if value.get("timings"):
            self.timings = value["timings"]
        if value.get("usage"):
            self.usage = value["usage"]
        if value.get("error"):
            self.error = value["error"]
        for choice in value.get("choices", []):
            delta = choice.get("delta") or choice.get("message") or {}
            reasoning = delta.get("reasoning_content") or delta.get("reasoning") or ""
            self.reasoning_chars += len(reasoning)
            calls = delta.get("tool_calls") or []
            self.tool_calls += sum(bool(c.get("function", {}).get("name")) for c in calls)
            if elapsed is not None and self.first_token is None and (reasoning or delta.get("content") or calls):
                self.first_token = elapsed
            self.outcome = choice.get("finish_reason") or self.outcome


def require_inline_media(messages):
    """Keep the native server from dereferencing URLs outside the case sandbox."""
    for message in messages:
        if not isinstance(message, dict):
            raise TypeError("invalid chat message")
        content = message.get("content")
        if not isinstance(content, list):
            continue
        for part in content:
            kind = part.get("type") if isinstance(part, dict) else None
            if kind == "text":
                continue
            if kind == "image_url":
                image = part.get("image_url")
                url = image.get("url") if isinstance(image, dict) else None
                if isinstance(url, str) and re.fullmatch(r"data:image/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=]+", url):
                    continue
            if kind in ("input_audio", "input_video"):
                media = part.get(kind)
                data = media.get("data") if isinstance(media, dict) else None
                if isinstance(data, str) and re.fullmatch(r"[A-Za-z0-9+/=]+", data):
                    continue
            raise ValueError("chat media requires inline data; remote and filesystem media are blocked")


def close_channels(channels):
    for channel in channels:
        try:
            channel.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *_):
        pass

    def send_error(self, code, message=None, explain=None):
        if code in (400, 404, 429):
            limits = self.server.limits
            with limits.lock:
                record = {"task": self.server.task, "label": self.server.label, "backend": self.server.backend,
                          "slot": self.server.slot, "http_status": code, "reason": message, "at": time.time(),
                          "wall_remaining_s": limits.seconds_left(), "generated_ceiling": limits.ceiling,
                          "charged": limits.charged, "reserved": limits.pending,
                          "queue_wait_s": getattr(self, "queue_wait_s", None)}
            with self.server.write_lock, (self.server.output / "adapter-rejections.jsonl").open("a") as saved:
                saved.write(json.dumps(record) + "\n")
        super().send_error(code, message, explain)

    def prepare(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not 0 < length < 32 * 1024 * 1024:
            raise ValueError("missing body or body exceeds 32 MiB")
        payload = json.loads(self.rfile.read(length))
        if not isinstance(payload, dict) or not isinstance(payload.get("messages"), list):
            raise TypeError("expected a chat-completion request")
        require_inline_media(payload["messages"])
        requested_model = payload.get("model")
        model = self.server.model
        if requested_model not in (model.id, model.title_id):
            raise ValueError("request used an unconfigured local model")
        is_title = requested_model == model.title_id
        if is_title and payload.get("tools"):
            raise ValueError("the OpenCode title route cannot carry worker tools")
        requested = [int(payload[field]) for field in OUT_KEYS
                     if payload.get(field) is not None]
        original_max = min(requested) if requested else None
        if any(payload.get(field) not in (None, 1) for field in ("n_cmpl", "n", "n_parallel")):
            raise ValueError("each case request gets one completion in one owned slot")
        # Keep prompts, requested tools, args and stock side-call behavior intact.
        kwargs = dict(payload.get("chat_template_kwargs") or {})
        thinking = self.server.thinking and not is_title
        kwargs.update(enable_thinking=thinking)
        for key in REASONING_MODE:
            kwargs.pop(key, None)
        kwargs.pop("reasoning_effort", None)
        if is_title or self.server.preserve_resume is not None:
            kwargs["preserve_thinking"] = False if is_title else self.server.preserve_resume
        if thinking and self.server.reasoning_effort is not None:
            kwargs["reasoning_effort"] = self.server.reasoning_effort
        payload.pop("id_slot", None)
        if self.server.slot is not None:
            payload["id_slot"] = self.server.slot
        payload.update(chat_template_kwargs=kwargs, timings_per_token=True)
        payload.update(self.server.sampling)
        payload["model"] = model.id
        if is_title:
            payload.update(TITLE_SAMPLING)
        if payload.get("stream"):
            value = dict(payload.get("stream_options") or {})
            value["include_usage"] = True
            payload["stream_options"] = value
        requested = original_max if original_max is not None else self.server.limits.output_cap
        requested = min(requested, TITLE_OUTPUT_CAP) if is_title else requested
        for key in OUT_KEYS:
            payload.pop(key, None)
        for key in ("n_cmpl", "n", "n_parallel"):
            payload.pop(key, None)
        return requested, original_max, payload, requested_model, is_title

    def do_POST(self):
        arrived = time.monotonic()
        if self.path != PATH:
            self.send_error(404)
            return
        try:
            prepared = self.prepare()
        except (TypeError, ValueError) as error:
            self.send_error(400, str(error))
            return
        queued_at = time.monotonic()
        try:
            self.server.gate.acquire(self.server, self.connection)
        except RuntimeError as error:
            self.queue_wait_s = round(time.monotonic() - queued_at, 4)
            try:
                self.send_error(429, str(error))
            except OSError:
                pass
            return
        try:
            self.queue_wait_s = round(time.monotonic() - queued_at, 4)
            self.forward(arrived, *prepared)
        finally:
            self.server.gate.release()

    def forward(self, arrived, requested, original_max, payload, requested_model, is_title):
        try:
            seq, cap = self.server.limits.reserve(requested, is_title=is_title)
        except RuntimeError as error:
            self.send_error(429, str(error))
            return
        payload["max_completion_tokens"] = cap
        started = time.time()
        tzero = time.monotonic()
        meter = EventMeter()
        headers_sent = False
        status = error = first_body = watchdog = channels = None
        forwarded_at = None
        body_ref = f"{self.server.label}-{seq:04d}.json.gz"
        body = json.dumps(payload, ensure_ascii=False).encode()
        try:
            with gzip.open(self.server.output / body_ref, "wb") as archive:
                archive.write(body)
            with closing(http.client.HTTPConnection("127.0.0.1", self.server.upstream, timeout=self.server.limits.seconds_left())) as conn:
                conn.connect()
                channels = (conn.sock, self.connection)
                with self.server.connection_lock:
                    self.server.connections.add(channels)
                    if self.server.closed:
                        close_channels(channels)
                watchdog = threading.Timer(self.server.limits.seconds_left(), close_channels, args=(channels,))
                watchdog.daemon = True
                watchdog.start()
                tzero = time.monotonic()
                forwarded_at = time.time()
                conn.request("POST", PATH, body, {"Content-Type": "application/json",
                                                  "X-Taskflow-Role": "worker"})
                response = conn.getresponse()
                status = response.status
                mime = response.getheader("Content-Type", "application/json")
                self.send_response(status)
                self.send_header("Content-Type", mime)
                self.end_headers()
                headers_sent = True
                buffered = b""
                streaming = "text/event-stream" in mime
                while data := response.read1(65536):
                    elapsed = time.monotonic() - tzero
                    if first_body is None:
                        first_body = elapsed
                    buffered += data
                    if streaming:
                        *lines, buffered = buffered.split(b"\n")
                        for line in lines:
                            if line.startswith(b"data: {"):
                                meter.read(json.loads(line[6:]), elapsed)
                    self.wfile.write(data)
                    self.wfile.flush()
                    if meter.first_token is not None and meter.delivered is None:
                        meter.delivered = time.monotonic() - tzero
                if not streaming and buffered:
                    try:
                        meter.read(json.loads(buffered), None)
                    except ValueError:
                        pass
        except (OSError, http.client.HTTPException, ValueError) as exc:
            error = f"{type(exc).__name__}: {exc}"
            if not headers_sent:
                try:
                    self.send_error(502, "model transport failed")
                except OSError:
                    pass
        finally:
            if watchdog:
                watchdog.cancel()
            if channels:
                with self.server.connection_lock:
                    self.server.connections.discard(channels)
            if self.server.limits.seconds_left() <= 0 and meter.outcome is None:
                error = error or "approved wall deadline reached"
            timing, usage = meter.timings, meter.usage
            client_ttft = meter.delivered + tzero - arrived if meter.delivered is not None else None
            # Native predicted_n includes reasoning where C22 emits no separate count.
            generated = timing.get("predicted_n", usage.get("completion_tokens"))
            if type(generated) is not int or generated < 0:
                generated = None
            if generated is None and status is not None and 400 <= status < 500:
                generated = 0
            completed = error is None and (meter.outcome is not None or usage.get("completion_tokens") is not None
                                           or (status is not None and 400 <= status < 500))
            self.server.limits.finish(cap, generated if completed else (None if forwarded_at is not None else 0))
            total = lambda value: round(value, 4) if value is not None else None
            template = payload["chat_template_kwargs"]
            digest = {"tools": len(payload.get("tools") or []), "thinking": template["enable_thinking"],
                      "preserve_thinking": template.get("preserve_thinking", False), "cap_agent": cap,
                      "sdk_model": requested_model, "role": "title" if is_title else None,
                      "upstream_requested_cap": original_max}
            row = {"task": self.server.task, "label": self.server.label, "seq": seq,
                   "slot": self.server.slot, "backend": self.server.backend, "t0": forwarded_at or started,
                   "wall_s": total(time.monotonic() - tzero), "http_status": status,
                   "queue_wait_s": self.queue_wait_s, "client_wall_s": total(time.monotonic() - arrived),
                   "upstream_attempted": forwarded_at is not None, "forwarded_at": forwarded_at,
                   "client_ttft_s": total(client_ttft),
                   "first_body_s": total(first_body), "ttft_s": total(meter.first_token),
                   "delivered_ttft_s": total(client_ttft), "server_error": meter.error,
                   "transport_error": error, "generation_complete": completed, "finish_reason": meter.outcome, "body_ref": body_ref,
                   "usage": usage or None, "prompt_n": timing.get("prompt_n"), "cache_n": timing.get("cache_n"),
                   "prompt_tok_s": timing.get("prompt_per_second"), "prompt_ms": timing.get("prompt_ms"),
                   "predicted_n": generated, "decode_tok_s": timing.get("predicted_per_second"),
                   "predicted_ms": timing.get("predicted_ms"), "draft_n": timing.get("draft_n"),
                   "draft_accepted": timing.get("draft_n_accepted"), "digest": digest,
                   "reasoning_characters": meter.reasoning_chars, "tool_calls": meter.tool_calls}
            with self.server.write_lock:
                self.server.rows.append(row)
                with (self.server.output / "requests.jsonl").open("a") as out:
                    out.write(json.dumps(row) + "\n")


class Proxy(ThreadingHTTPServer):
    daemon_threads = True

    def cancel(self):
        with self.connection_lock:
            self.closed = True
            for channels in self.connections:
                close_channels(channels)
        self.gate.wake()


@contextmanager
def proxy(upstream, output, *, limits, backend, slot, task, label, thinking,
          preserve_resume=False, sampling=None, model=DEFAULT_MODEL, allow_cpu_thinking=False,
          reasoning_effort=None):
    if backend == "cpu" and thinking and not allow_cpu_thinking:
        raise ValueError("CPU reasoning requires an explicitly qualified route")
    if reasoning_effort is not None:
        require_reasoning_effort(reasoning_effort, backend=backend, model=model, thinking=thinking)
    if set(sampling or {}) - SAMPLING_KEYS:
        raise ValueError("unsupported sampling keys in approved profile")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    with Proxy(("127.0.0.1", 0), Handler) as server:
        server.upstream, server.output, server.limits = upstream, output, limits
        server.backend, server.slot, server.task, server.label = backend, slot, task, label
        server.model = model
        server.thinking, server.preserve_resume = thinking, preserve_resume
        server.sampling = dict(sampling or {})
        server.reasoning_effort = reasoning_effort
        server.rows, server.write_lock = [], threading.Lock()
        server.connections, server.connection_lock, server.closed = set(), threading.Lock(), False
        with GATES_LOCK:
            # For ordinary endpoints the server owns scheduling. A request that
            # explicitly names a legacy C22 slot requires serialized delivery.
            key = (upstream, slot)
            server.gate = SlotGate() if slot is None else GATES.get(key) or SlotGate()
            if slot is not None:
                GATES[key] = server.gate
        threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
        try:
            yield server
        finally:
            server.cancel()
            server.shutdown()
