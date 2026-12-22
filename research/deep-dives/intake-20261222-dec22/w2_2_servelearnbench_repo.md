<!-- ENTRY: intake-4457 -->
# intake-4457 — Infini-AI-Lab/ServeLearnBench (repository, clone @ 57aa919)

This is the wave-2 code dive for the ServeLearnBench repository, expanded from the paper dive intake-4454 (arXiv:2610.07792v1). The README was read in full through the receipted batch (one chunk, 7,071 characters). I then read the package source in the shallow clone at commit 57aa919: `llm.py`, `cli.py`, `runner.py`, `protocol.py`, `scoring.py`, `scenarios.py`, `fingerprint.py`, `agent.py` (tool specs and the turn loop), `methods/` (base, baselines, rag), `engine/verifier.py`, `domains/banking/l1/rules.py`, `docs/methods.md`, `docs/getting-started.md`, `examples/local_server.sh`, `website/build.py`, `website/data/figures.json` and `docs/leaderboard.csv`. I also ran the scenario generator offline for two scenarios to test determinism. The disposition is adopt_component: the package is usable as-is as an external evaluation harness for our memory and skill arms. Relevance is high, novelty medium (the method is the paper's), and credibility is 4 of 5.

## License, scenarios and rule schedules

The license is Apache-2.0, and three places agree on it: the `LICENSE` file, the `license = {text = "Apache-2.0"}` field in `pyproject.toml`, and the OSI classifier. Local evaluation and modification are permitted. Runtime dependencies are small: `openai>=2.0,<3`, `httpx` and `pydantic`.

The nine EESD scenarios are not stored as opaque data. They are generated in code under `domains/{retail,banking,pitch}/{l1,l2,l3}`, with an exported copy under `dataset/` (14 MB). `servelearnbench/fingerprints.json` pins the per-scenario counts. Summed, they give 53 windows, 4,508 serving tasks and 3,210 test tasks, which matches the README and the paper. Banking L1 is the pilot target. `rules.py` declares four windows starting at stream positions 1, 85, 169 and 253, with 84 serving tasks per window (336 in total) and test batches of 41, 47, 42 and 48 (178 in total). The hidden schedule has four divergences from the printed manual:

- S1: gift cards need verified accounts, an unwritten static rule.
- S2: the electronics instant-approve limit is 650, while the manual prints 500.
- D1: an overseas-jewellery corridor block is born at W1.
- D2: the restricted-payee list grows from 3 to 5 at W3.

Every change only tightens the policy, and W2 is a consolidation window with no event. Regenerating the bundle, I counted 84 Hidden (`adapt`) and 94 Fully Specified (`general`) test tasks. So each Hidden Banking L1 task is worth about 1.19 points of the setting score, which sets the resolution of any local-versus-published comparison.

## Deterministic verifier

`EvalVerifier.compute` (in `engine/verifier.py`) is the Retail and Banking reward. It reloads a clean database, applies the same episode view, replays the ground-truth tool recipe, and hashes the result. The hash is `sha256(str(to_hashable(db)))`, where dicts and sets are order-independent and lists are order-sensitive. The reward is 1.0 only when the agent's terminal-state hash equals the ground-truth hash and the answer check also passes. The answer check rules:

- The agent must submit exactly one `finish` payload.
- A refusal must cite one of the accepted reason codes.
- Value answers are compared in a typed mode: `int`, `float` (tolerance 0.01), normalized string, or set.
- A refusal declared on a value question scores zero.

Replay fails closed: an unknown tool, or a tool error in the ground-truth recipe, raises an exception instead of hashing a partial state. Pitch alone uses a rubric verifier with an LLM judge.

I ran `fingerprint()` for `banking_l1` and `retail_l1` offline with the orchestrator venv's Python 3.11.17. Both matched the pinned hashes, and each took about 0.1 s. Note that `pyproject` declares Python ≥3.12, so `pip install -e .` would refuse this interpreter; for local runs, put the clone on `sys.path` instead of installing it.

## Pointing the client at :8070 or :8000

`ModelConfig` takes any `base_url`. `resolved_key()` reads `SLB_API_KEY`, falls back to `OPENAI_API_KEY`, and finally sends `EMPTY`, so key-less local servers work. `LLM.complete` behaves as follows on every call:

- It always streams.
- It sends the tool list with `parallel_tool_calls=False` and `stream_options={"include_usage": True}`.
- It sets `max_tokens=65,536` by default.
- It puts `reasoning_effort="high"` in the request body unless that is set to None. The CLI's `--reasoning-effort none` does this, as `examples/local_server.sh` shows.

It rebuilds streamed tool-call deltas by index and raises `ProviderParseError` if a call arrives without a function name, so the server must emit OpenAI-style streamed `tool_calls`. Other limits are a 600 s per-call watchdog and 8 retries. Per episode, the budgets are 50 tool calls, 100 turns and 256k output tokens.

For :8070 (the llama-server running Qwen4-35B-A3B), the working setup is `base_url=http://127.0.0.1:8070/v1` with reasoning effort `none`. I recommend building the `ModelConfig` in Python rather than using the CLI, for two reasons. The CLI does not expose `max_tokens`, so a 65,536-token request would be sent on every turn. It also defaults to 8 concurrent episodes, which is too many for a shared CPU host.

The orchestrator on :8000 is also reachable. At orchestrator 02127f1, `openai_compat.py` handles client tools in `_run_client_tool_completion` (line 954), passes `parallel_tool_calls` through (line 982), and emits indexed streamed `tool_calls` deltas (line 2859). However, it routes requests and can inject and strip server-side tools (lines 1010-1035), so it measures the orchestrator-as-agent rather than the raw model. Treat it as a separate arm, not a substitute for :8070.

## Methods and harness adapters

A method subclasses `Method`. `context(task, phase, window)` returns text that is appended to the system prompt. `update(results)` is called once per serving block (default `block_size=12`) with `EpisodeResult` rows, each carrying the instruction, stream position, reward and full episode record. Learning methods must not read `task.z`, the ground truth or the rules. The CLI's `--method` accepts only `blind`, `oracle` and `rag`; any other subclass runs through `runner.run()`. RAG is BM25 top-8 (k1=1.5, b=0.75) over the instruction text with its timestamp line removed. Its case store is frozen within each block, and each retrieved record is capped at 100k characters.

Mem0, SkillOpt, Continual Harness and Prime appear in this tree only as result rows: 40 data rows in `docs/leaderboard.csv`, plus the website JSON. Reproducing those arms locally therefore means writing adapters against the two-hook interface. That interface maps cleanly onto SkillBank: `context()` would supply the retrieved skills, and `update()` would run skill evolution over each block's records.

## Learning-dynamics metrics

`scoring.py` computes setting scores only. A task is Hidden when `slice == "adapt"` (every Pitch task is Hidden). Avg. H averages nine settings and Avg. F averages six, and each is reported only when every setting is present.

The learning-dynamics analyses live only as precomputed series in `website/data/figures.json`, which `website/build.py` reads to render the findings text:

- `speed`: adaptation curves over x = 0..11, per domain and harness.
- `drop`: learn-versus-drop rates in bins 1st / 2-3 / 4-6 / 7-10.
- `explore`: distinct-answer exploration over K = 1..8.
- `ka`: knowledge acquisition from −3 to +5 encounters around the first success.

Each result row still carries what a local analyzer needs: phase, window, stream timestamp, family, slice, category, reward, full trace and the retrieved timestamps. SLB-LEARNING-DYNAMICS-METRICS-1 should therefore compute these metrics from our own JSONL rows using the paper's definitions, and use `figures.json` as a shape reference for the published harnesses.

## Reference numbers for the local pilot

The published DeepSeek V4.1 Flash Banking L1 Hidden scores are:

| Arm | Hidden score |
|---|---|
| Oracle | 100.0 |
| Blind | 0.0 |
| RAG | 52.4 |
| Mem0 | 44.0 |
| CH | 83.3 |
| Prime | 71.4 |
| SkillOpt | 19.0 |

On Fully Specified tasks, Blind scores 88.3 and RAG 85.1. A Blind or Oracle arm costs 178 test episodes. RAG costs 514 episodes: 336 serving and 178 test. Temperature is left at the provider default, and the published cells are single runs, so a local gap of only a few points is not evidence of a difference.
