# d10: LIMIT, fastsh, Antinuous Monitor, Familiar-1, Ideogram 4.6 dev

lane_head: `1447dcc2fd393ecb75dafaa9ee7c2ffd28703969`. fastsh pinned at `14eaed7`. Orchestrator source read at `ab2f9aa3`.

## LIMIT: design implications for hybrid retrieval
- Theorem: d >= log C(n,k) / log(1+1/gamma). At n=4096 (MAX_DENSE_CHUNKS), k=5, gamma=0.1 this is about 15 dims, so the formal bound does not bind EG2@256.
- The paper's k=2 free-embedding fit evaluated at d=256 gives about 66,505 docs (my extrapolation, best case with test-set-optimized vectors). Real embedders did far worse, so the bound gives no safety margin.
- Appendix D: sign-rank(2A-1) - 1 <= rank_rop(A) <= sign-rank(2A-1). Sign-rank is at most 2k for k relevant docs per query, but needs effectively infinite precision.
- Dimension helps on LIMIT, so include EG2@768 as a control against the 256 truncation.
- Keep both legs: BM25 covers LIMIT-style combinatorial lexical queries, dense covers synonyms. Hybrid itself is untested by the paper.
- Multi-vector (ModernColBERT, already used by our KB index) is better but does not solve LIMIT.
- No change to dense-pool defaults; the REPL-EMB-2.2 rule still governs.

## fastsh audit
- Windows only: unconditional `mod runner_win` with Win32 imports; CI is Windows only (Linux build not attempted).
- Stall cutoff: Job Object + IOCP; after the primary exits, remaining helpers are terminated (10 ms grace, 50 ms fallback), then a bounded 50 ms completion drain on timeout/abort; sessions use a 100 ms EOF grace.
- Linux pattern worth noting: bound the post-exit pipe drain and kill the whole process group/cgroup, instead of waiting for EOF. See D10-A3.

## Claim verification

| id | # | claim | status |
|---|---|---|---|
| intake-3834 | 0 | Antinuous Monitor is a hosted-product pair model that watches a coding agent session, blocks test tampering and steers. | quote verified in extract; source-reported, not reproduced |
| intake-3834 | 1 | The pair model is a post-trained Inkling 2 Mini. | quote verified in extract; source-reported, not reproduced |
| intake-3834 | 2 | Test-skip style edits are stopped by deterministic guards that need no model call. | quote verified in extract; source-reported, not reproduced |
| intake-3834 | 3 | Prompts, tool calls and results are sent off-machine after client-side secret redaction. | quote verified in extract; source-reported, not reproduced |
| intake-3835 | 0 | fastsh is a Windows-targeted standalone command runner. | quote verified in extract; source-reported, not reproduced |
| intake-3835 | 1 | Its README attributes Windows agent slowness partly to a new shell process per command. | quote verified in extract; source-reported, not reproduced |
| intake-3835 | 2 | The vendor reports the orphaned-child pipe stall falling from 25-60 s to under 100 ms for single jobs. | quote verified in extract; source-reported, not reproduced |
| intake-3835 | 3 | The project states it is not a process or network sandbox. | quote verified in extract; source-reported, not reproduced |
| intake-3836 | 0 | The number of top-k document subsets a single-vector embedder can return is limited by its dimension. | quote verified in extract; source-reported, not reproduced |
| intake-3836 | 1 | On LIMIT, BM25 is near-perfect and multi-vector beats single-vector but does not solve the task. | quote verified in extract; source-reported, not reproduced |
| intake-3836 | 2 | With synonym substitution BM25 falls below the neural models. | quote verified in extract; source-reported, not reproduced |
| intake-3836 | 3 | A long-context LLM reranker solves the 46-document LIMIT-small set. | quote verified in extract; source-reported, not reproduced |
| intake-3836 | 4 | The paper leaves hybrid sparse/dense solutions to future work. | quote verified in extract; source-reported, not reproduced |
| intake-3837 | 0 | Familiar-1 is a vendor-announced 27B end-to-end full-duplex speech model without delegation. | quote verified in extract; source-reported, not reproduced |
| intake-3837 | 1 | It serves one live call on a single A100 80GB, with 80 ms rows executing in 54-55 ms. | quote verified in extract; source-reported, not reproduced |
| intake-3837 | 2 | Median time to first word on live calls is 0.94 s vs 1.25 s for GPT-Live. | quote verified in extract; source-reported, not reproduced |
| intake-3837 | 3 | The conversion retains 89.8% of written text-base accuracy overall. | quote verified in extract; source-reported, not reproduced |
| intake-3838 | 0 | Ideogram 4.6 dev is an open-weight image editing and generation model. | quote verified in extract; source-reported, not reproduced |
| intake-3838 | 1 | Weights allow non-commercial use, plus commercial use under US$1M annual revenue. | quote verified in extract; source-reported, not reproduced |
| intake-3838 | 2 | The 9.3B model is a 38 GB bf16 download including text encoder, VAE and LoRA; fp8/nf4 fit a 24 GB GPU. | quote verified in extract; source-reported, not reproduced |
| intake-3838 | 3 | Sampling takes 12 steps without classifier-free guidance. | quote verified in extract; source-reported, not reproduced |

## Verdicts and corrections
### intake-3834 Antinuous Monitor: Vendor SaaS; watch only, no adoption
source_revision: https://antinuous.com/monitor
- claim: Benchmark gains are vendor-run on MisalignmentBench; the page text gives no n, seeds or intervals.
- claim: The 100% vs 75% CDC lakehouse example is a single-task anecdote.
- dive: Not a local or open-weight artifact on the evidence of this page. The only transferable idea is the deterministic pre-edit guard.
### intake-3835 fastsh: Windows-only; not usable on Linux EPYC; no adoption
source_revision: https://github.com/QwinkleTee/fastsh
- claim: README says "150 ms pipe close"; source has EOF_DRAIN_GRACE_MS=100 (src/session.rs:20) for sessions and a 10 ms helper-reap grace for one-shot runs (src/runner_win.rs:1653).
- claim: The cutoff is mainly Job Object termination of leftover helpers after the primary exits, not an output-idle timeout.
- claim: Speedup figures are vendor benchmarks on Windows 11; not reproduced.
- dive: Linux build: main.rs declares mod runner_win without cfg and that file imports std::os::windows and windows_sys; CI matrix is Windows only. Inferred not to build on Linux (not compiled).
### intake-3836 On the Theoretical Limitations of Embedding-Based Retrieval (LIMIT): Adopt as retrieval eval/design constraint
source_revision: https://arxiv.org/html/2508.21038v2
- claim: The theorem bounds realizing ALL k-subsets with margin; it does not say which real queries fail.
- claim: Free-embedding critical-n values are a polynomial extrapolation, k=2.
- claim: The 100% reranker result is Gemini-2.5-Pro seeing all 46 documents at once; not evidence for a local pointwise cross-encoder.
- dive: Does not validate BM25+dense+RRF: hybrids are untested in the paper. It motivates the test only.
### intake-3837 Familiar-1: Watch; no weights announced on the page
source_revision: https://familiar.io/blog/introducing-familiar-1
- claim: BBA used a 120 s limit for Familiar-1 vs 750 s for GPT-Live; at equal 750 s Familiar-1 is 87.4%, a smaller lead than the headline 10.6 points.
- claim: One sample per question, LLM judge; approximate noise 2-5 points; live turn-taking n=30 calls per system.
- dive: The page announces a playground and pricing; it gives no weights link. "Release" means a hosted service as far as this source shows.
### intake-3838 Ideogram 4.6 dev: No priority for EPYC/MI210 text serving
source_revision: https://huggingface.co/ideogram-ai/Ideogram-4.6-dev
- claim: License is not purely non-commercial: there is an under-US$1M revenue commercial allowance; API/hosting offerings need a separate agreement.
- claim: Hive safety screening, when keys are set, sends prompts and images off-machine.
- dive: Personal use is unaffected by the license. The card lists ROCm support, but MI210 was not tested.

## Derived actionables ledger
| id | action | target | source | cost |
|---|---|---|---|---|
| D10-A1 | Add a LIMIT-small (46 docs, all pairs) plus synonym-variant cell to the REPL-EMB eval set: BM25, EG2@256, EG2@768, RRF(BM25+EG2), and +reranker; report recall@2/@10. Non-gating stress cell; it does not replace the REPL-EMB-2.1 kill rule. | handoffs/active/harness-program.md (REPL-EMB-2.x) | intake-3836 | inference, small |
| D10-A2 | In that cell check RRF (RRF_K=60) does not demote BM25-only hits relative to BM25 alone, and slice recall by lexical-overlap vs paraphrase. | harness-program.md (REPL-EMB-4.x) / memory-program.md raw-log hybrid | intake-3836 | inference, small |
| D10-A3 | Probe broker_v6 with a command that exits while a background child holds stdout (sleep 30 & echo done). communicate() at broker_v6.py:1197 may wait to timeout and mark timed_out. Unverified: the shim may already prevent it. If reproduced, reap the cgroup/process group on primary exit with a short drain. | epyc-orchestrator src/repl_environment/broker_v6.py | intake-3835 | non-inference |

## Dive-surfaced sources
- https://github.com/google-deepmind/limit: LIMIT data and code
- https://huggingface.co/lightonai/GTE-ModernColBERT-v1: multi-vector comparator
- https://github.com/ideogram-oss/ideogram4.6: Ideogram inference code
- https://familiar.io/playground: hosted demo; not fetched

Artifact audit: clean
