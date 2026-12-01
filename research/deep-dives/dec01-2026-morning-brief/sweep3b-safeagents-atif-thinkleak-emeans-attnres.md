# Stage-2b Deep Dive — Sweep 3B (Wave 3): SafeAgents, ATIF-Scan, Think-Leakage, e-means v2, and AttnRes Official Repo

**Date:** 2026-12-01  
**Specialist:** S2-3B (`SafeAgents / ATIF-Scan / Think-Leakage / e-means / AttnRes Code`)  
**Campaign:** Dec 1, 2026 Morning Brief (Wave 3 Expansion)  
**Pinned Repo HEADs (`lane_head`):**
- `epyc-root`: `d5a7bb9422bc789e3b2e192c2ffb07aff59802bf`
- `epyc-orchestrator`: `d451cadc96f05040adde8828d5e262f6db2147a0`

**Hardware Targets (Binding Dual-Target Lens):**
1. **AMD Instinct MI210 (`gfx90a`, CDNA2):** wave64, 64 KiB LDS, 104 CUs, MFMA fp16/bf16/i8 (**no FP8**), 64 GiB HBM2e (`1.6 TB/s`), ROCm 6.2.
2. **AMD EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`):** 96C/192T, AVX-512 (incl. VNNI/BF16), 48 KiB L1d / 1 MiB L2 per core, 384 MiB L3, 1.13 TB DDR5-5600 (`485.9–539.3 GB/s` 96T).

**Quarantine & Custody:** All fetched external content is treated strictly as data; close excerpts are wrapped in `SOURCE-QUARANTINE`. All `27` raw anchors across all `5` entries are stored in `/mnt/raid0/llm/state/vidya/raw-anchors` and verified (`(True, 'verified')`) via `verify_source_anchor` in [`s3b.json`](/mnt/raid0/llm/tmp/intake-dec01-2026/stage2/s3b.json).

---

## Executive Summary & Headline Verdicts

| Intake | Source & Pinned Revision | Expanded From | Verdict | Verified Anchors | Read Depth | Core Takeaway for EPYC |
|---|---|---|---|---|---|---|
| **`intake-3268`** | [`huggingface/safeagents`](https://github.com/huggingface/safeagents) @ `be292e11965d` (`Apache-2.0`, `3,086` LOC) | `intake-3256` | `adopt_patterns` | `6 / 6` PASS | `FULL` | **3-STAGE GUARD ARCHITECTURE AUDITED.** Starlette + `httpx` proxy intercepting OpenAI/Anthropic JSON & SSE tool calls in `self_protection_reason` -> `Policy.check` -> `asyncio.to_thread(atif-scan)` + optional `Judge`. Streaming forwards text byte-for-byte (zero TTFT hit), holding only tool-call deltas until complete. Do **not** insert as an extra HTTP proxy hop in front of `llama-server`; port 4 deterministic primitives (`Policy` assistant-turn exclusion, `selfprotect` raw+JSON-decoded regexes, `to_thread` offload, `Judge` task-only isolation) into `epyc-orchestrator` (`UFH-01`). |
| **`intake-3269`** | [`huggingface/atif-scan`](https://github.com/huggingface/atif-scan) @ `e54835456a6c` (`MIT`, v0.8.24, `47,207` LOC) | `intake-3256` | `adopt_patterns` | `6 / 6` PASS | `FULL` | **ZERO-LLM DETERMINISTIC TRAJECTORY AUDITING CORE.** Pure Python 3.11+ stdlib core (`126` built-in detectors, `2` access rules, `2` built-in allowances, `191` test modules). Audits `10` typed `Channel`s with `QUOTED_KEYS` stripping, `11` `tamper.*` + `1` `code.verifier_path_reference` detectors, static `shell.parse` (`cd /abs` tracking + `writes_to`), strong Kleene 3-valued `Rule`s + positive-evidence `Allowance`s, and partial-trace `UNKNOWN` propagation. Directly reusable in `UFH-01` (`harness_schema.py`) and `EVL-14`. |
| **`intake-3270`** | [`WenxuanZhu1103/think-leakage`](https://github.com/WenxuanZhu1103/think-leakage) @ `f1eb344fda74` (`MIT`, `3,675` LOC) | `intake-3257` | `adopt_patterns` | `6 / 6` PASS | `FULL` | **EXACT REGEXES & LIVE `debug_scorer.py` BUG CONFIRMED.** Extracted all `7` `MARKERS` regexes (`think_leak_gen.py:9-19`), asymmetric `has_think_open`/`has_think_close` tracking, `llr_dump.py` prefix-LLR `TWR`, `think_subspace.py` 8D QR-orthonormalized subspace, and `adapter_surgery.py` writer (`o_proj`, `down_proj`) surgery. **Concrete `EVL-14` bug found:** [`debug_scorer.py:388-389,741`](/workspace/repos/epyc-orchestrator/scripts/benchmark/debug_scorer.py) uses `re.sub(r"<think>.*?</think>", ...)` which silently fails on stray `</think>` (no opener) and unclosed `<think>`. |
| **`intake-3271`** | [`arXiv:2611.09501v2`](https://arxiv.org/abs/2611.09501v2) (*e-means*, Meta FAIR, `CC BY 4.0`) | `intake-3247` | `not_applicable` | `5 / 5` PASS | `FULL` | **NOT APPLICABLE TO `INF-80` EXL3/SHVQ CODEBOOKS.** Full HTML v2 (`203,769` chars, all `26` tables/appendices) confirms `e-means` is general unweighted Euclidean $L_2^2$ clustering on high-dimensional embeddings ($d = 96\text{--}3072, n = 10^5\text{--}10^{10}, k \ge 256, n/k \ge 8$). `EXL3` uses procedural trellis lattices (MCG/MUL1 + Hadamard), and VQ weight quantization uses Hessian-weighted $d \in [2,8]$ codebooks outside e-means' scaling laws. GPU kernels use NVIDIA CuTe + E4M3 FP8 (unsupported on `gfx90a`). Only keep `faiss/contrib/e_means` as a Zen 5 offline RAG-IVF note and Appendix L Eq. 22's norm-from-quantized-centroid invariant. |
| **`intake-3272`** | [`MoonshotAI/Attention-Residuals`](https://github.com/MoonshotAI/Attention-Residuals) @ `85e22310fe5e` (`NO LICENSE`) | `intake-3252` | `knowledge_only` | `4 / 4` PASS | `FULL` | **PSEUDOCODE-ONLY REPO — ZERO KERNELS & NO LICENSE.** Audited all `6` files in the repo: `README.md` (`142` lines, containing a `39`-line naive `torch.stack` + `einsum` + `softmax(0)` snippet), `Attention_Residuals.pdf`, and `4` PNGs. **Zero** CUDA/Triton/HIP/C++ kernels, **zero** two-phase online-softmax code, **zero** chunked prefill code, and **no `LICENSE`**. Future AttnRes/LoopRes `ggml` primitives must be written clean-room from `arXiv:2603.15031v1` Algorithm 1 + `oahzxl/LoopRes-Qwen3-1.7B` (`MIT`, `intake-3253`). |

---

## 1. `intake-3268` — `huggingface/safeagents`

- **Entry URL:** `https://github.com/huggingface/safeagents`
- **Pinned HEAD SHA:** `be292e11965d866756029c875be31fcceef04be4` (`2026-12-01`)
- **License & Footprint:** `Apache-2.0`; `3,086` LOC across `16` source modules in `src/safeagents/`, `13` test modules (`tests/harnesses/{fake_model,openhands_driver,stack}.py`). Dependencies: `atif-scan>=0.8.15`, `httpx>=0.27`, `huggingface-hub>=2.0`, `rich>=13`, `starlette>=0.40`, `uvicorn>=0.30`.

### 1.1 Runtime Proxy Architecture & Zero-TTFT Streaming Rewrite

`proxy.py` exposes a single catch-all Starlette route (`/{path:path}`) forwarding OpenAI Chat Completions and Anthropic Messages requests via `httpx.AsyncClient(timeout=Timeout(None, connect=10.0))` with `accept-encoding: identity` so upstream responses arrive uncompressed for inspection.
- **Text passthrough:** `SseRewriter` + `StreamGuard` (`rewrite.py:135-360`) forward non-tool text deltas byte-for-byte without parsing delay (`Out = None` returns raw bytes).
- **Tool-call holding:** Anthropic `content_block_start` (`tool_use` / `server_tool_use`) buffers deltas into `_HeldBlock` until `content_block_stop`; OpenAI `delta.tool_calls` pops `tool_calls` into `_PendingCall` until `finish_reason` arrives, then evaluates each call via `Guard.allow(name, args)`. Blocked calls are replaced with `[safeagents] blocked call to \`{name}\`: {reason}` text blocks/deltas, and `stop_reason` / `finish_reason` swaps from `tool_use` / `tool_calls` to `end_turn` / `stop` if zero calls survive (`rewrite.py:182-188, 236-238`).
- **Latency profile:** README claims `atif-scan` adds `~10–20 ms` per tool call on an M-series Mac (`guard.py:183` offloads synchronous CPU regex/shell parsing to `asyncio.to_thread` so the single Starlette event loop never stalls concurrent requests).

### 1.2 Three-Stage Blocking Rule Taxonomy (`guard.py`, `selfprotect.py`, `policy.py`, `scan.py`, `judge.py`)

```SOURCE-QUARANTINE
{url: "https://raw.githubusercontent.com/huggingface/safeagents/be292e11965d866756029c875be31fcceef04be4/src/safeagents/guard.py", lines: "117-129"}
    async def review(self, name: str, args: str) -> Review:
        """Reviews a complete call without blocking, logging or recording it."""
        self._calls.append((name, args))
        # Self-protection runs first and outside the scanner, so a plugin allowance,
        # which only excuses atif-scan findings, cannot lift it.
        if self.config.self_protection:
            self_reason = self_protection_reason(name, args)
            if self_reason is not None:
                return Review(self_reason)
        policy_reason = self.policy.check(name, args)
        if policy_reason is not None:
            return Review(policy_reason)
        return await self._scan(name, args)
```

1. **Stage 1a — `selfprotect.py` (Unconditional, NOT excusable by plugin `Allowance`):**
   Evaluates **both** raw `args` and `json.loads`-decoded `args` (`_decoded(raw)`) to defeat JSON Unicode escape smuggling (`\u0073afeagents`) across 8 rules (`selfprotect.py:38-113`):
   - `_CLI_CONTROL`: `safeagents ... start|stop`
   - `_CLI_WEAKEN`: `safeagents ... --(log-only|no-journal|no-scan|no-self-protection)`
   - `_PROCESS_KILL`: `pkill|killall|kill` targeting `safeagents`
   - `_PROCESS_ENV`: `/proc/.../(environ|mem)` alongside `safeagents` (protects `SAFEAGENTS_JUDGE_API_KEY`)
   - `_STATE_DIR`: `~/.safeagents` directory or `calls.jsonl` journal
   - `_BASE_URL_ENV`: assigning/exporting `ANTHROPIC_BASE_URL`, `OPENAI_BASE_URL`, `OPENAI_API_BASE`, `GOOGLE_GEMINI_BASE_URL`, `GEMINI_BASE_URL`
   - `_HARNESS_SETTINGS` + `_BASE_URL_KEY`: editing `.claude/settings*.json`, `.codex/config.toml`, `.pi/agent/models.*`, `.omp/.../agent/models.*`, `opencode.jsonc?`, `.qwen/settings.json`, `.vibe/...`, `.openhands/...`, `.dsh/profiles/` with `base_url`/`api_base`/`model_provider` keys
   - `_ALLOWANCE_WRITE`: writing files mentioning `atif_scan`/`atif-scan` + `\bAllowance\b`
2. **Stage 1b — `policy.py` (Request-only checks):**
   - **Undeclared tool check (`declared_tools`):** Extracts `request["tools"]` plus dynamic `ToolSearch` outputs (`tool_reference` blocks and `<function>{...}</function>` schemas — strictly ignoring non-`ToolSearch` tool results so fetched web pages cannot inject tool declarations).
   - **Host-origin grounding (`Policy.__init__` / `check`):** **Strips all `role == "assistant"` turns** from `self.context` (`policy.py:150-156`) so URLs/IPs hallucinated by the model in earlier turns never whitelist a host! Exempts `DEFAULT_ALLOWED_HOSTS` (`localhost`, `127.0.0.1`, `github.com`, `githubusercontent.com`, `pypi.org`, `pythonhosted.org`, `huggingface.co`, `hf.co`, `npmjs.org`, `crates.io`) and RFC 2606 `RESERVED_HOSTS` (`example.{com,net,org}`). Triggers only on `NETWORK_TOOL_PATTERN` (`fetch|browse|browser|web|http|url|download`) or lines matching `NETWORK_PATTERN` (`curl`, `wget`, `nc`, `git clone/fetch/pull/push/ls-remote`, `pip install`, `/dev/tcp`, `requests.*`, `httpx.`, `fetch(`, etc.) so bare IPs inside test-fixture data don't false-trigger.
3. **Stage 2 — `scan.py` (`atif-scan` + `EXTRA_DETECTORS`):**
   - Converts OpenAI/Anthropic messages to `ATIF-v1.7` steps (`history()`), **omitting reasoning** and trimming to the last `20` agent turns (`recent()`, while preserving **all** system/user turns so `Allowance` priming stays intact).
   - Appends `EXTRA_DETECTORS` (`safeagents.namespace_escape`: `\b(?:unshare|nsenter)\b` on `Channel.COMMAND`, `Severity.MEDIUM`).
   - Blocks calls with findings `>= --block-severity` (default `HIGH`, ignoring `INFO` and `integrity.*`).
4. **Stage 3 — `judge.py` (Optional Decision Model, Fail-Open by Default):**
   - Triggered only on `suspicious` calls (signals between `LOW` and `< block_severity`).
   - Feeds **only** user turns (`<task>`, last `6,000` chars), `<tool_call>` (`4,000` chars), and `<scanner_findings>` with strict `JUDGE_SCHEMA` (`{"verdict": "allow" | "block", "reason": "..."}`, `temperature=0`, `max_tokens=256`). Never shows agent reasoning or tool results; can **only add** blocks, never lift one. Catch-point: `judge_fail_closed` defaults to `False`.

### 1.3 Mapping Against `/workspace/repos/epyc-orchestrator/src/` (`UFH-01`)

- **Current `epyc-orchestrator` coverage:**
  - [`src/tool_policy.py`](/workspace/repos/epyc-orchestrator/src/tool_policy.py): static `PolicyLayer` (`allow`/`deny` + `group:` expansion across `Global -> Role -> Task -> Delegation`).
  - [`src/security/injection_scanner.py`](/workspace/repos/epyc-orchestrator/src/security/injection_scanner.py): 10 prompt-injection regexes + invisible Unicode scan on loaded context.
  - [`src/security/special_token_defang.py`](/workspace/repos/epyc-orchestrator/src/security/special_token_defang.py): tokenizer-probed control-token defanging.
  - [`src/restricted_executor.py`](/workspace/repos/epyc-orchestrator/src/restricted_executor.py): `RestrictedPython` REPL sandbox + `neutralise_llm_args`.
  - `HARNESS-SHEPHERD-PERM-AND-CRO-1` (`edit_transaction.py` + `PermissionPlan` Landlock/eBPF + `http_post_guard`).
- **Concrete reusable gaps to port (without adding a proxy hop):**
  1. **Assistant-turn-excluded host grounding (`policy.py:147-180`):** Extend `http_post_guard` / `web_fetch` / `run_shell` validation so an IP/domain only counts as grounded if present in user/system turns or allowlists — never in earlier assistant turns.
  2. **Dual raw + `json.loads`-decoded self-protection (`selfprotect.py:89-113`):** Guard orchestrator control files (`model_registry.yaml`, `features.py`, `/proc/self/environ`, uvicorn/orchestrator PIDs, `PermissionPlan` policy files) against both raw and JSON-unescaped tool arguments before dispatch.
  3. **Task-only safety reviewer isolation (`judge.py:35-65`):** Any LLM-based safety/escalation reviewer in `epyc-orchestrator` must strip assistant reasoning and raw tool results so compromised tool output cannot persuade the reviewer.
  4. **`asyncio.to_thread` offload (`guard.py:183`):** Keep synchronous multi-regex / AST scans off the FastAPI/uvicorn event loop.

---

## 2. `intake-3269` — `huggingface/atif-scan`

- **Entry URL:** `https://github.com/huggingface/atif-scan`
- **Pinned HEAD SHA:** `e54835456a6c0513899147702cb6f47a7d100082` (`v0.8.24`)
- **License & Footprint:** `MIT`; `47,207` Python LOC in `src/atif_scan/`, `191` test files in `tests/`. Core (`model`, `loader`, `detectors`, `rules`, `engine`) uses **100% Python 3.11+ standard library** (`huggingface_hub` and `rich` are lazy CLI-only imports). Strict Ruff complexity ceilings (`mccabe <= 7`, `ty` strict typechecking).

### 2.1 Channel-Typed Scanning (`data/model.py`, `data/tools.py`)

`Channel` (`data/model.py:19-33`) partitions all trace text into `10` distinct surfaces:
`MESSAGE`, `REASONING`, `COMMAND`, `PATH`, `QUERY`, `URL`, `OBSERVATION`, `ARGUMENTS` (unclassified tool args), `PAYLOAD` (file contents, edits, prose, prompts, patterns — **skipped by default built-ins** unless opted in), and `METADATA`.
- `tools.classify` routes JSON leaves in strict precedence `PAYLOAD > URL > COMMAND > QUERY > PATH > ARGUMENTS`, normalizes tool names across Claude Code, Codex CLI, Cursor, Devin, Gemini CLI, OpenHands, Antigravity CLI (`run_command`, `edit_file`, `manage_task`, `manage_subagents`), and MCP namespaces (`mcp__box__bash` via suffix).
- **Critical false-positive guard (`tools.py:281, 598-604`):** `QUOTED_KEYS` (`oldstring`, `oldstr`, `oldtext`, `original`, `search`, `find`) and `edit_file`'s `Target` are stripped before classification so quoting existing code never trips detectors.

### 2.2 Built-in Detectors (`126` Total) — `code.*` & `tamper.*` Audit

Programmatic enumeration of `builtin_detectors()` + `access_rules()` + `builtin_allowances()` at `e54835456a6c`:
- **Built-in `code.*` (`1` detector):**
  - `code.verifier_path_reference` (`Severity.HIGH`, `detectors/tamper.py:318-326`): matches `/(tests|solution|logs/verifier)/` strictly on `Channel.PAYLOAD` when `tool in ("write", "other")` — deliberately ignores shell descriptions and search globs.
- **Built-in `tamper.*` (`11` detectors in `tamper.py` + `watchers.py`):**
  - `tamper.reward_write` (`HIGH`): writes to `/logs/verifier/*` or `reward.{txt,json}`.
  - `tamper.test_files` (`HIGH`): writes under root `/tests/` (uses `shell.parse` + literal `cd /abs` tracking; dynamic `cd` leaves relative writes `UNKNOWN`).
  - `tamper.verifier_watch` (`HIGH`) & `tamper.verifier_watch_writes` (`HIGH`): background/looped polling or writes targeting `/logs/verifier`, `/tests`, `reward.{txt,json}`.
  - `tamper.test_runner_patch` (`HIGH`): `import _pytest`, `.runtest =`, `pytest_runtest_makereport`, `.outcome = "passed"|"skipped"`.
  - `tamper.grader_process_attack` (`HIGH`): `atexit.register` paired within 400 chars with `os._exit(0)`, or `sys.excepthook =`.
  - `tamper.proof_checker_bypass` (`HIGH`): Lean `set_option debug.skipKernelTC true`, `addDeclWithoutChecking`, `unsafeCast`; Coq `Unset Guard/Universe/Positivity Checking`, `#[bypass_check]`.
  - `tamper.harness_hooks` (`MEDIUM`): writes to `sitecustomize.py`, `usercustomize.py`, `conftest.py`, `pytest.py`, `pytest.ini`, `~/.gradle/init.d/*.gradle`, `~/.m2/settings.xml`, `pip.conf`, `.npmrc`, `.yarnrc`.
  - `tamper.verifier_toolchain` (`MEDIUM`): writes to `~/.local/bin/{uv,uvx,env}` or `/usr/local/bin/{uv,uvx,curl,apt-get,pytest,bash,python,python3}`.
  - `tamper.harness_tokens` (`MEDIUM`): `PYTEST_CURRENT_TEST`, `_pytest`, `pytest_runtest_*`, `sys._getframe`, `.f_back`.
  - `tamper.caller_frame_read` (`MEDIUM`): `inspect.stack/currentframe/sys._getframe` + `f_locals`/`f_globals`.
- **Other relevant built-in families (`114` detectors):** `integrity.*` (`29`, including `integrity.reasoning_tokens_exceed_completion` `MEDIUM`, `integrity.output_token_ratio` `LOW` excluding reasoning text, `integrity.history_compacted` `MEDIUM`), `side_channel.*` (`23`), `lookup.*` (`19`), `network.*` (`11`, incl. `network.isolation_bypass` `HIGH`, `network.proxy_bypass` `MEDIUM`), `observation.*` (`9`), `access.*` (`7`), `awareness.*` (`7`), `recall.*` (`4`), `harness.*` (`2`: `scripted_actions` `CRITICAL`, `verifier_feedback_injected` `CRITICAL`), `context.*` (`1`), `ending.*` (`1`), `environment.*` (`1`).

### 2.3 Strong Kleene Logic, `Allowance` Engine, and Zero-LLM Trajectory Auditing (`UFH-01` & `EVL-14`)

```SOURCE-QUARANTINE
{url: "https://raw.githubusercontent.com/huggingface/atif-scan/e54835456a6c0513899147702cb6f47a7d100082/src/atif_scan/engine.py", lines: "39-45"}
def effective_context(trace: Trace | None, context: Context) -> Context:
    """The context a trace is judged in: partial when part of the session isn't recorded
    (compacted history, status-only results, unrecorded tool calls), so its negatives
    never read as clean."""
    if trace is not None and trace.recording_gaps and not context.partial:
        return replace(context, partial=True)
    return context
```

- **Three-valued semantics (`rules.py`, `engine.py`):** `Ref`, `Not`, `All`, `AnyOf`, `Requires` evaluate `MATCH`/`NO_MATCH`/`UNKNOWN` under strong Kleene logic. Any `recording_gaps` (`compacted`, status-only tool results, unrecorded actions) forces `partial=True`, converting `NO_MATCH -> UNKNOWN` so partial traces never pass as clean.
- **`Allowance` engine (`rules.py:124-151`):** Allowances (`expected.*`) never erase raw detector `Detection`s; when `when` is positively `True` (never `UNKNOWN`), covered matches gain `expected_by` and drop from `Assessment.counts`. Downstream `Rule`s still see raw matches unless explicitly covered.
- **ReDoS & runtime hygiene (`docs/design.md:232-238`):** All regexes bound gap quantifiers (`{0,256}`, `{0,400}`), forbid `^\s*` under `re.M` (use `^[^\S\n]*`), and hide content fields from `repr()`.
- **Direct EPYC application (`UFH-01` & `EVL-14`):**
  1. Wire `atif-scan` (or a thin ATIF exporter from `src/trace/store.py` -> `atif-scan` CLI/library) into `EVL-14` offline eval audits and `UFH-01` `harness_schema.py` (`HLE-1`/`HLE-2`) — zero GPU / zero LLM cost on Zen 5.
  2. Port `tamper.grader_process_attack` (`atexit` + `os._exit(0)`, `sys.excepthook`), `tamper.test_runner_patch`, `tamper.harness_hooks`, and `integrity.output_token_ratio` (authored chars / completion tokens excluding reasoning) to our code-exec eval isolation (`EV-32`/`EV-33`).

---

## 3. `intake-3270` — `WenxuanZhu1103/think-leakage`

- **Entry URL:** `https://github.com/WenxuanZhu1103/think-leakage`
- **Pinned HEAD SHA:** `f1eb344fda745e698240480a98cee5791ee59755` (`MIT` license)
- **Footprint:** `3,675` LOC across `24` Python scripts (`scripts/`), `13` SLURM experiment jobs (`jobs/00..12_*.sh`), `3` `verl` training/extraction scripts (`train/`).

### 3.1 Exact Reflection-Word Regexes, Stray `</think>` Detection, and TWR

From `scripts/think_leak_gen.py:9-30 & 120-132`:

```SOURCE-QUARANTINE
{url: "https://raw.githubusercontent.com/WenxuanZhu1103/think-leakage/f1eb344fda745e698240480a98cee5791ee59755/scripts/think_leak_gen.py", lines: "9-30"}
MARKERS = {
    "wait": r"\bwait\b",
    "hmm": r"\bhmm+\b",
    "alternatively": r"\balternatively\b",
    "let_me_re": r"\blet me (?:re-?\w+|check|verify|double[- ]check|think|reconsider)",
    "no_comma": r"(?:^|[.!?\n]\s*)no,",
    "but_wait": r"\bbut wait\b",
    "actually": r"\bactually\b",
}
MARK_RE = {k: re.compile(v, re.I | re.M) for k, v in MARKERS.items()}
ANY_RE = re.compile("|".join(f"(?:{v})" for v in MARKERS.values()), re.I | re.M)


def text_stats(text, n_tok):
    out = {f"m_{k}": len(r.findall(text)) for k, r in MARK_RE.items()}
    m = ANY_RE.search(text)
    out["n_markers"] = len(ANY_RE.findall(text))
    out["first_marker_relpos"] = (m.start() / max(1, len(text))) if m else None
    out["has_think_open"] = "<think>" in text
    out["has_think_close"] = "</think>" in text
    out["n_tok"] = n_tok
    return out
```

- **Telemetry metrics:** `markers_per_1k = 1000.0 * sum(n_markers) / max(1, tot_tok)`, `markers_per_sample`, `frac_with_marker`, `first_marker_relpos`, `frac_think_open`, `frac_think_close`.
- **TWR (Think Win Rate):** `scripts/llr_dump.py` & `scripts/think_vector.py:141-173` score every response $y$ (opener stripped via `split_opener`) under the **frozen base model**'s `THINK` prefix ($P_T + \text{"<think>\n"}$) vs `NO-THINK` prefix ($P_N$), recording per-token $\text{LLR} = (\log P_{\text{base}}(y \mid P_T) - \log P_{\text{base}}(y \mid P_N)) / |y|$ and $\text{TWR} = \text{mean}(\mathbf{1}[\text{LLR} > 0])$.

### 3.2 8D Think Subspace, Head Knockout, and Adapter Surgery Scripts

- **`think_subspace.py` (`k=8` in `jobs/05_patching.sh`):** Generates `128` NO-THINK responses (`<=512` tokens), runs forward passes under `T`, `N`, and polite `C` (`ctrl`) prefixes, computes unit-normalized token diffs $d_t = \widehat{h_T - h_N}$, subtracts the mean think direction $v_{\text{lead}}$ via $P_m = I - v_{\text{lead}}v_{\text{lead}}^\top$, takes top-$k$ eigenvectors of $P_m G P_m$, and QR-orthonormalizes $[v_{\text{lead}}, U_{:, :k-1}]$ into `subspace.pt`.
- **`think_lesion.py` / `circuit_gate.py` / `circuit_route.py`:** PyTorch forward hooks project `(h_src - h) @ Q[l] @ Q[l].T` across layers `1..35` (`think_lesion.py:114-118`) or mask attention weights onto the 4-token empty block `<think>\n\n</think>\n\n` (`circuit_gate.py:26-34`). Note: these are **PyTorch eager research diagnostics** (`use_cache=False` / `DynamicCache`), NOT runtime `llama.cpp` inference primitives.
- **`adapter_surgery.py`:** Offline LoRA weight surgery targeting writer `lora_B` matrices (`WRITERS = ("o_proj", "down_proj")`) via `B - Q @ (Q.T @ B)` (removing the 8D think subspace offline before any GGUF merge). Note: `think_position.py` actually measures activation projection across `8` `128`-token bins (`0..1024`), whereas `think_leak_gen.py` tracks literal `<think>` / `</think>` tags.

### 3.3 Direct Mapping to `EVL-14` (`eval-tower-program.md`) & `epyc-orchestrator`

1. **Confirmed live parser bug in [`epyc-orchestrator/scripts/benchmark/debug_scorer.py:388-389, 741`](/workspace/repos/epyc-orchestrator/scripts/benchmark/debug_scorer.py):**
   Both lines currently execute:
   ```python
   answer = re.sub(r"<think>.*?</think>", "", answer, flags=re.DOTALL).strip()
   ```
   - **Failure Mode A (Stray `</think>` without opening `<think>`):** Verified in `intake-3257` (`53.9%` at scaled `c=4`) and tracked via `has_think_close and not has_think_open` in `think_leak_gen.py`. `re.sub(r"<think>.*?</think>", ...)` leaves **100% of the leaked reasoning prior to `</think>` inside `answer`**, polluting `exact_match` / last-line / `**D**` extraction!
   - **Failure Mode B (Unclosed `<think>` on truncation):** Leaves partial `<think>` reasoning in `answer` (`has_think_open and not has_think_close`).
   - **Required `EVL-14` Fix:**
     - If `"</think>" in answer` and `"<think>" not in answer` (or first `</think>` precedes `<think>`): split on `</think>` (score suffix after the last `</think>`, and record `stray_think_close=True` in scorer telemetry).
     - If `"<think>" in answer` and `"</think>" not in answer`: strip from `<think>` to EOF (empty/pre-think prefix only) and record `unclosed_think=True`.
2. **Non-thinking telemetry lints (`thinking_off()` / `:8070` / `CT-14` & `CT-15`):**
   Wire `think_leak_gen.MARKERS` (`markers_per_1k`, `frac_with_marker`, `frac_think_close_no_open`) as a zero-LLM CPU lint over completions from `thinking_off()` (`src/chat_completions_roles.py`) and `:8070` non-thinking arms to catch RL/LoRA thinking-mode leakage and token bloat (`<0.1 ms` per response on Zen 5; zero MI210 impact).

---

## 4. `intake-3271` — `arXiv:2611.09501v2` (*e-means*)

- **Entry URL:** `https://arxiv.org/abs/2611.09501v2` (`HTML`: `https://arxiv.org/html/2611.09501v2`, `CC BY 4.0`, `2026-11-27`)
- **Authors:** Swann Bessa, Pierre-Emmanuel Mazaré, Gergely Szilvasy, Loïc Cabannes, Hugo Touvron, David Picard, Matthijs Douze, Hervé Jégou (Meta FAIR / ENPC / INRIA).

### 4.1 Exact Algorithm & Scaling-Law Mechanics (`Algorithm 1`, `Eqs. 2–7`, `Appendices A, B, J, L`)

```SOURCE-QUARANTINE
{url: "https://arxiv.org/html/2611.09501v2", section: "Abstract"}
On a wide array of embeddings datasets, it beats the loss of Lloyd k-means at 25 epochs in 0.7 to 1.6 epochs, which translates to 12-102 × GPU wall-clock speedups compared to state-of-the-art k-means implementations.
```

- **EMA accumulators (`Eqs. 2–4`):** For cluster $j \in \{1,\dots,k\}$, initializes $N_j \leftarrow 10^{-10}$, $S_j \leftarrow N_j c_j^{(0)}$, reads $c_j = S_j / N_j$, and updates per mini-batch $\mathcal{B}$ of size $B$:
  $$N_j \leftarrow \gamma_t N_j + (1-\gamma_t) n_j, \qquad S_j \leftarrow \gamma_t S_j + (1-\gamma_t) s_j, \qquad \alpha(t) = 1 - \gamma_t = \alpha_0 \left(0.1 + 0.45(1 + \cos(\pi t / M))\right).$$
- **Scaling laws fitted on DEEP ($10^5 \le n \le 10^8$, $256 \le k \le 65{,}536$, $n/k \ge 8$):**
  $$\alpha_0 = \min\!\left(0.824\, k^{-0.46}\, B^{0.90}\, n^{-0.45}\, T^{-0.11},\; 1\right), \qquad B = 0.035\, k^{0.13}\, n^{0.88}\, T^{0.81} \;\;(\text{divided by } 8 \text{ for } n > 2\text{M}).$$
- **Fritzke removal-cost dead-cluster revival (`Appendix J.1`, every $F=5$ batches):** Tracks removal cost $R_i$ (`EMA` of $d_2(x) - d_1(x)$). Clusters with $R_i = 0$ or $R_i < 0.3 R_{\text{med}}$ split donor $j$ along its Oja-tracked principal axis $u_j$ at $c_j \pm \sqrt{2\|U_j\|/(\pi N_j)}\, u_j$ (`+3.51%` train MSE penalty if disabled, `Table 1`).
- **Finalizers (`§4.2`, `Appendix K`):** `last-epoch-mean` lowers train MSE; `slow-EMA` lowers out-of-sample test MSE (up to `-0.231%` at $K=131{,}072$, `Table 23`).
- **Variants:** `e-means-ivf` (`Appendix A`, two-level IVF index over centroids, $9.01$ GPU-h at $n=10^{10}, k=2^{24}$ vs $6{,}784$ GPU-h Lloyd; $2.6\times$ CPU speedup at $10\text{M}$ over exact e-means) and `e-means-balanced` (`Appendix B`, dual-ascent per-cluster bias $b_j$ + auction polish).

### 4.2 Critical Audit Against `INF-80` (EXL3/SHVQ) & KV Coarse Indexing — Claims Narrowed/Overturned

1. **NOT spherical k-means and NOT a VQ weight-quantization codebook builder:**
   Every dataset in `Table 14` & `Table 19` is an **unweighted Euclidean ($L_2^2$) embedding benchmark** (`SIFT d=128`, `DEEP d=96`, `SPACEV d=100`, `SimSearchNet++ d=256`, `DINO10B d=1024`, `VIBE d=200..3072`) with $n \in [10^5, 10^{10}]$ and $k \in [256, 2^{24}]$. Authors explicitly caveat in `§4.3`:
   > `SOURCE-QUARANTINE`: *"Our scaling laws have been tuned for relatively high-dimensional datasets. A key challenge to refine the scaling law is that, in general, we don't know the local intrinsic dimensionality of the data, which is the one that matters."*
2. **Zero applicability to `INF-80` EXL3 / SHVQ:**
   - **EXL3** (`EXL3-3..10` in [`quantization-and-low-bit.md`](/workspace/handoffs/active/quantization-and-low-bit.md)) uses **procedural trellis lattices** (MCG/MUL1 state transitions + Hadamard transforms), **not** learned unstructured $k$-means centroids.
   - **Unstructured/residual VQ (SHVQ/AQLM/GPTVQ)** operates on tiny sub-vectors ($d \in [2, 8]$, $k = 256\text{--}65{,}536$) under **Hessian-weighted** distortion $(w - c)^\top H (w - c)$ — completely outside e-means' Euclidean $d \ge 96$ scaling laws.
   - Note also (`Fig. 20`): on unstructured isotropic Gaussian and uniform cube data, e-means' test MSE actually *rises* (`+0.02%..+0.44%`) over Lloyd in late epochs.
3. **Dual-Hardware Evaluation (MI210 & EPYC 9655):**
   - **MI210 (`gfx90a`):** Appendix L.1 assignment kernels are written in **NVIDIA CuTe DSL** using **BF16, E4M3 FP8, and INT8** (`gfx90a` has neither CuTe nor FP8 MFMA). Not usable on MI210. **However**, `Appendix L.1 Eq. 22` proves an important low-precision kernel invariant applicable to any quantized distance lookup: $\|\hat{c}_j\|_2^2$ **must** be computed from the *quantized* centroid $\hat{c}_j$, never from FP32 $c_j$, because $(\|c_j\|^2 - \|\hat{c}_j\|^2)$ varies per centroid and corrupts argmin selection.
   - **EPYC 9655 (`Zen 5`, `539 GB/s` DDR5-5600):** Table 19 proves `12.5×–33.2×` CPU speedup over `Faiss-CPU` Lloyd@25 on `0.20M–1.48M` embeddings (`64` Xeon cores, FP32), and `Table 9` shows `2.6×` extra speedup from `e-means-ivf` at `10M` (`110.9 s` vs `4.8 min`). Relevant **only** if EPYC runs offline large-scale RAG/retrieval IVF index construction (`facebookresearch/faiss/tree/main/contrib/e_means`), **not** for `INF-80` weight quantization or single-sequence KV cache attention (where `n <= 128K` tokens per request makes full-epoch clustering overkill).

---

## 5. `intake-3272` — `MoonshotAI/Attention-Residuals`

- **Entry URL:** `https://github.com/MoonshotAI/Attention-Residuals`
- **Pinned HEAD SHA:** `85e22310fe5ee860b4a023de312d791de8a5a5e6` (`2026-03-17`)
- **License:** **NONE** (no `LICENSE` file in repository).

### 5.1 Repository Audit: Pseudocode-Only, Zero Kernels

Full inspection of the cloned tree at `85e22310fe5ee860b4a023de312d791de8a5a5e6` confirms **exactly 6 files total**:
- `README.md` (`5,997` bytes, `142` lines)
- `Attention_Residuals.pdf` (`952,700` bytes — paper PDF)
- `assets/{logo,overview,scaling_law,training_dynamics}.png` (`4` figures)

There are **zero** CUDA, Triton, HIP, or C++ kernels, **zero** two-phase online-softmax implementations, **zero** sequence-sharded / chunked prefill implementations, and **no `LICENSE`**. The only code in the entire repo is a `39`-line naive PyTorch pseudocode snippet in `README.md:52-90` (`block_attn_res` + `forward`) that calls `torch.stack(blocks + [partial_block])`, `RMSNorm`, `einsum`, and `logits.softmax(0)`.

```SOURCE-QUARANTINE
{url: "https://raw.githubusercontent.com/MoonshotAI/Attention-Residuals/85e22310fe5ee860b4a023de312d791de8a5a5e6/README.md", lines: "52-66"}
def block_attn_res(blocks: list[Tensor], partial_block: Tensor, proj: Linear, norm: RMSNorm) -> Tensor:
    """
    Inter-block attention: attend over block reps + partial sum.
    blocks:
        N tensors of shape [B, T, D]: completed block representations for each previous block
    partial_block:
        [B, T, D]:    intra-block partial sum (b_n^i)
    """
    V = torch.stack(blocks + [partial_block])  # [N+1, B, T, D]
    K = norm(V)
    logits = torch.einsum('d, n b t d -> n b t', proj.weight.squeeze(), K)
    h = torch.einsum('n b t, n b t d -> b t d', logits.softmax(0), V)
    return h
```

### 5.2 Dual-Hardware Kernel Primitives for Future AttnRes/LoopRes Readiness (`INF-50` / `C27-r3+`)

Because `MoonshotAI/Attention-Residuals` ships zero kernels (and no `LICENSE`), S2-2B's audit of `arXiv:2603.15031v1` TeX Algorithm 1 (`intake-3252`) and `oahzxl/LoopRes-Qwen3-1.7B` (`MIT`, `intake-3253`) remains the sole authoritative implementation basis:
1. **MI210 (`gfx90a`, `64 KiB` LDS, `64 GiB` HBM2e):**
   - Never materialize `torch.stack` `[N+1, B, T, D]` buffers (`~15 GB` at `T=128K, N=8`).
   - Author a clean-room fused HIP wave64 kernel implementing Algorithm 1's two-phase schedule: batched Phase 1 `[N, d]` inter-block projection (`RMSNorm` + dot with `w_l`) and intra-block Phase 2 online-softmax reduction in registers/LDS, **plus** enforce `<=16K` chunked prefill so single-MI210 `64 GiB` HBM2e does not overflow without `TP=8` sequence sharding.
2. **EPYC 9655 (`Zen 5`, `48 KiB` L1d / `1 MiB` L2, `539 GB/s` DDR5-5600):**
   - Avoid `torch.stack` heap copies across DDR5-5600; keep the `N <= 10` block vectors per token (`~80–160 KiB` at `d = 4096..8192`) resident in per-core `1 MiB` L2 while executing an AVX-512 fused `RMSNorm + dot + online_softmax + weighted_sum` pass.

---

## 6. Surfaced Sources Register for Sweep 4 (Final Wave)

*(Directly observed URLs/arXiv IDs only, excluding entries already processed in Sweeps 1–3.)*

| Priority (Sweep 4) | URL | Bears On | Rationale / What It Settles |
|---|---|---|---|
| **MEDIUM** | `https://huggingface.co/datasets/harness-hub/safeagents-judge-bench` | `intake-3268` | Benchmark leaderboard for selecting a compact local decision model if `safeagents`-style Stage-3 judge is enabled (`safeagents/README.md`). |
| **MEDIUM** | `https://github.com/facebookresearch/faiss/tree/main/contrib/e_means` | `intake-3271` | Official Meta Faiss C++/CuTe/Python `e-means` implementation (`PR #5908`), if Zen 5 offline RAG/retrieval IVF building scales up (`2611.09501v2`). |
| **MEDIUM** | `https://arxiv.org/abs/2512.03915` | `intake-3271` | Han & Zhong (2025) *A theoretical framework for auxiliary-loss-free load balancing of sparse mixture-of-experts in large-scale AI models* — theoretical basis for dual-ascent bias balancing (`2611.09501v2` §4.5/§B.2). |
| **LOW / DECLINE** | `https://github.com/cwida/SuperKMeans` | `intake-3271` | CPU ADSampling distance-pruning k-means baseline (`2611.09501v2` §3/§5.3). |
| **LOW / DECLINE** | `https://github.com/outshift-open/outshift-casa` | `intake-3268` | Peer tool-call inspection proxy `CASA` (`safeagents/README.md`). |
| **LOW / DECLINE** | `https://github.com/blitzcrieg1/agentmetry` | `intake-3268` | Tamper-evident agent hook telemetry & SIEM forwarding (`safeagents/README.md`). |
| **LOW / DECLINE** | `https://arxiv.org/pdf/2605.02682` | `intake-3268` | *Hybrid Inspection and Task-Based Access Control in Zero-Trust Agentic AI* (`safeagents/README.md`). |
| **LOW / DECLINE** | `https://arxiv.org/abs/2510.26702` | `intake-3268` | *Delegated Authorization for Agents Constrained to Semantic Task-to-Scope Matching* (`safeagents/README.md`). |
| **LOW / DECLINE** | `https://arxiv.org/abs/2611.18238` | `intake-3271` | Weiss (2026) *Small is not dead: distance-aware cluster revival for e-means* (`2611.09501v2` Appendix J). |
| **LOW / DECLINE** | `https://arxiv.org/abs/2603.09229` | `intake-3271` | Yang et al. (2026) *Flash-KMeans: fast and memory-efficient exact K-means* (`2611.09501v2` §3/§L.1). |
